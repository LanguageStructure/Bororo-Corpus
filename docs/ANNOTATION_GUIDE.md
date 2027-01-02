# Guia de anotação do CorBo (CoNLL-U)

> **Estado:** rascunho de trabalho (novembro de 2026). As decisões descritas aqui
> refletem o que já está no arquivo canônico. Os pontos marcados **[DECIDIR]**
> exigem uma decisão do responsável pela anotação antes de serem tratados como norma.

Arquivo canônico: `CorBo/Corpus_Files/CorBo.conllu`.
Responsável pela anotação manual e pelas correções do CoNLL-U: **Fabrício Ferraz Gerardi** (FFG). Toda anotação sem marca de automática (§6) é dele.
Inventário completo (gerado automaticamente, com contagens): [`ANNOTATION_INVENTORY.md`](ANNOTATION_INVENTORY.md).
Convenção de segmentação morfológica: [`MORPHOLOGY_ANNOTATION.md`](MORPHOLOGY_ANNOTATION.md).
Convenções ortográficas e de normalização: [`ORTOGRAFIA.md`](ORTOGRAFIA.md).
Princípios editoriais das fontes: [`../CorBo_vNext/schema/EDITORIAL_GUIDELINES.md`](../CorBo_vNext/schema/EDITORIAL_GUIDELINES.md).

---

## 1. Princípios

1. **A forma documental é intocável.** `FORM` reproduz a grafia da fonte. Normalização, correção e análise ficam em outras colunas ou camadas.
2. **Anotação manual e automática são distinguíveis no próprio arquivo** (ver §6). Nenhum campo automático é apresentado como revisado.
3. **Ausência não é análise.** `_` significa "não anotado nesta camada", não "vazio" nem "simples".
4. **Arquitetura UD quando aplicável.** UPOS e DEPREL seguem o inventário universal; traços específicos do Bororo são documentados aqui e no inventário.

## 2. Estrutura de uma sentença

```
# sent_id = boe_ero_01_01
# text = Oinore Boe egore tore kugure ji , Boe erore tore kugure ji .
# text_por = É desse jeito que os bororo falam com seus filhinhos, …
# text_eng = …
1	Oinore	oino	ADV	adv	_	3	advmod	_	Morph=oino=re
…
```

| Comentário | Obrigatório | Conteúdo |
|---|---|---|
| `sent_id` | sim | identificador único e estável (ver §7) |
| `text` | sim | texto da sentença; deve coincidir com a concatenação das formas, salvo espaços |
| `text_por`, `text_eng` | não | traduções livres |
| `source_conllu` | não | arquivo CoNLL-U de origem antes da unificação |
| `text_source` | não | texto da fonte antes de uma correção decidida pelo autor (ex.: *roino* → *ro oino*, 22/11/2026) |
| `source_unit`, `section` | não | unidade e seção na fonte documental (Boe Ero) |
| `auto_annotation`, `auto_fields`, `auto_tokens`, `auto_note` | quando houver campos automáticos | ver §6 |
| `model_projection` | não | sentença gold de onde a análise foi projetada e similaridade |
| `source_line` | não | número de linha/verso da fonte, retirado do `# text` (22/11/2026) |
| `text_note` | não | observação sobre o `# text` (ex.: reconstruído a partir das formas) |
| `sent_id_original` | não | identificador anterior, quando a sentença foi dividida (`X#2`, `X#3`…) |

**Regras estruturais** (verificadas por `scripts/validate_conllu.py`):

- `FORM` reproduz exatamente a grafia do `# text`, inclusive maiúsculas/minúsculas (decidido em 22/11/2026: a fonte prevalece);
- uma linha em branco separa sentenças — **nunca** dentro de uma sentença; um bloco sem `# sent_id` é tratado como fragmento e é erro;
- IDs de token `1..n`, sem lacunas nem repetições;
- `HEAD` inteiro que aponta para um token existente ou `0`; exatamente uma raiz (`HEAD=0` ⇔ `DEPREL=root`); sem ciclos;
- sintaxe parcial é permitida no arquivo de trabalho, mas a sentença não entra na camada gold.

## 3. UPOS e XPOS

`UPOS` usa somente as 17 etiquetas universais. `XPOS` guarda a etiqueta do projeto. Correspondência em uso:

| XPOS (projeto) | UPOS | Observação |
|---|---|---|
| `n` | NOUN | |
| `propn` | PROPN | A forma decide (22/11/2026): `Boe` → PROPN, lema `Boe`, `Number=Plur`; `boe` → NOUN (XPOS `n`), lema `boe`, `Number=Sing`. Substitui a regra por acepção de 21/11/2026 |
| `v`, `vt`, `vi` | VERB | `vt`/`vi` marcam transitividade |
| `aux` | AUX | |
| `adv`, `advm` | ADV | |
| `posp` | ADP | posposições |
| `bi` | PRON | formas pronominais livres (série *bi*) |
| `pron` | PRON | |
| `dem`, `det`, `art` | DET | |
| `prcl` | PART | partículas |
| `cconj` | CCONJ | `conj` foi unificado em `cconj` em 21/11/2026 |
| `sconj` | SCONJ | |
| `num` | NUM | |
| `intj` | INTJ | |
| `x`, `onom` | X | `onom` = onomatopeia |
| `punct` | PUNCT | |

`dukeje` tem duas funções (decidido em 21/11/2026): **SCONJ** com `DEPREL=mark` quando introduz oração subordinada; **ADV** com `DEPREL=advmod` nos demais casos. 317 tokens já seguem a regra; 67 combinações incoerentes (64 automáticas), como SCONJ+obl ou ADV+parataxis, estão listadas em `CorBo/validation/dukeje_review.tsv` para revisão.

## 4. DEPREL

Relações universais; os únicos subtipos são `iobj:agent` e `obl:agent`, usados nas causativas (ver abaixo). Usos específicos do projeto:

- **posposições**: a posposição é `case` dependente do seu complemento nominal (`kugure ← ji`);
- **causativas** (decidido em 23/11/2026): os índices pessoais são clíticos e `=do` é o marcador causativo; a construção é monoclausal e tem um só `nsubj` por verbo. O causador mais alto é `nsubj`: a forma sem `=do` (ex.: *ure*, u=re) ou, se todos os sujeitos têm `=do`, o primeiro. O causado `PRON=do` mais próximo do verbo é `iobj:agent` (ou `obl:agent`, se o verbo já tiver `iobj`); causados mais altos na cadeia são `obl:agent`. O token não é dividido: o pronome mantém `Voice=Cau` e recebe `Morph=<pessoa>=do`. Ex.: *ure edo imaragodudo* 'ele fez eles me fazerem trabalhar' → *ure* `nsubj`, *edo* `iobj:agent` (`Morph=e=do`), *imaragodudo* `root`. Aplicado por `scripts/apply_causative_subjects.py`; `PRON=do` que é o único sujeito do verbo ficou para revisão em `CorBo/validation/causative_subjects_review.tsv`; **revisão de 25/11/2026 (FFG): `-do` é sufixo do índice pessoal, não clítico**; o `Morph` desses pronomes passa a `<pessoa>-do` (ex.: *edo* `Morph=e-do`), sem alterar FORM, LEMMA, FEATS ou relações (48 tokens, 47 frases, 4 gold; `scripts/apply_causative_suffix_do.py`, registro em `CorBo/validation/causative_do_suffix_20261125.tsv`). O `=do` do imperativo (ex.: *akaiwodo* `a=aiwo=do`) não muda;
- **discurso citado** (decidido em 21/11/2026): os complementos oracionais de `ako` ('dizer') são `ccomp`; quando a oração citada tem seu próprio verbo principal, como frase independente, a relação é `parataxis`. A regra exige leitura caso a caso e não foi aplicada automaticamente (hoje: 2.128 `ccomp` e 448 `parataxis` dependentes de `ako`);
- **`dep`** (823 tokens) deve ser tratado como pendência, não como análise final.

## 5. FEATS

Traços universais conforme o UD; os específicos do Bororo estão marcados como *CorBo* no inventário. Ordem alfabética das chaves (exigência UD). Rascunho das definições:

| Traço | Valores | Notas |
|---|---|---|
| `Person`, `Number` | 1/2/3; Sing/Plur | concordância e índices pessoais |
| `Clusivity` | In/Ex | 1ª pessoa do plural inclusiva/exclusiva |
| `Number=Sgtv` | — | singulativo (formas em *-du/-edu*: *baraedu*, *imedu*, *onaregedu*) |
| `Number=Col` | — | 3 tokens; o UD usa `Coll` — **[DECIDIR]** (pendente com os valores raros) |
| `Mood` | Ind, Sub, Imp, Quot, Opt | **[DECIDIR]** `Qop`, `Qot`, `Imd`, `In` (1–3 tokens cada) — em resolução pelo anotador |
| `Status=Irr` | — | irrealis (*CorBo*) |
| `Nomzr` | Rel, Loc | nominalizador (*CorBo*) |
| `Intens` | Yes | pronome (bi) com a partícula *radu* antes do indicativo: *u-radu-re* (*CorBo*) |
| `Reflex=Yes` | — | prefixo correferente *t-* |
| `Deixis` | Prox, Med, Remt, Nvis | *awu* Prox, *nowu* Med, *cewu* Remt (distal), *jewu* Nvis (não visível); não usar `Dist` |
| `Voice` | Cau, Pass, CauPass, CauInc | `CauInc` = causativo-incoativo, sufixo *-go* (`CauI` e `IncCau` unificados em 21/11/2026); **[DECIDIR]** `CPass` (3 tokens) |
| `Aspect` | Prog, Inc, IncProg | `IncProg` = incoativo-progressivo (*-godu-* + *-nu-*, ex.: *paburedugodunure*); `IProg` corrigido para `IncProg` em 21/11/2026 |
| `Speech` | Ind, Quo, IndTrans | `Speech=Quo` licencia a evidência de *-iagu* (ver MORPHOLOGY_ANNOTATION.md) |
| `Person[psor]`, `Number[psor]` | — | traços do possuidor (camada `[psor]`, formato UD) |

## 6. Anotação automática

| Marca | Nível | Significado |
|---|---|---|
| `# auto_annotation = pendente de revisão manual` | sentença | há campos automáticos não revisados |
| `# auto_fields = lemma,upos,…` | sentença | quais colunas foram preenchidas |
| `Auto=lemma+upos+…` | token (MISC) | colunas preenchidas automaticamente neste token |
| `AutoLowConf=Yes` | token (MISC) | previsão de baixa confiança |
| `PosMorphAnnot=AI:…` | token (MISC) | anotação morfológica sugerida por IA |

Ao revisar um token, **remova** a marca correspondente. Uma sentença só entra na camada **gold** quando não restar nenhuma dessas marcas, a sintaxe estiver completa e o validador não acusar erro.

## 7. MISC

| Chave | Uso |
|---|---|
| `Morph=` | segmentação explícita (`-` afixo, `=` clítico; `0` = morfema zero). Grafia usada no arquivo (15.587 tokens); o build aceita `MORPH=` e `Morph=` e alimenta a busca por morfema do site |
| `Gloss=` | glosa (o campo foi criado para glosas soltas que estavam sem chave) |
| `Auto=`, `AutoLowConf=`, `PosMorphAnnot=` | ver §6 |

## 8. Identificadores

`sent_id` precisa ser único e estável entre versões. Os grupos atuais (`boe_ero_…`, `dic_…`, `Jussila-…`, numéricos `NNN-N`) estão listados com contagens em `CorBo/validation/sent_id_groups.tsv`, com colunas a preencher (coleção, fonte, gênero) para que a proveniência seja registrada sem ser inferida do conteúdo.

## 9. Fluxo de trabalho

```bash
python3 scripts/validate_conllu.py CorBo/Corpus_Files/CorBo.conllu \
    --report CorBo/validation/issues.tsv --summary CorBo/validation/summary.json
python3 scripts/fix_conllu_safe.py CorBo/Corpus_Files/CorBo.conllu --log CorBo/validation/safe_fixes.tsv          # simulação
python3 scripts/fix_conllu_safe.py CorBo/Corpus_Files/CorBo.conllu --log CorBo/validation/safe_fixes.tsv --apply  # grava
python3 scripts/build_annotation_inventory.py
python3 scripts/split_gold_silver.py
cp CorBo/validation/summary.json CorBo/validation/baseline.json   # depois de corrigir erros
```

## Formas com *oino* (decisão de 22/11/2026)

As formas separadas são as corretas: *iro oino*, *cero oino*, *ako oino*, e não *iroino*, *ceroino*, *akoino*.
*oino* é um token próprio (ADV, `advmod`), mesmo quando a fonte escreve as duas palavras juntas com
elisão do *o*. Nesse caso o `# text` recebe o espaço, e a grafia da fonte fica em `# text_source`.

## Formas decididas em 22/11/2026

- *barogwa to* e *barogwa tore* são sempre duas palavras: *barogwa* (NOUN) + *to*/*tore* (ADP, `case`).
  A grafia fundida da fonte (*Barogwato*) fica em `# text_source`.
- *Baadojeba* (nome próprio) é a forma correta; *Badojeba* no texto foi corrigido.
- *tagaregodure* é a forma correta (não *tagaaregodure*).
- *imedage* é o plural de *metuia* (`Number=Plur`).
- Os rótulos de dicionário *ref)* e *refl.)* no início do `# text` eram erro de extração e foram removidos.

## Formas decididas em 23/11/2026

- *bito* 'matar' é verbo transitivo; o *-to* não é causativo. Todo o paradigma (*bito*, *iwido*, *awido*, *ewido*, *cewido*…) tem `LEMMA=bito`, sem `Voice=Cau` (131 tokens corrigidos por `scripts/apply_bito_lemma.py`). As formas de *bi* (*bire*, *ewire*, *bikare*…) não são afetadas. Formas derivadas (*bitodure*, *ewidodu*, *bitoduredu* com `Voice=CauPass`) aguardam revisão em `CorBo/validation/bito_lemma_review.tsv`.

## Evangelho de Marcos (*Bakaru Maiwu*), integrado em 28/11/2026

- Fonte: `CorBo_vNext/annotations/marcos-ochoa/MarcosEv_anotado.conllu` (749 sentenças, 15.641 tokens), com revisão geral
  de FFG. IDs `NT-OCH-Mc-<capítulo>.<versículo>`; títulos de perícope como `…-tit`, com `# note = título de perícope`.
- **Camada:** silver até a revisão fina, sentença a sentença (decisão de FFG, 28/11/2026). Toda sentença leva
  `# auto_annotation = revisão geral de FFG (nov. 2026); pendente de revisão fina`, que a mantém fora do gold.
  Ao revisar uma sentença por completo, retire essa linha.
- Integração por `scripts/integrate_marcos_ochoa.py`, que aplica ao Marcos as regras já decididas, sem `Auto=`:
  correções seguras (`fix_conllu_safe.py`, agora também `Polarity=neg` → `Neg`), decisões de 21/11 (XPOS `cconj`,
  `Voice=CauInc`), *Boe*/*boe* pela forma (22/11), causativas e *bito* (23/11); e `Morph=` copiado do CoNLL-U existente
  quando o mesmo (forma, lema, UPOS) tem uma só análise manual (ex.: posposições `0-ji`, *egore* `e=ako=re`).
  Registros: `CorBo/validation/marcos_ochoa_*_20261128.tsv`.
