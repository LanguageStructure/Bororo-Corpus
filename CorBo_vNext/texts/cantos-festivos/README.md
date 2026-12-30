# Cantos festivos bororo

Acervo do Pe. Gonçalo Ochoa Camargo, *Cantos Bororo* III (Centro de Cultura Padre Rodolfo Lunkenbein, Meruri; inédito).
Informante, lugar e data de cada documento: `festivos_obras.tsv`. Publicação autorizada por FFG em 28/12/2026.

| Arquivo | Conteúdo |
|---|---|
| `festivos_parallel.tsv` | uma estrofe (versos separados por ` / `) ou parágrafo por linha, na ordem da fonte: `tipo` (texto, interpretacao, titulo, vocabulario, nota), `numero` da estrofe na fonte, `source`, `bororo`, `portuguese`, `glosa` (parênteses da fonte e repetições), `repetido_em` |
| `festivos_obras.tsv` | os documentos |
| `festivos_normalizacao.tsv` | cada mudança de grafia |
| `festivos_conferir.tsv` | casos a conferir por FFG |

Tabelas geradas por `python scripts/build_cantos_ochoa.py --apply` (sem `--apply`, só simula), depois de
`python scripts/build_corpus_indexes.py`. Não as edite à mão.

## Convenções

- IDs `BOR-CORBO-FES-<documento>-<linha>`. No índice público entram só as linhas com texto bororo e sem `repetido_em`.
- `repetido_em`: 90% ou mais do texto da estrofe já está na unidade indicada. A estrofe aparece no leitor, com o link.
- *-reu*, *-reuge*, *-reure* → *-rewu*, *-rewuge*, *-rewure*; aspas de repetição e versos abreviados completados pelo
  verso-modelo; "OK" (*oto kirimidu*) vira indicação de refrão na coluna `glosa`; apóstrofos no meio da palavra saem.
- As regras das filas do Editor do CorBo já são aplicadas na importação (sem dois-pontos depois de *ako(re)*, *rogu* ligado,
  *baru to*, *iera ji*, *ji tu*…).
- As imagens foram retiradas das cópias `.docx`; o texto é o mesmo.
- *Ritual de Oieigo* está aqui provisoriamente; as execuções de Oieigo ficam em `texts/oieigo/`.
- Não importados: *Marenaruie de Boe Emoriae* (repetido em `boe_emoriae`), *Awararege* e *Awarareuge* de Helinho (em
  `awararege`), *Ipare Ereru, explicação de Kanajó* (em `ipare_ereru`) e *Ritual de Mano* (em `texts/aroe-etawujedu/`).
