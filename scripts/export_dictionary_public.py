#!/usr/bin/env python3
"""Export only public lexical fields from the Bororo dictionary.

The source stays outside this repository. It can be the CSV exported from the
private Drive spreadsheet or data/dictionary.tsv of plataformasindigenas/boeenomoto
(tab-separated, homonym number in its own column):
 python3 scripts/export_dictionary_public.py /fora/do/repo/dictionary.tsv [--register-column COLUNA] [--source-label TEXTO]

Registro: entradas da linguagem ritual/do canto recebem o campo público
"register" = "ritual" e o painel lexical mostra um selo. O registro vem de uma
coluna própria (--register-column ou uma das REGISTER_COLUMNS) ou, sem coluna,
do comentário que começa por "Linguagem ritual" (convenção do dicionário,
dez. 2026: "Linguagem ritual/do canto. Forma comum: X. Fonte: ...").
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("id", "entry", "ipa", "pos", "definition", "example_sent", "scientific_name", "wiki_link", "pic_link", "comment")
REGISTER_COLUMNS = ("register", "registro", "linguagem", "language", "uso", "usage")
RITUAL_COMMENT = re.compile(r"^\s*linguagem ritual", re.I)
DEFAULT_LABEL = "Dicionário Bororo — índice público derivado de planilha privada no Google Drive"


def option(args, name):
    if name not in args:
        return None
    i = args.index(name)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main():
    args = sys.argv[1:]
    register_col = option(args, "--register-column")
    label = option(args, "--source-label") or DEFAULT_LABEL
    if len(args) != 1:
        raise SystemExit("Usage: export_dictionary_public.py /path/outside/repo/dicionario.{csv,tsv} "
                         "[--register-column COLUNA] [--source-label TEXTO]")
    source = Path(args[0]).resolve()
    if source.is_relative_to(ROOT):
        raise SystemExit("Keep the private source outside the repository.")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t" if source.suffix.lower() == ".tsv" else ",")
        if not {"entry", "definition", "pos"}.issubset(reader.fieldnames or []):
            raise SystemExit("Unexpected dictionary columns.")
        if register_col is None:
            register_col = next((c for c in reader.fieldnames if c.strip().casefold() in REGISTER_COLUMNS), None)
        elif register_col not in reader.fieldnames:
            raise SystemExit(f"Coluna de registro não encontrada: {register_col}")
        rows = []
        for row in reader:
            if not (row.get("entry") or "").strip():
                continue
            item = {k: (row.get(k) or "").strip() for k in FIELDS}
            # Número de homônimo em coluna própria (Boe Enomoto): volta ao fim da entrada (aka1), como no índice público.
            if (row.get("homonym") or "").strip():
                item["entry"] += row["homonym"].strip()
            if register_col and (row.get(register_col) or "").strip():
                item["register"] = row[register_col].strip()
            elif RITUAL_COMMENT.match(item["comment"]):
                item["register"] = "ritual"
            item["lemma_key"] = re.sub(r"\s*\d+$", "", item["entry"]).strip().casefold()
            rows.append(item)
    output = ROOT / "docs/data/dicionario-bororo-publico.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    # Mesmo formato do arquivo publicado (JSON compacto, sem quebra final), para diffs limpos.
    output.write_text(json.dumps({"source": label, "entries": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(rows)} entradas públicas exportadas para {output.relative_to(ROOT)}")
    print(f"{sum(1 for r in rows if r.get('register'))} entradas com registro ritual")


if __name__ == "__main__":
    main()
