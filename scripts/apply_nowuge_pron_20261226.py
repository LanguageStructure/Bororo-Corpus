#!/usr/bin/env python3
"""O plural de *nowu* é PRON, não DET, e tem `Deixis=Med` (decisão de FFG, 26/12/2026).

*nowuge* e *nowugere* (PRON, ou NOUN com `Number=Plur`): PRON, XPOS pron, lema nowu,
`Deixis=Med|Number=Plur|PronType=Dem` (o `Mood=Ind` de *nowugere* fica). *nowugere* ADV (389-6, 448-1), *nowugerema* e
*nowugeraduie* ficam para FFG decidir. Em 582-1, `PronType=Med` (erro de digitação) vira `PronType=Dem`.
Sem `Auto=`. Registro: CorBo/validation/nowuge_pron_20261226.tsv.

  python3 scripts/apply_nowuge_pron_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/nowuge_pron_20261226.tsv"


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
            f = t[1].lower()
            old = t[2:6]
            if f in ("nowuge", "nowugere") and (t[3] == "PRON" or "Number=Plur" in t[5]):
                fe = {x for x in t[5].split("|") if x != "_"} | {"Deixis=Med", "Number=Plur", "PronType=Dem"}
                t[2:6] = ["nowu", "PRON", "pron", "|".join(sorted(fe, key=str.lower))]
            elif f == "nowu" and "PronType=Med" in t[5]:
                t[5] = t[5].replace("PronType=Med", "PronType=Dem")
            if t[2:6] != old:
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], " ".join(old), " ".join(t[2:6])])
    for x in log:
        print(*x, sep=" | ")
    print(len(log), "tokens")
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
