#!/usr/bin/env python3
"""*jewu* e *jewure* que não estavam como DET: DET com nome depois, PRON sem nome (decisão de FFG, 26/12/2026).

DET: XPOS dem, `det` do nome seguinte. PRON: XPOS pron, `PronType=Dem`; a relação fica. Em boe_ero_08_21, *Jewu kugu rice*
("aquele lá é kugu") tem nome depois, mas o nome é o predicado: PRON, `nsubj`. Sem `Auto=`.
Registro: CorBo/validation/jewu_det_pron_20261226.tsv.

  python3 scripts/apply_jewu_det_pron_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/jewu_det_pron_20261226.tsv"
# (sent_id, ID): (UPOS, HEAD novo ou None, DEPREL novo ou None)
ALVO = {("boe_ero_03_08", "5"): ("PRON", None, None), ("boe_ero_03_08", "8"): ("PRON", None, None),
        ("boe_ero_03_08", "12"): ("PRON", None, None), ("boe_ero_07_10", "12"): ("PRON", None, None),
        ("boe_ero_08_21", "2"): ("PRON", None, None), ("640-4", "5"): ("PRON", None, None),
        ("boe_ero_08_21", "8"): ("PRON", None, "nsubj"),
        ("boe_ero_04_08", "31"): ("DET", "32", "det"), ("512-12", "10"): ("DET", "11", "det"),
        ("556-9", "16"): ("DET", "17", "det")}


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
            if (sid, t[0]) not in ALVO:
                continue
            if t[1].lower() not in ("jewu", "jewure"):
                raise SystemExit(f"{sid} {t[0]}: {t[1]}")
            up, head, rel = ALVO[sid, t[0]]
            old = " ".join(t[3:8])
            t[3], t[4] = up, "dem" if up == "DET" else "pron"
            if up == "PRON":
                t[5] = "|".join(sorted(set(t[5].split("|")) | {"PronType=Dem"}, key=str.lower))
            t[6], t[7] = head or t[6], rel or t[7]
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
