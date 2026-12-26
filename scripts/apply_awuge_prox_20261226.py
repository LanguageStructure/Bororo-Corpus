#!/usr/bin/env python3
"""*awuge* (e *awugere*) PRON plural: `Deixis=Prox`, como *awu* (decisão de FFG, 26/12/2026).

Fica `Deixis=Prox|Number=Plur|PronType=Dem` (mais `Mood=Ind` em *awugere*), lema awu. Sem `Auto=`.
Registro: CorBo/validation/awuge_prox_20261226.tsv.

  python3 scripts/apply_awuge_prox_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/awuge_prox_20261226.tsv"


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
            old = t[2:6]
            if t[1].lower() in ("awuge", "awugere") and t[3] == "PRON":
                fe = {x for x in t[5].split("|") if x != "_"} | {"Deixis=Prox", "Number=Plur", "PronType=Dem"}
                t[2], t[5] = "awu", "|".join(sorted(fe, key=str.lower))
            if t[2:6] != old:
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], " ".join(old), " ".join(t[2:6])])
    print(len(log), "tokens; gold:", [x[0] for x in log if x[1] == "gold"])
    for x in log:
        if x[3].lower() != "awuge":
            print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