- UPOS decididas por FFG em 28/11/2026 (`scripts/apply_upos_decisions.py`, registro
  `CorBo/validation/marcos_ochoa_upos_revisao_20261128_aplicado.tsv`): *mil* = NUM (numeral do português),
  *kr* = INTJ (onomatopeia), *sabactani* = X com `Foreign=Yes` (aramaico).
- Mc 15:34 corrigida por FFG em 28/11/2026 (`CorBo_vNext/annotations/correcoes/NT-OCH-Mc-15.34_20261128.conllu`,
  aplicada por `scripts/apply_sentence_corrections.py`): árvore nova, travessões retirados do `# text` (o anterior
  fica em `# text_source`). Segunda versão (mesmo dia): raiz *toiogwari*; *sabactani* volta a X com `Foreign=Yes`,
  `flat` de *toiogwari*.
- Mc 15:47 corrigida por FFG em 28/11/2026: raiz *enoebatodure*; *Maria Madalena* `nsubj`, coordenada com *José uce
  Maria*; *tuguwo* `xcomp`. As correções de sentença inteira mantêm o `Morph=` dos tokens com a mesma forma.
- Mc 16:1 corrigida por FFG em 28/11/2026 (terceira versão): raiz *akirodo*; *akedure* `advcl` com *dukeje* SCONJ
  `mark`; *Maria Madalena* `nsubj`, com *Tiago uce* `nmod` e *Salome* `conj`; *roreboeji* separado em *roreboe* + *ji* (posposição, `Morph=0-ji`), também no `# text`; *Salome* (a fonte
  tinha *Salom*). O texto da fonte fica em `# text_source`.
- Mc 15:32 dividida por FFG em 28/11/2026: `NT-OCH-Mc-15.32` fica com a primeira frase e `NT-OCH-Mc-15.32.2` é a
  segunda (*Nowu padure i keje apowuge emago pegare ji jamedu.*), com `# text_por` próprio. Na correção, as raízes
  vieram com HEAD `_`; passaram a HEAD 0 / `root` (*eimejera* e *emago*). Para dividir uma sentença, o bloco novo leva
  `# after = <sent_id>` no arquivo de correção; o `sent_id` original fica com a primeira parte.
- Pendente: casos de causativas e *bito* para revisão nos arquivos `…_review_20261128.tsv`.

## Morph= copiado entre tokens da mesma leitura (04/12/2026)

`scripts/harmonize_morph.py`: um token sem `Morph=` recebe a análise manual única que o corpus já dá ao mesmo
(forma, lema, UPOS); formas com mais de uma análise manual ficam de fora, e *inagu* (`ai=aku`, em dúvida) não é
copiado. Aplicado a 285 tokens em 257 sentenças (102 gold; lista no registro
`CorBo/validation/morph_harmonizacao_20261204.tsv`, coluna `camada`). Regra mecânica, sem `Auto=`.

## Grafia de *oino* (decisão de FFG, 04/12/2026)

- *aino* → *oino*; *inagoino* → *inago oino*, com *inago* = `i=ako`.
- `scripts/apply_grafia_oino.py`: no CoNLL-U, `# text` corrigido (anterior em `# text_source`) e tokens *aino* → *oino*
  (lema *oino*); os 24 tokens *inagoino* foram divididos em *inago* + *oino* por `scripts/apply_text_token_decisions.py`
  (regra de 22/11 para formas fundidas com *oino*). No corpus documental: texto-fonte adaptado do *Pao Kurirewu Bataru
  Kurirewu* e coluna `reviewed` das coleções em TSV. Registro: `CorBo/validation/grafia_oino_20261204.tsv`.
- Ainda não corrigidos (alterações locais de FFG sem commit nesses arquivos): `coqueiro_parallel.tsv` (26) e os JSON de
  1 Samuel, Deuteronômio e Jonas (2 cada).

## Traços de *ema* (decisão de FFG, 09/12/2026)

*ema* é o pronome pessoal independente da 3.ª pessoa do singular. `scripts/apply_ema_feats.py`: todo token de forma
*ema* (sem sufixos), lema *ema* e UPOS PRON recebe `FEATS = Number=Sing|Person=3|PronType=Prs`. Aplicado a 126
tokens (125 tinham `Person=1`; 1 tinha `Mood=Ind`); 8 tokens gold em 5 sentenças (17-2, 366-6, 367-5, 88-5, 90-8).
As formas derivadas (*emare*, *emage*, *emagere*, *emarogu*, *emageie*, *emawuge*, *emarema*) não foram tocadas.
Registro: `CorBo/validation/ema_feats_applied_20261209.tsv`. Regra mecânica, sem `Auto=`.
- Em aberto: relação de *rugadu* (advérbio de modo) quando depende de *ema* (no gold, 35 `advmod`, 8 `flat`, 2 `fixed`);
  `Mood=In` em *emare* na 873-9.

## Revisão manual de FFG mesclada (13/12/2026)

FFG revisou à mão uma cópia do `CorBo.conllu` de 21/11/2026 (commit 40e9b97). Para não desfazer o que entrou depois
(correções por regra, decisões aplicadas por script, Evangelho de Marcos), `scripts/merge_conllu_ffg.py` faz uma
mesclagem em três vias (base = 40e9b97; FFG; versão atual), por sentença e, dentro dela, por token e por célula:

- sentença que FFG não mexeu: fica a atual (7.992); só FFG mexeu ou as duas iguais: vale FFG (1.897);
- as duas mexeram: mescla célula a célula (2.029). FEATS traço a traço e MISC chave a chave; HEAD e DEPREL juntos.
  Trecho retokenizado só por um lado vem desse lado; retokenizado pelos dois de modo diferente vem de FFG;
- conflito (as três versões diferentes): vale FFG, salvo quando o token da cópia de FFG ainda traz `Auto=`/`AutoLowConf=`
  (mudança automática da cópia, não revisão): aí vale a versão atual. Exceções por decisão já tomada: `Morph=<pessoa>=do`
  da cópia cede a `<pessoa>-do` (25/11); *inago ino* / *ako ino* cedem a *inago oino* / *ako oino* (04/12); traço vazio
  da base (`Person=`) preenchido por FFG fica;
- sentenças só da versão atual (Marcos e fragmentos #2) ficam, salvo as que FFG renomeou (53, p. ex. *31-3#2* → *31-3-2*,
  *AdugoBiri-2.10#n* → *AdugoBiri-2.10-n*) ou reintegrou na sentença de origem (3); FFG apagou 6 (207-7, 209-6, 211-8 e
  3 fragmentos sem `sent_id`); 7 sentenças novas de FFG. A segunda *210-1* da cópia (divisão de FFG) virou *210-1-2*.
- Depois da mescla: `scripts/fix_conllu_safe.py` (17 normalizações de FEATS/MISC) e `scripts/apply_ema_feats.py`
  (3 tokens silver com *ema* `Person=1` vindos da cópia).

Registros em `CorBo/validation/`: `merge_revisao_ffg_20261213.tsv` (ação por sentença), `..._conflitos.tsv` (132 células
ou trechos em conflito, com coluna `decisao`), `..._gold_alteradas.tsv` (886 sentenças gold da versão anterior que
mudaram: 802 por revisão de FFG, 47 mescladas, 30 renomeadas, 7 removidas), `safe_fixes_merge_ffg_20261213.tsv`,
`ema_feats_merge_ffg_20261213.tsv`. Mudanças por regra sem `Auto=`.
- Erros de validação: 706 → 657. A linha de base foi atualizada; sobem só `upos_missing` (298 → 388: tokens novos da
  divisão de palavras por FFG, ainda sem anotação) e `root_mismatch` (140 → 141: *84-1#2*, raiz com DEPREL `det`, e
  *209-1*, *akore* com DEPREL `root` e HEAD 11, as duas como estão na cópia de FFG).


## Prefixo *du-* (decisão de FFG, 15/12/2026)

O *du* de *dukeje*, *dukodire* e *dukejere* é afixo, não clítico: no `Morph=` a fronteira é `-` (`du-keje=re`,
`du-kodi=re`, `du-keje`). `scripts/apply_du_prefix.py` troca `du=` por `du-` no `Morph=`: 153 tokens de *dukejere*
(`du=keje=re` → `du-keje=re`) em 153 sentenças, 10 gold (206-4, 208-2, 41-1, 5-1, 58-1, 58-3, 581-5, 6-1, 63-1, 64-1).
O mesmo script corrige um `Morph=0-kae_` (sublinhado a mais) para `0-kae`. Registro:
`CorBo/validation/morph_du_prefixo_20261215.tsv`. Regra mecânica, sem `Auto=`. Erros de validação: 657, como antes.

## Sufixo *-modu* (decisão de FFG, 15/12/2026)

*-modu* não é clítico: no `Morph=` a fronteira antes dele é `-` (`kodu-modu=re`, `rekodu-modu=re`, `pemega-modu=re`).
`scripts/apply_modu_suffix.py` troca `=modu` por `-modu` no `Morph=`: 18 tokens em 16 sentenças, 4 gold (364-2, 364-3,
63-1, 65-2). Registro: `CorBo/validation/morph_modu_sufixo_20261215.tsv`. Regra mecânica, sem `Auto=`. Erros de
validação: 657, como antes.

## Sufixo *-godu* (decisão de FFG, 15/12/2026)

*-godu* não é clítico: `0=are=godu=re` → `0=are-godu=re`, `ce=are=godu=re` → `ce=are-godu=re` (cf. *aregodumode*
`0=are-godu-modu=re`). `scripts/apply_godu_suffix.py`: 335 tokens em 324 sentenças, 46 gold (lista no registro
`CorBo/validation/morph_godu_sufixo_20261215.tsv`, coluna `gold`). Regra mecânica, sem `Auto=`. Erros de validação: 657.

## Grafias corrigidas nos textos (decisão de FFG, 15/12/2026)

*nou* → *nowu*, *eimijera* → *eimejera*, *eimijerage* → *eimejerage*, *pemegareu* → *pemegarewu*, *kurireu* →
*kurirewu*, *akoino* → *ako oino*, também em nomes e títulos (*Aroe Pemegarewu*, *Pao Kurirewu*, *Aroia Kurirewu*).
`scripts/apply_grafia_variantes.py` corrige o texto-fonte adaptado do *Pao Kurirewu Bataru Kurirewu* (3.699; TSV gerados
de novo por `import_pao_kurirewu_bataru.py`), a coluna `reviewed` das coleções em TSV (1.405, quase todas no *Bakaru
Maiwu*), a coluna `bororo` do Coqueiro (18) e o campo `text` dos JSON bíblicos (5; `source_text_original` fica). Na
*Enciclopédia Bororo II*, `build_enciclopedia_ii.py` passa a dar *-wu* a *Kurireu* também em nomes próprios
(`WU_IN_NAMES`; exceção à regra de 26/11/2026). Registro: `grafia_variantes_20261215.tsv`. Ficaram de fora os
testemunhos e colações da *História Mítica* (fontes de arquivo) e a etnobotânica. O CoNLL-U não tem essas grafias. As
grafias antigas ficam no tokenizador como variantes (`CorBo/validation/tokenizer_variantes_graficas.tsv`).

## *boeji*, *ewiagai*, *pagimijera* (decisão de FFG, 15/12/2026)

*boeji* → *boe ji* e *ewiagai* → *ewiaga ji* (duas palavras), *pagimijera* → *pagimejera*. Entraram na planilha de
variantes (`tokenizer_variantes_graficas.tsv`), que `scripts/apply_grafia_variantes.py` passou a ler: 1.026 trocas nos
textos (*Pao Kurirewu*, *Bakaru Maiwu*, JSON bíblicos e outros TSV); na *Enciclopédia II*, `boe-ji` > `boe ji` na
normalização (`SPLIT` de `build_enciclopedia_ii.py`). No CoNLL-U, `scripts/apply_boeji_split.py` divide os 16 tokens
*boeji* (15 sentenças, nenhuma gold) em *boe* (NOUN, herda HEAD e DEPREL; `case` vira `nmod`) + *ji* (ADP, `case`,
`Morph=0-ji`), como a maioria das sequências *boe ji* do corpus, e põe o espaço no `# text`. Conferir as três que
estavam como ADP: dic_1196, NT-OCH-Mc-2.23, NT-OCH-Mc-8.15. Registro: `CorBo/validation/boeji_divisao_20261215.tsv`.
Erros de validação: 657.

## *boebo* → *boe bo* (decisão de FFG, 15/12/2026)

"Não existe um sufixo *-bo*": *boebo* é *boe bo* ('penas'), duas palavras. Corrigido nos textos pela planilha de variantes
(`apply_grafia_variantes.py`, 106 trocas). No CoNLL-U, `scripts/apply_boebo_split.py` divide os 6 tokens *boebo* em *boe*
(NOUN, `nmod` de *bo*) + *bo* (NOUN, herda HEAD, DEPREL e dependentes), como a sequência *boe bo* já anotada; 4 estavam
como PROPN (835-1, 838-5, 927-2, 970-17), nenhum gold. Registro: `CorBo/validation/boebo_divisao_20261215.tsv`.

## Base *aidu* e *pegarewu* (decisões de FFG, 15/12/2026)

*itaidure* `i=aidu=re` e *etaidure* `e=aidu=re` (o *t* é da superfície; antes *etaidure* estava `e=taidu=re`).
*pegareu* → *pegarewu* e *pegareuge* → *pegarewuge* nos textos (planilha de variantes).

## Grafias corrigidas em palavras derivadas (decisão de FFG, 15/12/2026)

