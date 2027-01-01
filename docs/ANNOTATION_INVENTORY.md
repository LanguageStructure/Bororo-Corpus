# Inventário de rótulos do CorBo

> Gerado automaticamente por `scripts/build_annotation_inventory.py` a partir de `CorBo/Corpus_Files/CorBo.conllu`. Não edite à mão; edite as descrições no script.

Descrições marcadas *(a confirmar)* são rascunhos que dependem de revisão linguística.

## UPOS

| UPOS | Descrição | Tokens |
|---|---|---:|
| `PUNCT` | pontuação | 30028 |
| `VERB` | verbo | 26198 |
| `NOUN` | substantivo | 25989 |
| `ADV` | advérbio | 16687 |
| `ADP` | posposição | 13536 |
| `PRON` | pronome | 9790 |
| `PROPN` | nome próprio | 5935 |
| `DET` | determinante/artigo/demonstrativo | 4358 |
| `X` | outro / não classificado | 3109 |
| `AUX` | auxiliar | 929 |
| `PART` | partícula | 617 |
| `CCONJ` | conjunção coordenativa | 585 |
| `INTJ` | interjeição | 556 |
| `SCONJ` | conjunção subordinativa | 270 |
| `NUM` | numeral | 196 |
| `_` | **fora do UD — revisar** | 71 |

## XPOS (rótulos do projeto) → UPOS

| XPOS | UPOS observados |
|---|---|
| `punct` | `PUNCT` (30028) |
| `n` | `NOUN` (25901), `VERB` (30), `ADV` (14), `PROPN` (5), `PRON` (3), `X` (2), `ADP` (2), `NUM` (1) |
| `v` | `VERB` (20311), `NOUN` (65), `ADV` (9) |
| `adv` | `ADV` (16618), `NOUN` (1), `VERB` (1), `PRON` (1), `SCONJ` (1) |
| `posp` | `ADP` (13528), `ADV` (3), `NOUN` (2) |
| `bi` | `PRON` (8032), `PROPN` (1) |
| `propn` | `PROPN` (5887) |
| `dem` | `DET` (3468), `PRON` (1) |
| `vt` | `VERB` (3437) |
| `x` | `X` (3098), `AUX` (9), `ADV` (3), `SCONJ` (3) |
| `vi` | `VERB` (2365), `X` (1) |
| `pron` | `PRON` (1742), `PROPN` (2) |
| `aux` | `AUX` (920) |
| `det` | `DET` (772) |
| `prcl` | `PART` (614) |
| `cconj` | `CCONJ` (583) |
| `intj` | `INTJ` (556) |
| `sconj` | `SCONJ` (266), `ADV` (2) |
| `num` | `NUM` (195) |
| `_` | `_` (71), `PROPN` (40), `VERB` (34), `NOUN` (19), `ADV` (7), `PART` (3), `PRON` (3), `X` (2), `ADP` (1) |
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
| `punct` | 29992 |
| `root` | 18354 |
| `nsubj` | 16381 |
| `advmod` | 15582 |
| `obl` | 12650 |
| `parataxis` | 7799 |
| `nmod` | 7703 |
| `case` | 7568 |
| `ccomp` | 4263 |
| `det` | 3834 |
| `obj` | 3657 |
| `_` | 3114 |
| `dep` | 2013 |
| `flat` | 1987 |
| `conj` | 1253 |
| `aux` | 862 |
| `cc` | 566 |
| `discourse` | 523 |
| `xcomp` | 227 |
| `mark` | 143 |
| `appos` | 112 |
| `advcl` | 72 |
| `iobj:agent` | 69 |
| `vocative` | 44 |
| `obl:agent` | 32 |
| `dislocated` | 30 |
| `iobj` | 12 |
| `acl` | 7 |
| `nummod` | 3 |
| `fixed` | 2 |

## FEATS

