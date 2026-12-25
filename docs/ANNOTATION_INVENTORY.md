# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 22007 |
| `VERB` | verbo | 19543 |
| `NOUN` | substantivo | 18936 |
| `ADV` | advérbio | 12312 |
| `ADP` | posposição | 9648 |
| `PRON` | pronome | 7134 |
| `PROPN` | nome próprio | 3819 |
| `DET` | determinante/artigo/demonstrativo | 3251 |
| `X` | outro / não classificado | 1837 |
| `AUX` | auxiliar | 697 |
| `PART` | partícula | 562 |
| `CCONJ` | conjunção coordenativa | 482 |
| `INTJ` | interjeição | 455 |
| `SCONJ` | conjunção subordinativa | 244 |
| `_` | **fora do UD — revisar** | 231 |
| `NUM` | numeral | 161 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (22007) |
| `n` | `NOUN` (18856), `VERB` (19), `ADV` (8), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (15113), `NOUN` (57), `ADV` (8) |
| `adv` | `ADV` (12256), `X` (1), `NOUN` (1), `VERB` (1), `PRON` (1) |
| `posp` | `ADP` (9640), `ADV` (4), `NOUN` (2) |
| `bi` | `PRON` (5957), `PROPN` (1) |
| `propn` | `PROPN` (3768) |
| `vt` | `VERB` (2600) |
| `dem` | `DET` (2475) |
| `x` | `X` (1826), `AUX` (9), `SCONJ` (2), `ADV` (1) |
| `vi` | `VERB` (1764), `X` (1) |
| `pron` | `PRON` (1163), `PROPN` (2) |
| `aux` | `AUX` (688) |
| `det` | `DET` (663) |
| `prcl` | `PART` (559) |
| `cconj` | `CCONJ` (480) |
| `intj` | `INTJ` (455) |
| `_` | `_` (231), `PROPN` (43), `VERB` (32), `NOUN` (19), `ADV` (6), `PART` (3), `PRON` (2), `ADP` (1), `X` (1) |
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
| `punct` | 21860 |
| `root` | 13630 |
| `nsubj` | 11767 |
| `advmod` | 11333 |
| `obl` | 8965 |
| `parataxis` | 5537 |
| `nmod` | 5306 |
| `case` | 5116 |
| `_` | 3305 |
| `ccomp` | 3242 |
| `det` | 2764 |
| `obj` | 2716 |
| `dep` | 1407 |
| `flat` | 1264 |
| `conj` | 918 |
| `aux` | 629 |
| `cc` | 467 |
| `discourse` | 386 |
| `xcomp` | 214 |
| `mark` | 127 |
| `appos` | 113 |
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
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 8 |
| `Aspect` | `Prog` | UD | progressivo | 521 |
| `Clusivity` | `Ex` | UD | exclusivo | 2770 |
| `Clusivity` | `In` | UD | inclusivo | 1127 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 779 |
| `Degree` | `Aug` | UD | aumentativo | 3 |
| `Degree` | `Dim` | UD | diminutivo | 588 |
| `Deixis` | `Dist` | UD | distal | 232 |
| `Deixis` | `Med` | UD | medial | 1626 |
| `Deixis` | `Prox` | UD | proximal | 544 |
| `Deixis` | `Remt` | UD | remoto (a confirmar) | 2 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 7 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 30 |
| `Mood` | `Imp` | UD | imperativo | 284 |
| `Mood` | `Ind` | UD | indicativo | 18867 |
| `Mood` | `Opt` | UD | optativo | 40 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 91 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1082 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 12 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1350 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 14032 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 434 |
| `Number` | `Sing` | UD | singular | 28275 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 18 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 65 |
| `Person` | `1` | UD | primeira pessoa | 10266 |
| `Person` | `2` | UD | segunda pessoa | 2556 |
| `Person` | `21` | CorBo | (sem descrição) | 8 |
| `Person` | `3` | UD | terceira pessoa | 25768 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 68 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 33 |
| `Polarity` | `Neg` | UD | negativo | 1539 |
| `PronType` | `Art` | UD | artigo | 777 |
| `PronType` | `Dem` | UD | demonstrativo | 95 |
| `PronType` | `Ind` | UD | indefinido | 79 |
| `PronType` | `Int` | UD | interrogativo | 231 |
| `PronType` | `Prs` | UD | pessoal | 493 |
| `PronType` | `Rcp` | UD | recíproco | 105 |
| `PronType` | `Tot` | UD | total/coletivo | 91 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 1864 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 149 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 38 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1473 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 351 |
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
| `PronType` | `Med` | 1 |
| `PronType` | `Plur` | 1 |
| `Voice` | `CauPas` | 2 |
| `Voice` | `ICau` | 2 |