As grafias corrigidas valem também no início de palavras derivadas: *pemegareu-*, *kurireu-*, *pegareu-* → *…rewu-*;
*eimijera-* → *eimejera-*; *pagimijera-* → *pagimejera-* (linhas de tipo `início` em `tokenizer_variantes_graficas.tsv`).
`apply_grafia_variantes.py` corrigiu 913 ocorrências nos textos e 3 tokens no CoNLL-U (FORM, LEMMA e `# text`, com o texto
anterior em `# text_source`).

## Nonato (2008): frases elicitadas e narrativas em CoNLL-U silver (17/12/2026)

Fonte: Nonato, *Ainore Boe egore* (dissertação de mestrado, IEL-UNICAMP, 2008), Apêndice 2 (frases elicitadas) e
Apêndice 3 (narrativas). `scripts/build_nonato_2008.py` lê o texto Toolbox extraído do PDF
(`CorBo_vNext/texts/nonato-2008/fonte/`) e `scripts/annotate_nonato_2008.py` gera
`CorBo_vNext/annotations/nonato-2008/nonato2008.conllu`: 1.458 sentenças (1.303 do Apêndice 2, 155 do Apêndice 3),
5.476 tokens, 0 erros de validação. Integrado ao `CorBo.conllu` em 17/12/2026 (seção seguinte).

- FORM = texto de Nonato sem os sinais de análise (`_`, hífens; `*` de palavra não analisada no Apêndice 3); a linha
  original fica em `# text_source` quando difere. Grafia de Nonato mantida (*aino*, *bagai*, *adugoji*, ü/ö de 2007).
- Itens com julgamento `*`, `?`, `??` (137) ficam fora: `CorBo/validation/nonato2008_fora.tsv`.
- Anotação: UDPipe 1 treinado no CorBo (gold + silver com árvore completa; `scripts/train_udpipe_corbo.py`; heldout gold:
  UAS 86,0%, LAS 80,7%), com a forma de consulta *aino* > *oino*, *bagai* > *bogai*, ü > u, ö > o (`LookupForm=` no
  MISC; o FORM não muda). Formas com uma só análise no gold (≥ 2 ocorrências) recebem essa análise (990 tokens);
  `Morph=` vem da análise manual única do mesmo (forma, lema, UPOS) no `CorBo.conllu` (695 tokens), como na integração
  do Marcos. Tokens fora do vocabulário do CorBo: `AutoLowConf=Yes` (1.116).
- Todos os tokens têm `Auto=` e todas as sentenças `# auto_annotation`: entram como silver. As linhas `\mb \gp \ps` de
  Nonato ficam em `# mb_nonato`, `# gp_nonato`, `# ps_nonato`; as notas `\nt` em `# note`; o Apêndice 3 tem
  `# source_unit` com o ID da unidade no corpus paralelo.
- Para FFG decidir antes da integração: `CorBo/validation/nonato2008_grafia_propostas.tsv` (75 formas, 180 ocorrências:
  *bagai* > *bogai*, *aino* > *oino*, posposição separada como em *boeji* > *boe ji*, ü/ö de 2007). As propostas de
  posposição são mecânicas e incluem falsos casos (ex. *mototo* em *tugu mototo* 'enterrar').

## Nonato (2008) integrado ao CorBo.conllu (17/12/2026)

Decisão de FFG: as frases entram já, como silver, e a revisão manual continua no `CorBo.conllu`.
`scripts/integrate_nonato_2008.py` toma o arquivo com as primeiras correções de FFG
(`CorBo_vNext/annotations/nonato-2008/nonato2008_anotado.conllu`, saído do editor sem metadados e sem `Auto=`) e
acrescenta as 1.458 sentenças (5.478 tokens) ao fim do `CorBo.conllu`:

- colunas 1–9 de FFG; metadados de volta do arquivo automático (`# source`, `# text_source`, `# source_unit`,
  `# mb/gp/ps_nonato`, `# note`); toda sentença com `# auto_annotation`, então todas vão para o silver;
- `Auto=` só nos campos que FFG não mudou (12 tokens editados; 2 sentenças retokenizadas, com 3 tokens novos sem
  `Auto=`: *tawogu .* e *ikuri ji*, antes *ikuriji*);
- **XPOS `vt` → `vc`** quando FEATS = `Number=Sing|Person=1|Voice=Cau` (decisão de FFG, só nestas frases): 9 tokens
  (*itudo* ×6, *itudo* < *itüdö*, *itamudo*, *ekinogido*); o resto do corpus (76 tokens, 45 no gold, ex. *imaragodudo*)
  não foi tocado;
- **ü → u, ö → o** (e *û* → *u*) em FORM, LEMMA e `# text` (decisão de FFG): 57 tokens das sessões de 2007, com o
  texto anterior em `# text_source`; as linhas `# mb_nonato` ficam como na fonte. A mesma regra vale na normalização de
  `build_nonato_2008.py`;
- traço colado sem `|` separado (*Person=1PronType=Prs*, 1 token); `Morph=` pela análise manual única do mesmo
  (forma, lema, UPOS) no CoNLL-U (708 tokens).

Gold inalterado (1.915 sentenças); silver +1.458. Erros de validação: 657 (sem mudança). Registro:
`CorBo/validation/nonato2008_integracao_20261217.tsv`. As outras propostas de grafia (*aino*, *bagai*, posposição
colada) continuam em `nonato2008_grafia_propostas.tsv`, à espera de decisão.

## Nonato (2008): segunda rodada de revisão de FFG (19/12/2026)

FFG continua a revisão das frases de Nonato no editor, sobre `nonato2008_anotado.conllu`. Como o `CorBo.conllu`
recebeu regras depois da integração e guarda `Auto=`, `Morph=` e os metadados de Nonato, a versão nova entra por
mescla em três vias (`scripts/merge_nonato_2008_ffg.py`): a base é a versão anterior de FFG (no repositório); vale o
que FFG mudou e, no resto, o estado atual do `CorBo.conllu`. Os campos que FFG mudou saem do `Auto=` do token
(contam como manuais); tokens novos da retokenização ficam sem `Auto=`. Depois da mescla, a versão nova de FFG passa a
ser a base da rodada seguinte.

- 51 sentenças alteradas: retokenização (*rogu* ligado: *ewadarurogu*, *kururogu*; *ji* separado: *boe ji*;
  *kare* ligado: *inogwakiarikare*), *aino* > *oino*, pontuação final, `# text` e 13 lemas, 37 DEPREL, 63 HEAD.
  Registro: `CorBo/validation/nonato2008_revisao_ffg_20261219.tsv`.
- `scripts/fix_nonato_2008_20261219.py` corrige cinco frases em que o arquivo de FFG tinha `# text` e tokens
  divergentes ou árvore incompleta (só no `CorBo.conllu`; a base fica como FFG a exportou):
  ZePesq.22 *iraroguji* > *irarogu*, ZePesq.28 *imuga* > *imugarogu*, ZePesq.38 UPOS `NUN` > `NOUN` e ponto final no
  `# text` (confirmados por FFG); ZeAnta.34 *ko* sem HEAD > raiz e ZePesq.26 *kiarire* `root` > `parataxis`
  (suposições, a conferir por FFG). Registro: `CorBo/validation/nonato2008_correcoes_20261219.tsv`.
- As sentenças continuam silver (`# auto_annotation`). Erros de validação: 657, sem mudança.

## Ciclos e raízes mal rotuladas (19/12/2026)

Decisões de FFG sobre dois tipos de erro de validação, aplicadas por `scripts/fix_cycles_and_roots_20261219.py`
(registro em `CorBo/validation/ciclos_raizes_20261219.tsv`):

- **Token que depende de si mesmo** (HEAD = o próprio ID): passa a depender da raiz da frase, com o DEPREL que já
  tinha. Ex.: em *Akado awu Boe ero ji .*, *ero* (obl) passa a depender de *Akado*. 57 frases. Os ciclos mais
  longos (7 frases: 373-6, 710-5, 986-4, dic_0491, dic_0581, dic_0686, dic_1319; a dic_0491 foi resolvida depois por FFG) ficam para revisão manual.
- **Raiz com outro rótulo** (um só token com HEAD=0, rotulado advmod, nsubj, punct…, e nenhum root): o verbo
  principal vira root (o primeiro VERB sem outro VERB entre ele e a raiz antiga), e a raiz antiga passa a depender
  dele com o rótulo que tinha. Ex.: *Oino . Ainore Boe egore*: *egore* vira root e *Oino* fica advmod de *egore*.
  25 frases (24 com troca de raiz, 1 em que a raiz já era VERB e só o rótulo mudou).
- **Frases sem verbo** com o mesmo problema (65: 55 com predicado não verbal, como *Boe kimo* e *Ukare edo kabi*,
  e 10 só com pontuação) não mudaram: a decisão sobre a raiz é de FFG.
- Mudanças por regra, sem `Auto=`. 47 frases totalmente manuais passaram a não ter erro e entraram no gold;
  estão listadas para FFG conferir. Validação: 657 → 579 erros (cycle 60 → 7, root_mismatch 141 → 116).
- **Revisão de FFG das 48 frases** (as 47 que entraram no gold e a dic_0491): FFG corrigiu 21 delas (árvores,
  traços, lemas, XPOS, `# text` e `# text_por`, inclusive traduções que estavam em linhas trocadas, como 111-4 e
  370-5). Integradas por `scripts/merge_ffg_revision.py` (mescla em três vias; lote guardado em
  `CorBo/validation/revisao_ffg/`, registro em `CorBo/validation/ciclos_raizes_20261219_revisao_ffg.tsv`).
  Acertos depois da revisão em `scripts/fix_revisao_ciclos_raizes_20261219.py`: `cases` → `case` (53-2),
  `disocurse` → `discourse` (873-13), `# text` com *uu* (464-15) e com *taeruduiwado* (701-6, a conferir).
  dic_0491: *kare* passa a ser obj de *erego* (HEAD 3 → 5, FFG), o que desfaz o ciclo. Validação final: 578 erros;
  gold +48 frases.

## Erros estruturais: revisão de FFG de 18 frases (19/12/2026)

- FFG revisou no editor 18 frases com erros estruturais (colunas trocadas, IDs, ciclos, rótulos fora do UD, `# text`
  ausente) e corrigiu 14 delas: 449-5, 581-4.1, 862-5, boe_ero_08_19 (árvore nova, com o `# text` de uma frase só),
  dic_0581, dic_0686, 122-1 (`ccomp`), 718-7 (`case`), 711-8, 85-5, 240-1 (árvore parcial), além de traduções.
  Integradas por `scripts/merge_ffg_revision.py` (lote em `CorBo/validation/revisao_ffg/erros18_20261219_*`,
  registro em `CorBo/validation/erros18_20261219_revisao_ffg.tsv`).
- **HEAD e DEPREL trocados** (colunas 7 e 8): FFG autorizou a correção por regra. `scripts/fix_swapped_head_deprel_20261219.py`
  troca as colunas quando HEAD traz um rótulo e DEPREL traz um número ou `_`. Eram 26 tokens *Oino* em frases ainda
  sem árvore (HEAD `advmod` → `_`, DEPREL `_` → `advmod`). Registro em `CorBo/validation/head_deprel_trocados_20261219.tsv`.
- Acertos mecânicos aprovados por FFG (`scripts/fix_erros18_acertos_20261219.py`, registro em
  `CorBo/validation/erros18_20261219_acertos.tsv`): dic_0271-2, ID 71 → 1; 652-15, *ereore* com UPOS `AUX` e XPOS `aux`
  (colunas estavam deslocadas); dic_1319, *tumagu* → 1 `ccomp` de *akore* (desfaz o ciclo).
- Ficam para FFG: ciclos em 373-6, 710-5 e 986-4; 464-18 (Bororo no `# text_por`, sem `# text`); 240-1 (tokens sem
  anotação).
- Validação: 578 → 552 erros (ciclos 6 → 3); gold +9 frases (1.967).

## Correções mecânicas de formato (19/12/2026)

`scripts/fix_mecanicos_20261219.py` (registro em `CorBo/validation/mecanicos_20261219.tsv`), sem decisão de análise:
valores tirados da mesma forma no resto do corpus ou de regras já decididas (FORM segue o `# text`; posposição sem
prefixo = `Number=Sing|Person=3`, `Morph=0-<pos>`).

- FEATS malformados: *boekare* `Polarity` → `Polarity=Neg`; *pijire* `=Sing` → `Number=Sing`; espaço solto em
  *remawunure*; *tawo* `Number=≈` → `Number=Plur|Person=2`; `Reflex` → `Reflex=Yes` (dic_0393, dic_0394); `1` → `_`
  num ponto (dic_0895).
- FORM segue o `# text`: 199-1 *Ba*, 211-2 *Icare*, 267-1 *hu*.
- Token que faltava: *to* final (ADP, `case` de *moto*) em 434-6 e 486-8.
- Validação: 552 → 540 erros.

## *pamode* e *kodiba* (FFG, 19/12/2026)

- *pamode* (PRON): o número é sempre plural. Todos os tokens passam a `Clusivity=In|Mood=Ind|Number=Plur|Person=1|Status=Irr`
  (51 tinham `Number=Sing`, 1 tinha FEATS corrompido), e o lema passa a ser *pa* (53 tinham *u*, o pronome de 3ª pessoa).
- *kodiba* (ADV): `PronType=Int` em todas as 43 ocorrências (antes `_`, `Int` ou `Int=Yes`).
- `scripts/fix_pamode_kodiba_20261219.py`, registro em `CorBo/validation/pamode_kodiba_20261219.tsv`. Gold alteradas por
  regra: 211-3, 580-5, 608-7, dic_0437; entrou no gold: 152-9. Validação: 540 → 529 erros.

## Lote 3: duas raízes e rótulos root duplicados (revisão de FFG, 19/12/2026)

- 36 frases entregues a FFG em CoNLL-U, com propostas já aplicadas nas 9 de duas raízes (o segundo verbo vira `ccomp`
  de verbo de fala ou percepção, ou `parataxis`; *eto* `obl`; *jokodu* `flat`; *ji* ADP `obl`; ponto ligado à raiz).
  FFG aceitou as propostas e revisou mais 8 frases (entre elas 96-1, 103-5, 105-2, 106-3, 209-7 e 894-3).
  Integração por `scripts/merge_ffg_revision.py`, com o lote original (sem as propostas) como base; lote em
  `CorBo/validation/revisao_ffg/lote3_20261219_*`, registro em `CorBo/validation/lote3_20261219_revisao_ffg.tsv`.
