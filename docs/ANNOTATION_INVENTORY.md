# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 21450 |
| `VERB` | verbo | 18179 |
| `NOUN` | substantivo | 17214 |
| `ADV` | advérbio | 11993 |
| `ADP` | posposição | 9074 |
| `PRON` | pronome | 6525 |
| `PROPN` | nome próprio | 3644 |
| `DET` | determinante/artigo/demonstrativo | 3171 |
| `X` | outro / não classificado | 1726 |
| `AUX` | auxiliar | 661 |
| `PART` | partícula | 563 |
| `CCONJ` | conjunção coordenativa | 454 |
| `INTJ` | interjeição | 446 |
| `_` | **fora do UD — revisar** | 388 |
| `SCONJ` | conjunção subordinativa | 238 |
| `NUM` | numeral | 147 |
| `dukeje` | **fora do UD — revisar** | 1 |
| `reo` | **fora do UD — revisar** | 1 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (21450) |
| `n` | `NOUN` (17141), `VERB` (18), `ADV` (7), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (14100), `NOUN` (51), `ADV` (6) |
| `adv` | `ADV` (11943), `NOUN` (1), `PRON` (1) |
| `posp` | `ADP` (9066), `ADV` (3), `VERB` (1), `NOUN` (1) |
| `bi` | `PRON` (5466), `PROPN` (1) |
| `propn` | `PROPN` (3593) |
| `dem` | `DET` (2409) |
| `vt` | `VERB` (2332) |
| `x` | `X` (1717), `AUX` (9), `SCONJ` (2), `ADV` (1) |
| `vi` | `VERB` (1691) |
| `pron` | `PRON` (1041), `PROPN` (2) |
| `aux` | `AUX` (652) |
| `det` | `DET` (649) |
| `prcl` | `PART` (560) |
| `_` | `_` (388), `PROPN` (43), `VERB` (32), `NOUN` (19), `PRON` (6), `ADV` (4), `PART` (3), `dukeje` (1), `ADP` (1), `X` (1) |
| `cconj` | `CCONJ` (452) |
| `intj` | `INTJ` (446) |
| `sconj` | `SCONJ` (236), `ADV` (1) |
| `num` | `NUM` (146) |
| `art` | `DET` (112) |
| `advm` | `ADV` (26) |
| `onom` | `X` (6) |
| `adp` | `ADP` (4) |
| `bu` | `PRON` (3) |
| `p` | `PRON` (2), `ADP` (1) |
| `vc` | `VERB` (3) |
| `conj` | `CCONJ` (2) |
| `dir` | `ADV` (2) |
| `e` | `PRON` (2) |
| `vz` | `VERB` (1) |
| `Definite=Ind|PronType=Art` | `DET` (1) |
| `i` | `PRON` (1) |
| `b` | `VERB` (1) |
| `AUX` | `reo` (1) |
| `Mood=Ind|Nomzr=Rel` | `NOUN` (1) |

## DEPREL

| DEPREL | Tokens |
|---|---:|
| `punct` | 21290 |
| `root` | 12154 |
| `advmod` | 11038 |
| `nsubj` | 10873 |
| `obl` | 8370 |
| `parataxis` | 5403 |
| `nmod` | 4828 |
| `case` | 4822 |
| `_` | 3404 |
| `ccomp` | 3124 |
| `det` | 2686 |
| `obj` | 2459 |
| `dep` | 1237 |
| `flat` | 1204 |
| `conj` | 880 |
| `aux` | 598 |
| `cc` | 439 |
| `discourse` | 368 |
| `xcomp` | 204 |
| `mark` | 124 |
| `appos` | 118 |
| `advcl` | 63 |
| `iobj:agent` | 59 |
| `vocative` | 42 |
| `obl:agent` | 32 |
| `dislocated` | 29 |
| `iobj` | 12 |
| `acl` | 5 |
| `nummod` | 3 |
| `fixed` | 2 |
| `comp` | 1 |
| `15` | 1 |
| `6` | 1 |
| `cae` | 1 |
| `5` | 1 |

## FEATS

| Traço | Valor | Origem | Descrição | Tokens |
|---|---|---|---|---:|
| `Aspect` | `Inc` | CorBo | incoativo | 102 |
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 4 |
| `Aspect` | `Prog` | UD | progressivo | 469 |
| `Clusivity` | `Ex` | UD | exclusivo | 2709 |
| `Clusivity` | `In` | UD | inclusivo | 1077 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 765 |
| `Degree` | `Aug` | UD | aumentativo | 3 |
| `Degree` | `Dim` | UD | diminutivo | 564 |
| `Deixis` | `Dist` | UD | distal | 9 |
| `Deixis` | `Med` | UD | medial | 1833 |
| `Deixis` | `Prox` | UD | proximal | 507 |
| `Deixis` | `Remt` | UD | remoto (a confirmar) | 2 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 5 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 29 |
| `Mood` | `Imp` | UD | imperativo | 267 |
| `Mood` | `Ind` | UD | indicativo | 17540 |
| `Mood` | `Opt` | UD | optativo | 40 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 90 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1033 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 12 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1277 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 13330 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 406 |
| `Number` | `Sing` | UD | singular | 25882 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 18 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 59 |
| `Person` | `1` | UD | primeira pessoa | 9490 |
| `Person` | `2` | UD | segunda pessoa | 2367 |
| `Person` | `21` | CorBo | (sem descrição) | 8 |
| `Person` | `3` | UD | terceira pessoa | 23986 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 62 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 32 |
| `Polarity` | `Neg` | UD | negativo | 1409 |
| `PronType` | `Art` | UD | artigo | 763 |
| `PronType` | `Dem` | UD | demonstrativo | 95 |
| `PronType` | `Ind` | UD | indefinido | 77 |
| `PronType` | `Int` | UD | interrogativo | 146 |
| `PronType` | `Prs` | UD | pessoal | 443 |
| `PronType` | `Rcp` | UD | recíproco | 90 |
| `PronType` | `Tot` | UD | total/coletivo | 85 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 1787 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 120 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 38 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1348 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 338 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 2153 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 14 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 26 |
| `Voice` | `Pass` | UD | passivo | 81 |

## Valores raros ou não documentados (revisar)

| Traço | Valor | Tokens |
|---|---|---:|
| `` | `Sing` | 1 |
| `Aspect` | `CauInc` | 2 |
| `Clusivity[psor]` | `Ex` | 1 |
| `Foreign` | `Yes` | 1 |
| `Mod` | `Imp` | 2 |
| `Mod` | `Ind` | 1 |
| `Mood` | `CauInc` | 1 |
| `Mood` | `Imd` | 1 |
| `Mood` | `In` | 1 |
| `Mood` | `Qot` | 2 |
| `Number` | `≈` | 1 |
| `Person` | `S` | 1 |
| `Plur` | `3` | 1 |
| `PronType` | `Adv` | 1 |
| `PronType` | `Med` | 1 |
| `PronType` | `Plur` | 1 |
| `Voice` | `CauPas` | 2 |
| `Voice` | `ICau` | 2 |
