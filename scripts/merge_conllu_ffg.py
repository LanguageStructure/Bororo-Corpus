#!/usr/bin/env python3
"""Mescla no CoNLL-U canônico a revisão manual de FFG feita sobre uma cópia antiga.

FFG revisou à mão uma cópia do CorBo.conllu de 21/11/2026 (commit 40e9b97). Desde
então o arquivo canônico recebeu correções por regra, decisões de FFG aplicadas por
script e o Evangelho de Marcos. Copiar a revisão por cima desfaria tudo isso; por isso
a mesclagem é em três vias (diff3), como no git, com a cópia de 21/11 como base:

  base  B = CorBo.conllu no commit --base (40e9b97)
  FFG   F = a cópia revisada por FFG (fora do repositório)
  atual H = CorBo.conllu canônico

Por sentença (sent_id):
  F == B  -> H (FFG não mexeu; vale o estado atual)
  H == B  -> F (só FFG mexeu)
  F == H  -> F
  as três diferem -> mescla por token e por célula:
    * tokens alinhados pela forma (minúsculas); trechos que só um lado retokenizou
      vêm desse lado; trechos que os dois retokenizaram de modo diferente vêm de F;
    * FORM, LEMMA, UPOS, XPOS, DEPREL: diff3 da célula;
    * FEATS e MISC: diff3 traço a traço / chave a chave (Auto= removido por FFG some,
      Morph= acrescentado por regra fica);
    * HEAD: diff3 do alvo (o token apontado), renumerado no fim;
    * comentários: diff3 por chave (# text, # text_por, # auto_annotation...).
  Conflito real (as três versões diferentes na mesma célula): vale F, e a célula vai
  para a planilha de conflitos com a coluna `decisao` para FFG conferir.

Sentenças só em H (Marcos, fragmentos #2): ficam, salvo quando FFG as reintegrou ou
renomeou (mesmas formas em outra sentença de F). Sentenças só em F (divisões de FFG,
AdugoBiri renumerado): entram na posição de F. Sentenças de B e H que FFG apagou: saem.
sent_id duplicado em F (210-1 dividida em duas): a segunda vira 210-1-2, na convenção
de FFG (31-3-2, 102-4-2).

  python3 scripts/merge_conllu_ffg.py /fora/do/repo/CorBo_FFG.conllu            # simulação
  python3 scripts/merge_conllu_ffg.py /fora/do/repo/CorBo_FFG.conllu --apply

Registros: CorBo/validation/merge_revisao_ffg_<data>.tsv (uma linha por sentença tocada)
e CorBo/validation/merge_revisao_ffg_<data>_conflitos.tsv (células em conflito).
"""
import argparse
import collections
import csv
import difflib
import re
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
REL = "CorBo/Corpus_Files/CorBo.conllu"
COLS = ("ID", "FORM", "LEMMA", "UPOS", "XPOS", "FEATS", "HEAD", "DEPREL", "DEPS", "MISC")


# ---------------------------------------------------------------- leitura
class Sent:
    __slots__ = ("sid", "comments", "toks", "raw")

    def __init__(self, sid, comments, toks, raw):
        self.sid, self.comments, self.toks, self.raw = sid, comments, toks, raw


def parse(text):
    out = collections.OrderedDict()
    for raw in re.split(r"\n\s*\n", text):
        raw = raw.strip("\n")
        if not raw.strip():
            continue
        comments, toks = [], []
        for line in raw.split("\n"):
            if line.startswith("#"):
                comments.append(line)
            elif line.strip():
                f = line.split("\t")
                toks.append((f + ["_"] * 10)[:10] if len(f) < 10 else f[:10])
        m = next((re.match(r"#\s*sent_id\s*=\s*(.*)$", c) for c in comments if re.match(r"#\s*sent_id\s*=", c)), None)
        sid = m.group(1).strip() if m else "NOID"
        key, i = sid, 2
        while key in out:
            key, i = f"{sid}@@{i}", i + 1
        out[key] = Sent(sid, comments, toks, raw)
    return out


def nform(t):
    return unicodedata.normalize("NFC", t[1]).casefold()


def forms(s):
    return [nform(t) for t in s.toks]


# ---------------------------------------------------------------- diff3 de valores
CONFLICTS = []


AUTO = re.compile(r"(^|\|)(Auto=|AutoLowConf=)")
DO_CLITIC = re.compile(r"^Morph=(.*)=do$")


