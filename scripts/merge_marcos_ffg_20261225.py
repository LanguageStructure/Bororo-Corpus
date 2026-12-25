#!/usr/bin/env python3
"""Integra a revisão de FFG do Evangelho de Marcos (arquivo devolvido em 25/12/2026).

FFG editou a cópia de antes da integração de 28/11/2026. Mescla em três vias:
  B = CorBo_vNext/annotations/marcos-ochoa/MarcosEv_anotado.conllu, F = arquivo de FFG, H = CorBo.conllu.
Célula que FFG não mudou (F == B) fica como em H; Morph= de H fica. HEAD vem de F nas frases reanotadas.

  1. Travessão de fala: FFG o tirou do `# text`; aqui sai também o token `-` depois de `:` (IDs renumerados;
     o que pendia dele passa ao núcleo dele, com o mesmo rótulo).
  2. Lema *kiari* em *kiarigodure*; *cinco* NUM.
  3. Frases reanotadas ou divididas: 6.45-tit e 14.31-14.38.
  4. `# text_por` novos.
Ficam como em H: 14.35 e 14.37 (árvore incompleta em F; só entra o text_por) e as frases que FFG corrigiu
depois, em 28/11/2026 (15.32, 15.34, 15.35, 16.1, 16.12, 16.18, 16.19-tit).
Nenhuma frase muda de camada: `# auto_annotation` fica até FFG confirmar quais vão para o gold.

  python3 scripts/merge_marcos_ffg_20261225.py ARQUIVO_FFG [--apply]
"""
import argparse, csv, difflib, importlib.util, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
BASE = ROOT / "CorBo_vNext/annotations/marcos-ochoa/MarcosEv_anotado.conllu"
VAL = ROOT / "CorBo/validation"
TAG = "marcos_20261225"
P = "NT-OCH-Mc-"
REANOT = {"6.45-tit": ["6.45-tit"], "14.31": ["14.31", "14.31-2"], "14.32-tit": ["14.32-tit"],
          "14.32": ["14.32", "14.32-2"], "14.33": ["14.33"], "14.34": ["14.34"], "14.36": ["14.36"],
          "14.38": ["14.38", "14.38-2", "14.38-3"]}
LEXICO = ["3.5", "6.26", "10.22", "6.44"]
SO_TRADUCAO = ["14.35", "14.37", "15.33-tit", "15.33", "15.34", "15.47", "16.1", "16.12", "16.13"]
# Erros de digitação ou restos de divisão no arquivo de FFG: (frase, ID, coluna) -> valor
MECANICO = {("6.45-tit", "5", 2): "ji", ("14.31-2", "4", 2): "oinodu", ("14.31-2", "5", 6): "3",
            ("6.44", "7", 4): "num", ("6.44", "8", 4): "num"}
MEC_COMENT = {("14.38-2", "text"): "Akurodumodukare tu jao ."}


def sid(b):
    return next((l.split("=", 1)[1].strip() for l in b if l.startswith("# sent_id =")), None)


def load(p):
    return {sid(b): b for b in (x.strip("\n").split("\n") for x in Path(p).read_text(encoding="utf-8").split("\n\n")) if sid(b)}


def toks(b):
    return [[c.strip() for c in l.split("\t")] for l in b if l and not l.startswith("#")]


def get(b, k):
    return next((l.split("=", 1)[1].strip() for l in b if re.match(rf"# {k} *=", l)), "")


def put(b, k, v, after="text"):
    """Troca o comentário k ou o insere depois de `after`."""
    for i, l in enumerate(b):
        if re.match(rf"# {k} *=", l):
            b[i] = f"# {k} = {v}"
            return
    i = max(j for j, l in enumerate(b) if re.match(rf"# ({after}|text) *=", l))
    b.insert(i + 1, f"# {k} = {v}")


def with_toks(b, ts):
    return [l for l in b if l.startswith("#")] + ["\t".join(t) for t in ts]


def set_text(b, new):
    old = get(b, "text")
    if old != new:
        if not get(b, "text_source"):
            put(b, "text_source", old, after="text_por")
        put(b, "text", new)


