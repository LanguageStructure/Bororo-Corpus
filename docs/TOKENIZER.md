# Arquivos do tokenizador

Mapa dos arquivos, de onde vêm e quem os usa. Os JSONs em `docs/data/` são **derivados**: corrija as fontes e reconstrua.

| Arquivo | Gerado por | Usado por | Papel |
|---|---|---|---|
| `docs/data/tokenizer-model.json` | `scripts/train_tokenizer.py` (CI: `tokenizer-model.yml`) | `tokenizer.html` | modelo distribucional treinado no CoNLL-U (famílias de lemas, padrões, candidatas) |
| `docs/data/tokenizer-v2.json` | `scripts/build_tokenizer_v2.py` | `tokenizer.html`, `forms.html`, `word.html` | análises conservadoras por forma (`confirmed` / `proposed` / `unanalysed`) e `support` |
| `docs/data/tokenizer-lexicon-v3.json` | revisão manual | v4, v5 | inventário lexical externo com `surface_segments` e `underlying_morphemes` |
| `docs/data/tokenizer-v3.json` | `scripts/integrar_tokenizador_v3.py` | v4 | v2 + `CorBo_vNext/annotations/tokenizer_confirmed_inventory.tsv` |
| `docs/data/tokenizer-v4.json`, `tokenizer-v4-site.json` | integração de 2026-11-18 (sem script no repositório) | v5; recuo do site | v3 + confirmações e `-guraga` |
| `docs/data/tokenizer-v5-site.json` | `scripts/build_tokenizer_v5.py` | v6; recuo do site | v4 + pré-tokenização, `review_status`, suporte, superfície × subjacente, suspeita de português |
| **`docs/data/tokenizer-v6-site.json`** | **`scripts/build_tokenizer_v6.py`** (CI: `build-corbo-indexes.yml`) | **`tokenizer.html`** (recuo para v5 e v4) e **pacote `corbo-tokenizer`** | **inventário do site**: v5 + análises do `Morph=` do CoNLL-U como confirmadas (`morph`, com `=`, `-` e `0`) + decisões das planilhas + todas as formas do corpus documental (as novas como `unanalysed`) |

Relatório do v5: `CorBo/validation/tokenizer_v5_report.json` (formas suspeitas de português, confirmadas não concatenativas, pontuação removida das bordas, caracteres de uso privado).

## v6 (26/11/2026)

`python3 scripts/build_tokenizer_v6.py` (simula) e `--apply` (grava). Relatório: `CorBo/validation/tokenizer_v6_report.json`.

- **`Morph=` do CoNLL-U é a fonte de verdade.** Formas com `Morph=` em tokens anotados à mão (sem `morph` em
  `Auto=`) e uma só análise passam a `confirmed`. A análise vai em `morph` (`e=ako=re`, `0-ji`), os morfemas em
  `underlying_morphemes` e as fatias da grafia em `surface_segments` (ou a segmentação de superfície já
  confirmada, como *egore* `e+go+re`). Registro: `CorBo/validation/tokenizer_v6_morph_AAAAMMDD.tsv`.
  Homógrafos não são generalizados: se a maioria dos tokens da grafia tem outro lema ou outra classe, a forma
  fica de fora e aparece no relatório (ex.: *jii*).
- **Palavras de classe fechada** (ADP, ADV, PRON, DET, SCONJ, CCONJ, PART, INTJ, AUX, NUM em ≥ 80% dos tokens)
  com segmentação não confirmada vão para `CorBo/validation/tokenizer_v6_classe_fechada.tsv`. Só `decisao=remover`
  é aplicado; a coluna `sugestao` é uma heurística (índice pessoal + base e base + `=re` ficam para revisão).
- **Site:** o tokenizador mostra a análise do CoNLL-U quando existe; hipóteses fracas de formas sem análise
  (`productive_attested_stem`) deixam de aparecer como proposta.
- **Avaliação:** `evaluate_tokenizer_gold.py --inventory docs/data/tokenizer-v6-site.json` avalia o inventário do
  site. A planilha gold deve ser anotada sem consultar as análises do tokenizador; as formas do teste já
  confirmadas no desenvolvimento estão em `CorBo/validation/tokenizer_gold_teste_vazamento.tsv` e devem sair do
  teste ou passar para `train`.

## Revisão por frequência (04/12/2026)

