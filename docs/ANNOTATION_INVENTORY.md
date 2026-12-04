# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 21016 |
| `VERB` | verbo | 18150 |
| `NOUN` | substantivo | 17229 |
| `ADV` | advérbio | 11906 |
| `ADP` | posposição | 9062 |
| `PRON` | pronome | 6517 |
| `PROPN` | nome próprio | 3634 |
| `DET` | determinante/artigo/demonstrativo | 3167 |
| `X` | outro / não classificado | 1728 |
| `AUX` | auxiliar | 658 |
| `PART` | partícula | 565 |
| `CCONJ` | conjunção coordenativa | 453 |
| `INTJ` | interjeição | 444 |
| `_` | **fora do UD — revisar** | 298 |
| `SCONJ` | conjunção subordinativa | 237 |
| `NUM` | numeral | 147 |
| `dukeje` | **fora do UD — revisar** | 1 |
| `reo` | **fora do UD — revisar** | 1 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (21014) |
| `n` | `NOUN` (17140), `VERB` (18), `ADV` (7), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (14065), `NOUN` (51), `ADV` (9) |
| `adv` | `ADV` (11851), `NOUN` (1), `PRON` (1) |
| `posp` | `ADP` (9052), `ADV` (3), `VERB` (1), `NOUN` (1) |
| `bi` | `PRON` (5456), `PROPN` (1) |
| `propn` | `PROPN` (3582) |
| `dem` | `DET` (2404) |
| `vt` | `VERB` (2325) |
| `x` | `X` (1718), `AUX` (8), `SCONJ` (2), `ADV` (1) |
| `vi` | `VERB` (1690) |
| `pron` | `PRON` (1042), `PROPN` (2) |
| `aux` | `AUX` (650) |
| `det` | `DET` (649) |
| `prcl` | `PART` (562) |
| `cconj` | `CCONJ` (453) |
| `_` | `_` (298), `VERB` (46), `PROPN` (44), `NOUN` (35), `PRON` (7), `ADV` (6), `ADP` (3), `PART` (3), `PUNCT` (2), `X` (2), `DET` (1), `dukeje` (1) |
| `intj` | `INTJ` (444) |
| `sconj` | `SCONJ` (235), `ADV` (1) |
| `num` | `NUM` (146) |
| `art` | `DET` (112) |
| `advm` | `ADV` (26) |
| `onom` | `X` (6) |
| `adp` | `ADP` (4) |
| `bu` | `PRON` (3) |
| `p` | `PRON` (2), `ADP` (1) |
| `vc` | `VERB` (3) |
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
| `punct` | 21025 |
| `root` | 12150 |
| `advmod` | 10988 |
| `nsubj` | 10873 |
| `obl` | 8358 |
| `parataxis` | 5392 |
| `nmod` | 4821 |
| `case` | 4817 |
| `_` | 3135 |
| `ccomp` | 3125 |
| `det` | 2679 |
| `obj` | 2455 |
| `dep` | 1229 |
| `flat` | 1205 |
| `conj` | 876 |
| `aux` | 597 |
| `cc` | 438 |
| `discourse` | 356 |
| `xcomp` | 204 |
| `mark` | 123 |
| `appos` | 117 |
| `advcl` | 61 |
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
| `Aspect` | `Prog` | UD | progressivo | 471 |
| `Clusivity` | `Ex` | UD | exclusivo | 2695 |
| `Clusivity` | `In` | UD | inclusivo | 1066 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 765 |
| `Degree` | `Aug` | UD | aumentativo | 3 |
| `Degree` | `Dim` | UD | diminutivo | 565 |
| `Deixis` | `Dist` | UD | distal | 9 |
| `Deixis` | `Med` | UD | medial | 1829 |
| `Deixis` | `Prox` | UD | proximal | 506 |
| `Deixis` | `Remt` | UD | remoto (a confirmar) | 1 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 5 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 29 |
| `Mood` | `Imp` | UD | imperativo | 264 |
| `Mood` | `Ind` | UD | indicativo | 17519 |
| `Mood` | `Opt` | UD | optativo | 40 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 90 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1033 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 12 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1273 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 13257 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 404 |
| `Number` | `Sing` | UD | singular | 25665 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 17 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 37 |
| `Person` | `1` | UD | primeira pessoa | 9589 |
| `Person` | `2` | UD | segunda pessoa | 2315 |
| `Person` | `21` | CorBo | (sem descrição) | 8 |
| `Person` | `3` | UD | terceira pessoa | 23522 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 40 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 32 |
| `Polarity` | `Neg` | UD | negativo | 1400 |
| `PronType` | `Art` | UD | artigo | 763 |
| `PronType` | `Dem` | UD | demonstrativo | 95 |
| `PronType` | `Ind` | UD | indefinido | 77 |
| `PronType` | `Int` | UD | interrogativo | 149 |
| `PronType` | `Prs` | UD | pessoal | 440 |
| `PronType` | `Rcp` | UD | recíproco | 90 |
| `PronType` | `Tot` | UD | total/coletivo | 85 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 1777 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 120 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 38 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1348 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 337 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 2149 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 14 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 21 |
| `Voice` | `Pass` | UD | passivo | 79 |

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