def drop_dash(b):
    ts = toks(b)
    out = {t[0] for i, t in enumerate(ts) if t[1] == "-" and i and ts[i - 1][1] == ":"}
    head = {t[0]: t[6] for t in ts}
    for t in ts:                    # dependente do travessão passa ao núcleo dele; o rótulo fica (conferir)
        if t[6] in out:
            t[6] = head[t[6]]
            print(f"conferir {sid(b)}: {t[1]} ({t[7]}) pendia do travessão")
    keep = [t for t in ts if t[0] not in out]
    new = {t[0]: str(i) for i, t in enumerate(keep, 1)} | {"0": "0"}
    for t in keep:
        t[0], t[6] = new[t[0]], new.get(t[6], t[6])
    b = with_toks(b, keep)
    set_text(b, re.sub(r": -(?= |$)", ":", get(b, "text")).strip())
    return b, len(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ffg", type=Path)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    B, F, H = load(BASE), load(a.ffg), load(CONLLU)
    spec = importlib.util.spec_from_file_location("imo", ROOT / "scripts/integrate_marcos_ochoa.py")
    imo = importlib.util.module_from_spec(spec); spec.loader.exec_module(imo)
    table = imo.morph_table(CONLLU)

    new, why = {}, {}
    ndash = 0
    for s in F:                                                     # 1. travessões
        if s in B and ": -" in get(B[s], "text") and ": -" not in get(F[s], "text") and ": -" in get(H[s], "text"):
            b, n = drop_dash(list(H[s]))
            ndash += n
            if s == P + "15.31":                                    # FFG: ure minúsculo
                ts = toks(b)
                ts[15][1] = "ure"
                b = with_toks(b, ts)
                set_text(b, get(b, "text").replace("egore: Ure", "egore: ure"))
            new[s], why[s] = [b], "travessão"

    def merge(names, parent):
        ft = [t for n in names for t in toks(F[P + n])]
        own = [n for n in names for _ in toks(F[P + n])]
        bt, ht = toks(B[P + parent]), toks(H[P + parent])
        if [t[1] for t in bt] != [t[1] for t in ht]:
            raise SystemExit(f"{parent}: B e H com tokens diferentes")
        res = [list(t) for t in ft]
        for t in res:
            t[9] = "_"
        sm = difflib.SequenceMatcher(None, [t[1].casefold() for t in bt], [t[1].casefold() for t in ft], autojunk=False)
        for i, j, n in sm.get_matching_blocks():
            for k in range(n):
                for c in (2, 3, 4, 5, 8):
                    if ft[j + k][c] == bt[i + k][c]:
                        res[j + k][c] = ht[i + k][c]
                res[j + k][9] = ht[i + k][9]
        out = []
        for n in names:
            ts = [t for t, o in zip(res, own) if o == n]
            for t in ts:
                for (mn, mid, c), v in MECANICO.items():
                    if (mn, mid) == (n, t[0]):
                        t[c] = v
                m = table.get((t[1].casefold(), t[2].casefold(), t[3]))
                if "Morph=" not in t[9] and m:
                    t[9] = f"Morph={m}" if t[9] == "_" else f"{t[9]}|Morph={m}"
            b = [l for l in H[P + parent] if l.startswith("#") and not re.match(r"# (auto_tokens|text_por) *=", l)]
            b[0:len(b)] = [f"# sent_id = {P + n}" if l.startswith("# sent_id") else l for l in b]
            set_text(b, MEC_COMENT.get((n, "text"), get(F[P + n], "text")))
            if n != names[0]:
                b = [l for l in b if not l.startswith("# text_source")]
            if get(F[P + n], "text_por"):
                put(b, "text_por", get(F[P + n], "text_por"))
            out.append(with_toks(b, ts))
        return out

    for parent, names in REANOT.items():
        new[P + parent], why[P + parent] = merge(names, parent), "reanotada" if len(names) == 1 else "dividida"
    for n in LEXICO:
        b = merge([n], n)[0]
        # só o léxico muda: comentários e árvore de H
        new[P + n], why[P + n] = [with_toks(H[P + n], toks(b))], "lema/UPOS"
    for n in SO_TRADUCAO:
        b = list(H[P + n])
        por = get(F[P + n], "text_por").replace("Entnao", "Então")
        put(b, "text_por", re.sub(r"^[¹²³]\s*", "", por))
        new[P + n], why[P + n] = [b], "tradução"

    log = []
    for s, bs in new.items():
        old, nw = H[s], [l for b in bs for l in b]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, nw, autojunk=False).get_opcodes():
            if op != "equal":
                for k in range(max(i2 - i1, j2 - j1)):
                    log.append([s, why[s], old[i1 + k] if i1 + k < i2 else "", nw[j1 + k] if j1 + k < j2 else ""])
    cnt = {w: sum(v == w for v in why.values()) for w in sorted(set(why.values()))}
    print(f"{len(new)} frases alteradas {cnt}; {ndash} tokens de travessão retirados; "
          f"{sum(len(b) - 1 for b in new.values())} frases novas por divisão")
    if a.apply:
        parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
        for i, p in enumerate(parts):
            s = sid(p.strip("\n").split("\n"))
            if s in new:
                lead = p[:len(p) - len(p.lstrip("\n"))]
                parts[i] = lead + "\n\n".join("\n".join(b) for b in new[s])
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(VAL / f"{TAG}_revisao_ffg.tsv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "tipo", "linha_antes", "linha_depois"])
            w.writerows(log)
        shutil.copyfile(a.ffg, VAL / "revisao_ffg" / f"{TAG}_ffg.conllu")
        print("gravado")


if __name__ == "__main__":
    main()