`python3 scripts/prepare_tokenizer_frequency_review.py --n 200 --apply` gera
`CorBo/validation/tokenizer_revisao_frequencia.tsv`: as formas mais frequentes do corpus documental ainda sem
segmentação confirmada, com leituras do CoNLL-U, exemplo e uma sugestão heurística na notação do `Morph=`. Com as 200
primeiras, a cobertura confirmada passa de 16% para cerca de 64% dos tokens. Na coluna `decisao`: `ok` (aceita a
sugestão), a análise (`e=ako=re`, `0-tada`, `indivisível`) ou `pular`. O `build_tokenizer_v6.py` aplica as decisões
(`source: ffg_revisao_frequencia`); fronteiras sem tipo (`+`) não são aplicadas e, se a forma tem `Morph=` no CoNLL-U,
vale o CoNLL-U. Formas decididas assim são de desenvolvimento: não entram no teste cego.

O fluxo `build-corbo-indexes.yml` reconstrói `docs/data/tokenizer-v6-site.json` (depois de `build_corpus_indexes.py`)
quando o CoNLL-U, as coleções, as planilhas `tokenizer_revisao_frequencia.tsv` e `tokenizer_v6_classe_fechada.tsv` ou o
próprio script mudam. Até 15/12/2026 nenhum fluxo fazia isso (o `tokenizer-model.yml` só treina o `tokenizer-model.json`).

## Melhorias de 15/12/2026

- **Pré-tokenização igual à do CoNLL-U, no site e no pacote.** Sequências do mesmo sinal (`...`, `..`, `!!`, `***`)
  e `…` são um token; números com separador de milhar (`2.000`) também; palavras com hífen ou apóstrofo internos
  (`ko-go-ri-ga`) ficam inteiras; os caracteres de uso privado do *Boe Ero* ficam à parte, como na maior parte do
  CoNLL-U. A regra está em `docs/tokenizer.html` (`const pattern`) e em `python/corbo_tokenizer` (`TOKEN_RE`).
  `tests/test_pretokenization.py` confere as duas contra os FORM do CoNLL-U (de 92,3% para 97,8% das sentenças
  idênticas) e uma contra a outra (Node). As 270 sentenças que ainda divergem são de dados (`# text` × FORM: *ba to* ×
  *bato*, *ewiapagamodukare* × *ewiapaga modukare*, travessão colado em *-Cio*): lista para decisão em
  `CorBo/validation/pretokenizacao_texto_tokens_20261215.tsv` (`scripts/report_pretokenization_diffs.py`).
- **Pacote no v6.** `corbo-tokenizer` 0.6.0 lê o mesmo inventário do site e escolhe a análise como a página
  (`corboV4Tokens`): análise do `Morph=` quando existe (`Token.morph`, `SegMorph=` na saída CoNLL-U), hipóteses fracas
  não aparecem. Diferença que fica: para formas **fora** do inventário, a página ainda tenta as heurísticas antigas
  (`grammaticalParts`, `productiveParts`); o pacote devolve `unanalysed` com `known=False`.
- **Inventário com todo o corpus documental.** O v6 herdava a lista de formas do v5; as 16.135 formas das coleções
  posteriores (16,6% dos tokens) ficavam fora. Agora entram como `unanalysed` (`category: documentary_corpus`), e
  toda forma tem `doc_frequency`. Na página, essas formas aparecem como "forma reconhecida, sem segmentação" em vez
  das heurísticas antigas.
- **Gerador de sugestões** (`scripts/suggest_tokenizer_segmentations.py`): [prefixo] base [sufixo…], com peças e
  tipos de fronteira aprendidos só das análises confirmadas, bases dos lemas do CoNLL-U, índices pessoais sempre
  proclíticos; fronteira de tipo incerto sai como `+` (ex.: `pemega+do`, porque *-do* causativo e *=do* imperativo
  existem). Não sugere `0-` nem alomorfia. `--eval` deixa cada forma confirmada de fora: das 27 análises
  concatenativas com mais de uma peça, 17 exatas, 7 com as fronteiras certas e o tipo a decidir (`+`), 2 erradas,
  1 sem sugestão. Alimenta a planilha de frequência (colunas `fonte_sugestao` = `gerador` e `alternativas`) quando a
  heurística da planilha não sugere nada; é heurística e precisa de decisão.
- `prepare_tokenizer_frequency_review.py`: decisões tomadas mantêm a sugestão a que se referem (o `ok` não muda de
  sentido quando a planilha é gerada de novo); linhas decididas de formas que saíram do corpus (*aino*) ficam no fim;
  a cobertura acumulada não conta duas vezes as formas já confirmadas.

## Revisão por frequência, 2ª rodada (21/12/2026)

