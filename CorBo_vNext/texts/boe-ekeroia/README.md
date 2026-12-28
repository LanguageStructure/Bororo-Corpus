# Boe Eke Roia — cantos clânicos bororo

Fonte: OCHOA CAMARGO, Gonçalo. *Boe Ekeroia* (letras dos cantos clânicos Bororo, com interpretações). Meruri, 2007,
inédito (`source/boe_ekeroia_total_interpretacoes.docx`, sem a imagem do original). Publicação autorizada por FFG em 28/12/2026.

Letras ditadas por Frederico Coqueiro nos primeiros anos da década de 1980, em Meruri, com interpretação dele; cantadas,
completadas e comentadas por Antônio Kanajó Brame entre 2004 e 2006 (22 CDs).

| Arquivo | Conteúdo |
|---|---|
| `boe_ekeroia_parallel.tsv` | uma estrofe por linha: clã, CD, gênero, série, número e faixa da fonte, versos (separados por ` / `), interpretação em português, paráfrase em bororo corrente, notas |
| `boe_ekeroia_versos.tsv` | um verso por linha: `source` (linha da fonte), `bororo`, `vocalizacao`, `tipo` (verso ou refrao) |
| `boe_ekeroia_vocabulario.tsv` | vocabulários da fonte, por estrofe |
| `boe_ekeroia_notas.tsv` | notas e observações da fonte; cabeçalhos trocados |
| `boe_ekeroia_conferir.tsv` | casos a conferir por FFG, com a linha da fonte e a proposta do script |

Tabelas geradas por `python scripts/build_boe_ekeroia.py --apply` (sem `--apply`, só simula). Não as edite à mão.

## Convenções

- Unidade = estrofe da fonte (1a, 1b…), a mesma divisão das interpretações. IDs `BOR-CORBO-EKE-<clã>-<estrofe>`; no índice
  público, a paráfrase é outra unidade, com o sufixo `-P`.
- Aspas de repetição (“): trocadas pelas palavras do verso-modelo da estrofe. Quando a conta de palavras não fecha, o verso
  traz a proposta do script e aparece em `boe_ekeroia_conferir.tsv`.
- Séries em que a fonte dá só a palavra que muda (resto em branco): o verso é completado pelo verso-modelo (FFG, 28/12/2026).
  Todos estão em `boe_ekeroia_conferir.tsv`, com a linha da fonte; os que não têm lugar claro ficam como na fonte.
- *-reu*, *-reuge*, *-reure* → *-rewu*, *-rewuge*, *-rewure* (FFG, 28/12/2026): `boe_ekeroia_normalizacao.tsv`.
- Nome da coleção: *Boe Eke Roia*; o primeiro clã aparece como *Baadojebae* (FFG, 28/12/2026). O texto dos cantos não muda.
- OK (*oto kirimidu*): indicação do refrão; sai do texto. O refrão por extenso é um verso com `tipo` = refrao.
- "O ... O ...", "Wo ... Wo ...!" no fim do verso: coluna `vocalizacao`. Sílabas alongadas são unidas (*Aki...rowo* → *Akirowo*).
- Nenhuma outra grafia foi corrigida: variantes e possíveis erros de digitação ficam como na fonte.
- Bokodori Ecerae 4.1–4.12 e Bakoro Ecerae 2.1–2.12 são a interpretação verso a verso do canto anterior e repetem a letra.

Depois de regravar as tabelas, rodar `python3 scripts/build_corpus_indexes.py && python3 scripts/fix_fila_editor_ekeroia_20261228.py --apply`,
que reaplica as regras das filas do Editor do CorBo (sem dois-pontos depois de *ako(re)*, *rogu* ligado, *baru to*, *barae*, *eke roia*…).
