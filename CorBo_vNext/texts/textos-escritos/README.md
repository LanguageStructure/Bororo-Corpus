# Textos escritos

Textos em Bororo de falantes da língua, com crédito aos autores e narradores (licença CC BY 4.0, como o restante
do CorBo): textos escritos por eles e narrativas publicadas em livros das comunidades. O texto não é normalizado
pelo script: `source` reproduz a fonte; a ortografia revisada por FFG vai na coluna `reviewed`.

| doc_id | Autor | Título | Fonte |
|---|---|---|---|
| KUD001 | Fernando Kudoro | *Bai managajewu, Aroe Ewai (Baito)* — "Produção de texto na Língua Materna" | `source/Bai-Sprachmanagement-Anleitung.pages` (texto em `source/kudoro_bai_managajewu.txt`) |
| ANJ001 | Maria José dos Anjos (narradora) | *Adugo Rugodui Aredu Maria José Dos Anjos Uwo Pegaji* — "Boe Readodae", mito narrado | livro *Ipie Baga Bororo*, pp. 98–100: `source/ipie_baga_bororo_pp98-100.pdf` (capa e pp. 98–100; texto em `source/anjos_adugo_rugodui.txt`) |

**ANJ001** (17/12/2026): 39 parágrafos, 60 frases, como impressas; ortografia ainda não revisada e sem tradução.
O fim do texto (p. 100) é um comentário da narradora com muito português; por decisão de FFG fica tudo, e as 11
frases com português (2 só em português) estão marcadas em `editorial_note`. O livro traz depois (pp. 101–108)
*Onça com o Teiu*, de Arídio Apu, só em português, que não entrou. Dados bibliográficos do livro (organização, ano,
editora) a completar; o PDF recebido se chama `LIVRO_BORORO_-_FELIX2.indd_98_a_108.pdf`.

## Arquivos

- `manifest.tsv`: um texto por linha (autor, título, gênero, arquivos-fonte, licença).
- `source/`: o documento original e o texto extraído dele (`.txt`, um parágrafo por linha; as duas primeiras
  linhas são o gênero e o título).
- `<doc_id>.tsv`: uma unidade por frase, gerada por `scripts/import_textos_escritos.py`, com as colunas
  `id, doc_id, author, title, paragraph, sentence, source, reviewed, portuguese, editorial_note`.
  IDs: `BOR-CORBO-TE-<doc_id>-<parágrafo>-<frase>`. As colunas `reviewed`, `portuguese` e `editorial_note`
  são preservadas quando o script roda de novo.

No site: `docs/textos-escritos.html`; os textos entram na busca e nas estatísticas do corpus documental.
