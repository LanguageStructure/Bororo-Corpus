# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 22051 |
| `VERB` | verbo | 19546 |
| `NOUN` | substantivo | 18997 |
| `ADV` | advérbio | 12311 |
| `ADP` | posposição | 9637 |
| `PRON` | pronome | 7164 |
| `PROPN` | nome próprio | 3761 |
| `DET` | determinante/artigo/demonstrativo | 3251 |
| `X` | outro / não classificado | 1834 |
| `AUX` | auxiliar | 698 |
| `PART` | partícula | 564 |
| `CCONJ` | conjunção coordenativa | 481 |
| `INTJ` | interjeição | 454 |
| `SCONJ` | conjunção subordinativa | 244 |
| `_` | **fora do UD — revisar** | 238 |
| `NUM` | numeral | 160 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (22051) |
| `n` | `NOUN` (18918), `VERB` (19), `ADV` (8), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (15114), `NOUN` (56), `ADV` (8) |
| `adv` | `ADV` (12255), `X` (1), `NOUN` (1), `VERB` (1), `PRON` (1) |
| `posp` | `ADP` (9629), `ADV` (4), `NOUN` (2), `VERB` (1) |
| `bi` | `PRON` (5982), `PROPN` (1) |
| `propn` | `PROPN` (3710) |
| `vt` | `VERB` (2600) |
| `dem` | `DET` (2475) |
| `x` | `X` (1824), `AUX` (9), `SCONJ` (2), `ADV` (1) |
| `vi` | `VERB` (1765) |
| `pron` | `PRON` (1163), `PROPN` (2) |
| `aux` | `AUX` (689) |
| `det` | `DET` (663) |
| `prcl` | `PART` (561) |
| `cconj` | `CCONJ` (479) |
| `intj` | `INTJ` (454) |
| `_` | `_` (238), `PROPN` (43), `VERB` (32), `NOUN` (19), `PRON` (7), `ADV` (6), `PART` (3), `ADP` (1), `X` (1) |
| `sconj` | `SCONJ` (242), `ADV` (1) |
| `num` | `NUM` (159) |
| `art` | `DET` (112) |
| `advm` | `ADV` (26) |
| `vc` | `VERB` (12) |
| `onom` | `X` (6) |
| `adp` | `ADP` (4) |
| `bu` | `PRON` (3) |
| `p` | `PRON` (2), `ADP` (1) |
| `conj` | `CCONJ` (2) |
| `dir` | `ADV` (2) |
| `e` | `PRON` (2) |
| `vz` | `VERB` (1) |
| `Definite=Ind|PronType=Art` | `DET` (1) |
| `i` | `PRON` (1) |
| `b` | `VERB` (1) |
| `Mood=Ind|Nomzr=Rel` | `NOUN` (1) |

## DEPREL

| DEPREL | Tokens |
|---|---:|
| `punct` | 21897 |
| `root` | 13623 |
| `nsubj` | 11780 |
| `advmod` | 11334 |
| `obl` | 8954 |
| `parataxis` | 5539 |
| `nmod` | 5327 |
| `case` | 5116 |
| `_` | 3334 |
| `ccomp` | 3244 |
| `det` | 2762 |
| `obj` | 2715 |
| `dep` | 1406 |
| `flat` | 1262 |
| `conj` | 908 |
| `aux` | 630 |
| `cc` | 466 |
| `discourse` | 388 |
| `xcomp` | 211 |
| `mark` | 127 |
| `appos` | 115 |
| `advcl` | 65 |
| `iobj:agent` | 59 |
| `vocative` | 45 |
| `obl:agent` | 33 |
| `dislocated` | 29 |
| `iobj` | 12 |
| `acl` | 5 |
| `nummod` | 3 |
| `fixed` | 2 |

## FEATS

| Traço | Valor | Origem | Descrição | Tokens |
|---|---|---|---|---:|
| `Aspect` | `Inc` | CorBo | incoativo | 126 |
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 7 |
| `Aspect` | `Prog` | UD | progressivo | 521 |
| `Clusivity` | `Ex` | UD | exclusivo | 2770 |
| `Clusivity` | `In` | UD | inclusivo | 1127 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 779 |
| `Degree` | `Aug` | UD | aumentativo | 3 |
| `Degree` | `Dim` | UD | diminutivo | 588 |
| `Deixis` | `Dist` | UD | distal | 11 |
| `Deixis` | `Med` | UD | medial | 1847 |
| `Deixis` | `Prox` | UD | proximal | 544 |
| `Deixis` | `Remt` | UD | remoto (a confirmar) | 2 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 7 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 30 |
| `Mood` | `Imp` | UD | imperativo | 280 |
| `Mood` | `Ind` | UD | indicativo | 18864 |
| `Mood` | `Opt` | UD | optativo | 40 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 91 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1082 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 12 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1350 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 14030 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 434 |
| `Number` | `Sing` | UD | singular | 28282 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 18 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 65 |
| `Person` | `1` | UD | primeira pessoa | 10281 |
| `Person` | `2` | UD | segunda pessoa | 2553 |
| `Person` | `21` | CorBo | (sem descrição) | 8 |
| `Person` | `3` | UD | terceira pessoa | 25762 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 68 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 33 |
| `Polarity` | `Neg` | UD | negativo | 1535 |
| `PronType` | `Art` | UD | artigo | 777 |
| `PronType` | `Dem` | UD | demonstrativo | 95 |
| `PronType` | `Ind` | UD | indefinido | 79 |
| `PronType` | `Int` | UD | interrogativo | 231 |
| `PronType` | `Prs` | UD | pessoal | 493 |
| `PronType` | `Rcp` | UD | recíproco | 105 |
| `PronType` | `Tot` | UD | total/coletivo | 91 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 1862 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 149 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 38 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1471 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 356 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 2330 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 14 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 26 |
| `Voice` | `Pass` | UD | passivo | 84 |

## Valores raros ou não documentados (revisar)

| Traço | Valor | Tokens |
|---|---|---:|
| `Aspect` | `CauInc` | 2 |
| `Clusivity[psor]` | `Ex` | 1 |
| `Foreign` | `Yes` | 1 |
| `Mod` | `Imp` | 2 |
| `Mod` | `Ind` | 2 |
| `Mood` | `CauInc` | 1 |
| `Mood` | `Imd` | 1 |
| `Mood` | `In` | 1 |
| `Mood` | `Qot` | 2 |
| `Person` | `S` | 1 |
| `Plur` | `3` | 1 |
| `PronType` | `Adv` | 1 |
| `PronType` | `Med` | 1 |
| `PronType` | `Plur` | 1 |
| `Voice` | `CauPas` | 2 |
| `Voice` | `ICau` | 2 |
