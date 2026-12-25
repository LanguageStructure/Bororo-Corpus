#!/usr/bin/env python3
"""Decisões de FFG de 25/12/2026 (segunda parte), por regra, sem `Auto=`.

  1. *cewu*: `Deixis=Dist` em todo o corpus (antes, quase sempre `Med`).
  2. O Bororo não usa travessão: sai o token `-` e o sinal no `# text` (o anterior vai para `# text_source`).
     Em 447-1, que é uma lista, `-` vira vírgula. O que pendia do travessão passa ao núcleo dele, com o mesmo
     rótulo; se o travessão era a raiz, a raiz passa ao primeiro dependente que não é pontuação (conferir).
     Ficam para FFG decidir: 469-7, 526-5 e 542-4 (o sinal não introduz fala).
  3. Lema *akiari* -> *kiari* (o *a-* é o índice de 2SG).

  python3 scripts/apply_cewu_travessao_20261225.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/cewu_travessao_20261225.tsv"
PULAR = {"469-7", "526-5", "542-4"}
LISTA = {"447-1"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M))
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log = []
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m:
            continue
        s = m[1].strip()
        start = len(log)
        rec = lambda rule, x, y: log.append([s, "gold" if s in gold else "silver/revisão", rule, x, y])
        lines = p.split("\n")
        idx = [i for i, l in enumerate(lines) if l[:1].isdigit()]
        ts = [lines[i].split("\t") for i in idx]
        for t in ts:
            if t[1].lower() == "cewu" and "Deixis=Med" in t[5]:
                rec("cewu", f"{t[0]} {t[1]} {t[5]}", "Deixis=Dist")
                t[5] = t[5].replace("Deixis=Med", "Deixis=Dist")
            if t[2] == "akiari" and t[3] == "VERB":
                rec("lema", f"{t[1]} akiari", f"{t[1]} kiari")
                t[2] = "kiari"
        dash = {t[0] for t in ts if t[1] == "-"} if s not in PULAR else set()
        com = {i: lines[i] for i in range(len(lines)) if i not in idx}
        extra = None
        if dash:
            by = {t[0]: t for t in ts}
            for d in sorted(dash, key=int):         # travessão como raiz: promove o primeiro dependente
                if by[d][6] == "0":
                    kid = next(t for t in ts if t[6] == d and t[0] not in dash and t[7] != "punct")
                    rec("nova raiz (conferir)", f"{kid[1]} {kid[7]}", f"{kid[1]} root")
                    for t in ts:
                        if t[6] == d and t is not kid:
                            t[6] = kid[0]
                    kid[6], kid[7] = "0", "root"
                    by[d][6] = kid[0]
            for t in ts:
                while t[6] in dash:
                    if t[0] not in dash:
                        rec("dependente do travessão (conferir)", f"{t[1]} ({t[7]})", by[by[t[6]][6]][1])
                    t[6] = by[t[6]][6]
            ti = next(i for i, l in com.items() if l.startswith("# text ="))
            old = com[ti][len("# text ="):].strip()
            if s in LISTA:
                for d in dash:
                    t = by[d]
                    t[1:5], t[5], t[7] = [",", ",", "PUNCT", "punct"], "_", "punct"
                txt = re.sub(r" -(?= |$)", ",", old)
            else:
                auto = sum("Auto" in by[d][9] for d in dash)
                keep = [k for k, t in enumerate(ts) if t[0] not in dash]
                for i, l in com.items():
                    mm = re.match(r"# auto_tokens = (\d+)/(\d+)$", l)
                    if mm:
                        com[i] = f"# auto_tokens = {int(mm[1]) - auto}/{int(mm[2]) - len(dash)}"
                    if l.startswith("# orig_ids ="):
                        o = l.split("=", 1)[1].split()
                        if len(o) == len(ts):
                            com[i] = "# orig_ids = " + " ".join(o[k] for k in keep)
                ts = [ts[k] for k in keep]
                new = {t[0]: str(i) for i, t in enumerate(ts, 1)} | {"0": "0"}
                for t in ts:
                    t[0], t[6] = new[t[0]], new.get(t[6], t[6])
                txt = re.sub(r"(^| )-(?= |$)", "", old).strip()
            com[ti] = f"# text = {txt}"
            rec("travessão", old, txt)
            if not any(l.startswith("# text_source") for l in com.values()):
                extra = (ti, f"# text_source = {old}")
        if len(log) > start:
            out, first = [], idx[0]
            for i in range(len(lines)):
                if i in com:
                    out.append(com[i])
                    if extra and i == extra[0]:
                        out.append(extra[1])
                elif i == first:
                    out += ["\t".join(t) for t in ts]
            parts[n] = "\n".join(out)
    for r in dict.fromkeys(x[2] for x in log):
        print(r, sum(x[2] == r for x in log))
    print("gold alteradas:", [x[0] for x in log if x[1] == "gold"])
    for x in log:
        if x[2] not in ("cewu",):
            print("  ", x[0], x[2], "|", x[3], "->", x[4])
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada_antes", "regra", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