- Acerto mecânico (`scripts/fix_lote3_acertos_20261219.py`): 894-3, FORM *Ma* → *ma*, como no `# text`.
- boe_ero_07_31: FFG tirou *arokagado* do `# text` e fez de *Inagore* a raiz (lote em
  `CorBo/validation/revisao_ffg/boe_ero_07_31_20261219_*`).
- Linha de base da validação (`CorBo/validation/baseline.json`) refeita com os números depois desta rodada.

## Tokens sem UPOS preenchidos por consulta ao corpus (19/12/2026)

- `scripts/fill_upos_lookup_20261219.py`: um token sem UPOS recebe a análise (LEMMA, UPOS, XPOS, FEATS) mais frequente
  da mesma forma no corpus, quando a forma tem pelo menos 2 ocorrências anotadas e uma UPOS responde por 90% ou mais
  delas. Só células vazias; HEAD e DEPREL não mudam.
- É anotação automática: os campos preenchidos levam `Auto=`, e `AutoLowConf=Yes` quando a UPOS não é unânime. As
  frases continuam silver; o gold não mudou.
- 139 tokens preenchidos (registro em `CorBo/validation/upos_preenchidos_20261219.tsv`). Ficam para FFG 242: 142 de
  formas ambíguas e 100 de formas raras ou nunca anotadas.
- Validação: 511 → 372 erros; linha de base refeita.

## Lote 4: rótulo root duplicado (FFG, 19/12/2026)

- 26 frases em que um token dependente tinha DEPREL `root`. Proposta por classe de palavra, aplicada no lote entregue
  a FFG: pronome → `nsubj`; advérbio → `advmod`; verbo → `parataxis`; nome → `obj` (verbo `vt`), `nsubj` (outro verbo)
  ou `nmod` (dependente de nome). FFG aceitou as propostas e mudou duas: 52-4, *jire* → `obl`; 68-4, *atu* → `obj`
  (`scripts/fix_lote4_acertos_20261219.py`).
- Integração por `scripts/merge_ffg_revision.py`; lote em `CorBo/validation/revisao_ffg/lote4_20261219_*`, registro em
  `CorBo/validation/lote4_20261219_revisao_ffg.tsv`.
- 104-6: árvore nova de FFG (*amedugo* raiz, *Imedu* `vocative`, *are* `nsubj`, *pagare* ADV `advmod`, *iwogai* `obl`),
  com `# text` e `# text_por` revisados (lote em `CorBo/validation/revisao_ffg/104-6_20261219_*`).
- 92-6: árvore de FFG, com *bowuje* como raiz, *Boe* `discourse` de *bowuje* e *kimo* `flat` de *Boe*; a vírgula
  perdeu os traços `Number=Plur|Person=3` (lotes em `CorBo/validation/revisao_ffg/92-6_20261219_*`).
- 101-7: retokenização e árvore de FFG (*baruto* → *baru to*; *baru* `obl` de *akurugudu*, *moto* `conj` de *baru*);
  `# text` e `# text_por` revisados; saiu o `# auto_note` sobre sintaxe não anotada (lote em
  `CorBo/validation/revisao_ffg/101-7_20261219_*`).
- Validação: 372 → 339 erros (root_mismatch 109 → 76); linha de base refeita.

## Frases sem verbo, lote 1 (FFG, 19/12/2026)

- 10 frases sem verbo cuja raiz tinha outro rótulo (boe_ero_02_33-2, 149-4, 197-8, 212-4, 217-3, 391-1, 402-7, 407-6,
  459-2, 459-3). FFG escolheu a raiz e revisou as árvores e as traduções (inclusive as que tinham uma segunda frase
  colada, como 391-1 e 459-3). O arquivo devolvido por FFG não tem as linhas `# auto_annotation`, `# auto_fields` e
  `# auto_tokens`: FFG as tirou de propósito, como marca de frase revisada (convenção: quando FFG retira essas linhas,
  a frase deixa de estar pendente de revisão). Lote em `CorBo/validation/revisao_ffg/sem_verbo1_20261219_*`.
- Acertos (`scripts/fix_sem_verbo1_acertos_20261219.py`): DEPREL `root` no token que FFG manteve com HEAD=0 em 402-7
  (*marigudu*) e 459-3 (*Missare*); `_` solto no MISC retirado (459-2, 459-3).
- Validação: 339 → 329 erros; linha de base refeita. Entraram no gold: 149-4, 217-3, 407-6, 459-2, boe_ero_02_33-2.

## Frases sem verbo, lote 2 (FFG, 19/12/2026)

- 5 frases (492-8, 496-19, 502-15, 502-19, 511-5): FFG escolheu a raiz (*woe*, *poboe*, *Marigu*, *Marigu*, *makai*),
  revisou as árvores (em 492-8, *edo* passa a `obl:agent`; em 502-15 e 502-19, os *marigu* seguintes são `parataxis`)
  e tirou as linhas de anotação automática. Lote em `CorBo/validation/revisao_ffg/sem_verbo2_20261219_*`.
- Acertos aprovados por FFG (`scripts/fix_sem_verbo2_acertos_20261219.py`): 496-19, *Boe* → `nsubj` de *poboe*
  (desfaz o ciclo com *kimo*); 502-19, ponto final → *!*, como no `# text`.
- Validação: 329 → 324 erros; linha de base refeita.

## Frases sem verbo, lote 3 (FFG, 20/12/2026)

- 5 frases (517-7, 517-15, 544-12, 585-3, 585-12): FFG escolheu a raiz e revisou árvores e traduções. Em 517-15,
  *okware* passa a VERB raiz; em 585-3 e 585-12, *ewu* (lema *bu*) é o verbo raiz; em 585-12, *epaji* → *epa ji*.
  Lote em `CorBo/validation/revisao_ffg/sem_verbo3_20261219_*`.
- Acertos mecânicos (`scripts/fix_sem_verbo3_acertos_20261220.py`): 517-7, *Barogwa* dependia de si mesmo → `nsubj`
  da raiz *kododu*, e o segundo *kododu* → `parataxis` da raiz (FFG); 544-12, *kimo* (HEAD=0) → `root`; 585-3, coluna vazia a mais em *ewu* retirada.
- Validação: 324 → 319 erros; linha de base refeita.

## Promoção ao gold: lote 1 (FFG, 20/12/2026)

- Convenção: quando FFG devolve um lote sem as linhas `# auto_annotation`, `# auto_fields` e `# auto_tokens` de uma
  frase, a frase foi revisada por inteiro. `scripts/promote_reviewed_ffg.py ARQUIVO --tag NOME` retira então dos tokens
  dessa frase os atributos `Auto=`, `AutoLowConf=` e `PosMorphAnnot=AI` do MISC; sem erro de validação, a frase entra
  no gold.
- Lote 1: 20 frases silver com um só token automático (102-3 a 132-8). FFG revisou todas e corrigiu algumas (texto,
  tradução, *hm*/*o* em minúscula, ponto duplicado retirado em 111-6). As linhas `# model_projection` e `# orig_ids`,
  que o arquivo devolvido não trazia, foram mantidas (proveniência). Integração por `scripts/merge_ffg_revision.py`
  (`CorBo/validation/revisao_ffg/gold1_20261220_*`); marcas retiradas em `CorBo/validation/gold1_20261220_promovidas.tsv`.
- 104-5: a tradução era a da 104-6; FFG deu a certa, "Então eu disse: hm!" (`scripts/fix_gold1_traducao_20261220.py`).
- 132-1: tradução sem a segunda frase colada e *jewudo* com `Gender=Fem` (FFG; `CorBo/validation/revisao_ffg/132-1_20261220_*`).
- Gold: 2.002 → 2.022 frases. Validação: 319 erros (sem mudança).

## Nonato (2008): terceira rodada de revisão de FFG (20/12/2026)

- 8 frases do paradigma de pronomes independentes do Apêndice 2 (nonato2008-a2-02-09-04.28 a .35: *imire ire bito*,
  *emagere ere bito*, *imi inudure*, *aki anudure*, *ema unudure*, *cegi cenudure*, *pagi panudure*, *emage enudure*): o
  pronome independente (ou a forma posposicional) que antecede o verbo passa de `nsubj` a `discourse`; o sujeito é o
  índice pessoal do verbo.
- Mesclagem por `scripts/merge_nonato_2008_ffg.py`, como nas rodadas anteriores (registro em
  `CorBo/validation/nonato2008_revisao_ffg_20261220.tsv`); o arquivo de FFG passa a ser a base da próxima rodada.
- Nota sobre as contagens do gold de 19–20/12/2026: os números absolutos dados nas mensagens e nos PRs desses dias
  contavam também 5 linhas `# sent_id_original` e ficaram 5 acima do real; os acréscimos estavam certos. Em 20/12/2026,
  depois desta rodada, o gold tem 2.022 frases (eram 1.910 em 19/12 de manhã).

## Promoção ao gold: lote 2 (FFG, 20/12/2026)

- 5 frases enviadas; FFG devolveu 3 revisadas (135-8, 136-1, 137-2), com traduções novas ("Eu disse Sim!",
  "Não é nada!", "Wow!") e as linhas `# auto_*` apagadas. 143-12 e 143-15 ficam para depois.
- `scripts/merge_ffg_revision.py` (lote em `CorBo/validation/revisao_ffg/gold2_20261220_*`) e
  `scripts/promote_reviewed_ffg.py` (`CorBo/validation/gold2_20261220_promovidas.tsv`); a linha `# orig_ids` da 135-8,
  que o arquivo devolvido não trazia, foi mantida (`revisao_ffg/gold2_20261220_proveniencia_*`).
- Gold: 2.022 → 2.025 frases. Validação: 319 erros (sem mudança).

## Promoção ao gold: lote 3 (FFG, 20/12/2026)

- 5 frases enviadas; FFG devolveu 3 revisadas (143-2, 151-11, 153-12). Em 151-11 (*Ino .*) a tradução, que era de
  outra frase, ficou vazia; em 153-12 a tradução ganhou "está". 143-12 e 143-15 (*Ceboere !*) continuam silver.
- Mesmos scripts (`CorBo/validation/revisao_ffg/gold3_20261220_*`, `CorBo/validation/gold3_20261220_promovidas.tsv`).
- Gold: 2.025 → 2.028 frases. Validação: 319 erros (sem mudança).

## Promoção ao gold: lote 4 (FFG, 20/12/2026)

- 5 frases revisadas por FFG (153-16, 154-11, 154-4, 155-14, 159-2). Em 154-4, FFG tirou do `# text` e dos tokens a
  marca `***` da fonte; em 153-16 e 159-2 a tradução foi corrigida ("Eles são muitos.", "Escute!").
- Mesmos scripts (`CorBo/validation/revisao_ffg/gold4_20261220_*`, `CorBo/validation/gold4_20261220_promovidas.tsv`).
- Gold: 2.028 → 2.033 frases. Validação: 319 erros (sem mudança).

## Promoção ao gold: lote 5 (FFG, 20/12/2026)

- 5 frases revisadas por FFG (160-1, 160-3, 178-6, 2-2, 206-6), com traduções corrigidas (160-1 sem a frase colada;
  160-3 "Escutei."; 178-6 "Que bom!"; 2-2 "Foi ele quem me ensinou o bem.").
- Mesmos scripts (`CorBo/validation/revisao_ffg/gold5_20261220_*`, `CorBo/validation/gold5_20261220_promovidas.tsv`).
- Gold: 2.033 → 2.038 frases. Validação: 319 erros (sem mudança).

## Erros de validação: lote de UPOS 1 (FFG, 20/12/2026)

- 5 frases com tokens sem UPOS, com a análise mais frequente da forma já proposta no arquivo: 229-5, Jussila-6, 223-3,
  boe_ero_02_21, boe_ero_01_34. FFG revisou as análises, as árvores, os textos e as traduções (em 223-3, a segunda
  frase colada, *Akore ps !*, saiu do texto; em boe_ero_02_21, as aspas soltas saíram do texto).
- Integração por `scripts/merge_ffg_revision.py` (`CorBo/validation/revisao_ffg/validacao_upos1_20261220_*`); as linhas
  `# source_unit` mantidas; `# orig_ids` de boe_ero_01_34 não mantida, porque a tokenização mudou.
- Acerto mecânico (`scripts/fix_validacao_upos1_20261220.py`): boe_ero_01_34, FORM *ioga* → *Ioga*, como no texto.
- Promovidas ao gold (linhas `# auto_*` apagadas por FFG): boe_ero_02_21 e boe_ero_01_34
  (`CorBo/validation/validacao_upos1_20261220_promovidas.tsv`); 223-3 entrou no gold por não ter marcas automáticas.
  Jussila-6 continua incompleta (*durogu* sem análise; *pijire* e *rogu* sem HEAD) e não foi promovida.
- Validação: 319 → 315 erros; linha de base refeita. Gold: 2.038 → 2.041.

## Erros de validação: lote de UPOS 2 (FFG, 21/12/2026)

- 5 frases enviadas com propostas; FFG devolveu 4 revisadas (627-3, 837-4, 597-14, 269-1), com textos reescritos (sem
  as falas coladas com `!..`), árvores completas e traduções; 552-12 (*Pe .*) fica para depois.
- Integração por `scripts/merge_ffg_revision.py` (`CorBo/validation/revisao_ffg/validacao_upos2_20261221_*`); as linhas
  `# orig_ids` não foram mantidas, porque a tokenização mudou.
- Acertos mecânicos (`scripts/fix_validacao_upos2_20261221.py`): 597-14, FORM *inhe* → *Inhe*, como no texto; IDs
  renumerados em 269-1 (11 → 1) e 837-4 (1 2 3 5 6 → 1–5).
- As quatro entraram no gold (linhas `# auto_*` apagadas por FFG; `CorBo/validation/validacao_upos2_20261221_promovidas.tsv`).
- Validação: 315 → 311 erros; linha de base refeita. Gold: 2.041 → 2.045.

## Erros de validação: lote de UPOS 3 (FFG, 21/12/2026)

- 3 frases revisadas por FFG (348-3, 464-18, 495-9). Em 495-9, *Jaruruto* → *Jaruru to*.
- Integração por `scripts/merge_ffg_revision.py` (`CorBo/validation/revisao_ffg/validacao_upos3_20261221_*`).
- Acertos (`scripts/fix_validacao_upos3_20261221.py`): 495-9, HEAD `2_` → `2`; 464-18, o Bororo que estava em
  `# text_por` passa para `# text` e a tradução que FFG escreveu em `# text_eng` passa para `# text_por` (a frase
  deixa de ter `# text` ausente); 837-4, a tradução nova de FFG, escrita em `# text_eng`, passa para `# text_por`.
- Entraram no gold 348-3 (linhas `# auto_*` apagadas por FFG) e 495-9 (sem marcas automáticas); 464-18 mantém `Auto=`
  em *inodu* e continua silver. Gold: 2.045 → 2.047.
- Validação: 311 → 307 erros; linha de base refeita.

## Lemas isolados e *ai*/*ei* (FFG, 21/12/2026)

- **Lemas isolados.** FFG: os lemas minoritários de formas frequentes são erros. `scripts/fix_lemas_ai_ei_20261221.py`
  dá o lema dominante ao token quando a forma tem 10 ou mais ocorrências, o lema dominante tem 90% ou mais, o lema
  minoritário tem até 3 ocorrências (até 5%) e o token tem a mesma UPOS da análise dominante. 53 tokens (ex.: *ji* com
  lema *ki*; *ere* com *a*; *aregodure* com *are*; *toro* com *Toro*). O par *Boe*/*boe* fica de fora; 31 casos com UPOS
  diferente da dominante (ex.: *inagore* ADV com lema *icare*; *cei* PRON com lema *ce*) ficam para revisão.
- **_ai_ e _ei_ são sempre ADP** (FFG): LEMMA *ji*, UPOS ADP, XPOS posp, só Number e Person nos traços. 18 tokens
  mudaram: 8 eram PRON com `VerbForm=Ger` nos exemplos do dicionário (dic_0038–0041, dic_0444–0447), 1 era VERB
  (boe_ero_01_14-2) e 9 tinham o lema *ai*. HEAD e DEPREL não mudaram.
- Registro em `CorBo/validation/lemas_ai_ei_20261221.tsv`. Gold alterado por regra: 1-1, 16-1, 278-3, 283-1, 477-5.1,
  58-1, 82-2, 83-2, 894-18, 90-2, 941-1, 983-10, dic_0031, dic_0038–0041, dic_0234, dic_0412, dic_0444–0447, dic_0663,
  dic_0743, dic_0873, dic_1150. Validação: 307 erros (sem mudança).

## Nomes próprios, lemas com maiúscula e formato UD (21/12/2026)

Correções mecânicas autorizadas por FFG (lemas e formato), por regra e sem `Auto=`.

- **Nomes próprios** (`scripts/fix_nomes_lemas_maiusc_20261221.py`). Passam a PROPN, XPOS propn:
  - nomes portugueses de pessoa e lugar: *Rafael* (15 tokens, antes PRON com Person=1), *Dario* (10), *João* (7),
    *Elias* (6), *Filomena* (5), *André* (4, antes PRON), *Adão* (2), *Pedro*, *Maria* (*Ave Mariamode*), *Galiléia*
    (antes PRON), *Sangradouro* (antes VERB);
  - lemas que são PROPN em 80% ou mais das ocorrências, com forma em maiúscula: *Cibae Tawadu* (281-1), *Ave*.

  Os traços vindos de uma análise PRON ou VERB passam a `_`; os de NOUN ficam. 58 tokens. HEAD e DEPREL não mudam.
- **Lema com maiúscula do início da frase** vai para minúscula quando o lema minúsculo existe com a mesma UPOS:
  *Oecerewu* → *oecerewu* (536-5, 583-4), *Butugugodu* → *butugugodu* (854-8), *Metuia* → *metuia* (940-17).
- **Lema igual à etiqueta** (`NOUN`) em 15-1: *enogwage* → *okwage* (lema das outras ocorrências), *Parabara* e
  *Bakorodoge* → a própria forma.
- **Coluna DEPS** (`scripts/fix_deps_20261221.py`): o CorBo não usa DEPS. Quatro tokens tinham ali o conteúdo de outra
  coluna; passam a `_`. Em 514-3, *eto* tinha em DEPS os traços Number=Plur|Person=3, que vão para FEATS (é a anotação
  de 13 das 16 ocorrências). Some o erro de formato `invalid-deps` do validador do UD (1-4, dic_0296).
- **Espaço no fim de `# text`** (`scripts/fix_text_espaco_final_20261221.py`): apagado em 10 frases.
- Ficam para FFG: *Deu* (NOUN, 24 vezes, criação), *Ecerae* (NOUN 6, PROPN 5), *etawadu* (496-19), *Kogure* (VERB),
  *Boere* (AdugoBiri-2.1), *Mano*, *Bororo*, *Kadagare*, e os dois `# text` de AdugoBiri-2.10#38.
- Registros em `CorBo/validation/nomes_lemas_maiusc_20261221.tsv`, `deps_20261221.tsv` e
  `text_espaco_final_20261221.tsv`. Gold alterado por regra: 583-4, 894-3 (nomes e lemas); 1-4, dic_0296 (DEPS);
  29-4, 682-5, dic_0440 (espaço final). Validação: 307 erros (sem mudança).

## *Ecerae* PROPN, *Deu* NOUN (FFG, 21/12/2026)

- *Ecerae* (metade clânica) é PROPN: `scripts/fix_ecerae_propn_20261221.py` muda os 6 tokens que estavam como NOUN
  (16-5, 220-5, 221-3, 221-9, 222-1, 228-1) para PROPN, XPOS propn; o resto do token não muda. Registro em
  `CorBo/validation/ecerae_propn_20261221.tsv`. Gold alterado por regra: 16-5. Validação: 307 erros (sem mudança).
- *Deu* (Deus, nos textos da criação) fica NOUN.

## *joruduwadowuge* `Morph=joruduwa-do-wu-ge` (FFG, 21/12/2026)

- FFG segmentou *joruduwadowuge* como `joruduwa-do-wu-ge` (na revisão do tokenizador; antes `joruduwadowu-ge` no
  inventário). `scripts/add_morph_joruduwadowuge_20261221.py` acrescenta `Morph=joruduwa-do-wu-ge` aos 52 tokens com
  lema *joruduwadowu* que não tinham `Morph=` (49 frases, nenhuma gold). Registro em
  `CorBo/validation/morph_joruduwadowuge_20261221.tsv`. Validação: 307 erros (sem mudança).
- *joruduwadowugebo* são duas palavras, *joruduwadowuge ebo* (NOUN ADP): variante gráfica no tokenizador.

## Marcos: revisão de FFG devolvida em 25/12/2026

`scripts/merge_marcos_ffg_20261225.py`: FFG editou a cópia anterior à integração de 28/11; a mescla em três vias traz só
o que ele mudou e mantém as regras aplicadas depois (`Morph=`, XPOS `cconj`, *Boe*/*boe*).
- Travessão de fala depois de `:` retirado do `# text` e dos tokens (49 tokens, 48 frases); o texto anterior fica em
  `# text_source`. Em 5.7, 5.35, 6.23, 9.33, 11.2 e 12.16 uma palavra pendia do travessão e passou ao núcleo dele (conferir).
