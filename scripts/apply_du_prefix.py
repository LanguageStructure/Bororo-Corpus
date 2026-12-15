#!/usr/bin/env python3
"""Prefixo du-: de clítico (du=) para afixo (du-) no Morph; e um erro de digitação em 0-kae_.

Decisão de FFG (15/12/2026): o *du* de *dukeje*, *dukodire*, *dukejere* é afixo, não clítico.
A notação do Morph passa de du=... para du-... (ex.: du=keje=re -> du-keje=re), em acordo com as
decisões da planilha do tokenizador (du-keje, du-kodi=re).

Regras:
  du_prefixo  Morph que começa por du= (ou tem du= depois de outra fronteira) -> du-
  kae_typo    Morph=0-kae_ -> Morph=0-kae (sublinhado a mais)

Só muda o MISC:Morph; FORM, LEMMA, FEATS, HEAD e DEPREL ficam iguais.
Mudança por regra: não recebe Auto=.

  python3 scripts/apply_du_prefix.py            # simulação
  python3 scripts/apply_du_prefix.py --apply    # grava no CorBo.conllu
Depois: validate_conllu.py e split_gold_silver.py.
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo" / "Corpus_Files" / "CorBo.conllu"
LOG = ROOT / "CorBo" / "validation" / "morph_du_prefixo_20261215.tsv"
GOLD = ROOT / "CorBo" / "Corpus_Files" / "splits" / "CorBo.gold.conllu"

DU = re.compile(r"(^|[=-])du=")


def gold_ids(path):
    if not path.exists():
        return set()
    return {l.split("=", 1)[1].strip() for l in path.read_text(encoding="utf-8").split("\n")
            if l.startswith("# sent_id")}


def fix(value):
    """Devolve (valor novo, regra) ou (None, None)."""
    if value == "0-kae_":
        return "0-kae", "kae_typo"
    if DU.search(value):
        return DU.sub(r"\1du-", value), "du_prefixo"
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="grava as mudanças no CorBo.conllu")
    ap.add_argument("--conllu", type=Path, default=CONLLU)
    args = ap.parse_args()

    gold = gold_ids(GOLD)
    lines = args.conllu.read_text(encoding="utf-8").split("\n")
    sent_id, rows = None, []
    for i, line in enumerate(lines):
        if line.startswith("# sent_id"):
            sent_id = line.split("=", 1)[1].strip()
            continue
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        if len(c) != 10:
            continue
        misc = c[9].split("|")
        for k, item in enumerate(misc):
            if not item.startswith("Morph="):
                continue
            new, rule = fix(item[6:])
            if new:
                rows.append([sent_id, c[0], c[1], rule, item[6:], new, "gold" if sent_id in gold else ""])
                misc[k] = "Morph=" + new
                c[9] = "|".join(misc)
                lines[i] = "\t".join(c)
            break

    sents = {r[0] for r in rows}
    gold_sents = sorted({r[0] for r in rows if r[6]})
    by_rule = {}
    for r in rows:
        by_rule[r[3]] = by_rule.get(r[3], 0) + 1
    print(f"tokens: {len(rows)} {by_rule} | frases: {len(sents)} | frases gold: {len(gold_sents)}")
    for g in gold_sents:
        print("  gold:", g)

    if args.apply:
        args.conllu.write_text("\n".join(lines), encoding="utf-8")
        with LOG.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "token_id", "form", "regra", "morph_old", "morph_new", "gold"])
            w.writerows(rows)
        print(f"gravado: {args.conllu.relative_to(ROOT)} e {LOG.relative_to(ROOT)}")
    else:
        print("simulação: nada foi gravado (use --apply)")


if __name__ == "__main__":
    main()
