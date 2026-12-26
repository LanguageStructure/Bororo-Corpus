#!/usr/bin/env python3
"""Decisões de FFG de 26/12/2026: *nowu* em 862-5 é `Deixis=Med`; *jewu* DET recebe `Deixis=Remt` onde faltava.

Por regra, sem `Auto=`. Registro: CorBo/validation/deixis_nowu_jewu_20261226.tsv.

  python3 scripts/apply_deixis_nowu_jewu_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/deixis_nowu_jewu_20261226.tsv"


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
            old = t[5]
            if sid == "862-5" and t[2] == "nowu":
                t[5] = old.replace("Deixis=Remt", "Deixis=Med")
            elif t[2] == "jewu" and t[3] == "DET" and "Deixis=" not in old:
                t[5] = "|".join(sorted([x for x in old.split("|") if x != "_"] + ["Deixis=Remt"], key=str.lower))
            if t[5] != old:
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], old, t[5]])
    print(len(log), "tokens; gold:", [x[0] for x in log if x[1] == "gold"])
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "feats_antes", "feats_depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