- *kiarigodure*: lema *kiari* (3.5, 6.26, 10.22, 14.33, 14.34). *cinco* = NUM (6.44).
- 14.31, 14.32 e 14.38 divididas (`-2`, `-3`); 6.45-tit, 14.32-tit, 14.33, 14.34 e 14.36 reanotadas.
- 14.35 e 14.37 só receberam `# text_por`: a árvore devolvida está incompleta.
Registro: `CorBo/validation/marcos_20261225_revisao_ffg.tsv`.

Decisões de FFG no mesmo dia (`scripts/apply_marcos_decisoes_20261225.py`, registro
`CorBo/validation/marcos_20261225_decisoes.tsv`):
- *kiarigodure*, *ekiarigodu* etc.: lema *kiari* no corpus todo (antes também *kiarigo*, *kiarigodu*, *ikkiari*; o Bororo não tem *kk*).
- *Akurodumodukare*, *Tagurodudo* VERB; *tabaru* NOUN (Mc 14.38-2, 14.38-3).
- O Bororo não usa travessão: retirados os que restavam em Mc 2.10, 8.5 e 8.19.
- 14.39 corrigida por FFG (`CorBo_vNext/annotations/correcoes/NT-OCH-Mc-14.39_20261225.conllu`): *tumagoi* `xcomp`, *cewu* `Deixis=Dist`; vai ao gold.
- 24 frases de Marcos, revisadas por inteiro por FFG, passam ao gold. 14.35 e 14.37 ficam no silver até a árvore ser completada.

## *cewu* = `Deixis=Dist`; travessões fora de Marcos (25/12/2026)

Decisões de FFG, por `scripts/apply_cewu_travessao_20261225.py` (registro `CorBo/validation/cewu_travessao_20261225.tsv`):
- *cewu* é distal: `Deixis=Dist` em todo o corpus (antes, quase sempre `Med`).
- O Bororo não usa travessão: o sinal sai do `# text` e dos tokens (o texto anterior fica em `# text_source`). Em 447-1,
  uma lista, vira vírgula. Onde o travessão era a raiz, ela passou à primeira palavra que pendia dele (conferir). Ficam por decidir 469-7, 526-5 e 542-4.
- *akiarikaba*, *akiarigodu*: lema *kiari* (*a-* é o índice de 2SG). O Bororo não tem *kk*.

## Marcos: 2ª revisão de FFG de 25/12/2026

`scripts/merge_marcos_ffg_20261225b.py`, base = a cópia da manhã (`CorBo/validation/revisao_ffg/marcos_20261225_ffg.conllu`);
registro `CorBo/validation/marcos_20261225b_revisao_ffg.tsv`.
- 14.64, 15.2 e 16.20 divididas (`-2`, `-3`); 14.39, 14.42, 14.43-tit, 14.50, 14.51, 14.57, 14.59, 14.66-tit, 14.69, 15.1-tit e
  15.3 reanotadas; novas traduções; 19 frases ao gold.
- Léxico: *Cristo* com lema; *ewimodukare*, *bitumodukare* lema *bitu*, `Status=Irr`; *Amagomodukare* VERB, lema *mako*;
  *Pagimejera* NOUN em 2.23 e 16.19.
- 16.20-2: *ierabararere* (a fonte traz *ierabrarere*) é correção de FFG.

Decisões gerais do mesmo dia (`scripts/apply_jitu_pagimejera_20261225.py`, registro `CorBo/validation/jitu_pagimejera_20261225.tsv`):
- *jitu* → *ji tu*, duas palavras, em todo o corpus: *ji* ADP herda a posição de *jitu* na árvore; *tu* X, `case` se *ji* é `case`,
  senão `dep`. *jituji*, *jitudu* e outras formas compostas não foram tocadas.
- *Pagimejera* é sempre NOUN. *uu* "sim" (Mc 15.2-2) é INTJ.

## `Deixis=Remt` no lugar de `Deixis=Dist` (26/12/2026)

Decisão de FFG, por `scripts/apply_deixis_remt_20261226.py` (registro `CorBo/validation/deixis_remt_20261226.tsv`): o distal é
`Deixis=Remt`, o valor do UD, em todo o corpus. `Dist` deixa de ser usado; nas entradas anteriores deste guia, leia-se `Remt`.

No mesmo dia (`scripts/apply_deixis_nowu_jewu_20261226.py`): *jewu* DET recebe `Deixis=Remt` onde o traço faltava (depois trocado por `Nvis`, ver abaixo); *nowu* em 862-5
passa a `Deixis=Med`, como os outros.
*nowu* é sempre `Deixis=Med` (`scripts/apply_deixis_nowu_20261226.py`).
*nowu* não recebe `Mood`, `Number` nem `Person` (`scripts/clean_nowu_feats_20261226.py`).
O plural (*nowuge*, *nowugere*) é PRON, não DET, com lema *nowu* e `Deixis=Med|Number=Plur|PronType=Dem`
(`scripts/apply_nowuge_pron_20261226.py`). No singular, *nowu* pode ser DET (com nome) ou PRON (sem nome).
Por `scripts/apply_demonstrativos_pron_20261226.py`: 15 *nowu* sem nome passam de DET a PRON; *nowugere* (389-6, 448-1),
*nowugerema* e *nowugeraduie* são PRON plural; *cewuge* é PRON plural com `Deixis=Remt`.
*awuge* e *awugere* (PRON plural) têm lema *awu* e `Deixis=Prox` (`scripts/apply_awuge_prox_20261226.py`).

## *boei* = *boe ei* (26/12/2026)

Decisão de FFG, por `scripts/apply_boei_split_20261226.py` (registro `CorBo/validation/boei_divisao_20261226.tsv`): *boei* são duas
palavras, *boe ei*, e *Boei*, *Boe ei*. *Boe* é PROPN plural, *boe* NOUN singular; *ei* é ADP, lema *ji*, `Number=Plur|Person=3`,
`case`. *boeji* continua *boe ji*. Fica 293-2 (canto ritual).
Provisório: em alguns casos *boei* pode ser *boe ji*. FFG vai conferir as 22 frases do registro uma a uma, inclusive a relação de *boe*.

## *Boe Ero* 03_06 a 03_14: revisão de FFG (26/12/2026)

Correções manuais de FFG, por `scripts/merge_ffg_revision.py` (lote `boe_ero_03_20261226`, base de 20/12) e
`scripts/apply_boe_ero_03_ajustes_20261226.py` (volta de `Morph=` e da fonte, e deslizes; registro
`CorBo/validation/boe_ero_03_ajustes_20261226.tsv`). *ekuno*: lema *kuno*; *ia* DET: lema *ia*; *pagimejeramode* é uma palavra.

## *jewu* = `Deixis=Nvis` (26/12/2026)

Decisão de FFG, por `scripts/apply_jewu_nvis_20261226.py` (registro `CorBo/validation/jewu_nvis_20261226.tsv`): *jewu* e *jewure*
são `Deixis=Nvis` (não visível), não `Remt`.

boe_ero_03_06: revisada por inteiro por FFG; vai ao gold (`scripts/promote_reviewed_ffg.py`, tag `boe_ero_03_06_20261226`).

## Demonstrativo em foco = PRON (26/12/2026)

Decisão de FFG: o demonstrativo sozinho e anteposto (foco), como em *nowu ure boe ekuno*, é PRON com `PronType=Dem`, não DET
(`scripts/apply_demonstrativo_foco_20261226.py`; boe_ero_03_08, 03_13, Mc 9.41). Quando um pronome o
retoma (*ure*, *ere*…), a relação é `dislocated`, no predicado; sem pronome que o retome (03_13), fica `nsubj`.

