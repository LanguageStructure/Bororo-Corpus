# Noções de Catecismo em lingua Boróro (1919)

Fonte: MISSÃO SALESIANA. *Noções de Catecismo em lingua Boróro*. Colonia S. Coração; Cuyabá: Calhão & Filho, 1919.
Portaria de aprovação de D. Carlos Luiz d'Amour, Arcebispo de Cuyabá, 24/9/1919; prefácio datado de Cuiabá, novembro de 1919.
Exemplar digitalizado (PDF de 160 páginas, só imagem), enviado por FFG em 18/12/2026. Leitor: `docs/catecismo-1919.html`.

## Estrutura do livreto

| Páginas | Conteúdo | Tratamento |
|---|---|---|
| 1–5 | capa, folha de rosto, dedicatória, portaria, prefácio (só português) | `catecismo_1919_editorial.tsv` |
| 6–135 | catecismo em perguntas e respostas: bororo nas páginas pares, português nas ímpares | texto paralelo |
| 136–137 | índice; advertência sobre a ortografia (*xe, xi* = [tʃ]; *je, ji* = [dʒ]) | `catecismo_1919_editorial.tsv` |
| 138–160 | apêndice datilografado, só em bororo, em outra grafia (*c* por *x*, *g* por *gu*, aspas entre grupos de palavras): orações, atos, mandamentos | não incluído |

Seções (14): Principaes verdades da nossa fé; Da oração; Dos sacramentos; Do baptismo; Da penitencia; Da eucharistia;
Da chrisma ou confirmação; Da extrema uncção; Da ordem; Do matrimonio; Dos mandamentos da lei de Deus;
Dos mandamentos da Igreja; Oração ao SS. Coração de Jesus; Oração a Maria SS.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `transcricao/pNNN.txt` | transcrição do impresso, um arquivo por par de páginas, lida das imagens (OCR só como apoio) |
| `transcricao/00_abertura.txt`, `99_final.txt` | páginas só em português (1–5, 136–137) |
| `transcricao/catecismo_1919_revisao_ffg.txt` | revisão de FFG: texto paralelo com a ortografia bororo revista e o português atualizado |
| `catecismo_1919_parallel.tsv` | uma linha por unidade: `source` e `portuguese_source` (impresso), `bororo` e `portuguese` (revisão de FFG) |
| `catecismo_1919_editorial.tsv` | blocos editoriais (capa, rosto, dedicatória, portaria, prefácio, índice, advertência) |
| `catecismo_1919_caixa.tsv` | maiúsculas e minúsculas da revisão que voltaram às do impresso |
| `catecismo_1919_duvidas.tsv` | leituras duvidosas do impresso e rótulos corrigidos |

As tabelas são geradas por `python3 scripts/build_catecismo_1919.py` (`--check` só confere o alinhamento).
Para atualizar a ortografia, edite `transcricao/catecismo_1919_revisao_ffg.txt` (mantendo a ordem e os rótulos
P./R./N./O.) e rode o script de novo; o impresso não muda.

## Unidades e alinhamento

- 484 unidades: 232 perguntas (P), 232 respostas (R), 15 itens numerados de mandamentos e preceitos (N) e
  5 parágrafos de oração (O).
- Alinhamento pela sequência de unidades. O script para se a sequência de tipos do bororo impresso, do português
  impresso e da revisão divergir. Por página, as contagens batem em todos os pares, exceto 86/87 e 88/89: a
  pergunta *Eucharistiare Sacramento tu ruddu?* (p. 86) tem a tradução na p. 89.
- IDs: `BOR-CORBO-CAT1919-SS-NNN` (seção, número da unidade na seção).
- Palavras partidas por hífen no fim da linha foram juntadas; unidades que continuam na página seguinte foram unidas.
- Cinco rótulos impressos trocados (pp. 18, 72, 88, 103, 120) foram corrigidos e ficam registrados na coluna `nota`.
- No português, o item VIII dos mandamentos está numerado IX no impresso (p. 121); mantido.

## Ortografia

- **Bororo:** revisão de FFG em andamento (`bororo`); o impresso fica em `source`.
- **Português:** grafia parcialmente atualizada por FFG (*pecado*, *Ele*, *efeito*, *É*); o impresso fica em
  `portuguese_source`.
- **Maiúsculas e minúsculas** (`catecismo_1919_caixa.tsv`; só a caixa muda, nunca a grafia):
  - `pt-meio`: maiúscula no meio da palavra criada pela troca *elle* → *Ele* (*aquEles* → *aqueles*, *pEle* → *pele*);
  - `pt-ele`: *Ele/Eles* com maiúscula onde o impresso tem *elle/elles* com minúscula (no impresso, a maiúscula marca Deus);
  - `bor-inicio`: início de frase com minúscula onde o impresso tem maiúscula (*ce remoduka* → *Ce remoduka*).
