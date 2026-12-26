#!/usr/bin/env python3
"""`Deixis=Dist` → `Deixis=Remt` em todo o corpus (decisão de FFG, 26/12/2026). `Remt` é o valor do UD para distal.

Mudança por regra: não recebe `Auto=`. Registro: CorBo/validation/deixis_remt_20261226.tsv.

  python3 scripts/apply_deixis_remt_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/deixis_remt_20261226.tsv"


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
            f = t[5].split("|")
            if "Deixis=Dist" in f:
                t[5] = "|".join("Deixis=Remt" if x == "Deixis=Dist" else x for x in f)
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], t[2], t[3], "Dist", "Remt"])
    print(f"{len(log)} tokens; gold: {sum(x[1] == 'gold' for x in log)} em {[*dict.fromkeys(x[0] for x in log if x[1] == 'gold')]}")
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "lema", "upos", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