*jewu* segue a mesma divisão de *nowu*: DET com nome, PRON sem nome (*jewure*, *jewu kae*, *Jewu rema*), por
`scripts/apply_jewu_det_pron_20261226.py`.

## Fila do Editor do CorBo, 1ª integração (26/12/2026)

O Editor do CorBo é uma página privada de FFG; cada correção fica numa fila com o estado anterior e o novo, integrada por
`scripts/integrar_fila_editor.py` (registro `CorBo/validation/editor_20261226_editor.tsv`; dados da página por
`scripts/build_editor_data.py`). Nesta fila, 70 frases: aspas retas retiradas (o texto e os tokens), dois-pontos retirados
depois de *egore* e *akore*, *akoino* → *ako oino*, *oinoduji* → *oino duji*.

Análise das divisões, por decisão de FFG (`scripts/fix_fila_editor_acertos_20261226.py`, registro
`CorBo/validation/fila_editor_acertos_20261226.tsv`; manual, sem `Auto=`):
- *ako oino*: *ako* é VERB, lema *ako*, `Number=Sing|Person=3`, e fica com a relação da palavra inteira; *oino* é ADV, `advmod` de *ako*;
- *ako oinodu*, *ako oinowuge*: *oinodu* e *oinowuge* são ADV, lemas *oinodu* e *oinowu* (`Nomzr=Rel`);
- *oino duji*: *oino* é ADV, lema *oino*, `advmod`; *duji* é X, lema *duji*, `dep`;
- *egoino duji* → *ego oino duji* (794-10, 934-18): *ego* é VERB, lema *ako*, `Number=Plur|Person=3`.
- boe_ero_02_06: *batarure* é VERB, lema *bataru*, `Mood=Ind|Number=Sing|Person=3`; a frase passa ao gold;
- boe_ero_01_34 e boe_ero_01_42: aspas restantes retiradas.

## Fila do Editor do CorBo, 2ª integração (27/12/2026)

292 frases (registro `CorBo/validation/editor_20261227_editor.tsv`): reticências `.. .` → `...` (244, um token só);
*bataruji* → *bataru ji* (2), *awu meriji* → *awu meri ji* (36, com *jawu* e *jire*), *awuji* → *awu ji* (11, inclusive
*remawuji* → *remawu ji* em 690-10 e 928-11).

