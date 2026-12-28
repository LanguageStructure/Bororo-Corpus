# Aroe Etawujedu — rituais bororo

Fonte: OCHOA CAMARGO, Gonçalo. *Aroe Etawujedu* (descrição de alguns rituais Bororo). Informante: Frederico Coqueiro.
Meruri, 1980–1986, inédito; cópia impressa em 2015 (`source/aroe_etawujedu.docx`). *Aroe Kewara* vem de um arquivo
separado do mesmo acervo (`source/aroe_kewara.docx`). O ritual de Mano traz versões e observações de Antônio Kanajó
Brame (2005). Publicação autorizada por FFG em 28/12/2026.

| Arquivo | Conteúdo |
|---|---|
| `aroe_etawujedu_parallel.tsv` | um parágrafo ou verso por linha, na ordem da fonte: `tipo` (texto, interpretacao, titulo, nota), `source`, `bororo`, `portuguese`, `glosa` (parênteses da fonte) |
| `aroe_etawujedu_rituais.tsv` | os 40 rituais: metade (Ecerae ou Tugarege), número e título na fonte, clã |
| `aroe_etawujedu_normalizacao.tsv` | cada mudança de grafia |
| `aroe_etawujedu_conferir.tsv` | casos a conferir por FFG |

Tabelas geradas por `python scripts/build_aroe_etawujedu.py --apply` (sem `--apply`, só simula). Não as edite à mão.

## Convenções

- IDs `BOR-CORBO-AET-<ritual>-<linha>`. No índice público entram só as linhas com texto bororo.
- *-reu*, *-reuge*, *-reure* → *-rewu*, *-rewuge*, *-rewure* (FFG, 28/12/2026). Apóstrofos saem (*mak'ai* → *makai*).
- Aspas de repetição e versos abreviados: completados pelo verso-modelo; os casos duvidosos estão em `aroe_etawujedu_conferir.tsv`.
- Os acentos da fonte ficam (*tôro*, *Ícare*).
- `CorBo/Corpus_Files/ritual/aroe_etawujedu.txt` é outra cópia do mesmo texto (cerca de 84% igual) e não foi usada.

As fotos do original foram retiradas da cópia `.docx` do repositório (uma delas é creditada a Bordignon); o texto é o mesmo.

Depois de regravar as tabelas, rodar `python3 scripts/build_corpus_indexes.py && python3 scripts/fix_fila_editor_ekeroia_20261228.py --apply`,
que reaplica as regras das filas do Editor do CorBo (sem dois-pontos depois de *ako(re)*, *rogu* ligado, *baru to*, *barae*, *eke roia*…).
