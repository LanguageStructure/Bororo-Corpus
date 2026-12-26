#!/usr/bin/env python3
"""*nowu* não tem `Mood`, `Number` nem `Person` (decisão de FFG, 26/12/2026): os traços saem; `Deixis=Med` e `PronType` ficam.

Só a forma *nowu*. Sem `Auto=`. Registro: CorBo/validation/nowu_tracos_20261226.tsv.

  python3 scripts/clean_nowu_feats_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/nowu_tracos_20261226.tsv"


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
            if t[1].lower() != "nowu":
                continue
            old = t[5]
            t[5] = "|".join(x for x in old.split("|") if x.split("=")[0] not in ("Mood", "Number", "Person")) or "_"
            if t[5] != old:
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], t[3], old, t[5]])
    for x in log:
        print(*x, sep=" | ")
    print(len(log), "tokens")
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "upos", "feats_antes", "feats_depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
