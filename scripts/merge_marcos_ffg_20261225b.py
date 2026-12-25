#!/usr/bin/env python3
"""Integra a 2ª revisão de FFG de Marcos devolvida em 25/12/2026 (noite).

FFG continuou na cópia dele da manhã. Mescla em três vias:
  B = CorBo/validation/revisao_ffg/marcos_20261225_ffg.conllu (manhã), F = arquivo novo, H = CorBo.conllu.
Só entra o que mudou de B para F. Mudança só de léxico (LEMMA/UPOS/FEATS/FORM): a célula vai para H, e a árvore de H
fica. Frase reanotada ou dividida (sent_id novos `…-2`, `…-3`): entra a árvore de F; as células que FFG não mudou e o
Morph= vêm de H. Frase que FFG devolveu sem `# auto_annotation` (B tinha) passa ao gold.
MECANICO: erros de digitação e índices que sobraram da divisão, corrigidos aqui e registrados como `mecânico`.

  python3 scripts/merge_marcos_ffg_20261225b.py ARQUIVO_FFG [--apply]
"""
import argparse, collections, csv, difflib, re, shutil
from pathlib import Path
from importlib import util

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
VAL = ROOT / "CorBo/validation"
BASE = VAL / "revisao_ffg/marcos_20261225_ffg.conllu"
TAG = "marcos_20261225b"
P = "NT-OCH-Mc-"


def mod(name):
    spec = util.spec_from_file_location(name, ROOT / f"scripts/{name}.py")
    m = util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


M1 = mod("merge_marcos_ffg_20261225")
get, put, load, toks, with_toks, set_text = M1.get, M1.put, M1.load, M1.toks, M1.with_toks, M1.set_text
FORM, LEMMA, UPOS, XPOS, FEATS, HEAD, DEPREL, DEPS, MISC = range(1, 10)
MECANICO = {
    ("14.43-tit", 7, HEAD): "3",                # apontava para jidu, agora dividido
    ("14.51", 14, DEPREL): "parataxis",         # tinha HEAD 3 com o rótulo root
    ("14.57", 2, FEATS): "Mood=Ind|Number=Plur|PronType=Ind",       # Person=Plur
    ("14.59", 5, XPOS): "x",                    # pxosp
    ("14.60", 19, FEATS): "Mood=Ind|Number=Sing|Person=2|Polarity=Neg|Status=Irr",   # como em 15.4
    ("15.1-tit", 4, FORM): "jokorai", ("15.1-tit", 4, LEMMA): "jokorai", ("15.1-tit", 4, XPOS): "posp",
    ("15.2", 8, LEMMA): "kurirewu",
}
TEXTO = {"14.42": "Taragojedo, marigu paduwo , cewu umode imaguwu puredugodure.",
         "14.66-tit": "Pedro ui tuioruduwa bokwado Jesus ji tu ."}