- Lote 1: 52 formas (2,2% dos tokens), gerado com `prepare_tokenizer_frequency_review.py --n 300 --apply`. Atenção: `--n`
  conta também as linhas já decididas da planilha, que sempre ficam; para acrescentar formas novas, `--n` precisa ser
  maior que o número de linhas decididas.
- FFG decidiu 39 formas (32 `ok`, 7 análises próprias: *ewiaga* `e=biaga`, *tamearutorure* `ta=mearutoru=re`,
  *tuginaiwuge* `tu=inoi-wu-ge` (posposição nominalizada), *uo* `u=o`, *emogadure* `e=mogadu=re`, *eda* e *pudabo*
  indivisíveis; *pudabo* talvez ADP recíproca). Cobertura confirmada: 67,4% → 69,1% dos tokens.
- *pegarewuji* e *pemegarewuji* são duas palavras (*pegarewu ji*, *pemegarewu ji*): entram em
  `tokenizer_variantes_graficas.tsv`.
- Em aberto no lote 1 (`pular`): *ko*, *dure*, *tudawuje*, *tagaba*, *nakore*, *tonaregedu* (sem análise); *jodo*, *boekare*,
  *akedudo* (fronteira sem tipo); *dumogadure* e *joruduwadowugebo* (possíveis erros de grafia nos textos).
- Lote 2 (50 formas, 1,7% dos tokens): 34 `ok` e 6 análises de FFG (*taruduwado* `ta=joruduwa-do`, *ewogai* `e=bogai`,
  *itaregodure* `i=aregodu=re`, *makareuge* `maka=re=wu-ge`, *tuibagi* `tu=jipagi`, *tagae* `ta=0-ae`; *pagi* indivisível, PRON). Duas
  palavras (variantes gráficas): *bakaruji* → *bakaru ji*, *paoji* → *pao ji*, *jituji* → *ji tuji* (FFG, 24/12/2026; antes *jitu ji*), *egoino* → *ego oino*
  (*e=ako oino*). Em aberto: *nouia*, *padui* (sem análise); *emearutoruwo*, *turagojedo*, *utugarege* (fronteira sem
  tipo). Cobertura confirmada: 69,1% → 70,5%.
- Fronteiras decididas depois (21/12/2026): *turagojedo* `tu=rakoje-do`, *emearutoruwo* `e=mearutoru-wo`, *akedudo*
  `akedu-do`, *boekare* `boe-ka=re` (NOUN ou VERB, tanto faz), *jodo* indivisível (VERB), *ko* `0-ko` (VERB),
  *tudawuje* `tu=tawuje` (VERB), *tagaba* `ta=kaba` (PRON, lema *bi*), *tonaregedu* `t=onarege=du` (NOUN). Ainda em
  aberto: *dure*, *nakore*, *nouia*, *padui* (sem análise); *utugarege* (fronteira sem tipo);
  *dumogadure* (possível erro de grafia). *joruduwadowugebo* são duas palavras, *joruduwadowuge ebo* (NOUN ADP;
  FFG: `joruduwa-do-wu-ge` + *ebo*), variante gráfica; *joruduwadowuge* passa de `joruduwadowu-ge` a `joruduwa-do-wu-ge`.

- *jituji* (24/12/2026): FFG corrige para *ji tuji*. Os textos-fonte (cerca de 400 ocorrências, quase todas nas
  traduções bíblicas publicadas) ficam com a grafia original; tokenizador, busca e índice leem *ji tuji*. Os 11 tokens
  *jituji* do CoNLL-U ficam para FFG corrigir no editor.

## Composição e linha de análise (15/12/2026)

- **Propostas por composição** (`python/corbo_tokenizer/compose.py`): uma forma sem análise é dividida em uma
  forma confirmada (hospedeira) + sufixos/enclíticos conhecidos, e herda a análise da hospedeira. Ex.: *itaidure*
  `i=aidu=re` dá a hospedeira *itaidu* `i=aidu`; *itaidukare* → `i=aidu-ka=re`; *joruduware* `joruduwa=re` dá
  *joruduwawo* → `joruduwa=wo`. A alomorfia já registrada na hospedeira passa para a forma nova.
  - Hospedeiras: formas confirmadas com 3 letras ou mais e, para as que terminam em `=re`, a forma sem *re*.
  - Sufixos: peças que aparecem depois de uma base (não de um índice pessoal) nas análises confirmadas, com o tipo de
    fronteira da maioria (80%; senão `+`), menos as posposições (`0-ji`…) e o que FFG disse não ser sufixo (`NOT_SUFFIX`: *bo*, 15/12/2026), mais *-ka*
    negativo (FFG, 01/12/2026).
  - Escolha: a hospedeira mais longa, depois a cadeia com menos sufixos. Sempre `proposed`, nunca `confirmed`.
  - O build grava o modelo em `composition` no v6; site e pacote aplicam a mesma regra também a palavras fora do
    inventário (`tests/test_compose_parity.py`). As formas `unanalysed` do inventário já recebem a proposta no build.
