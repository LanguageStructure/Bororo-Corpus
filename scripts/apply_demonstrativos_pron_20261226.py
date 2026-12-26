#!/usr/bin/env python3
"""Demonstrativos como PRON: decisões de FFG de 26/12/2026 (conclusão).

  1. *nowu* singular sem nome: DET → PRON (XPOS pron, `Deixis=Med|PronType=Dem`), nos 15 tokens que FFG confirmou (SING).
  2. *nowugere* em 389-6 e 448-1: PRON plural, `nsubj`. *nowugerema* (479-20) e *nowugeraduie* (806-14): PRON plural.
  3. *cewuge*: PRON plural, `Deixis=Remt` (saem `Nomzr` e `Clusivity`, da análise como nome).
O DEPREL só muda em 2. Sem `Auto=`. Registro: CorBo/validation/demonstrativos_pron_20261226.tsv.

  python3 scripts/apply_demonstrativos_pron_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/demonstrativos_pron_20261226.tsv"
SING = {("268-2", "obl"), ("279-6", "dislocated"), ("434-8", "obl"), ("505-16", "obl"), ("595-4", "obl"), ("622-9", "obl"),
        ("689-7", "obl"), ("790-3", "obl"), ("149-13", "nsubj"), ("455-1", "nsubj"), ("888-13", "root"), ("909-16", "ccomp"),
        ("920-11", "ccomp"), ("215-1", "ccomp"), ("criação-028", "advmod")}
PLUR = {("389-6", "nowugere"), ("448-1", "nowugere"), ("479-20", "nowugerema"), ("806-14", "nowugeraduie")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M))
    lines = CONLLU.read_text(encoding="utf-8").split("\n")
    log, seen, sid = [], [], ""
    for i, l in enumerate(lines):
        if l.startswith("# sent_id = "):
            sid = l[12:].strip()
        elif l[:1].isdigit():
            t = l.split("\t")
            f, old = t[1].lower(), t[2:8]
            if f == "nowu" and t[3] == "DET" and (sid, t[7]) in SING:
                seen.append((sid, t[7]))
                t[2:6] = ["nowu", "PRON", "pron", "Deixis=Med|PronType=Dem"]
            elif (sid, f) in PLUR:
                seen.append((sid, f))
                mood = ["Mood=Ind"] if "Mood=Ind" in t[5] else []
                t[2:6] = ["nowu", "PRON", "pron", "|".join(["Deixis=Med", *mood, "Number=Plur", "PronType=Dem"])]
                if f == "nowugere":
                    t[7] = "nsubj"
            elif f == "cewuge":
                t[2:6] = ["cewu", "PRON", "pron", "Deixis=Remt|Number=Plur|PronType=Dem"]
            if t[2:8] != old:
                lines[i] = "\t".join(t)
                log.append([sid, "gold" if sid in gold else "silver/revisão", t[0], t[1], " ".join(old), " ".join(t[2:8])])
    if len(seen) != len(SING | PLUR) or set(seen) != SING | PLUR:
        raise SystemExit(f"casos não encontrados ou repetidos: {(SING | PLUR) - set(seen)} {len(seen)}")
    for x in log:
        print(*x, sep=" | ")
    print(len(log), "tokens; gold:", [x[0] for x in log if x[1] == "gold"])
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token", "form", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
