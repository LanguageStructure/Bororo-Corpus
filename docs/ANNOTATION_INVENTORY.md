# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 30118 |
| `VERB` | verbo | 26137 |
| `NOUN` | substantivo | 25930 |
| `ADV` | advérbio | 16746 |
| `ADP` | posposição | 13448 |
| `PRON` | pronome | 9794 |
| `PROPN` | nome próprio | 5988 |
| `DET` | determinante/artigo/demonstrativo | 4356 |
| `X` | outro / não classificado | 2930 |
| `AUX` | auxiliar | 931 |
| `PART` | partícula | 616 |
| `INTJ` | interjeição | 588 |
| `CCONJ` | conjunção coordenativa | 586 |
| `SCONJ` | conjunção subordinativa | 268 |
| `_` | **fora do UD — revisar** | 227 |
| `NUM` | numeral | 196 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (30118) |
| `n` | `NOUN` (25839), `VERB` (30), `ADV` (14), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (20246), `NOUN` (66), `ADV` (9) |
| `adv` | `ADV` (16677), `NOUN` (1), `VERB` (1), `PRON` (1) |
| `posp` | `ADP` (13440), `ADV` (3), `NOUN` (2) |
| `bi` | `PRON` (8034), `PROPN` (1) |
| `propn` | `PROPN` (5940) |
| `dem` | `DET` (3466) |
| `vt` | `VERB` (3440) |
| `x` | `X` (2919), `AUX` (9), `ADV` (3), `SCONJ` (3) |
| `vi` | `VERB` (2365), `X` (1) |
| `pron` | `PRON` (1745), `PROPN` (2) |
| `aux` | `AUX` (922) |
| `det` | `DET` (772) |
| `prcl` | `PART` (613) |
| `intj` | `INTJ` (588) |
| `cconj` | `CCONJ` (584) |
| `_` | `_` (227), `PROPN` (40), `VERB` (35), `NOUN` (21), `ADV` (7), `PART` (3), `PRON` (3), `X` (2), `ADP` (1) |
| `sconj` | `SCONJ` (265), `ADV` (2) |
| `num` | `NUM` (195) |
| `art` | `DET` (117) |
| `advm` | `ADV` (29) |
| `vc` | `VERB` (12) |
| `vz` | `VERB` (7) |
| `onom` | `X` (6) |
| `adp` | `ADP` (4) |
| `bu` | `PRON` (3) |
| `p` | `PRON` (2), `ADP` (1) |
| `conj` | `CCONJ` (2) |
| `dir` | `ADV` (2) |
| `e` | `PRON` (2) |
| `Definite=Ind|PronType=Art` | `DET` (1) |
| `i` | `PRON` (1) |
| `b` | `VERB` (1) |
| `Mood=Ind|Nomzr=Rel` | `NOUN` (1) |

## DEPREL

| DEPREL | Tokens |
|---|---:|
| `punct` | 30088 |
| `root` | 18383 |
| `nsubj` | 16395 |
| `advmod` | 15642 |
| `obl` | 12605 |
| `nmod` | 7730 |
| `parataxis` | 7716 |
| `case` | 7460 |
| `ccomp` | 4268 |
| `det` | 3836 |
| `obj` | 3595 |
| `_` | 3189 |
| `dep` | 2021 |
| `flat` | 1988 |
| `conj` | 1253 |
| `aux` | 861 |
| `cc` | 568 |
| `discourse` | 521 |
| `xcomp` | 224 |
| `mark` | 139 |
| `appos` | 113 |
| `advcl` | 68 |
| `iobj:agent` | 66 |
| `vocative` | 45 |
| `obl:agent` | 32 |
| `dislocated` | 30 |
| `iobj` | 12 |
| `acl` | 6 |
| `nummod` | 3 |
| `fixed` | 2 |

## FEATS

| Traço | Valor | Origem | Descrição | Tokens |
|---|---|---|---|---:|
| `Aspect` | `Inc` | CorBo | incoativo | 139 |
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 8 |
| `Aspect` | `Prog` | UD | progressivo | 675 |
| `Clusivity` | `Ex` | UD | exclusivo | 3008 |
| `Clusivity` | `In` | UD | inclusivo | 1477 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 892 |
| `Degree` | `Aug` | UD | aumentativo | 5 |
| `Degree` | `Dim` | UD | diminutivo | 754 |
| `Deixis` | `Med` | UD | medial | 2493 |
| `Deixis` | `Nvis` | UD | não visível | 50 |
| `Deixis` | `Prox` | UD | proximal | 690 |
| `Deixis` | `Remt` | UD | distal | 288 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 8 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 39 |
| `Intens` | `Yes` | CorBo | partícula radu entre o pronome (bi) e o indicativo: u-radu-re | 4 |
| `Mood` | `Imp` | UD | imperativo | 372 |
| `Mood` | `Ind` | UD | indicativo | 26198 |
| `Mood` | `Opt` | UD | optativo | 65 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 129 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1346 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 15 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1806 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 18987 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 598 |
| `Number` | `Sing` | UD | singular | 38002 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 22 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 87 |
| `Person` | `1` | UD | primeira pessoa | 11884 |
| `Person` | `2` | UD | segunda pessoa | 3343 |
| `Person` | `21` | CorBo | (sem descrição) | 11 |
| `Person` | `3` | UD | terceira pessoa | 37278 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 90 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 52 |
| `Polarity` | `Neg` | UD | negativo | 1948 |
| `PronType` | `Art` | UD | artigo | 890 |
| `PronType` | `Dem` | UD | demonstrativo | 182 |
| `PronType` | `Ind` | UD | indefinido | 92 |
| `PronType` | `Int` | UD | interrogativo | 284 |
| `PronType` | `Prs` | UD | pessoal | 748 |
| `PronType` | `Rcp` | UD | recíproco | 146 |
| `PronType` | `Tot` | UD | total/coletivo | 141 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 2804 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 201 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 41 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1649 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 402 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 3197 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 18 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 28 |
| `Voice` | `Pass` | UD | passivo | 136 |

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
| `Voice` | `CauPas` | 2 |
| `Voice` | `ICau` | 2 |
