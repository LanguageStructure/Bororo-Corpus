#!/usr/bin/env python3
"""Copia o Morph= manual para tokens da mesma leitura que ainda não o têm.

Regra (alta confiança, sem Auto=): se um (FORM em minúscula, LEMMA, UPOS) tem no CorBo.conllu uma única análise
Morph= feita à mão (sem "morph" em Auto=), os tokens com a mesma forma, lema e UPOS e sem Morph= recebem essa análise.
Formas com mais de uma análise manual ficam de fora. Registro em CorBo/validation/morph_harmonizacao_<data>.tsv,
com a lista das sentenças gold alteradas para conferência.

  python3 scripts/harmonize_morph.py            # simulação
  python3 scripts/harmonize_morph.py --apply    # grava
Depois: validate_conllu.py, split_gold_silver.py, build_annotation_inventory.py.
"""
import argparse
import collections
import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
MORPH = re.compile(r"(?:^|\|)Morph=([^|]+)")
AUTO_MORPH = re.compile(r"(?:^|\|)Auto[^=|]*=[^|]*morph", re.I)
# Análises manuais em dúvida (não são copiadas até a decisão de FFG).
EXCLUDE = {"inagu"}   # Morph=ai=aku num só token; parece erro de digitação


def key(c):
    return (c[1].casefold(), c[2].casefold(), c[3])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding="utf-8").split("\n")
    table = collections.defaultdict(collections.Counter)
    for line in lines:
        c = line.split("\t")
        if len(c) == 10 and c[0].isdigit():
            m = MORPH.search(c[9])
            if m and not AUTO_MORPH.search(c[9]):
                table[key(c)][m.group(1)] += 1
    unique = {k: v.most_common(1)[0][0] for k, v in table.items() if len(v) == 1}
    gold_ids = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M)) if GOLD.exists() else set()
    log, sid = [], ""
    for i, line in enumerate(lines):
        if line.startswith("# sent_id"):
            sid = line.split("=", 1)[1].strip()
            continue
        c = line.split("\t")
        if len(c) != 10 or not c[0].isdigit() or MORPH.search(c[9]):
            continue
        val = unique.get(key(c)) if c[1].casefold() not in EXCLUDE else None
        if not val:
            continue
        before = c[9]
        c[9] = f"Morph={val}" if c[9] in ("_", "") else c[9] + f"|Morph={val}"
        lines[i] = "\t".join(c)
        log.append([sid, c[0], c[1], c[2], c[3], before, c[9], "gold" if sid in gold_ids else "",
                    "Morph manual único do mesmo (forma, lema, UPOS)"])
    by = collections.Counter(f"{r[2].casefold()} {r[6].split('Morph=')[-1]}" for r in log)
    gold = sorted({r[0] for r in log if r[7]})
    print(f"{len(log)} tokens recebem Morph= em {len({r[0] for r in log})} sentenças; {len(gold)} sentenças gold")
    for k, n in by.most_common(25):
        print(f"   {n:4d}  {k}")
    if gold:
        print("Sentenças gold alteradas:", ", ".join(gold))
    if not a.apply:
        print("Simulação: nada foi gravado (use --apply).")
        return
    CONLLU.write_text("\n".join(lines), encoding="utf-8")
    p = ROOT / f"CorBo/validation/morph_harmonizacao_{date.today():%Y%m%d}.tsv"
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["sent_id", "token", "form", "lemma", "upos", "misc_antes", "misc_depois", "camada", "regra"])
        w.writerows(log)
    print("registro:", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