def pick(b, f, h, where=None, f_auto=False):
    """diff3 de um valor. Conflito: vale F (revisão manual), exceto quando o token de F
    ainda traz Auto=/AutoLowConf= (mudança automática da cópia de FFG): aí vale H."""
    if f == h:
        return f
    if f == b:
        return h
    if h == b:
        return f
    if where is not None:
        CONFLICTS.append((*where, b, f, h, "atual (F automático)" if f_auto else "FFG"))
    return h if f_auto else f


def kv_merge(b, f, h, sep, kv, where, sort=False, f_auto=False):
    """diff3 chave a chave de FEATS (k=v|k=v) ou MISC."""
    def parse_kv(s):
        d = collections.OrderedDict()
        for item in (s or "_").split(sep):
            if item in ("", "_"):
                continue
            k = item.split("=", 1)[0] if kv and "=" in item else item
            d[k] = item
        return d
    db, df, dh = parse_kv(b), parse_kv(f), parse_kv(h)
    keys = list(dh) + [k for k in df if k not in dh] + [k for k in db if k not in dh and k not in df]
    res = collections.OrderedDict()
    for k in keys:
        vb, vf, vh = db.get(k), df.get(k), dh.get(k)
        if vb is not None and vb.endswith("=") and vf not in (None, vb) and vh is None:
            v = vf          # traço vazio na base (Person=): FFG preencheu, a regra tinha apagado
        elif vf and vh and DO_CLITIC.match(vf) and vh == "Morph=" + DO_CLITIC.match(vf).group(1) + "-do":
            v = vh          # causativo -do como sufixo (decisão de FFG, 25/11)
        else:
            v = pick(vb, vf, vh, where + (k,) if where else None, f_auto)
        if v is not None:
            res[k] = v
    items = list(res.values())
    if sort:
        items.sort(key=lambda x: x.split("=", 1)[0].casefold())
    return sep.join(items) if items else "_"


def merge_comments(b, f, h, sid):
    def parse_c(lines):
        d = collections.OrderedDict()
        for line in lines:
            m = re.match(r"(#\s*[^=]+?)\s*=", line)
            k = m.group(1).replace(" ", "") if m else line
            while k in d:
                k += "+"
            d[k] = line
        return d
    db, df, dh = parse_c(b), parse_c(f), parse_c(h)
    keys = list(dh)
    for i, k in enumerate(df):              # chaves novas de F, na posição de F
        if k not in keys:
            prev = next((p for p in reversed(list(df)[:i]) if p in keys), None)
            keys.insert(keys.index(prev) + 1 if prev else 0, k)
    out = []
    oino = lambda x: re.sub(r"\bo?ino\b", "oino", x or "")
    for k in keys:
        vb, vf, vh = db.get(k), df.get(k), dh.get(k)
        if vf and vh and vf.rstrip() == vh.rstrip():
            out.append(vh.rstrip())    # só espaço no fim
            continue
        if vf and vh and vf != vh and vf != vb and vh != vb and oino(vf) == oino(vh):
            out.append(vh)  # inago oino / ako oino (decisão de FFG, 04/12) contra "ino" automático
            continue
        v = pick(vb, vf, vh, (sid, "comentário", k))
        if v is not None:
            out.append(v)
    # sent_id sempre primeiro
    out.sort(key=lambda c: 0 if re.match(r"#\s*sent_id\s*=", c) else 1)
    return out


# ---------------------------------------------------------------- mescla de tokens
def align(a, b):
    """Mapa índice de a -> índice de b para os tokens casados (formas iguais)."""
    m = {}
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = blk.b + k
    return m


