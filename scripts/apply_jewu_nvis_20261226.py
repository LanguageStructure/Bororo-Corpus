#!/usr/bin/env python3
"""*jewu* é `Deixis=Nvis` (não visível), não `Remt` (decisão de FFG, 26/12/2026).

Vale para *jewu* e *jewure* (= jewu=re) com lema jewu, qualquer que seja o UPOS. Sem `Auto=`.
Registro: CorBo/validation/jewu_nvis_20261226.tsv.

  python3 scripts/apply_jewu_nvis_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/jewu_nvis_20261226.tsv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M))
    lines = CONLLU.read_text(encoding="utf-8").split("\n")
    log, sid = [], ""
    for i, l in enumerate(lines):
        if l.startswith("# sent_id = "):
            sid = l[12:].strip()
        elif l[:1].isdigit():
            t = l.split("\t")
            if t[1].lower() in ("jewu", "jewure") and t[2] == "jewu" and "Deixis=Nvis" not in t[5]:
                old = t[5]
                fe = [x for x in old.split("|") if x != "_" and not x.startswith("Deixis=")] + ["Deixis=Nvis"]
                t[5] = "|".join(sorted(fe, key=str.lower))
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], t[3], old, t[5]])
    print(len(log), "tokens; gold:", [x[0] for x in log if x[1] == "gold"])
    for x in log:
        if x[4] != "DET":
            print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "upos", "feats_antes", "feats_depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
