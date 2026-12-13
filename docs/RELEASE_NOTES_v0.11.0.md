# CorBo v0.11.0 — notas de lançamento

Data: 5 de dezembro de 2026. DOI desta versão: [10.5281/zenodo.24878967](https://doi.org/10.5281/zenodo.24878967).
DOI de todas as versões: [10.5281/zenodo.12110451](https://doi.org/10.5281/zenodo.12110451).
Versão anterior: v0.10.2, [10.5281/zenodo.24539905](https://doi.org/10.5281/zenodo.24539905).

## O que muda

### Corpus documental: três coleções novas

- ***Enciclopédia Bororo II* (Lendas).** 36 lendas do vol. II da *Enciclopédia Bororo* (Albisetti & Venturelli,
  1969), com 2.147 frases bororo e a tradução numerada da edição, além de notas, introduções, narrativas e
  variantes. Leitor: `docs/enciclopedia-bororo-ii.html`. Dados e convenções:
  `CorBo_vNext/texts/enciclopedia-bororo-ii/`. Faltam as pp. 493, 598, 605, 611, 700 e as de 736 em diante.
- ***Enciclopédia Bororo III* (Cantos).** Os 9 cantos de caça e pesca do vol. III, parte I (1976), com 1.116
  versos em corpus paralelo, numerados por estrofe e verso como na edição, além dos metadados e notas de cada
  canto. O texto bororo perde os apóstrofos (*j'akomema* → *jakomema*, *t'abo* → *tabo*). Leitor:
  `docs/enciclopedia-bororo-iii.html`.
- ***Textos escritos*.** Textos escritos em Bororo por falantes, com crédito ao autor. Primeiro texto:
  *Bai managajewu, Aroe Ewai (Baito)*, de Fernando Kudoro, com ortografia revisada e tradução parcial de FFG.

Nas três coleções, as palavras bororo abrem o painel lexical, e os textos entram na busca e nas estatísticas.

### Camada anotada (CoNLL-U)

- **Evangelho de Marcos** do *Bakaru Maiwu*: 749 sentenças como **silver**, com as regras já decididas aplicadas
  (correções seguras, *Boe*/*boe*, causativas, *bito*) e `Morph=` copiado das análises manuais
  (`scripts/integrate_marcos_ochoa.py`). Correções de FFG em Mc 15–16 (`scripts/apply_sentence_corrections.py`).
- **Grafia *oino*** (decisão de FFG): *aino* → *oino* e *inagoino* → *inago oino* em todo o corpus
  (`scripts/apply_grafia_oino.py`). No CoNLL-U, os 24 tokens *inagoino* foram divididos.
- **`Morph=` harmonizado** em 285 tokens com a mesma forma, lema e UPOS de análises manuais
  (`scripts/harmonize_morph.py`). Há 102 sentenças gold nessa lista
  (`CorBo/validation/morph_harmonizacao_20261204.tsv`).

### Tokenizador

- **Inventário v6**, usado pelo site. As formas com `Morph=` manual passam a confirmadas (de 82 para 122), e as
  decisões da revisão por frequência (bloco 1–50) entram no inventário. A cobertura confirmada sobe de 16% para
  cerca de 42% dos tokens.

## Números

| Camada | v0.10.2 | v0.11.0 |
|---|---|---|
| Corpus documental: unidades | 19.488 | 22.772 |
| Corpus documental: tokens | 539.117 | 567.404 |
| Formas gráficas distintas | — | 22.343 |
| Coleções | 36 | 39 |
| Sem textos bíblicos: unidades / tokens | 2.374 / 85.753 | 5.658 / 112.812 |
| Camada anotada: unidades | 12.020 | 12.771 (12.511 tokenizadas + 260 a tokenizar) |
| Camada anotada: tokens | 79.521 | 95.188 |
| Sentenças gold / silver / a revisar | 1.900 / 8.980 / 880 | 1.900 / 9.731 / 880 |
| Erros de validação | 706 | 706 |

Na camada anotada, 74,3% dos tokens têm algum valor atribuído automaticamente.

## Limitações

- Parte das traduções em português da camada anotada está desalinhada e em revisão.
- A camada silver é anotação automática. Os 706 erros de validação estão listados em `CorBo/validation/`.
- *Enciclopédia Bororo III*: a cobertura indicada na fonte para os cantos 2, 7, 8 e 9 está a conferir. Os acentos
  e a escrita da posposição *-to* ainda serão decididos.
- *Textos escritos*: a tradução portuguesa do texto de Kudoro é parcial.
- Mateus 1:12–23 falta na fonte do *Pao Kurirewu Bataru Kurirewu*.

## Licença

CC BY 4.0, com a exceção do diretório `CorBo_vNext/texts/pao-kurirewu-bataru/` e dos dados derivados dele
(CC BY-NC-ND 4.0), como desde a v0.10.1.