def merge_tokens(B, F, H, sid, stats):
    fb, ff, fh = forms(B), forms(F), forms(H)
    mF, mH = align(fb, ff), align(fb, fh)
    stable = [b for b in range(len(fb)) if b in mF and b in mH]
    # garante monotonia (SequenceMatcher já é monotônico em cada lado)
    items = []   # (origem, iB, iF, iH)

    def segment(b0, b1, f0, f1, h0, h1):
        bs, fs, hs = fb[b0:b1], ff[f0:f1], fh[h0:h1]
        if not (bs or fs or hs):
            return
        if fs == bs and hs == bs:
            for k in range(len(bs)):
                items.append(("S", b0 + k, f0 + k, h0 + k))
        elif fs == bs:
            items.extend(("H", None, None, h) for h in range(h0, h1))
            if any(F.toks[f0 + k][2:] != B.toks[b0 + k][2:] for k in range(len(bs))):
                stats["edição de FFG perdida em trecho retokenizado na versão atual"] += 1
                CONFLICTS.append((sid, "tokens", f"{b0+1}-{b1}", " ".join(bs), "(células editadas)", " ".join(hs), "atual (retokenizada)"))
        elif hs == bs:
            items.extend(("F", None, f, None) for f in range(f0, f1))
        elif fs == hs:
            for k in range(len(fs)):
                items.append(("FH", b0 + k if len(bs) == len(fs) else None, f0 + k, h0 + k))
        else:
            f_auto = fs and all(AUTO.search(F.toks[f][9]) for f in range(f0, f1))
            if f_auto:
                items.extend(("H", None, None, h) for h in range(h0, h1))
                stats["retokenização em conflito (F automático: vale a atual)"] += 1
            else:
                items.extend(("F", None, f, None) for f in range(f0, f1))
                stats["retokenização em conflito (vale FFG)"] += 1
            CONFLICTS.append((sid, "tokens", f"{b0+1}-{b1}", " ".join(bs), " ".join(fs), " ".join(hs),
                              "atual (F automático)" if f_auto else "FFG"))

    def ngram_dup(seq_items):
        """Material duplicado: um 5-grama mais frequente no resultado que em F e em H
        (as duas versões acrescentaram o mesmo trecho em pontos diferentes)."""
        def grams(x):
            return collections.Counter(tuple(x[i:i + 5]) for i in range(len(x) - 4))
        res = [ff[jf] if jf is not None else fh[jh] for o, ib, jf, jh in seq_items]
        gr, gf, gh = grams(res), grams(ff), grams(fh)
        return any(v > max(gf.get(g, 0), gh.get(g, 0)) for g, v in gr.items())

    pb = pf = ph = -1
    for b in stable:
        f, h = mF[b], mH[b]
        if f <= pf or h <= ph:          # cruzamento: trata como não estável
            continue
        segment(pb + 1, b, pf + 1, f, ph + 1, h)
        items.append(("S", b, f, h))
        pb, pf, ph = b, f, h
    segment(pb + 1, len(fb), pf + 1, len(ff), ph + 1, len(fh))
    if ngram_dup(items):
        # vale a tokenização de F; células mescladas com H onde o token casa nas três versões
        invF0 = {v: k for k, v in mF.items()}
        items = [("S", invF0[f], f, mH[invF0[f]]) if f in invF0 and invF0[f] in mH else ("F", None, f, None)
                 for f in range(len(ff))]
        stats["trecho duplicado evitado (vale a tokenização de FFG)"] += 1
        CONFLICTS.append((sid, "tokens", "", " ".join(fb), " ".join(ff), " ".join(fh), "FFG (duplicação evitada)"))

    # posições no resultado
    pos = {"B": {}, "F": {}, "H": {}}
    for i, (o, ib, jf, jh) in enumerate(items):
        if ib is not None and o in ("S", "FH"):
            pos["B"][ib] = i
        if jf is not None:
            pos["F"][jf] = i
        if jh is not None:
            pos["H"][jh] = i
    invF = {v: k for k, v in mF.items()}
    invH = {v: k for k, v in mH.items()}
    idmap = {s: {t[0]: k for k, t in enumerate(x.toks)} for s, x in (("B", B), ("F", F), ("H", H))}
    toks = {"B": B.toks, "F": F.toks, "H": H.toks}

    def target(side, i):
        """Alvo do HEAD do token i do lado: 'root', '_' ou índice no próprio lado."""
        hv = toks[side][i][6]
        if hv == "0":
            return "root"
        j = idmap[side].get(hv)
        return j if j is not None else "_"

    def in_base(side, t):
        if t in ("root", "_"):
            return t
        if side == "B":
            return t
        inv = invF if side == "F" else invH
        return inv.get(t, (side, t))

    def to_out(side, t):
        if t in ("root", "_"):
            return t
        if t in pos[side]:
            return pos[side][t]
        inv = invF if side == "F" else invH if side == "H" else None
        b = t if side == "B" else (inv.get(t) if inv else None)
        if b is not None and b in pos["B"]:
            return pos["B"][b]
        for other in ("F", "H"):            # o alvo pode ter vindo do outro lado
            m = mF if other == "F" else mH
            if b is not None and b in m and m[b] in pos[other]:
                return pos[other][m[b]]
        return None

    out = []
    for i, (o, ib, jf, jh) in enumerate(items):
        if o in ("F", "H"):
            side, j = ("F", jf) if o == "F" else ("H", jh)
            row = list(toks[side][j])
            t = to_out(side, target(side, j))
            if t is None:
                stats["HEAD sem alvo no resultado"] += 1
                t = "_"
            row[6] = t
            out.append(row)
            continue
        bt = B.toks[ib] if ib is not None else None
        ft, ht = F.toks[jf], H.toks[jh]
        where = lambda c: (sid, ht[1], COLS[c])
        row = [None] * 10
        # sem base (trecho retokenizado igual pelos dois lados): vale F
        base = bt if bt else ht
        fa = bool(AUTO.search(ft[9]))
        for c in (1, 2, 3, 4, 8):
            row[c] = pick(base[c], ft[c], ht[c], where(c) if bt else None, fa)
        row[5] = kv_merge(base[5], ft[5], ht[5], "|", True, where(5) if bt else None, sort=True, f_auto=fa)
        row[9] = kv_merge(base[9], ft[9], ht[9], "|", True, where(9) if bt else None, f_auto=fa)
        # HEAD
        tf, th = target("F", jf), target("H", jh)
        # HEAD e DEPREL juntos (misturar os dois lados criaria raízes e árvores incoerentes)
        if bt is not None:
            tb = target("B", ib)
            cf = in_base("F", tf) != tb or ft[7] != bt[7]
            ch = in_base("H", th) != tb or ht[7] != bt[7]
            of, oh = to_out("F", tf), to_out("H", th)
            choice = ("F", tf) if cf and of is not None else ("H", th)
            if cf and ch and of is not None and oh is not None and (of, ft[7]) != (oh, ht[7]):
                if fa:
                    choice = ("H", th)
                lab = lambda x, t: (x.toks[t][1] if isinstance(t, int) else t)
                CONFLICTS.append((sid, ht[1], "HEAD+DEPREL", f"{lab(B, tb)}/{bt[7]}", f"{lab(F, tf)}/{ft[7]}",
                                  f"{lab(H, th)}/{ht[7]}", "atual (F automático)" if fa else "FFG"))
        else:
            choice = ("F", tf)
        row[7] = ft[7] if choice[0] == "F" else ht[7]
        t = to_out(*choice)
        if t is None:
            alt = ("H", th) if choice[0] == "F" else ("F", tf)
            t = to_out(*alt)
        if t is None:
            stats["HEAD sem alvo no resultado"] += 1
            t = "_"
        row[6] = t
        out.append(row)
    # renumera
    for k, row in enumerate(out):
        row[0] = str(k + 1)
    for row in out:
        if isinstance(row[6], int):
            row[6] = str(row[6] + 1)
        elif row[6] == "root":
            row[6] = "0"
    return out