- **Linha de análise no site:** cada palavra com análise mostra embaixo a análise na notação do `Morph=`
  (confirmada em cinza; proposta em itálico âmbar).

## Lemas do CoNLL-U nas propostas (31/12/2026)

- **Lemas como hospedeiras da composição:** além das formas confirmadas, os lemas anotados à mão no CoNLL-U (iniciados
  por consoante, terminados em vogal, 3 ou mais tokens, que não se decompõem em hospedeira + sufixo conhecido):
  *kogudo* → `kogu-do`, *tudugarege* → `tuduga=re-ge`. 235 lemas entram.
- **Sufixo com análise:** forma confirmada cuja análise começa por sufixo vira sufixo com a sua análise: *mode* `modu=re`
  → *pegamode* `pega-modu=re`.
- **Indivisível pelo lema:** forma igual ao lema anotado à mão em 90% ou mais de 2 ou mais tokens (fora ADP, X e PUNCT,
  sem *-re* final e sem terminar em sufixo conhecido) recebe a proposta de forma indivisível (`source: conllu_lemma`).
  O site mostra "proposta: forma igual ao lema anotado à mão no CoNLL-U".
- **Avaliação** (`scripts/evaluate_tokenizer_proposals.py`, deixando cada forma confirmada de fora; resultado em
  `CorBo/validation/tokenizer_avaliacao_propostas.json`): composição 103 certas e 16 erradas em 320 formas confirmadas
  com fronteira (precisão 87%; 201 sem proposta); indivisível pelo lema 122 certas e 9 erradas (93%). Mede só as
  propostas, sobre formas já decididas; não é acurácia sobre texto corrido.
- Corpus documental (709.394 tokens): sem análise de 31,3% para 26,5%; propostas de 4,2% para 8,9%; confirmadas 64,2%.

## Variantes gráficas (15/12/2026)

`CorBo/validation/tokenizer_variantes_graficas.tsv` (`variante`, `forma_padrao`, `decisao`): grafias que FFG corrigiu nos
textos (*nou* → *nowu*…). O `build_tokenizer_v6.py` dá à variante a análise e o estado da forma padrão, com
`variant_of`; o site mostra "variante gráfica de …" e o pacote preenche `Token.variant_of`. Forma padrão com duas
palavras (*akoino* → *ako oino*) deixa a variante sem análise.

## Estados de revisão (v5)

| `review_status` | Significado |
|---|---|
| `confirmed` | segmentação confirmada por revisão humana |
| `proposed` | hipótese do modelo, com família lexical de pelo menos 3 ocorrências |
| `proposed_low_support` | hipótese com menos de 3 ocorrências na família; exibida com aviso |
| `unanalysed` | forma reconhecida, sem segmentação registrada |

`lang_suspect: "pt"` é só um indício gráfico (diacríticos; dígrafos *lh, nh, qu, ss, rr*) e inclui empréstimos com morfologia Bororo (*caminhãoto*, *açucarogu*). Não exclui a forma e não é classificação.

## Superfície e subjacente

Algumas análises confirmadas não reconstroem a grafia: `amode → a + modu + re`, `inago → i(n) + ago`. No v5, `underlying_morphemes` guarda a análise e `surface_segments` guarda as fatias da grafia quando são conhecidas (`null` quando não). **Pendente:** registrar as fatias de superfície dessas 10 formas no `tokenizer-lexicon-v3.json`.

## Avaliação

1. Anote `CorBo_vNext/annotations/tokenizer_gold_worksheet_v1.tsv` (gerada por `scripts/prepare_tokenizer_gold_worksheet.py`): preencha `surface_segments` (ex.: `a+ka+re`) e `decision` (`confirmed`, `ambiguous`, `unresolved`, `reject`). A planilha não mostra a análise do modelo.
2. `python3 scripts/evaluate_tokenizer_gold.py --gold CorBo_vNext/annotations/tokenizer_gold_worksheet_v1.tsv --report …` (só o split `test` é pontuado; linhas vazias são ignoradas).
3. Siga [`tokenizer-evaluation-protocol.md`](tokenizer-evaluation-protocol.md) para o congelamento e a revisão cega.