| Traço | Valor | Origem | Descrição | Tokens |
|---|---|---|---|---:|
| `Aspect` | `Inc` | CorBo | incoativo | 139 |
| `Aspect` | `IncProg` | CorBo | incoativo-progressivo (-godu- + -nu-) | 8 |
| `Aspect` | `Prog` | UD | progressivo | 677 |
| `Clusivity` | `Ex` | UD | exclusivo | 3011 |
| `Clusivity` | `In` | UD | inclusivo | 1485 |
| `Clusivity` | `Ind` | CorBo | (sem descrição) | 3 |
| `Definite` | `Ind` | UD | indefinido | 892 |
| `Degree` | `Aug` | UD | aumentativo | 5 |
| `Degree` | `Dim` | UD | diminutivo | 754 |
| `Deixis` | `Med` | UD | medial | 2493 |
| `Deixis` | `Nvis` | UD | não visível | 52 |
| `Deixis` | `Prox` | UD | proximal | 690 |
| `Deixis` | `Remt` | UD | distal | 288 |
| `Dub` | `Yes` | CorBo | (sem descrição) | 8 |
| `Emph` | `Yes` | UD | enfático (a confirmar) | 41 |
| `Gender` | `Fem` | UD | feminino (empréstimos?) | 8 |
| `Gender` | `Masc` | UD | masculino (empréstimos?) | 2 |
| `Int` | `Yes` | CorBo | interrogativo (a confirmar; considerar PronType=Int ou Mood=Int) | 39 |
| `Intens` | `Yes` | CorBo | partícula radu entre o pronome (bi) e o indicativo: u-radu-re | 4 |
| `Mood` | `Imp` | UD | imperativo | 375 |
| `Mood` | `Ind` | UD | indicativo | 26201 |
| `Mood` | `Opt` | UD | optativo | 65 |
| `Mood` | `Qop` | CorBo | (sem descrição) | 3 |
| `Mood` | `Quot` | UD | quotativo (a confirmar) | 129 |
| `Mood` | `Sub` | UD | subjuntivo/dependente (a confirmar) | 1346 |
| `Nomzr` | `Loc` | CorBo | nominalização locativa (a confirmar) | 15 |
| `Nomzr` | `Rel` | CorBo | nominalização relativa (a confirmar) | 1807 |
| `Nomzr` | `Sing` | CorBo | (sem descrição) | 4 |
| `Number` | `Col` | CorBo | coletivo (a confirmar; o UD usa `Coll`) | 3 |
| `Number` | `Plur` | UD | plural | 19007 |
| `Number` | `Sgtv` | CorBo | singulativo (formas em -du/-edu: baraedu, imedu, onaregedu) | 642 |
| `Number` | `Sing` | UD | singular | 38053 |
| `Number[psor]` | `Plur` | UD | possuidor plural | 22 |
| `Number[psor]` | `Sing` | UD | possuidor singular | 87 |
| `Person` | `1` | UD | primeira pessoa | 11913 |
| `Person` | `2` | UD | segunda pessoa | 3364 |
| `Person` | `21` | CorBo | (sem descrição) | 11 |
| `Person` | `3` | UD | terceira pessoa | 37347 |
| `Person[psor]` | `1` | UD | possuidor de 1ª pessoa | 90 |
| `Person[psor]` | `2` | UD | possuidor de 2ª pessoa | 1 |
| `Person[psor]` | `3` | UD | possuidor de 3ª pessoa | 52 |
| `Polarity` | `Neg` | UD | negativo | 1949 |
| `PronType` | `Art` | UD | artigo | 890 |
| `PronType` | `Dem` | UD | demonstrativo | 183 |
| `PronType` | `Ind` | UD | indefinido | 92 |
| `PronType` | `Int` | UD | interrogativo | 283 |
| `PronType` | `Prs` | UD | pessoal | 748 |
| `PronType` | `Rcp` | UD | recíproco | 146 |
| `PronType` | `Tot` | UD | total/coletivo | 141 |
| `Reflex` | `Yes` | UD | reflexivo / correferente com o sujeito (prefixo t-) (a confirmar) | 2808 |
| `Speech` | `Ind` | CorBo | discurso indireto (a confirmar) | 201 |
| `Speech` | `IndTrans` | CorBo | (a definir) | 7 |
| `Speech` | `Quo` | CorBo | discurso citado (a confirmar) | 41 |
| `Status` | `Irr` | CorBo | irrealis (a confirmar) | 1649 |
| `VerbForm` | `Ger` | UD | gerúndio/forma adverbial (a confirmar) | 403 |
| `Voice` | `CPass` | CorBo | (sem descrição) | 7 |
| `Voice` | `Cau` | UD | causativo | 3198 |
| `Voice` | `CauInc` | CorBo | causativo-incoativo, sufixo -go (ex.: epemegago, itaidugo) | 18 |
| `Voice` | `CauPass` | CorBo | causativo-passivo (a confirmar) | 28 |
| `Voice` | `Pass` | UD | passivo | 137 |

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