def render(comments, toks):
    return "\n".join(comments + ["\t".join(r) for r in toks])


def fmt(s):
    return render(s.comments, s.toks)


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ffg")
    ap.add_argument("--base", default="40e9b97")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--date", default="20261213")
    a = ap.parse_args()
    ffg = Path(a.ffg).resolve()
    B = parse(subprocess.run(["git", "-C", str(ROOT), "show", f"{a.base}:{REL}"], capture_output=True, text=True, check=True).stdout)
    H = parse(CANON.read_text(encoding="utf-8"))
    F = parse(ffg.read_text(encoding="utf-8"))
    log, stats = [], collections.Counter()

    # sent_id duplicado em F: a segunda ocorrência ganha -2 (convenção de FFG)
    for k in [k for k in F if "@@" in k]:
        base_id, n = k.split("@@")
        new = f"{base_id}-{n}"
        s = F[k]
        s.sid = new
        s.comments = [re.sub(r"^(#\s*sent_id\s*=\s*).*$", rf"\g<1>{new}", c) for c in s.comments]
        F = collections.OrderedDict((new if kk == k else kk, v) for kk, v in F.items())
        log.append((new, "id duplicado em F renomeado", f"segunda sentença {base_id} da cópia de FFG"))

    fkeys = list(F)
    f_only = [k for k in fkeys if k not in H and k not in B]
    by_forms_F = collections.defaultdict(list)
    for k in f_only:
        by_forms_F[tuple(forms(F[k]))].append(k)
    split_parents = set()                   # sentenças que FFG dividiu: vale a versão de F
    for k in f_only:
        i = fkeys.index(k)
        if i and fkeys[i - 1] in H:
            split_parents.add(fkeys[i - 1])

    merged = collections.OrderedDict()
    consumed = set()

    def contains(seq, sub):
        n = len(sub)
        return n > 0 and any(seq[i:i + n] == sub for i in range(len(seq) - n + 1))

    for k, h in H.items():
        if k in F:
            f, b = F[k], B.get(k)
            if b is None:
                merged[k] = fmt(f) if fmt(f) != fmt(h) else fmt(h)
                stats["sem base: vale FFG"] += fmt(f) != fmt(h)
                if fmt(f) != fmt(h):
                    log.append((k, "sem base, vale FFG", ""))
                continue
            sf, sh, sb = fmt(f), fmt(h), fmt(b)
            if sf == sb:
                merged[k] = sh
                stats["inalterada por FFG (fica a atual)"] += 1
            elif sh == sb or sf == sh:
                merged[k] = sf
                stats["só FFG mudou"] += 1
                log.append((k, "revisão de FFG", ""))
            elif k in split_parents and forms(f) != forms(h):
                merged[k] = sf
                stats["dividida por FFG (vale FFG)"] += 1
                log.append((k, "dividida por FFG: vale a versão de FFG", ""))
            else:
                n0 = len(CONFLICTS)
                toks = merge_tokens(b, f, h, k, stats)
                com = merge_comments(b.comments, f.comments, h.comments, k)
                merged[k] = render(com, toks)
                stats["mesclada (FFG + regras posteriores)"] += 1
                log.append((k, "mesclada", f"{len(CONFLICTS) - n0} conflito(s), vale FFG" if len(CONFLICTS) > n0 else ""))
            continue
        # só na versão atual
        hf = tuple(forms(h))
        twin = next((x for x in by_forms_F.get(hf, []) if x not in consumed), None)
        parent = re.split(r"#|@@", k)[0]
        if twin:
            consumed.add(twin)
            merged[twin] = fmt(F[twin])
            stats["renomeada por FFG"] += 1
            log.append((twin, "renomeada por FFG", f"era {k}"))
        elif k in B and k not in F:
            stats["apagada por FFG"] += 1
            elsewhere = any(contains(forms(F[x]), list(hf)) for x in F) if hf else False
            log.append((k, "apagada por FFG", "formas presentes em outra sentença de F" if elsewhere else "formas ausentes de F"))
        elif parent in F and hf and contains(forms(F[parent]), list(hf)):
            stats["fragmento reintegrado por FFG"] += 1
            log.append((k, "fragmento reintegrado por FFG", f"em {parent}"))
        else:
            merged[k] = fmt(h)
            stats["só na versão atual (fica)"] += 1

    # sentenças novas de F, na posição de F
    keys = list(merged)
    for k in f_only:
        if k in consumed or k in merged:
            continue
        i = fkeys.index(k)
        prev = next((p for p in reversed(fkeys[:i]) if p in merged), None)
        at = keys.index(prev) + 1 if prev else 0
        keys.insert(at, k)
        merged[k] = fmt(F[k])
        stats["nova de FFG"] += 1
        log.append((k, "nova de FFG", f"depois de {prev}"))
    out = "\n\n".join(merged[k] for k in keys) + "\n\n"

    for k, v in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"{v:6d}  {k}")
    print(f"{len(CONFLICTS):6d}  células/trechos em conflito (vale FFG)")
    print("sentenças:", len(H), "->", len(keys))
    if not a.apply:
        print("Simulação. Use --apply para gravar.")
        return
    CANON.write_text(out, encoding="utf-8")
    val = ROOT / "CorBo/validation"
    with open(val / f"merge_revisao_ffg_{a.date}.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(("data", "regra", "sent_id", "acao", "nota"))
        for r in log:
            w.writerow((a.date, "mesclagem diff3 da revisão manual de FFG (base 40e9b97)", *r))
    with open(val / f"merge_revisao_ffg_{a.date}_conflitos.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(("sent_id", "token", "campo", "base_21nov", "ffg", "versao_atual", "aplicado", "decisao"))
        for r in CONFLICTS:
            r = list(r)
            if len(r) == 8:     # FEATS/MISC: campo:chave
                r = [r[0], r[1], f"{r[2]}:{r[3]}", *r[4:8]]
            if r[1] == "comentário":
                r[1] = ""
            w.writerow(["" if x is None else x for x in r[:7]] + [""])
    print("gravado:", CANON.relative_to(ROOT))


if __name__ == "__main__":
    main()