Análise das divisões, por decisão de FFG (`scripts/fix_fila_editor_ji_20261227.py`, registro
`CorBo/validation/fila_editor_ji_20261227.tsv`; sem `Auto=` nos tokens acertados):
- *ji*: ADP, lema *ji*, `Number=Sing|Person=3`, `Morph=0-ji`, `case` da palavra anterior; *jire* é *ji* com indicativo (`Mood=Ind`);
- *meri*, *bataru*: NOUN; *awu* sem nome: PRON, `Deixis=Prox|PronType=Dem`; *awu*/*jawu* antes de *meri*: DET, `det`;
- a palavra inteira passa a sua relação à primeira parte; se era `case` do nome anterior (*jawu* + *meriji*), o nome novo
  toma o lugar dele na árvore;
- *awu merijituduji* → *awu meri jituduji* (nonato2008-a2-x10-05.20): *jituduji* ADP, `case`, como nas outras frases.

## Fila do Editor do CorBo, 3ª integração (27/12/2026)

593 unidades, 36 frases anotadas e 557 textos documentais (registro `CorBo/validation/editor_20261227b_editor.tsv`):
*baruto* → *baru to* (também *urubaru to*, *orebaru to*, *baru towu*, *baru todu*), *mototo* → *moto to*, *U!* → *Uu!*,
dois-pontos retirados depois de *Egore*.

- Análise (`scripts/fix_fila_editor_to_20261227.py`, registro `CorBo/validation/fila_editor_to_20261227.tsv`; sem `Auto=`):
  *to* é ADP, lema *to*, `Number=Sing|Person=3`, `Morph=0-to`, `case`; *baru*, *moto*, *urubaru* são NOUN, com a relação
  da palavra inteira.
- **Sem dois-pontos depois de *ako(re)* "dizer" e de *mako* "falar"**, em todas as formas (*inagore*, *akagodo*, *akomode*,
  *cenagore*, *tagoi*, *egomode*, *imagore*, *cemagore*, *makore*…), nos textos documentais e nas frases anotadas
  (`scripts/apply_dois_pontos_fala_20261227.py`, registro `CorBo/validation/dois_pontos_fala_20261227.tsv`); o travessão ou
  hífen de fala logo depois sai junto. Ficam *akogodure* "latiu" e o nome do canto *Jure ika ako*. As fontes ficam como
  impressas. Rodar de novo depois de um importador que regrave as tabelas (Enciclopédia II, Catecismo 1919, Pajé Maria
  Pedrosa).

## Fila do Editor do CorBo, 4ª integração (27/12/2026)

Fila de 42 unidades (registro `CorBo/validation/editor_20261227c_editor.tsv`), estendida a todo o corpus por decisão de FFG
(`scripts/apply_aeruduwo_maku_20261227.py`, registro `CorBo/validation/aeruduwo_maku_20261227.tsv`; sem `Auto=` nos tokens
anotados):
- *aerduw-*, *taerduw-*, *paerduw-* → *aeruduw-*, *taeruduw-*, *paeruduw-* em todas as formas (*aeruduwa*, *taeruduware*…);
  *aeruduwo*, *taeruduwo* e *paeruduwo* são VERB, lema *jorudu*; *paeruduwo* é 1ª pessoa do plural inclusiva
  (`Clusivity=In|Number=Plur|Person=1`);
- *mak'inai*, *makinai* → *maku inai*; *mak'akai*, *makakai* → *maku akai*: *maku* é VERB; *inai* é ADP, lema *ai*, 1ª pessoa,
  `obl` de *maku*; *akai* é ADP, lema *a*, 2ª pessoa, `obl` de *maku*;
- *Bopejao* → *Bope Jao*, nome próprio (PROPN + PROPN `flat`).

## Fila do Editor do CorBo, 5ª integração (27/12/2026)

997 unidades, 43 frases anotadas e 954 textos documentais (registro `CorBo/validation/editor_20261227d_editor.tsv`), parte delas
já corrigida na 4ª integração: *aerduwa* → *aeruduwa*, *brae* → *barae* (também *baraere*, *baraedu*…), *braeduji* → *baraedu ji*,
*wadaruji* → *wadaru ji*, *bataruji* → *bataru ji*, *meriji* → *meri ji*, *imeduji* → *imedu ji*, *areduji* → *aredu ji*.

Análise das divisões (`scripts/fix_fila_editor_divisoes_20261227.py`, registro
`CorBo/validation/fila_editor_divisoes_20261227.tsv`), com a regra da 2ª integração: a primeira parte é NOUN e fica com a relação
da palavra inteira; *ji* é ADP, `case`, `Morph=0-ji`. *iwadaru*, *ewadaru*, *awadaru* e *cewadaru* têm lema *bataru*; *imedu* e
*aredu* seguem a análise mais comum no corpus (`Number=Sgtv`, lemas *imedu* e *are*).

## Fila do Editor do CorBo, 6ª integração (27/12/2026)

342 unidades, 27 frases anotadas e 315 textos documentais (registro `CorBo/validation/editor_20261227e_editor.tsv`): *rogu*
ligado à palavra anterior (*jumento rogu* → *jumentorogu*), também a pronomes e verbos (*iworogu*, *urerogu*, *pijirerogu*).
Análise e acertos, por decisão de FFG (`scripts/fix_fila_editor_rogu_20261227.py`, registro
`CorBo/validation/fila_editor_rogu_20261227.tsv`):
- a palavra ligada fica com lema, UPOS e traços da palavra principal, mais `Degree=Dim`, e com a relação que o conjunto tinha;
  com *-rogure*, também `Mood=Ind`; um nome que receberia `advmod` de *rogure* fica `obl`;
- as marcas `Auto=` das colunas herdadas são mantidas;
- a posposição fica separada: *kururogu ji*, *kururogu to*, *kururogu ce*;
- *rogu* não se liga à pontuação.

## Fila do Editor do CorBo, 7ª integração (27/12/2026)

*roguji* → *rogu ji* onde já estava ligado (*tugeroguji* → *tugerogu ji*; registro
`CorBo/validation/editor_20261227f_editor.tsv`; 104 unidades na fila, 71 já corrigidas na 6ª integração). Acertos por decisão de
FFG (`scripts/fix_fila_editor_roguji_20261227.py`, registro `CorBo/validation/fila_editor_roguji_20261227.tsv`):
- *ikerogu ji* (nonato2008-a2-19-08-05m.37): *ikerogu* é NOUN, lema *ke*, 1ª pessoa, `Degree=Dim`; *ji* é ADP, `case`;
- *dierurogu jire ji* (nonato2008-a3-anta-ZeAnta.60): *dierurogu* é NOUN, `Degree=Dim`, raiz; *jire* é *ji* com `Mood=Ind`, `case`;
- nos textos documentais, *-roguto* e *-roguce* também se separam (*baporogu to*, *koborogu ce*), e *tudurogujii* → *tudurogu jii*.

## Jussila-1 e Boe Ero 03, revisão de FFG (27/12/2026)

FFG devolveu o corpus editado sobre a cópia de 20/12; oito frases eram novas (lote `jussila_20261227` em
`CorBo/validation/revisao_ffg/`, registro `CorBo/validation/jussila_20261227_revisao_ffg.tsv`):
- Jussila-1#6 a #12, antes sem tokens, com análise completa;
- boe_ero_03_04: *-kaba* (imperativo negativo) fica ligado ao verbo, com `Mood=Imp|Polarity=Neg`.

Deslizes e HEAD renumerados por `scripts/apply_jussila_ajustes_20261227.py` (registro
`CorBo/validation/jussila_ajustes_20261227.tsv`), sem mudar a análise.

Decisões de FFG na mesma data (`scripts/apply_uradu_jugo_kaba_20261227.py`, registro
`CorBo/validation/uradu_jugo_kaba_20261227.tsv`):
- *okwarigudukaba*, *akiwogukaba* (boe_ero_03_04) são VERB, como os outros imperativos negativos da frase;
- *radu* é a única partícula que entra entre o pronome (bi) e o indicativo: *uradure* = PRON, lema *u*,
  `Intens=Yes|Mood=Ind|Number=Sing|Person=3` (3 ocorrências). Outras pessoas (*iradure*, *pagaradure*…) e *radure* em aberto;
- *jugorewu* "porco": lema *jugo*, `Mood=Ind|Nomzr=Rel`.

*-roguto* e *-roguce* na camada anotada (`scripts/fix_rogu_to_ce_20261227.py`, registro
`CorBo/validation/rogu_to_ce_20261227.tsv`), por decisão de FFG: *bakurirewuroguto* → *ba kurirewurogu to* (Mc 8.26, com a árvore
de Mc 1.9), *riruroguto* → *rirurogu to* (dic_0838), *awuroguce* → *awurogu ce* (843-2). *awurogu* é PRON, lema *awu*: *awu*
pode ser DET ou PRON, nunca NOUN. À espera de FFG: *boturoguto* (Mc 11.2) e *akeroguto to* (888-8).

## Fila do Editor do CorBo, 8ª integração (28/12/2026)

*ekeroia* → *eke roia*, *ekeroiaji* → *eke roia ji* (registro `CorBo/validation/editor_20261228_editor.tsv`: 3 frases anotadas e
5 textos documentais). Análise e regras, por decisão de FFG (`scripts/fix_fila_editor_ekeroia_20261228.py`, registro
`CorBo/validation/fila_editor_ekeroia_20261228.tsv`; sem `Auto=` nos tokens anotados):
- *eke*: NOUN, lema *ke*, `Number=Plur|Person=3`, `nmod` de *roia*; *roia*: NOUN, lema *roia*, com a relação da palavra inteira;
  *ji*: ADP, `case`. Onde a palavra inteira era `case` de *boe* (boe_ero_01_31), *roia* toma o lugar de *boe*, que passa a `nmod`;
- as coleções Boe Eke Roia e Aroe Etawujedu, que entraram depois das filas anteriores, recebem as mesmas regras (906 unidades):
  sem dois-pontos depois de *ako(re)* e *mako*, *rogu* ligado e posposição separada, *baru to*, *moto to*, *barae*, *aeruduw-*,
  *imedu ji*, *bataru ji*, *aredu ji*, *Uu!* e *eke roia*. Rodar de novo o script depois dos importadores dessas coleções.

`integrar_fila_editor.py` passa a reconhecer essas coleções: ignora as tabelas `_conferir.tsv` e leva a unidade `-P` do Boe Eke
Roia à coluna `parafrase_bororo`.

## Fila do Editor do CorBo, 9ª integração (29/12/2026)

926 unidades (registro `CorBo/validation/editor_20261229_editor.tsv`): *Judeu doge* → *Judeudoge* (Pao Kurirewu Bataru Kurirewu),
*pegarewuji* → *pegarewu ji*, *baperaji* → *bapera ji*, *ieraji* → *iera ji*, *Du ko□are* (letra perdida) → *Dukoiare*. Análise em
7 frases, por decisão de FFG (`scripts/fix_fila_editor_ieraji_20261229.py`, registro
`CorBo/validation/fila_editor_ieraji_20261229.tsv`; tokens acertados sem `Auto=`):
- *iera*: NOUN, lema *era*, 3ª pessoa do singular; *bapera*: NOUN, lema *bapera*; *pegarewu*: NOUN, lema *pega*,
  `Mood=Ind|Nomzr=Rel`; *ji*: ADP, `case`. O nome fica com a relação da palavra inteira; em Mc 8.23, onde ela era `case` de *joku*,
  *iera* toma o lugar de *joku*, que passa a `nmod`;
- boe_ero_07_60: *Dukoiare*, uma palavra, X, `dep` de *kedore*, que passa a raiz.

## Corpus devolvido por FFG em 30/12/2026

FFG devolveu o corpus editado sobre a cópia de 20/12 (b748ac4f). Descontado o que já tinha sido integrado em 26 e 27/12, são 27
frases (lote `corpus_20261230` em `CorBo/validation/revisao_ffg/`, registro `CorBo/validation/corpus_20261230_revisao_ffg.tsv`):
- Jussila-1#13, #16 a #20 e #23 e AdugoBiri-2.7-1, antes sem tokens, com análise; Jussila-1#14 só no `# text`;
- AdugoBiri (1.8 a 2.10-47), ritual-onca-1-02 e 3-2 a 4-4 revisadas;
- AdugoBiri-2.10#47 apagada (repetia AdugoBiri-2.10-47).

Mescla das quatro frases que o `main` também tinha mudado, deslizes e colunas vazias por
`scripts/apply_ffg_ajustes_20261230.py` (registro `CorBo/validation/ffg_ajustes_20261230.tsv`), e duas decisões de FFG da mesma data:
- 3-2: *iere Butoregadu* como *iere Kodoridurewu* (*iere* `nsubj` do nome, o nome `parataxis` de *iwagudu*);
- 3-3: *Eceraredo* tem lema *Ecerae*.

As marcas `Auto=` que restavam em ritual-onca-1-02, AdugoBiri-2.3, 2.10-41, 2.10-43 e 4-2 saíram: FFG confirmou que reviu esses
tokens. Com elas, 26 frases passam ao gold (2.107 → 2.133).

FFG ainda não sabe o lema de *caci* e *kare* (AdugoBiri-2.7-1), que ficam vazios.

## Fila do Editor do CorBo, 10ª e 11ª integrações (30/12/2026)

Registro `CorBo/validation/editor_20261230_editor.tsv`: 1.312 textos documentais e 44 frases anotadas. *motoji* → *moto ji*;
*-rewuji* → *-rewu ji* (*kurirewu ji*, *pemegarewu ji*); *bakaruji* → *bakaru ji*; *nure* ligado à palavra anterior (*boenure*).

*doge* ligado (`scripts/apply_doge_ligado_20261230.py`, registro `CorBo/validation/doge_ligado_20261230.tsv`): *doge* e suas formas
(*dogei*, *dogere*, *dogenure*, *dogebo*…) ligam-se sempre à palavra anterior, por decisão de FFG: *bopedoge*, *Israeldogei*,
*Judeudoge* (também de *Judeu Doge*), em 1.225 casos nos textos documentais e 6 frases anotadas. A palavra ligada fica com a análise
da palavra principal, mais `Number=Plur`, e com a relação que o conjunto tinha; as marcas `Auto=` das colunas herdadas são mantidas.
Em Mc 9.18, *moto* é NOUN, com a relação da palavra inteira, e *ji* é ADP, `case`.

Análise das outras divisões, por decisão de FFG (`scripts/fix_fila_editor_nure_20261230.py`, registro
`CorBo/validation/fila_editor_nure_20261230.tsv`):
- *-rewu*: NOUN, `Mood=Ind|Nomzr=Rel`; lemas: *kurirewu* → *kuri*, *rakarewu* → *raka*, *ururewu* → *uru*, *akorewu* → *ako*,
  *takorewu* → *tako*, *cerewu* → *ce*, *motorewu* → *moto*, *pegagodurewu* → *pega*; *amirewu*, *juirewu*, *oecerewu*,
  *bapoarewu* e *riboarewu* têm o lema igual à forma; o de *ikurewu* e *iworewu* fica vazio, porque FFG ainda não sabe;
- onde a palavra inteira era `case` do nome anterior, o nome continua núcleo, *-rewu* é `nmod` dele e *ji* é `case` dele, como em
  *ba kurirewurogu to* (Mc 8.26); nos outros casos, *-rewu* fica com a relação da palavra inteira e *ji* é `case` de *-rewu*;
- *bakaru ji*: *bakaru* NOUN, com a relação da palavra inteira; *ji* ADP, `case`;
- *nure* é sempre ligado: a palavra ligada fica com lema, classe e traços da palavra principal, mais `Aspect=Prog|Mood=Ind`, e
  com a relação do conjunto; marcas `Auto=` das colunas herdadas mantidas. Também nos títulos (*Eimejeranure*). *nure* não se liga
  à vírgula nem ao parêntese.

## Frases da História Mítica (30/12/2026)

`scripts/annotate_historia_mitica_20261230.py`, registro `CorBo/validation/historia_mitica_anotacao_20261230.tsv`. Divide em frases
as 16 coleções de narrativas da História Mítica e anota as que ainda não estavam no CoNLL-U: 4.735 frases, 37.625 tokens.

- Repetições: 953 frases ficaram fora porque já existem na camada anotada ou aparecem mais de uma vez nesses textos. A comparação
  ignora pontuação, acentos e as variações *y/u*, *-reu/-rewu*, *tch/c*. Outras 51 estavam em português.
- Anotação: UDPipe treinado no próprio corpus. No conjunto separado para teste: UPOS e traços 86,2%, lemas 94,5%, UAS 83,6%, LAS
  78,6%. Formas com uma só análise no corpus recebem essa análise; o lema segue o uso manual quando este é constante (90% ou mais).
- Todos os tokens levam `Auto=`; formas que não existiam no corpus levam também `AutoLowConf=Yes` (3.694). As frases são silver.
- `# text_por`: só quando a tradução do trecho tem o mesmo número de frases (1.544). O pareamento é automático, consta em
  `# auto_fields` e tem erros, como em hm-PC.221-1 e hm-BUT.041-7. Nas demais, `# text_por_trecho` traz a tradução do trecho inteiro.
- `# text_source` guarda a frase como está no texto documental, quando a grafia foi ajustada às decisões de FFG (*-rewu*, *boe ji*,
  *nure* e *doge* ligados, sem aspas nem travessões).

*-reu* → *-rewu* nas narrativas da História Mítica (FFG, 30/12/2026): `scripts/apply_rewu_historia_mitica_20261230.py`, registro
`CorBo/validation/rewu_historia_mitica_20261230.tsv`, 111 formas em 72 trechos. Vale também antes de outros sufixos: *kurirewunure*,
*pegarewugere*, *arogiarewudo*, *kiaorewuto*. *-reuji* → *-rewu ji*.

*tagi* pronome tem `Number=Plur|Person=2|PronType=Prs` (FFG, 30/12/2026): `scripts/apply_tagi_prontype_20261230.py`, registro
`CorBo/validation/tagi_prontype_20261230.tsv`; corrigido em Mc 1.17 (silver). Nenhuma frase gold mudou.

## AdugoBiri, revisão de FFG (31/12/2026)

FFG devolveu o corpus editado sobre a cópia de 20/12; 21 frases de AdugoBiri eram novas (lote `corpus_20261231` em
`CorBo/validation/revisao_ffg/`, registro `CorBo/validation/corpus_20261231_revisao_ffg.tsv`): AdugoBiri-2.8.1, 2.8.2 e 19 de
AdugoBiri-2.10. Cinco, que o `main` tinha mudado, foram mescladas campo a campo; os deslizes estão em
`scripts/apply_ffg_ajustes_20261231.py` (registro `CorBo/validation/ffg_ajustes_20261231.tsv`).
- *bureagurudo* (2.10-7): lema *bureaguru*, com `Voice=Cau`; *ukere* (2.8.2): lema *ke*;
- interjeições depois da fala (*no, no, huuu*): a primeira é `discourse` do verbo, as outras `conj`.

Decisões de FFG na mesma data (`scripts/apply_adugobiri_decisoes_20261231.py`, registro
`CorBo/validation/adugobiri_decisoes_20261231.tsv`): os lemas *bureaguru* (*bureagurudo*) e *ke* (*ukere*) valem em todo o corpus;
*Bakororo Ika*, nome de canto, é PROPN + PROPN `flat`, lema *Ika*; *hu* (grito) é X; AdugoBiri-2.10#10, que repetia
2.10-10, foi apagada.

## Sinais repetidos colados (31/12/2026)

Correção mecânica de formato: quando o `# text` tem o mesmo sinal (`.`, `!`, `?`, `*`) repetido sem espaço e o CoNLL-U o
tem em tokens separados, os tokens são juntados (`!` `!` → `!!`), como no resto do corpus e no tokenizador.
`scripts/apply_merge_punct_runs.py`: 3 frases da *História Mítica* (hm-BUT.029-4, hm-AIJF.049-12, hm-AIJF.052-2),
nenhuma gold. Registro: `CorBo/validation/pontuacao_juntada_20261231.tsv`. Erros de validação: 301, como antes.

## Índice zero nas derivadas, *mode*, *=wo* (decisões de FFG, 31/12/2026)

- Posposições de 3SG têm índice zero também em formas derivadas: `0-keje-wu`, `0-tada-wu-ge`, `0-ji=re`, `0-tabo=re`,
  `0-to=re` (planilha do tokenizador; 12 formas).
- *mode* = `modu=re` (*tamode* `ta=modu=re`, *emearutorumode* `e=mearutoru-modu=re`); *-wo* é clítico `=wo`.
- *aidure* `0=aidu=re`, *ainore* `aino=re`, *aiwore* `aiwo=re` (antes `a=idu=re`, `a=ino=re`, `a=iwo=re`).

*boenure* é NOUN, lema *boe*, `Aspect=Prog|Mood=Ind|Number=Sing`, também em boe_ero_08_19, 327-8 e 696-1, que tinham PROPN ou VERB
(decisão de FFG, 30/12/2026; `scripts/fix_boenure_20261230.py`, registro `CorBo/validation/boenure_20261230.tsv`).

## Fila do Editor do CorBo, 12ª integração (31/12/2026)

Pontuação em 334 unidades (21 frases anotadas e 313 textos documentais; registro `CorBo/validation/editor_20261231_editor.tsv`):
`!! !` e `!!` → `!`, `....` → `...`, `.. .` → `...`. Nas frases, o sinal que fica mantém a relação e as marcas `Auto=` que já tinha.

## Fila do Editor do CorBo, 13ª integração (31/12/2026)

Sai o espaço de dentro dos parênteses, `( ` → `(` e ` )` → `)`, em 89 textos documentais e 1 frase anotada (registro
`CorBo/validation/editor_20261231b_editor.tsv`). No mesmo PR, o título *Paje Maria Pedrosa* fica sem acento (FFG).

## Revisão manual de FFG (31/12/2026)

13 frases revistas por FFG (AdugoBiri-2.10-38 e AdugoBiri-2.10#38, com `Mood=Ind|Number=Sing|Person=3` em *jire*, e 11 da História Mítica
e do Pemo–Coqueiro), uma nova (hm-PC.088-1-2, dividida de hm-PC.088-1) e uma apagada (hm-HM001-u196-1). Frases como FFG as enviou em
`CorBo/validation/revisao_ffg_20261231.conllu`; script `scripts/apply_revisao_ffg_20261231.py`, registro
`CorBo/validation/revisao_ffg_20261231.tsv`. Dez frases passam a gold.

## Pontuação repetida (31/12/2026)

O que sobrou da 12ª fila do editor, com o aval de FFG (`scripts/fix_pontuacao_repetida_20261231.py`, registro
`CorBo/validation/pontuacao_repetida_20261231.tsv`): quatro ou mais pontos seguidos → `...` (ficam as duas linhas de preenchimento,
com 50 pontos ou mais) e `!!`, `! !` → `!`, nos textos documentais, nos versos do Boe Eke Roia e nas frases anotadas.

## Revisão manual de FFG (01/01/2027)

16 frases revistas por FFG e uma nova (NT-OCH-Mc-11.33-2, dividida de NT-OCH-Mc-11.33), como ele as enviou em
`CorBo/validation/revisao_ffg_20270101.conllu`. Regras da mesma data (`scripts/apply_revisao_ffg_20270101.py`, registro
`CorBo/validation/revisao_ffg_20270101.tsv`):
- *imedu* é NOUN, lema *ime*, `Number=Sgtv`, como *aredu*, de lema *are* (antes, lema *imedu*; em 43 casos, `Number=Sing` ou sem traço);
- *tugerabararedo* → *tugera bararedo*: *tugera* é NOUN, lema *era*, `obj`; *bararedo* é VERB, lema *barare*, com a relação da palavra
  inteira;
- *jokuji* → *joku ji*: *joku* é NOUN, lema *joku*, `obl`; *ji* é ADP, `case`. Em 335-6, onde a palavra era a raiz, *joku* é a raiz.
- nos textos documentais, *jokuji* → *joku ji* vem da 14ª fila do editor (registro `CorBo/validation/editor_20270101_editor.tsv`).
- *brare-* escreve-se *barare-* e fica separado de *-era*: *tugerabraredo*, *akerabararedo* → *tugera bararedo*, *akera bararedo*;
  *ierabrarere*, *ierabrarewo* → *iera bararere*, *iera bararewo*; em 118 textos documentais e 16 frases anotadas. *bararedo* tem a
  mesma análise em *tugera bararedo*, com a pessoa da forma em *-era*. Nas formas sem *-do*, *iera* (3ª pessoa do singular) e *ekera*
  (3ª do plural) são `nsubj`, como já era em 670-5 e Mc 6.20, e o verbo tem lema *barare* (`scripts/apply_bararedo_20270101.py`,
  registro `CorBo/validation/bararedo_20270101.tsv`).
- em 124-2, *iera barare kuricigore ei*: *kuricigore* é ADV, lema *kuricigo*, com `Mood=Ind`, `advmod` de *barare*; *barare* fica sem
  `Mood` (`scripts/fix_kuricigore_124_2_20270101.py`).

## Revisão manual de FFG (02/01/2027)

- 40 frases revistas em arquivo (boe_ero_02_42, 08_02, 08_03; 111-9; 397-1 a 397-8; 698-17; 710-5; 925 a 931; hm-HM001-u099-7; hm-PAND.018-10) e 6 apagadas (925-23, 925-24, 929-20, 929-21, sem texto; 927-1, 930-5).
- *Joruduwarewudo* "a que sabe": VERB, lema `joruduiwa`, `Gender=Fem|Nomzr=Rel`. *tonaregedu ji*, *tore ji*: NOUN `obl` + ADP `case`.
- *iwigodunure*, *iwogagodunure*, *iwoganure*: lema `bi`. *boeco to* → *boe co to* em boe_ero_08_03 (*boe* `nmod` de *co*). `Voice=ICau` unificado em `CauInc` (*ekudugo*).
- *arodu* (hm-HM001-u099-7) tem o lema `rodu`, 2SG; *kaire* é `obl` dele.
- Script `scripts/apply_revisao_ffg_20270102.py`, frases em `CorBo/validation/revisao_ffg_20270102.conllu`, registro `CorBo/validation/revisao_ffg_20270102.tsv`.

## Raízes: respostas da planilha (02/01/2027)

- Raiz dada por FFG em 12 frases: 590-3 *oiko*, 678-8 *ceedu*, 705-3 *tuwugeje*, 726-2 *pagare*, 735-4 *reorere*, 818-2 *nogwaredurogu*, 856-11 *tado*, 922-4 *Joku* (*Joku kurirewu* PROPN, `flat`), dic_0968 *itoki*, 486-11 *ceeruduiware* (era *ceerudiware*), 812-4 *cewaigodure*, 961-9 *etugu*.
- Por decisão caso a caso, um pronome pode ser raiz (726-2, 856-11).
- 888-8 *Akire are akeno to co akeroguto to*: a raiz é o primeiro *to* (VERB). 678-8 *ceedu* é VERB.
- "Saber": lema `joruduiwa` em todas as formas (*ioruduware*, *aruduiware*, *ceeruduiware*, *eruduwado*…), em lugar de `joruduwa`, `jorudiwa`, `aruduiwa` etc. As derivadas *joruduwadowu(ge)* (lema `joruduwadowu`), *joruduwarewugere* e *joruduiwabokwa* ficam como estavam (a decidir).
- *Joku kurirewu* é PROPN em todo lugar, *kurirewu* `flat`; também *jokukurirewu(ge)*.
- Script `scripts/apply_respostas_20270102.py`, registro `CorBo/validation/respostas_20270102.tsv`.
- BOE-08-003: a letra perdida é *c*, *boe co to*.
- Script `scripts/apply_planilha5_20270102.py`, registro `CorBo/validation/planilha5_20270102.tsv`.

## *je* "rosto" e as pessoas (01/01/2027)

- Paradigma (FFG): *ie* meu rosto, *ae* teu, *je* dele/a, *cee* nosso (excl.), *pae* nosso (incl.), *tae* vosso, *ee* deles/as, *tuie* dele/a(s) mesmo/a(s). NOUN, lema `je`, com a pessoa do índice e `Morph=i=je`, `a=je`, `ce=je`, `pa=je`, `ta=je`, `e=je`.
- Não confundir com *ie* "nome dele" e *ae* ADP. Aplicado antes de *kabi* "lavar" e onde a tradução ou *codo* "pintar" mostra o sentido. *tuie* tem ainda o lema `ja` (a decidir).
- Script `scripts/apply_je_rosto_20270101.py`, registro `CorBo/validation/je_rosto_20270101.tsv`.

## *kabi* é sempre VERB (01/01/2027)

- *kabi* "lavar, limpar" é VERB, lema `kabi`; não existe *kabi* ADP (decisão de FFG). Também *ekabi* (3PL), *ikabi* (1SG). Todo *kabi* tem `Morph=0-kabi`.
- *Icare ure oto kabi*: *kabi* é a raiz, *ure* `nsubj`, *oto* `obj`. Depois de outra oração, *kabi* é `parataxis`; na fala de *ako*, `ccomp`.
- *edo* (e-do, causativo) é `iobj:agent`: *Icare ure edo iage kabi* 'mandou-os limpar', *ure* `nsubj`, *edo* `iobj:agent`.
- *ceru kabi* 'lamber' é um verbo só: *ceru* é o núcleo, *kabi* é `flat`. Em *ire ikeru kabi* (nonato2008 m.40), *ire* é `nsubj`, *ikeru* (`i=keru` 'minha língua', NOUN, lema `eru`) é `obj` e *kabi* é a raiz (decisões de FFG; se *ceru kabi* segue a mesma análise, a confirmar).
- *Tae kabi* (698-17) 'lavai vossos rostos' = `ta=je 0-kabi`: *tae* é NOUN, lema `je` 'rosto', 2PL, `obj` (decisão de FFG).
- Provisória, a confirmar: *nowu to atuie kabi* (424-6, *to* `dep`).
- Script `scripts/apply_kabi_verbo_20270101.py`, registro `CorBo/validation/kabi_verbo_20270101.tsv`.

## Planilha "palavras que faltam" (01/01/2027)

- *oino j* → *oino ji* em boe_ero_02_38, e 11 palavras com a classe dada por FFG. *tai* é ADP, lema `ai`, 2PL; *towu* é ADP, `Nomzr=Rel`.
- *kudawuce* → *kudawu ce*: *kudawu* NOUN `obl`, *ce* ADP `case`, nos textos e nas frases (FFG).
- O nome e *to* "em, para" escrevem-se separados: *pobo to* "na água", *jure to*, *kuruga to*, *kuruguga to*, *nowa to*, *kugaru to* (FFG): nome NOUN `obl`, *to* ADP `case`. Do mesmo modo *pobo towu*, *pobo todu*. *Roiao* é sempre NOUN. Script `scripts/apply_to_separado_20270101.py`, registro `CorBo/validation/to_separado_20270101.tsv`.
- *manoto* → *mano to* "no caeté", *keoto* → *keo to* "no junco": NOUN `obl` + *to* ADP `case` (FFG). Nos cantos da mesma série também *jure to*, *kaia to*, *marido to*, *iwo to*, *roia to*. Também *roiaoji* → *roiao ji* "com o canto roiao", NOUN `obl` + *ji* ADP `case` (`scripts/apply_planilha3_20270101.py`, com mais 6 palavras da planilha).
- *kaire* é *kai* + `=re`: ADP, lema `kai`, `Mood=Ind` (FFG). *ewudore* é NOUN, lema `butore`, 3PL. Script `scripts/apply_planilha4_20270101.py`, registro `CorBo/validation/planilha4_20270101.tsv`.
- *Paje* "nossa mãe" e *Ituie* "minha irmã mais velha" são sempre NOUN (FFG). Script `scripts/apply_planilha2_20270101.py`, registro `CorBo/validation/planilha2_20270101.tsv`.

## *kuricigore* é ADV (01/01/2027)

- ADV, lema `kuricigo`, `Mood=Ind`, também quando é o predicado (*Kare ki kuricigore toro*); aí pode ser raiz (decisão de FFG). Script `scripts/apply_respostas_20270101.py`, registro `CorBo/validation/respostas_20270101.tsv`, com 10 palavras da planilha.

## *-goia* é *koia* (01/01/2027)

- *goia* não existe: é variante de *koia* depois de índice de pessoa. *eigoia* = `e=koia`, *igoia*/*iigoia* = `i=koia`, *ceigoia* = `ce=koia`, *taigoia* = `ta=koia`: ADP, lema `koia`, com a pessoa do índice (decisão de FFG).
- Em *marenaruie eigoia*, *barae eigoia*, o nome é `obl` do verbo e *eigoia* é o `case` dele; sem nome, *igoia* é `obl` do verbo.
- *atu...goia* (276-2, hm-AIJF.062-2) é outra palavra, *atugoia*, NOUN. A decidir: *inagoia*, *egoia*. Script `scripts/apply_koia_flexionado_20270101.py`, registro `CorBo/validation/koia_flexionado_20270101.tsv`.

