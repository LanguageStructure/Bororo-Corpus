#!/usr/bin/env python3
"""Demonstrativo sozinho em foco (anteposto) é PRON, não DET (decisão de FFG, 26/12/2026).

Aplicado a boe_ero_03_08 (*nowu ure boe ekuno*), Mc 9.41 (*Cewu ure pobo maku*) e boe_ero_03_13 (*awu okudure*):
UPOS PRON, XPOS pron, `PronType=Dem`; `Deixis` fica. Em 03_08, retomado por *ure*, DEPREL `dislocated`. Os outros demonstrativos antes de pronome sujeito
dependem da leitura de FFG. Sem `Auto=`. Registro: CorBo/validation/demonstrativo_foco_20261226.tsv.

  python3 scripts/apply_demonstrativo_foco_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/demonstrativo_foco_20261226.tsv"
ALVO = {("boe_ero_03_08", "nowu", "discourse"), ("boe_ero_03_13", "awu", "nsubj"), ("NT-OCH-Mc-9.41", "cewu", "dislocated")}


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
            if (sid, t[1].lower(), t[7]) in ALVO and t[3] == "DET":
                old = " ".join(t[3:8])
                t[3], t[4] = "PRON", "pron"
                t[5] = "|".join(sorted(set(t[5].split("|")) - {"_"} | {"PronType=Dem"}, key=str.lower))
                if t[7] == "discourse":
                    t[7] = "dislocated"
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], old, " ".join(t[3:8])])
    if len(log) != len(ALVO):
        raise SystemExit(f"esperados {len(ALVO)}, achados {len(log)}")
    for x in log:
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
