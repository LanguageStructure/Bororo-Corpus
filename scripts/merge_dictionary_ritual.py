#!/usr/bin/env python3
"""Acrescenta ao dicionário público as entradas da linguagem ritual/do canto.

Fonte: data/dictionary.tsv de plataformasindigenas/boeenomoto (commit 1370f81,
06/12/2026: 105 formas rituais, ids 4872–4976, da Enciclopédia Bororo v. II,
pp. 273–277). O resto do índice público não muda: as outras diferenças entre
o TSV e o índice (edições de cabeçalho, entradas ausentes de um lado) ficam
para decisão à parte.

  - entrada ritual nova no TSV (created_at 06/12/2026): acrescentada como
    entrada própria, mesmo quando há homógrafo comum no índice (baka "pênis"
    continua; a baka ritual entra ao lado). Numerar homônimos fica para FFG;
  - entrada ritual antiga (aromeri, imaiari, Orowaribo): a entrada do índice
    com a mesma grafia recebe definição e comentário do TSV;
  - as duas recebem "register": "ritual" (selo no painel lexical).

  python3 scripts/merge_dictionary_ritual.py /fora/do/repo/dictionary.tsv          # simulação
  python3 scripts/merge_dictionary_ritual.py /fora/do/repo/dictionary.tsv --apply

Registro em CorBo/validation/dicionario_linguagem_ritual_20261206.tsv.
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIC = ROOT / "docs/data/dicionario-bororo-publico.json"
LOG = ROOT / "CorBo/validation/dicionario_linguagem_ritual_20261206.tsv"
FIELDS = ("id", "entry", "ipa", "pos", "definition", "example_sent", "scientific_name", "wiki_link", "pic_link", "comment")
RITUAL = re.compile(r"^\s*linguagem ritual", re.I)


def main():
    args = [a for a in sys.argv[1:] if a != "--apply"]
    apply = "--apply" in sys.argv
    if len(args) != 1:
        raise SystemExit(__doc__)
    source = Path(args[0]).resolve()
    if source.is_relative_to(ROOT):
        raise SystemExit("A fonte fica fora do repositório.")
    data = json.loads(DIC.read_text(encoding="utf-8"))
    entries = data["entries"]
    by_entry = {}
    for e in entries:
        by_entry.setdefault(e["entry"], []).append(e)
    log = []
    with source.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if not RITUAL.match(row.get("comment") or ""):
                continue
            item = {k: (row.get(k) or "").strip() for k in FIELDS}
            item["entry"] += (row.get("homonym") or "").strip()
            item["register"] = "ritual"
            item["lemma_key"] = re.sub(r"\s*\d+$", "", item["entry"]).strip().casefold()
            old = [] if (row.get("created_at") or "").strip() == "06/12/2026" else by_entry.get(item["entry"], [])
            if len(old) == 1:
                e = old[0]
                log.append(("atualizada", item["id"], item["entry"], e["definition"], item["definition"], item["comment"]))
                e.update(definition=item["definition"], comment=item["comment"], register="ritual")
            elif not old and (row.get("created_at") or "").strip() == "06/12/2026":
                log.append(("acrescentada", item["id"], item["entry"], "", item["definition"], item["comment"]))
                entries.append(item)
            else:
                log.append(("ambígua (não alterada)", item["id"], item["entry"], "", item["definition"], item["comment"]))
    n = {k: sum(1 for x in log if x[0] == k) for k in ("acrescentada", "atualizada", "ambígua (não alterada)")}
    print(n, "· total no índice:", len(entries))
    if not apply:
        for x in log:
            if x[0] != "acrescentada":
                print(" ", x[:5])
        print("Simulação. Use --apply para gravar.")
        return
    DIC.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    with LOG.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("data", "regra", "acao", "id_boeenomoto", "entry", "definicao_antes", "definicao_depois", "comentario"))
        for x in log:
            w.writerow(("2026-12-06", "linguagem ritual/do canto do Boe Enomoto (1370f81) no índice público", *x))
    print("gravado:", DIC.relative_to(ROOT), "e", LOG.relative_to(ROOT))


if __name__ == "__main__":
    main()