## Uma só raiz por frase (01/01/2027)

- Quando a frase junta dois turnos (*Inagore…! Akore…!*) ou duas orações, a raiz é o primeiro verbo e o segundo é `parataxis` dele, como já no gold.
- A fala de *ako* é `ccomp`; *moto to* é `obl` do verbo. 65 frases, `scripts/fix_raizes_duplas_20270101.py`, registro `CorBo/validation/raizes_duplas_20270101.tsv`.

## Sons imitados são X (01/01/2027)

- *m* sozinho e outras sílabas que imitam sons (*hu*, *tbr*, *cuku*, *ga*, *no*, *ps*, *pr*…) são X, lema = forma. Reconhecem-se pela pontuação ou pela repetição (regra de FFG).
- Os que já eram INTJ ficam, menos *m*, *hm* e *hmm*, que também são X (FFG).
- Script `scripts/apply_onomatopeias_20270101.py`, registro `CorBo/validation/onomatopeias_20270101.tsv`.

## *bubutuji* → *bubutu ji* (01/01/2027)

- *bubutu* NOUN `obl`, *ji* ADP `case` (decisão de FFG). Script `scripts/apply_bubutuji_20270101.py`, registro `CorBo/validation/bubutuji_20270101.tsv`.

## *Bakororo* em cantos (01/01/2027)

- Nos cantos, *Bako...roro*, *Ba... ko... roro* e *Bako ro ro* são o nome *Bakororo*, PROPN, escrito junto; *roro* não é palavra aí (decisão de FFG).
- Também com vogal cantada no meio: *Bako...ho...ro.ro* (276-2), *Bako... o roro* (FES-16-012).
- Em 397-7, *roro* é som imitado: X.
- Script `scripts/apply_bakororo_20270101.py`, registro `CorBo/validation/bakororo_20270101.tsv`.

## *Marenaruie*, nome de canto (01/01/2027)

- *marena* não existe como palavra. *marenaru* "órfão, pobre" é uma palavra; *marenaruie*, nome de um canto, fica inteira, sem segmentação (decisão de FFG).
- Sílabas separadas pela melodia (*Marena...ruie*, *Mare...na...ru...ie*) escrevem-se juntas, nos textos e nas frases: NOUN, lema `marenaruie`.
- Script `scripts/apply_marenaruie_20270101.py`, registro `CorBo/validation/marenaruie_20270101.tsv`.

- O verso *ei...goia...mai...dodo jetuia...rega* escreve-se *eigoia maidodo jetuiarega*, como nos Cantos fúnebres. Decisão provisória de FFG.
- Foram apagados 33 fragmentos ("#n") que repetiam palavras da frase de origem. Ficam os 4 que têm outras palavras.
- Script `scripts/apply_verso_marenaruie_20270101.py`, registro `CorBo/validation/verso_marenaruie_20270101.tsv`.

## *bato* → *ba to*; planilha de palavras sem classe (01/01/2027)

- *bato* "para a aldeia" escreve-se *ba to*: *ba* NOUN, lema `ba`, `obl` do verbo; *to* ADP, lema `to`, `case` de *ba* (decisão de FFG).
- Continuam *bato*: o nome da mangaba (*bato i*, *bato kuru*, *Bato bogai* em 852-10) e o verbo de *ere bato (pui)* "reunir-se, acampar".
- A classe de 20 palavras sem análise vem da planilha preenchida por FFG; lema e traços são os da mesma forma no corpus.
- Script `scripts/apply_planilha_bato_20270101.py`, registro `CorBo/validation/planilha_bato_20270101.tsv`.
- 752-19 e AET-36-108 também têm *ba to* (`scripts/fix_bato_752_19_20270101.py`). Sem decisão: 853-8 (*batoji*), 681-4 e FES-11-458.

## Erros do validador (01/01/2027)

Decisões de FFG (`scripts/fix_erros_validacao_20270101.py`, registro `CorBo/validation/erros_validacao_20270101.tsv`):
- pontuação e pronome com `nsubj` não podem ser raiz; a raiz é o verbo ou o predicado;
- *pogodawu* escreve-se *pogodawo* (NOUN); *icai* é ADV; *jewu* é DET ou PRON, sempre com `Deixis=Nvis`;
- a letra perdida de *Ko□are* é *c*: *Kocare*, ADV;
- onde havia uma raiz só com outra relação, a relação passa a `root`; três ciclos desfeitos (373-6, 710-5, 986-4); 15 palavras sem
  classe recebem a que têm sempre, ou quase sempre, no corpus.

## Lemas `pega` e `bi`, *-godu* e *t(u)-* (FFG, 02/01/2027)

- *tubegagodu* = *tu-* + *pega* + *-godu*: lema `pega` em todas as formas de *pegagodu*; *tuwigodu* = *tu-* + *bi* + *-godu*: lema `bi`;
  *taguru* = *t-* + *aguru*: lema `aguru`, `Person=3|Reflex=Yes`. Depois de *ce-*, *pa-*, *ta-*, *tu-* a consoante inicial sonoriza (*k* → *g*, *p* → *b*, *t* → *d*); depois de
  qualquer índice, *b* → *w*. Script `scripts/apply_lemas_pega_bi_20270102.py`, registro `CorBo/validation/lemas_pega_bi_20270102.tsv`.
- *-godu* = `Aspect=Inc`; com *-nure*, `IncProg`. Não vale onde *-godu*/*-kodu* é da raiz (*aregodu*, *kodu*, *rekodu*, *rakodu*).
  *t(u)-* = `Person=3|Reflex=Yes`. Script `scripts/apply_godu_inc_tu_reflex_20270102.py`, registro
  `CorBo/validation/godu_inc_tu_reflex_20270102.tsv`.

## Lemas da planilha de FFG (02/01/2027)

550 formas tinham no lema o índice de pessoa ou o sufixo (*tuge*, *emerure*, *kiarigodu*). FFG conferiu os lemas propostos na planilha
`CorBo/validation/planilha_lemas_20270102.tsv`: entre outros, *tuge* = `ke`, *turugadu* = `rugadu`, *amirewu* = `ami`, *ceragojedo* =
`rakoje`, *ereadodure* = `rea`, *ogwarigodure* = `okwari`, *taeruduia* = `jorudu`. Aplicados às palavras automáticas NOUN e VERB por
`scripts/apply_planilha_lemas_20270102.py` (registro `CorBo/validation/lemas_planilha_aplicados_20270102.tsv`), com `Inc`/`IncProg` e
`Person=3|Reflex=Yes` pela regra acima. *eragudure* = `eragu`; *marenaruie* continua uma palavra só, com lema `marenaru` em
todo o corpus (antes `marenaruie`; `scripts/apply_respostas_lemas_20270102.py`). Em aberto: *tugu*, *taodo*.

## A posposição *ji* separada (FFG, 02/01/2027)

- *ji* escreve-se separada da palavra anterior: *paru ji*, *okwa ji*, *Cristo ji*, *tona ji*, *eiwo ji*, *boeto ji*, *onaregedu ji*. Também
  *oto biji*, *okwa biji*, *bakuje biji* (*biji*: ADP, lema `piji`).
- Terminam de fato em *-ji* e ficam inteiras: *piji* e *rekodaji*, também com índice (*epiji*, *ipiji*, *eregodaji*…), *duji* e *kodaji*.
- Em aberto: *inoduji*, *jituji*, *jituduji*; *kejeduji* e parecidas (*kejedu ji* ou *keje duji*?); *tuji*.
- *ji* é ADP, `case` da palavra anterior, que é `obl` (ou guarda a relação da palavra inteira) e tem análise automática.
  Decisões em `CorBo/validation/planilha_ji_20270102.tsv`; script `scripts/apply_ji_separado_20270102.py`, registro
  `CorBo/validation/ji_separado_20270102.tsv` (4.982 textos, 939 frases).
