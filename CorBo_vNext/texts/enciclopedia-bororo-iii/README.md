# Enciclopédia Bororo, vol. III, parte I — Cantos

Fonte: ALBISETTI, César; VENTURELLI, Ângelo Jayme. *Enciclopédia Bororo*, vol. III, parte I. Campo Grande:
Museu Regional Dom Bosco, 1976.

Corpus paralelo Bororo–Português preparado por FFG a partir da Enciclopédia (`source/cantos_bororo.html`): para
cada canto, título bororo e português, cobertura, metadados e notas da edição, e os versos numerados por estrofe e
verso, com a tradução corrida da edição (sem as glosas interlineares).

| Canto | Título | Versos | Páginas |
|---|---|---|---|
| 1 | Kie Eparu (1.º) — Canto para o Início da Caçada à Anta | 235 | 1–47 |
| 2 | Kie Eparu (2.º) | 164 | 49– (a conferir) |
| 3 | Kie Eparu (3.º) | 59 | 89–101 |
| 4 | Barege Eparu — Caçada a Animais Bravios | 139 | 103–139 |
| 5 | Okiwoe Eparu — Caçada às Capivaras | 71 | 141–157 |
| 6 | Kare Eparu (1.º) — Pescaria | 50 | 159–169 |
| 7 | Kare Eparu (2.º) | 56 | 171– (a conferir) |
| 8 | Kare Eparu (3.º) | 244 | (a conferir) |
| 9 | Joru Mugu Paru — Caçada com Fogo | 98 | 243– (a conferir) |

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `source/cantos_bororo.html` | fonte desta coleção (não editar aqui sem gerar de novo as tabelas) |
| `enciclopedia_iii_parallel.tsv` | um verso por linha: `source` (como na fonte), `bororo` (ortografia do CorBo), `repeticao`, `portuguese`, `editorial_note` |
| `enciclopedia_iii_cantos.tsv` | um canto por linha: título, subtítulo, cobertura indicada na fonte, páginas, versos, estrofes, `confere` (divergência entre a cobertura indicada e os versos presentes), metadados (parágrafos separados por ` ¶ `) |
| `enciclopedia_iii_normalizacao.tsv` | cada mudança no texto bororo: forma da fonte, forma do CorBo, regra |
| `enciclopedia_iii_cantoNN_paralelo.txt` | texto paralelo simples, verso bororo / verso português |

Todas as tabelas são geradas por `python scripts/build_enciclopedia_iii.py --apply` (sem `--apply`, só simula).
Não as edite à mão: corrija a fonte e gere de novo.

## Convenções (FFG, 05/12/2026)

- Sem apóstrofos no texto bororo: *j'akomema* → *jakomema*, *j'eture* → *jeture*, *t'abo* → *tabo*, *c'edo* →
  *cedo*, *tag'ogea* → *tagogea*. As formas resultantes são as já usadas no CorBo (*tabo*, *jeture*, *jore*). Nos
  metadados sai só o apóstrofo das formas bororo citadas; *d'água* fica.
- "(bis)", "[bis]" e "(seis vezes)" são indicações da edição: saem do texto bororo e vão para a coluna `repeticao`.
- Uma unidade por verso; IDs `BOR-CORBO-ENC3-<canto>-<verso>`, com o ID da fonte (`EB3-…`) em `source_id`.
- Canto 3: a estrofe II repete integralmente a I, sem nova numeração; fica como nota editorial depois do verso 11.
- Divergências da edição mantidas (numeração de estrofes, traduções repetidas, "com és" no verso 1-142, "baruho" no
  1-66 etc.; ver os metadados de cada canto).
