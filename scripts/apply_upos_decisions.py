#!/usr/bin/env python3
"""Aplica ao CorBo.conllu decisões de UPOS tomadas em planilha (coluna `decisao`).

Planilha TSV com as colunas: sent_id, token, form, sugestao_upos, sugestao_lema, observacao, decisao.
- decisao = "ok" (ou vazio não é aplicado) → usa sugestao_upos e sugestao_lema;
- decisao = uma UPOS (ex.: "NOUN") → usa essa UPOS e sugestao_lema.
O XPOS segue o tagset do projeto (NUM → num, INTJ → intj, X → x...). Se a observação contém
"Foreign=Yes", o traço é acrescentado. Só altera tokens cujo FORM confere e cuja UPOS está vazia.

  python3 scripts/apply_upos_decisions.py PLANILHA.tsv            # simulação
  python3 scripts/apply_upos_decisions.py PLANILHA.tsv --apply    # grava e registra
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
XPOS = {"NOUN": "n", "VERB": "v", "ADV": "adv", "ADP": "posp", "PRON": "pron", "PROPN": "propn", "DET": "det",
        "NUM": "num", "INTJ": "intj", "X": "x", "CCONJ": "cconj", "SCONJ": "sconj", "PART": "prcl", "AUX": "aux",
        "PUNCT": "punct", "ADJ": "adj", "SYM": "sym"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet", type=Path)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    with a.sheet.open(encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh, delimiter="\t") if (r.get("decisao") or "").strip()]
    want = {}
    for r in rows:
        d = r["decisao"].strip()
        upos = r["sugestao_upos"].strip() if d.casefold() == "ok" else d.upper()
        feats = "Foreign=Yes" if "Foreign=Yes" in (r.get("observacao") or "") else "_"
        want[(r["sent_id"].strip(), r["token"].strip())] = (r["form"].strip(), upos, r["sugestao_lema"].strip(), feats)
    lines = CONLLU.read_text(encoding="utf-8").split("\n")
    sid, log = "", []
    for i, line in enumerate(lines):
        if line.startswith("# sent_id"):
            sid = line.split("=", 1)[1].strip()
            continue
        c = line.split("\t")
        if len(c) != 10 or (sid, c[0]) not in want:
            continue
        form, upos, lemma, feats = want[(sid, c[0])]
        if c[1] != form or c[3] not in ("_", ""):
            log.append([sid, c[0], c[1], "\t".join(c[2:6]), "", "não aplicado: FORM diferente ou UPOS já preenchida"])
            continue
        before = "\t".join(c[2:6])
        c[2], c[3], c[4] = lemma or c[1].casefold(), upos, XPOS.get(upos, "_")
        if c[5] in ("_", ""):
            c[5] = feats
        lines[i] = "\t".join(c)
        log.append([sid, c[0], c[1], before, "\t".join(c[2:6]), "decisão de FFG em " + a.sheet.name])
    applied = sum(1 for r in log if r[4])
    print(f"{applied} tokens alterados, {len(log) - applied} não aplicados, {len(want)} decisões na planilha")
    for r in log:
        print("  ", r[0], r[1], r[2], "|", r[3].replace("\t", " "), "→", r[4].replace("\t", " ") or r[5])
    if a.apply:
        CONLLU.write_text("\n".join(lines), encoding="utf-8")
        out = a.sheet.with_name(a.sheet.stem + "_aplicado.tsv")
        with out.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "token", "form", "antes", "depois", "regra"])
            w.writerows(log)
        print("registro:", out)


if __name__ == "__main__":
    main()
