#!/usr/bin/env python3
"""Importa textos escritos por falantes (coleção "Textos escritos") para o corpus documental.

Cada texto está listado em CorBo_vNext/texts/textos-escritos/manifest.tsv (doc_id, author, title, genre, source_txt,
source_original, license, note). O arquivo-fonte (.txt) traz o texto como o autor o escreveu, com a ortografia já
revisada por FFG: as duas primeiras linhas não vazias são o cabeçalho (gênero e título) e o resto é o corpo, um
parágrafo por linha.

Saída: CorBo_vNext/texts/textos-escritos/<doc_id>.tsv, uma unidade por frase, com as colunas
  id, doc_id, author, title, paragraph, sentence, source, reviewed, portuguese, editorial_note
O texto não é normalizado: `source` reproduz a frase como está no arquivo. As colunas `reviewed` e `portuguese`
ficam para revisão e tradução; quando o TSV já existe, o que estiver preenchido nelas é preservado.

Uso: python3 scripts/import_textos_escritos.py            (simula)
     python3 scripts/import_textos_escritos.py --apply    (grava)
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "CorBo_vNext/texts/textos-escritos"
COLS = ["id", "doc_id", "author", "title", "paragraph", "sentence", "source", "reviewed", "portuguese", "editorial_note"]
# Fim de frase: . ! ? (e reticências), seguidos de espaço, aspas de fechamento opcionais.
SPLIT = re.compile(r"(?<=[.!?…])[”\"']?\s+(?=\S)")


def sentences(par):
    out, start = [], 0
    for m in SPLIT.finditer(par):
        out.append(par[start:m.start() + len(m.group(0).rstrip())].strip())
        start = m.end()
    out.append(par[start:].strip())
    return [s for s in out if s]


def build(doc):
    lines = [l.strip() for l in (DIR / doc["source_txt"]).read_text(encoding="utf-8").split("\n")]
    nonempty = [l for l in lines if l]
    header, body = nonempty[:2], nonempty[2:]
    rows = []
    for p, par in enumerate(body, 1):
        for s, sent in enumerate(sentences(par), 1):
            rows.append({"id": f"BOR-CORBO-TE-{doc['doc_id']}-{p:02d}-{s:02d}", "doc_id": doc["doc_id"],
                         "author": doc["author"], "title": doc["title"], "paragraph": p, "sentence": s,
                         "source": sent, "reviewed": "", "portuguese": "", "editorial_note": ""})
    return header, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    with (DIR / "manifest.tsv").open(encoding="utf-8") as fh:
        docs = list(csv.DictReader(fh, delimiter="\t"))
    for doc in docs:
        header, rows = build(doc)
        out = DIR / f"{doc['doc_id']}.tsv"
        if out.exists():   # preserva revisão e tradução já feitas
            with out.open(encoding="utf-8") as fh:
                old = {r["id"]: r for r in csv.DictReader(fh, delimiter="\t")}
            for r in rows:
                for k in ("reviewed", "portuguese", "editorial_note"):
                    r[k] = (old.get(r["id"], {}).get(k) or "").strip()
        print(f"{doc['doc_id']} ({doc['author']}): cabeçalho {header}; "
              f"{len({r['paragraph'] for r in rows})} parágrafos, {len(rows)} frases")
        for r in rows[:3]:
            print("   ", r["id"], r["source"][:90])
        if a.apply:
            with out.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, COLS, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
            print("    gravado:", out.relative_to(ROOT))
    if not a.apply:
        print("Simulação: nada foi gravado (use --apply).")


if __name__ == "__main__":
    main()
