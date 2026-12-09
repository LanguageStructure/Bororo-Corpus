#!/usr/bin/env python3
"""Traços de *ema*, pronome pessoal independente da 3.ª pessoa do singular
(decisão de FFG, 09/12/2026).

Todo token de FORMA ema (sem sufixos), LEMMA ema e UPOS PRON recebe
FEATS = Number=Sing|Person=3|PronType=Prs. Antes, parte deles tinha Person=1.
As formas derivadas (emare, emage, emagere, emarogu, emageie, emawuge, emarema)
não são tocadas: têm número, modo ou grau próprios.
LEMMA, UPOS, HEAD, DEPREL e MISC não são tocados (a marca Auto= de cada token fica
como está; mudança por regra não recebe Auto=).

  python3 scripts/apply_ema_feats.py            # simulação
  python3 scripts/apply_ema_feats.py --apply    # grava no CorBo.conllu
"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo" / "Corpus_Files" / "CorBo.conllu"
GOLD = ROOT / "CorBo" / "Corpus_Files" / "splits" / "CorBo.gold.conllu"
LOG = ROOT / "CorBo" / "validation" / "ema_feats_applied_20261209.tsv"
NEW = "Number=Sing|Person=3|PronType=Prs"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--conllu", type=Path, default=CONLLU)
    a = ap.parse_args()
    gold = {l.split("=", 1)[1].strip() for l in GOLD.read_text(encoding="utf-8").splitlines()
            if re.match(r"#\s*sent_id\s*=", l)}
    lines = a.conllu.read_text(encoding="utf-8").split("\n")
    log, sid, total = [], "?", 0
    for k, line in enumerate(lines):
        if re.match(r"#\s*sent_id\s*=", line):
            sid = line.split("=", 1)[1].strip()
        c = line.split("\t")
        if len(c) != 10 or not re.fullmatch(r"\d+", c[0]):
            continue
        if c[1].lower() == "ema" and c[2] == "ema" and c[3] == "PRON":
            total += 1
            if c[5] != NEW:
                log.append([sid, "gold" if sid in gold else "silver", c[0], c[1], c[5], NEW])
                c[5] = NEW
                lines[k] = "\t".join(c)
    print(f"tokens ema (forma simples) PRON: {total} | alterados: {len(log)}")
    print("FEATS antes:", Counter((r[1], r[4]) for r in log).most_common())
    g = sorted({r[0] for r in log if r[1] == "gold"})
    print(f"frases gold alteradas ({len(g)}):", ", ".join(g))
    if a.apply:
        a.conllu.write_text("\n".join(lines), encoding="utf-8")
        with LOG.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, delimiter="\t")
            w.writerow(["sent_id", "camada", "token", "form", "feats_antes", "feats_depois"])
            w.writerows(log)
        print("gravado; registro:", LOG.relative_to(ROOT))
    else:
        print("(simulação; use --apply para gravar)")


if __name__ == "__main__":
    main()
