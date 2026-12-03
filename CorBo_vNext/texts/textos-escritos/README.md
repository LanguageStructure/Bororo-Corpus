# Textos escritos

Textos escritos em Bororo por falantes da língua, publicados com autorização e crédito aos autores
(licença CC BY 4.0, como o restante do CorBo). A ortografia foi revisada e adaptada à do CorBo por
Fabrício Ferraz Gerardi antes da importação; o texto não é normalizado de novo pelo script.

| doc_id | Autor | Título | Fonte |
|---|---|---|---|
| KUD001 | Fernando Kudoro | *Bai managajeu, Aroe Ewai (Baito)* — "Produção de texto na Língua Materna" | `source/Bai-Sprachmanagement-Anleitung.pages` (texto em `source/kudoro_bai_managajewu.txt`) |

## Arquivos

- `manifest.tsv`: um texto por linha (autor, título, gênero, arquivos-fonte, licença).
- `source/`: o documento original e o texto extraído dele (`.txt`, um parágrafo por linha; as duas primeiras
  linhas são o gênero e o título).
- `<doc_id>.tsv`: uma unidade por frase, gerada por `scripts/import_textos_escritos.py`, com as colunas
  `id, doc_id, author, title, paragraph, sentence, source, reviewed, portuguese, editorial_note`.
  IDs: `BOR-CORBO-TE-<doc_id>-<parágrafo>-<frase>`. As colunas `reviewed`, `portuguese` e `editorial_note`
  são preservadas quando o script roda de novo.

No site: `docs/textos-escritos.html`; os textos entram na busca e nas estatísticas do corpus documental.