# verbos que ainda estavam PROPN por causa da maiúscula (decisão de FFG de 25/12 para casos iguais)
VERBO = {("14.60", 19), ("15.4", 7)}
SILVER = {"15.2-2"}                             # uu: UPOS por decidir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ffg", type=Path)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    B, F, H = load(BASE), load(a.ffg), load(CONLLU)
    table = mod("integrate_marcos_ochoa").morph_table(CONLLU)
    kids = collections.OrderedDict()
    for s in F:
        if s not in B:
            kids.setdefault(re.sub(r"-\d+$", "", s), []).append(s)
    if set(B) - set(F):
        raise SystemExit(f"faltam em F: {set(B) - set(F)}")
    new, kind, mech, used = {}, {}, [], set()

    def fix(n, ts):
        for i, t in enumerate(ts, 1):
            for c in range(1, 8):
                if (n, i, c) in MECANICO:
                    used.add((n, i, c))
                    if t[c] != MECANICO[n, i, c]:
                        mech.append((n, f"{t[1]}: {t[c]}", MECANICO[n, i, c]))
                        t[c] = MECANICO[n, i, c]
            if (n, i) in VERBO:
                mech.append((n, f"{t[1]}: {t[UPOS]}", "VERB"))
                t[UPOS], t[XPOS] = "VERB", "v"
            if t[LEMMA] == "Cristo" and t[XPOS] == "_":
                t[XPOS] = "propn"
            if t[FEATS] != "_":
                t[FEATS] = "|".join(sorted(t[FEATS].split("|"), key=str.lower))

    for s in F:
        if s not in B or (F[s] == B[s] and s not in kids):
            continue
        fam = [s] + kids.get(s, [])
        ft = [(n, t) for n in fam for t in toks(F[n])]
        bt, ht = toks(B[s]), toks(H[s])
        low = lambda ts: [t[1].casefold() for t in ts]
        same_len = len(fam) == 1 and len(ft) == len(bt)
        arv = not same_len or any(x[1][k] != y[k] for x, y in zip(ft, bt) for k in (HEAD, DEPREL))
        rev = not any(l.startswith("# auto_annotation") for l in F[s]) and any(l.startswith("# auto_annotation") for l in B[s])
        n0 = s[len(P):]
        if not arv and not rev and [x[1] for x in ft] == bt and re.sub(r"\s", "", get(F[s], "text")) == re.sub(r"\s", "", get(B[s], "text")) and get(F[s], "text_por") == get(B[s], "text_por"):
            print("só espaços no # text, ignorada:", s)
            continue
        bs = []
        if not arv:                                                  # só léxico ou comentários
            res = [list(t) for t in ht]
            pos = {}                                                 # posição em B -> token de H (H pode ter outra divisão)
            for i, j, n in difflib.SequenceMatcher(None, low(bt), low(ht), autojunk=False).get_matching_blocks():
                pos.update({i + k: res[j + k] for k in range(n)})
            formch = False
            for k, t in enumerate(bt):
                for c in range(1, 9):
                    if ft[k][1][c] != t[c]:
                        if k not in pos:
                            raise SystemExit(f"{s}: {t[1]} mudou nos dois lados")
                        pos[k][c] = ft[k][1][c]
                        formch |= c == FORM
            fix(n0, res)
            b = with_toks(H[s], res)
            if formch or rev:
                set_text(b, TEXTO.get(n0, get(F[s], "text")))
            bs = [(s, b)]
            kind[s] = "léxico/tradução"
        else:
            res = [[*t[:9], "_"] for _, t in ft]
            hk = {}                                                  # posição em B -> token de H
            for i, j, n in difflib.SequenceMatcher(None, low(bt), low(ht), autojunk=False).get_matching_blocks():
                hk.update({i + k: ht[j + k] for k in range(n)})
            for i, j, n in difflib.SequenceMatcher(None, low(bt), [t[1].casefold() for _, t in ft], autojunk=False).get_matching_blocks():
                for k in range(n):
                    h = hk.get(i + k)
                    if h is None:
                        continue
                    for c in (LEMMA, UPOS, XPOS, FEATS, DEPS):
                        if ft[j + k][1][c] == bt[i + k][c]:
                            res[j + k][c] = h[c]
                    m = re.search(r"Morph=[^|]+", h[MISC])
                    if m:
                        res[j + k][MISC] = m[0]
            for t in res:
                m = table.get((t[1].casefold(), t[2].casefold(), t[3]))
                if t[MISC] == "_" and m:
                    t[MISC] = f"Morph={m}"
            for n in fam:
                ts = [t for t, (o, _) in zip(res, ft) if o == n]
                fix(n[len(P):], ts)
                b = [f"# sent_id = {n}" if l.startswith("# sent_id") else l for l in H[s]
                     if l.startswith("#") and not re.match(r"# (auto_tokens|text_por) *=", l)]
                set_text(b, TEXTO.get(n[len(P):], get(F[n], "text")))
                if n != s:
                    b = [l for l in b if not l.startswith("# text_source")]
                bs.append((n, with_toks(b, ts)))
            kind[s] = "dividida" if len(fam) > 1 else "reanotada"
        out = []
        for n, b in bs:
            por = get(F[n], "text_por")
            if por:
                put(b, "text_por", por)
            if (rev or n != s) and n[len(P):] not in SILVER:
                b = [l for l in b if not l.startswith("# auto_")]
            forms = "".join(t[1] for t in toks(b)).replace(" ", "")
            if forms != re.sub(r"\s", "", get(b, "text")):
                print("CONFERIR text x tokens:", n, get(b, "text"), "|", " ".join(t[1] for t in toks(b)))
            out.append(b)
        if [b for b in out] == [H[s]]:
            kind.pop(s)
            continue
        new[s] = out
    falta = set(MECANICO) - used
    if falta:
        raise SystemExit(f"correções mecânicas não aplicadas: {falta}")

    log = [[P + n, "mecânico", x, y] for n, x, y in mech]
    for s, bs in new.items():
        nw = [l for b in bs for l in b]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, H[s], nw, autojunk=False).get_opcodes():
            if op != "equal":
                for k in range(max(i2 - i1, j2 - j1)):
                    log.append([s, kind[s], H[s][i1 + k] if i1 + k < i2 else "", nw[j1 + k] if j1 + k < j2 else ""])
    for k in sorted(set(kind.values())):
        print(k, [s[len(P):] for s in new if kind[s] == k])
    print("frases novas:", sum(len(b) - 1 for b in new.values()))
    print("sem auto_annotation:", [re.search(r"Mc-(.*)", b[0])[1] for bs in new.values() for b in bs if not any(l.startswith("# auto_ann") for l in b)])
    for m in mech:
        print("mecânico", *m, sep=" | ")
    if a.apply:
        parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
        for i, p in enumerate(parts):
            s = M1.sid(p.strip("\n").split("\n"))
            if s in new:
                parts[i] = p[:len(p) - len(p.lstrip("\n"))] + "\n\n".join("\n".join(b) for b in new[s])
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(VAL / f"{TAG}_revisao_ffg.tsv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "tipo", "antes", "depois"])
            w.writerows(log)
        shutil.copyfile(a.ffg, VAL / "revisao_ffg" / f"{TAG}_ffg.conllu")
        print("gravado")


if __name__ == "__main__":
    main()
