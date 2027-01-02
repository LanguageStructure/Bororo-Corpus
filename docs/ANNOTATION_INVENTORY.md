# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 30022 |
| `NOUN` | substantivo | 26775 |
| `VERB` | verbo | 26221 |
| `ADV` | advérbio | 16698 |
| `ADP` | posposição | 13800 |
| `PRON` | pronome | 9814 |
| `PROPN` | nome próprio | 5974 |
| `DET` | determinante/artigo/demonstrativo | 4367 |
| `X` | outro / não classificado | 3113 |
| `AUX` | auxiliar | 930 |
| `PART` | partícula | 617 |
| `CCONJ` | conjunção coordenativa | 585 |
| `INTJ` | interjeição | 556 |
| `SCONJ` | conjunção subordinativa | 270 |
| `NUM` | numeral | 196 |
| `_` | **fora do UD — revisar** | 68 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (30022) |
| `n` | `NOUN` (26687), `VERB` (30), `ADV` (14), `PROPN` (5), `PRON` (4), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (20326), `NOUN` (65), `ADV` (9) |
| `adv` | `ADV` (16629), `NOUN` (1), `VERB` (1), `PRON` (1), `SCONJ` (1) |
| `posp` | `ADP` (13792), `ADV` (3), `NOUN` (2) |
| `bi` | `PRON` (8034), `PROPN` (1) |
| `propn` | `PROPN` (5926) |
| `dem` | `DET` (3470), `PRON` (1) |
| `vt` | `VERB` (3445) |
| `x` | `X` (3102), `AUX` (9), `ADV` (3), `SCONJ` (3) |
| `vi` | `VERB` (2365), `X` (1) |
| `pron` | `PRON` (1763), `PROPN` (2) |
| `aux` | `AUX` (921) |
| `det` | `DET` (780) |
| `prcl` | `PART` (614) |
| `cconj` | `CCONJ` (583) |
| `intj` | `INTJ` (556) |
| `sconj` | `SCONJ` (266), `ADV` (2) |
| `num` | `NUM` (195) |
| `_` | `_` (68), `PROPN` (40), `VERB` (34), `NOUN` (19), `ADV` (7), `PART` (3), `PRON` (3), `X` (2), `ADP` (1) |
| `art` | `DET` (116) |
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
| `punct` | 29986 |
| `root` | 18365 |
| `nsubj` | 16337 |
| `advmod` | 15560 |
| `obl` | 12737 |
| `case` | 8293 |
| `nmod` | 8100 |
| `parataxis` | 7801 |
| `ccomp` | 4260 |
| `det` | 3852 |
| `obj` | 3655 |
| `_` | 3090 |
| `dep` | 2007 |
| `flat` | 1995 |
| `conj` | 1259 |
| `aux` | 862 |
| `cc` | 566 |
| `discourse` | 526 |
| `xcomp` | 227 |
| `mark` | 143 |
| `appos` | 112 |
| `advcl` | 72 |
| `iobj:agent` | 70 |
| `vocative` | 45 |
| `obl:agent` | 32 |
| `dislocated` | 30 |
| `iobj` | 12 |
| `acl` | 7 |
| `nummod` | 3 |
| `fixed` | 2 |

## FEATS

| Traço | Valor | Origem | Descrição | Tokens |
|---|---|---|---|---:|
| `Aspect` | `Inc` | CorBo | incoativo | 437 |
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 33 |
| `Aspect` | `Prog` | UD | progressivo | 650 |
| `Clusivity` | `Ex` | UD | exclusivo | 2982 |
| `Clusivity` | `In` | UD | inclusivo | 1483 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 900 |
| `Degree` | `Aug` | UD | aumentativo | 5 |
| `Degree` | `Dim` | UD | diminutivo | 754 |
| `Deixis` | `Med` | UD | medial | 2495 |
| `Deixis` | `Nvis` | UD | não visível | 52 |
| `Deixis` | `Prox` | UD | proximal | 693 |
| `Deixis` | `Remt` | UD | distal | 290 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 9 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 39 |
| `Intens` | `Yes` | CorBo | partícula radu entre o pronome (bi) e o indicativo: u-radu-re | 4 |
| `Mood` | `Imp` | UD | imperativo | 375 |
| `Mood` | `Ind` | UD | indicativo | 26204 |
| `Mood` | `Opt` | UD | optativo | 66 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 129 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1389 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 15 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1814 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 18876 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 659 |
| `Number` | `Sing` | UD | singular | 38877 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 22 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 89 |
| `Person` | `1` | UD | primeira pessoa | 11824 |
| `Person` | `2` | UD | segunda pessoa | 3337 |
| `Person` | `21` | CorBo | (sem descrição) | 12 |
| `Person` | `3` | UD | terceira pessoa | 38685 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 92 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 53 |
| `Polarity` | `Neg` | UD | negativo | 1950 |
| `PronType` | `Art` | UD | artigo | 898 |
| `PronType` | `Dem` | UD | demonstrativo | 187 |
| `PronType` | `Ind` | UD | indefinido | 103 |
| `PronType` | `Int` | UD | interrogativo | 283 |
| `PronType` | `Prs` | UD | pessoal | 749 |
| `PronType` | `Rcp` | UD | recíproco | 145 |
| `PronType` | `Tot` | UD | total/coletivo | 146 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 3020 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 202 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 41 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1649 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 403 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 3204 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 21 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 29 |
| `Voice` | `Pass` | UD | passivo | 139 |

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
