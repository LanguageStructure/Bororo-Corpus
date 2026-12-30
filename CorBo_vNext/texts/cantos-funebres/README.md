# Cantos fúnebres bororo

Acervo do Pe. Gonçalo Ochoa Camargo, *Cantos Bororo* II (Centro de Cultura Padre Rodolfo Lunkenbein, Meruri; inédito).
Informante, lugar e data de cada documento: `funebres_obras.tsv`. Publicação autorizada por FFG em 28/12/2026.

| Arquivo | Conteúdo |
|---|---|
| `funebres_parallel.tsv` | uma estrofe (versos separados por ` / `) ou parágrafo por linha, na ordem da fonte: `tipo` (texto, interpretacao, titulo, vocabulario, nota), `numero` da estrofe na fonte, `source`, `bororo`, `portuguese`, `glosa` (parênteses da fonte e repetições), `repetido_em` |
| `funebres_obras.tsv` | os documentos |
| `funebres_normalizacao.tsv` | cada mudança de grafia |
| `funebres_conferir.tsv` | casos a conferir por FFG |

Tabelas geradas por `python scripts/build_cantos_ochoa.py --apply` (sem `--apply`, só simula), depois de
`python scripts/build_corpus_indexes.py`. Não as edite à mão.

## Convenções

- IDs `BOR-CORBO-FUN-<documento>-<linha>`. No índice público entram só as linhas com texto bororo e sem `repetido_em`.
- `repetido_em`: 90% ou mais do texto da estrofe já está na unidade indicada. A estrofe aparece no leitor, com o link.
- *-reu*, *-reuge*, *-reure* → *-rewu*, *-rewuge*, *-rewure*; aspas de repetição e versos abreviados completados pelo
  verso-modelo; "OK" (*oto kirimidu*) vira indicação de refrão na coluna `glosa`; apóstrofos no meio da palavra saem.
- As regras das filas do Editor do CorBo já são aplicadas na importação (sem dois-pontos depois de *ako(re)*, *rogu* ligado,
  *baru to*, *iera ji*, *ji tu*…).
- Os nomes de finados e de seus parentes foram retirados das notas e das cópias `.docx` e substituídos por `[nome omitido]`
  (FFG, 30/12/2026). Os nomes dos recitadores e informantes ficam.
- As imagens foram retiradas das cópias `.docx`; o texto é o mesmo.
- `roia_kurireu_enciclopedia_iii.docx`: verso e tradução da *Enciclopédia Bororo*, vol. III, parte I. A coluna de notas da
  edição foi retirada da cópia. Faltam na fonte os versos 18 e 152 em bororo.
- Não importados por serem repetidos: *Cantos curtos do funeral*, *Artigo Ordem dos Cantos* e *Roia Kurireu Koborigodu* (em
  `ordem_dos_cantos`), *Roia Kurireu CD1* (em `roia_kurireu`), *Tuguo, letra limpa* (em `tuguo`), *Kiege barege kurireuge*
  (em `juredoge`).
