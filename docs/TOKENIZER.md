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
| **`docs/data/tokenizer-v6-site.json`** | **`scripts/build_tokenizer_v6.py`** | **`tokenizer.html`** (recuo para v5 e v4) | **inventário do site**: v5 + análises do `Morph=` do CoNLL-U como confirmadas (`morph`, com `=`, `-` e `0`) + remoção, decidida em planilha, de segmentações de palavras de classe fechada |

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

O fluxo `tokenizer-model.yml` reconstrói `docs/data/tokenizer-v6-site.json` quando o CoNLL-U ou as planilhas mudam.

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
