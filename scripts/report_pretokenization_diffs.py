#!/usr/bin/env python3
"""Lista as sentenças em que a pré-tokenização do `# text` não reproduz os FORM do CoNLL-U.

A pré-tokenização é a do tokenizador (python/corbo_tokenizer, igual à de docs/tokenizer.html). Com ela
agrupando a pontuação como o corpus (..., .., !!, ***), o que sobra são divergências de dados entre o `# text` e
os tokens (ex.: *ba to* × *bato*, *ewiapagamodukare* × *ewiapaga modukare*, travessão colado em *-Cio*).
Não corrige nada: gera a planilha para decisão de FFG (coluna `decisao`: `texto`, `tokens` ou outra correção).
Sentenças que já estão em texto_tokens_revisao.tsv são marcadas na coluna `ja_listada`.

  python3 scripts/report_pretokenization_diffs.py            # resumo
  python3 scripts/report_pretokenization_diffs.py --apply    # grava a planilha
"""
import argparse
import csv
import collections
import difflib
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "tests"))
from test_pretokenization import sentences, py_tokens  # noqa: E402

VAL = ROOT / "CorBo" / "validation"
OLD = VAL / "texto_tokens_revisao.tsv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    listed = set()
    if OLD.exists():
        with OLD.open(encoding="utf-8") as fh:
            listed = {r["sent_id"] for r in csv.DictReader(fh, delimiter="\t")}
    rows, kinds = [], collections.Counter()
    for sid, text, forms in sentences():
        toks = py_tokens(text)
        if toks == forms:
            continue
        diffs = []
        for op, a1, a2, b1, b2 in difflib.SequenceMatcher(a=forms, b=toks, autojunk=False).get_opcodes():
            if op == "equal":
                continue
            a, b = forms[a1:a2], toks[b1:b2]
            diffs.append(f"[{' '.join(a)}]→[{' '.join(b)}]")
            if a and b and "".join(a) == "".join(b):
                kinds["espaço (fusão ou divisão)"] += 1
            elif not a or not b:
                kinds["token só de um lado"] += 1
            else:
                kinds["grafia diferente"] += 1
        rows.append({"sent_id": sid, "diferencas_tokens_para_texto": " ; ".join(diffs), "text": text,
                     "tokens": " ".join(forms), "ja_listada": "sim" if sid in listed else "",
                     "decisao": "", "observacao": ""})
    print(f"{len(rows)} sentenças com # text ≠ tokens ({sum(r['ja_listada'] == 'sim' for r in rows)} já em {OLD.name})")
    print(dict(kinds))
    if args.apply:
        out = VAL / f"pretokenizacao_texto_tokens_{date.today().strftime('%Y%m%d')}.tsv"
        with out.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, list(rows[0]), delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print("gravado:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
