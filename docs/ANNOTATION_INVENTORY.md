# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 21619 |
| `VERB` | verbo | 19557 |
| `NOUN` | substantivo | 18944 |
| `ADV` | advérbio | 12320 |
| `ADP` | posposição | 9749 |
| `PRON` | pronome | 7192 |
| `PROPN` | nome próprio | 3807 |
| `DET` | determinante/artigo/demonstrativo | 3248 |
| `X` | outro / não classificado | 1923 |
| `AUX` | auxiliar | 697 |
| `PART` | partícula | 561 |
| `CCONJ` | conjunção coordenativa | 482 |
| `INTJ` | interjeição | 456 |
| `SCONJ` | conjunção subordinativa | 244 |
| `_` | **fora do UD — revisar** | 227 |
| `NUM` | numeral | 161 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (21619) |
| `n` | `NOUN` (18864), `VERB` (19), `ADV` (8), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (15118), `NOUN` (57), `ADV` (8) |
| `adv` | `ADV` (12265), `NOUN` (1), `VERB` (1), `PRON` (1) |
| `posp` | `ADP` (9741), `ADV` (3), `NOUN` (2) |
| `bi` | `PRON` (5967), `PROPN` (1) |
| `propn` | `PROPN` (3759) |
| `vt` | `VERB` (2610) |
| `dem` | `DET` (2472) |
| `x` | `X` (1913), `AUX` (9), `SCONJ` (2), `ADV` (1) |
| `vi` | `VERB` (1763), `X` (1) |
| `pron` | `PRON` (1211), `PROPN` (2) |
| `aux` | `AUX` (688) |
| `det` | `DET` (663) |
| `prcl` | `PART` (558) |
| `cconj` | `CCONJ` (480) |
| `intj` | `INTJ` (456) |
| `_` | `_` (227), `PROPN` (40), `VERB` (32), `NOUN` (19), `ADV` (6), `PART` (3), `PRON` (2), `ADP` (1), `X` (1) |
| `sconj` | `SCONJ` (242), `ADV` (1) |
| `num` | `NUM` (160) |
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
| `punct` | 21584 |
| `root` | 13641 |
| `nsubj` | 11771 |
| `advmod` | 11342 |
| `obl` | 8978 |
| `parataxis` | 5536 |
| `case` | 5297 |
| `nmod` | 5291 |
| `ccomp` | 3242 |
| `_` | 3189 |
| `det` | 2779 |
| `obj` | 2718 |
| `dep` | 1437 |
| `flat` | 1262 |
| `conj` | 922 |
| `aux` | 629 |
| `cc` | 467 |
| `discourse` | 392 |
| `xcomp` | 217 |
| `mark` | 127 |
| `appos` | 112 |
| `advcl` | 66 |
| `iobj:agent` | 59 |
| `vocative` | 45 |
| `obl:agent` | 32 |
| `dislocated` | 30 |
| `iobj` | 12 |
| `acl` | 5 |
| `nummod` | 3 |
| `fixed` | 2 |

## FEATS

| Traço | Valor | Origem | Descrição | Tokens |
|---|---|---|---|---:|
| `Aspect` | `Inc` | CorBo | incoativo | 129 |
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 8 |
| `Aspect` | `Prog` | UD | progressivo | 521 |
| `Clusivity` | `Ex` | UD | exclusivo | 2769 |
| `Clusivity` | `In` | UD | inclusivo | 1128 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 779 |
| `Degree` | `Aug` | UD | aumentativo | 3 |
| `Degree` | `Dim` | UD | diminutivo | 617 |
| `Deixis` | `Med` | UD | medial | 1667 |
| `Deixis` | `Nvis` | UD | não visível | 47 |
| `Deixis` | `Prox` | UD | proximal | 581 |
| `Deixis` | `Remt` | UD | distal | 235 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 7 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 31 |
| `Intens` | `Yes` | CorBo | partícula radu entre o pronome (bi) e o indicativo: u-radu-re | 3 |
| `Mood` | `Imp` | UD | imperativo | 289 |
| `Mood` | `Ind` | UD | indicativo | 18875 |
| `Mood` | `Opt` | UD | optativo | 40 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 91 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1083 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 12 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1355 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 14084 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 442 |
| `Number` | `Sing` | UD | singular | 28382 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 18 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 65 |
| `Person` | `1` | UD | primeira pessoa | 10261 |
| `Person` | `2` | UD | segunda pessoa | 2553 |
| `Person` | `21` | CorBo | (sem descrição) | 8 |
| `Person` | `3` | UD | terceira pessoa | 25920 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 68 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 33 |
| `Polarity` | `Neg` | UD | negativo | 1545 |
| `PronType` | `Art` | UD | artigo | 777 |
| `PronType` | `Dem` | UD | demonstrativo | 150 |
| `PronType` | `Ind` | UD | indefinido | 79 |
| `PronType` | `Int` | UD | interrogativo | 230 |
| `PronType` | `Prs` | UD | pessoal | 494 |
| `PronType` | `Rcp` | UD | recíproco | 105 |
| `PronType` | `Tot` | UD | total/coletivo | 91 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 1870 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 149 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 38 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1477 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 354 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 2331 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 14 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 26 |
| `Voice` | `Pass` | UD | passivo | 85 |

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
| `PronType` | `Plur` | 1 |
| `Voice` | `CauPas` | 2 |
| `Voice` | `ICau` | 2 |
