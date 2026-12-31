# Registro de mudanças

Formato inspirado em [Keep a Changelog](https://keepachangelog.com/pt-BR/). As versões publicadas
têm DOI próprio no Zenodo; cite sempre a versão consultada.

## [Não publicado]

### Tokenizador: lemas do CoNLL-U nas propostas (31/12/2026)
- Composição com os lemas anotados à mão como hospedeiras (*kogudo* → `kogu-do`) e com sufixos que têm análise própria
  (*mode* `modu=re` → *pegamode* `pega-modu=re`).
- Proposta de forma indivisível quando a forma é igual ao lema anotado à mão (*Bakororo*, *mano*, *atugo*…): 309 formas.
- Corpus documental: tokens sem análise de 31,3% para 26,5%; com proposta de 4,2% para 8,9%.
- Avaliação reproduzível das propostas (`scripts/evaluate_tokenizer_proposals.py`): composição 87% de precisão,
  indivisível pelo lema 93%, sobre formas já confirmadas.
- Decisões de FFG (31/12): posposições 3SG mantêm o índice zero também nas derivadas (*kejewu* `0-keje-wu`, *tadawu*
  `0-tada-wu`, *jire* `0-ji=re`, *tore* `0-to=re`; 12 formas); *mode* = `modu=re` (*tamode* `ta=modu=re`, *emearutorumode*
  `e=mearutoru-modu=re`); *-wo* é `=wo` (*emearutoruwo*); *aidure* `0=aidu=re`, *ainore* `aino=re`, *aiwore* `aiwo=re`.
- CoNLL-U: `!!` em três frases da *História Mítica* (hm-BUT.029-4, hm-AIJF.049-12, hm-AIJF.052-2) estava em dois tokens;
  juntado como no resto do corpus (`scripts/apply_merge_punct_runs.py`, registro `pontuacao_juntada_20261231.tsv`).
- `corbo-tokenizer` 0.8.0.

- História Mítica, partes que faltavam (`scripts/import_historia_mitica_20261230.py`): *História de Aije e o funeral bororo*
  (77 trechos, AIJF.001–077), partes 2 e 3 de *Parijura mata o monstro Butoriku* (27 trechos novos, BUT.030–059; três que
  já existiam ficam fora do índice) e a abertura em bororo do discurso do Cirilo (CIR.001). `source` guarda a fonte; `reviewed`
  traz *-reu* → *-rewu*. Corpus documental: 31.012 unidades, 709.394 tokens, 28.319 formas, 49 coleções.
- *-reu* → *-rewu* também nas narrativas da História Mítica que já estavam no site: 111 formas em 72 trechos
  (`scripts/apply_rewu_historia_mitica_20261230.py`; FFG, 30/12/2026), com *-reuji* → *-rewu ji*. A fonte fica em `source`;
  `archive_parallel_witnesses.tsv` ganha a coluna `reviewed`, que o índice passa a usar.
- *tagi* em Mc 1.17: `PronType=Plur` → `PronType=Prs` (`scripts/apply_tagi_prontype_20261230.py`; FFG).
- Camada anotada: 4.735 frases da História Mítica (37.625 tokens, 16 coleções) com anotação automática, `sent_id` `hm-…`
  (`scripts/annotate_historia_mitica_20261230.py`), todas no silver; 953 frases que já estavam na camada anotada, ou que se
  repetem, não entraram. Total: 18.969 unidades, 138.881 tokens; gold 2.133 sentenças, silver 15.961, a revisar 631; 301 erros
  de validação, como antes.
- Coleção **Oieigo**: quatro documentos novos do acervo do Pe. Gonçalo Ochoa Camargo (`scripts/build_oieigo_ochoa.py`): *Oieigo
  para o finado Coqueiro* (Garças, 1987), *Oieigo — Garças, 1988*, *Oieigo interpretado* (Frederico Coqueiro, 1986; 66
  paráfrases em bororo corrente com tradução) e *Esquema de nomes para um Oieigo*. São 325 linhas novas. `source` guarda a
  fonte; `reviewed` traz *-reu* → *-rewu* e as demais regras de FFG, sem revisão manual. Casos a conferir em
  `CorBo_vNext/texts/oieigo/ochoa_conferir.tsv`. Os documentos anteriores da coleção não mudam.
- A coleção **Oieigo** inteira (11 documentos, 578 unidades, 12.949 tokens) entra na busca, nas estatísticas, no inventário de
  textos e nos dados do editor (FFG, 30/12/2026). Corpus documental: 30.907 unidades, 706.202 tokens, 27.940 formas, 48 coleções.
- Leitor de Oieigo: paráfrases e indicações da fonte à vista, link direto por documento (`?texto=`) e clique nas palavras
  consertado.

## [0.13.0] — 2026-12-30

Resumo: coleções novas *Boe Eke Roia*, *Aroe Etawujedu*, *Cantos fúnebres*, *Cantos festivos* e *Pajé Maria Pedrosa*;
revisão manual de FFG na camada anotada (Marcos, Nonato, Jussila, AdugoBiri e lotes de promoção ao gold); nove filas de
correções do Editor do CorBo; demonstrativos com `Deixis` revista; site com desenho próprio. Corpus documental: 30.329
unidades, 693.254 tokens, 27.495 formas, 47 coleções (sem os textos bíblicos: 13.215 unidades, 237.860 tokens). Camada
anotada: 14.234 unidades, 101.252 tokens; gold 2.133 sentenças (11.740 tokens), silver 11.226, a revisar 631; 301 erros de
validação. Notas: `docs/RELEASE_NOTES_v0.13.0.md`.

- Camada anotada (PRs #53, #55–#65, #67–#70, #72, #73, #78, #80–#84, #86–#93, #95–#97): validação de 657 para 301 erros;
  gold de 1.910 para 2.133 sentenças; *ai*/*ei* ADP; *cewu* `Deixis=Remt`, *nowu* `Med`, *jewu* `Nvis`; plurais *nowuge*,
  *awuge*, *cewuge* PRON. Detalhes em `docs/ANNOTATION_GUIDE.md`; registros em `CorBo/validation/`.
- Editor do CorBo, 1ª a 9ª filas (PRs #86–#91, #95, #96): grafia e separação de palavras (*baru to*, *moto to*, *Uu!*,
  *aeruduw-*, *rogu* ligado, *eke roia*, *Judeudoge*, *pegarewu ji*, *bapera ji*, *iera ji*, *ji tu*, *boe ei*), sem
  dois-pontos depois de *ako(re)*, *egore* e *mako*, sem travessões.
- Tokenizador (PRs #75–#79): segunda rodada da revisão por frequência; cobertura confirmada de 67,4% para 70,9%.
- Site (PRs #66, #85): página inicial em inglês igual à portuguesa; sistema visual próprio e árvores redesenhadas.

- Novas coleções **Cantos fúnebres** (`CorBo_vNext/texts/cantos-funebres/`, leitor `docs/cantos-funebres.html`) e
  **Cantos festivos** (`CorBo_vNext/texts/cantos-festivos/`, leitor `docs/cantos-festivos.html`), do acervo do Pe. Gonçalo
  Ochoa Camargo: 51 documentos, 1.943 estrofes, 9.471 versos, 856 estrofes com interpretação ou tradução. Importação por
  `scripts/build_cantos_ochoa.py`; IDs `BOR-CORBO-FUN-<documento>-<linha>` e `BOR-CORBO-FES-<documento>-<linha>`. Mesmas
  convenções do Boe Eke Roia; 58 estrofes que já estavam noutra unidade ficam marcadas em `repetido_em` e fora do índice.
  Nomes de finados e de seus parentes retirados das notas e dos `.docx` (`[nome omitido]`; FFG, 30/12/2026).

- Nova coleção **Aroe Etawujedu** (`CorBo_vNext/texts/aroe-etawujedu/`, leitor `docs/aroe-etawujedu.html`): 40 rituais
  contados em bororo por Frederico Coqueiro ao Pe. Gonçalo Ochoa Camargo (Meruri, 1980–1986), 3.240 parágrafos e versos.
  Importação por `scripts/build_aroe_etawujedu.py`; IDs `BOR-CORBO-AET-<ritual>-<linha>`; *-reu* → *-rewu*.

- Nova coleção **Boe Eke Roia** (`CorBo_vNext/texts/boe-ekeroia/`, leitor `docs/boe-ekeroia.html`): cantos dos oito clãs
  bororo, ditados por Frederico Coqueiro (anos 1980), cantados por Antônio Kanajó Brame (2004–2006) e recolhidos pelo
  Pe. Gonçalo Ochoa Camargo. 735 estrofes, 4.229 versos, 241 paráfrases em bororo corrente, 519 estrofes com
  interpretação em português, 188 entradas de vocabulário. Importação por `scripts/build_boe_ekeroia.py`; IDs
  `BOR-CORBO-EKE-<clã>-<estrofe>` (paráfrase: sufixo `-P`). Aspas de repetição expandidas, versos abreviados
  completados, *-reu* → *-rewu*; casos a conferir em `boe_ekeroia_conferir.tsv`.

- Pajé Maria Pedrosa: narradora registrada (Maria Pedrosa); PMP-042 *Duboe* (no PDF, *DyBoe*), por FFG.
- *Ecerae* passa a PROPN em 6 tokens (FFG); *Deu* fica NOUN.

- Nova coleção **Pajé Maria Pedrosa** (a onça e o tamanduá): narrativa colhida, transcrita e traduzida por Fabrício
  Ferraz Gerardi e Mariel Kujibo Ekureu; 68 unidades paralelas Bororo–Português (`BOR-CORBO-PMP-001` a `-068`),
  com leitor próprio (`docs/paje-maria-pedrosa.html`). Ortografia: todo *y* da fonte é *u* (FFG). Fonte e extração em
  `CorBo_vNext/texts/paje-maria-pedrosa/fonte/`; montagem por `scripts/build_paje_maria_pedrosa.py`.

- Metadados por texto: `CorBo_vNext/metadata/texts.tsv`, uma linha por texto (207 textos: 153 só no corpus
  documental, 14 nos dois, 39 só na camada anotada, 1 preparado e ainda fora do site), gerada por
  `scripts/build_text_inventory.py`. O script recalcula as contagens e mantém os campos preenchidos à mão
  (narrador ou autor, comunidade, data, coletor, transcritor, tradutor, modalidade, gênero, referência, licença,
  consentimento, restrições). Primeiro preenchimento por FFG; muitos campos ainda em rascunho.
- Revisão de Nonato (2008), segunda rodada de FFG: 51 sentenças (PR #53).

## [0.12.0] — 2026-12-18

Resumo: coleções novas *Saberes Indígenas na Escola*, *Nonato 2008* e *Noções de Catecismo* (1919); lendas 37–43 da
*Enciclopédia Bororo II*; grafias corrigidas (*pegarewu*, *pemegarewu*, *kurirewu*, *eimejera*, *boe ji*…); revisão
manual de FFG e Nonato (2008) no CoNLL-U; *du-*, *-godu* e *-modu* no `Morph=`; tokenizador com inventário completo e
propostas por composição; módulo de aprendizagem; linguagem ritual no dicionário. Corpus documental: 24.034 unidades,
583.187 tokens, 23.232 formas, 42 coleções (sem os textos bíblicos: 6.920 unidades, 127.501 tokens). Camada anotada:
14.227 unidades, 101.374 tokens; gold 1.910 sentenças (9.862 tokens), silver 11.244, a revisar 814; 657 erros de
validação. Notas: `docs/RELEASE_NOTES_v0.12.0.md`.

### Noções de Catecismo em lingua Boróro, 1919 (18/12/2026)
- Nova coleção *Noções de Catecismo* (`CorBo_vNext/texts/catecismo-1919/`, leitor `docs/catecismo-1919.html`): o
  catecismo da Missão Salesiana (Colônia Sagrado Coração; Cuiabá: Calhão & Filho, 1919), bororo nas páginas pares e
  português nas ímpares. 484 unidades em 14 seções: 232 perguntas, 232 respostas, 15 mandamentos e preceitos numerados
  e 5 parágrafos das orações finais. Transcrição lida das imagens do exemplar digitalizado (pp. 1–137); o apêndice
  datilografado (pp. 138–160, orações só em bororo) não entrou.
- Duas camadas por unidade: o texto impresso (`source`, `portuguese_source`) e a revisão de FFG (`bororo`, com a
  ortografia revista, em andamento; `portuguese`, com a grafia parcialmente atualizada). O site mostra a revisão e,
  como opção, o impresso. Gerada por `scripts/build_catecismo_1919.py`; maiúsculas e minúsculas da revisão que
  voltaram às do impresso ficam em `catecismo_1919_caixa.tsv`.

### Saberes Indígenas na Escola, vol. 1 (17/12/2026)
- Nova coleção *Saberes Indígenas na Escola* (`CorBo_vNext/texts/saberes-indigenas-2019/`, leitor
  `docs/saberes-indigenas.html`): os textos em bororo do livro organizado por Félix Rondon Adugoenau (*Boe Erudu Iware
  Jiboe…*, EdUFMT, 2019), de professoras, professores e alunos de Meruri, Córrego Grande, Piebaga, Tadarimana e Pobore.
  14 textos e 318 unidades: as duas versões do canto *Kuiada Paru* (verso a verso, por metade), frutas do cerrado,
  aves, peixes e animais dos clãs, *Juko Ro* (do *Boe Eno Bakaru*) e o mito narrado por Maria José dos Anjos; 66
  verbetes com a versão em português do próprio livro e a tradução de *Juko Ro*. O alfabeto ilustrado não entrou (FFG).
  Gerada por `scripts/build_saberes_indigenas.py` a partir de uma transcrição marcada, conferida letra a letra com o PDF.
- O mito de Maria José dos Anjos sai de *Textos escritos* (ANJ001, IDs `BOR-CORBO-TE-ANJ001-*`) e passa para esta
  coleção, por parágrafo (`BOR-CORBO-SIE-ANJ-*`).

### Textos escritos: mito narrado por Maria José dos Anjos (17/12/2026)
- *Adugo Rugodui Aredu Maria José Dos Anjos Uwo Pegaji* ("Boe Readodae", mito narrado pela anciã Maria José dos
  Anjos), do livro *Ipie Baga Bororo*, pp. 98–100, entra na coleção *Textos escritos* (ANJ001): 60 frases como
  impressas, sem tradução e com a ortografia ainda não revisada. Os trechos em português do comentário final da
  narradora ficam (FFG) e estão marcados nas notas editoriais.

### Nonato (2008) integrado ao CorBo.conllu (17/12/2026)
- As 1.458 sentenças de Nonato (2008), com as primeiras correções de FFG, entram no `CorBo.conllu` como silver
  (`scripts/integrate_nonato_2008.py`): 5.478 tokens; XPOS `vt` → `vc` nos causativos de 1sg (9 tokens) e ü/ö → u/o
  (57 tokens), por decisão de FFG. Gold inalterado (1.915 sentenças), silver +1.458; erros de validação: 657.

### Nonato (2008): narrativas no corpus paralelo e frases elicitadas em CoNLL-U (17/12/2026)
- Nova coleção *Nonato 2008* (`CorBo_vNext/texts/nonato-2008/`, leitor `docs/nonato-2008.html`): as quatro narrativas
  do Apêndice 3 da dissertação de Rafael Bezerra Nonato (*Ainore Boe egore*, IEL-UNICAMP, 2008; orientadora Maria
  Filomena Spatti Sandalo; FAPESP), *História da Pescaria* (Dário Brame) e *História da Agricultura*, *da Anta* e *dos
  Pesquisadores* (Zé Upe): 155 frases Bororo–Português, com as linhas `\mb \gp \ps` de Nonato. Gerada por
  `scripts/build_nonato_2008.py`.
- CoNLL-U silver dos Apêndices 2 e 3 (`CorBo_vNext/annotations/nonato-2008/nonato2008.conllu`): 1.458 sentenças,
  5.476 tokens, anotadas com UDPipe treinado no CorBo (`scripts/train_udpipe_corbo.py`, `scripts/annotate_nonato_2008.py`);
  0 erros de validação. Ainda fora do `CorBo.conllu`, à espera da decisão de FFG sobre a grafia
  (`CorBo/validation/nonato2008_grafia_propostas.tsv`).

### Enciclopédia Bororo II: lendas 37–43 (15/12/2026)
- Lendas 37–43 (pp. 739–851, arquivo *cut-8.pdf*) transcritas das imagens: *A raia Meru*, *O menino guloso*, *A pedra
  Tori e a taquara Kado*, *Interpretação popular do nome de alguns animais*, *A mulher Aturuarodo e o monstro Butoriku*
  (116 frases e 65 notas, com duas variantes interlineares), *A mulher Cibairago e seu marido Jure* e *A mulher Merirodo
  e seu marido Kuieje Kuri* (até a frase 59; o resto está depois da p. 851). 305 frases novas; a coleção passa a 43
  lendas e 2.452 frases. Faltam as pp. 736–738 (fim da lenda 36); as pp. 741, 754, 760, 766, 774–776, 781 e 830 não
  vieram no PDF (em branco ou só com imagens, FFG). Divergências do impresso no README da coleção.

### Grafias corrigidas também em palavras derivadas (15/12/2026)
- Decisão de FFG: o início de palavras derivadas segue a grafia corrigida (*pemegareuji* → *pemegarewuji*, *kurireuge* →
  *kurirewuge*, *pegareuto* → *pegarewuto*, *eimijeranure* → *eimejeranure*, *pagimijeraji* → *pagimejeraji*). Regras de
  tipo `início` em `tokenizer_variantes_graficas.tsv`; `apply_grafia_variantes.py` passa a tratar também o CoNLL-U
  (FORM, LEMMA e `# text`). 913 trocas nos textos (555 no *Bakaru Maiwu*, 258 no *Pao Kurirewu*, 78 nos JSON bíblicos) e
  3 tokens no CoNLL-U (*pemegarewuie*, *Pemegarewure*, *kurirewure*, lema *kurirewu*; nenhum gold). Erros de validação: 657.

### Tokenizador: revisão das propostas por composição (15/12/2026)
- 85 das 100 propostas por composição mais frequentes confirmadas por FFG (aba Composição), 2 delas corrigidas
  (*ikarerewu* `i=kare=re-wu`, *taiwowo* `ta=aiwo=wo`); *kare* passa a indivisível (antes `ka=re`).
- **Base *aidu*** (FFG): *etaidure* `e=aidu=re` (antes `e=taidu=re`); *itaidukare* `i=aidu-ka=re`, *tagaidure* e
  *taidure* `ta=aidu=re`, *taidu* e *tagaidu* `ta=aidu`, *etaidu* `e=aidu`, *tagaidukare* `ta=aidu-ka=re`,
  *etaidumodukare* `e=aidu-modu-ka=re`. Também *tagaiwodo* `ta=aiwo-do`, *jorubo* indivisível, *pagabo* `pa=kabo`,
  *eregodure* `e=rekodu=re` ("pode ser"). Cobertura confirmada: 67,8% dos tokens. Sem análise: *joruduwadowugebo*.
- **Não existe sufixo *-bo*** (FFG): a composição deixa de usar *bo* como sufixo (`NOT_SUFFIX` em `compose.py`);
  *boebo* → *boe bo* ('penas') nos textos (106 trocas) e no CoNLL-U (6 tokens divididos em *boe* `nmod` + *bo*, como a
  sequência já anotada; `scripts/apply_boebo_split.py`; 4 estavam como PROPN: 835-1, 838-5, 927-2, 970-17).
- ***pegareu* → *pegarewu*** e *pegareuge* → *pegarewuge* nos textos (867 trocas, pela planilha de variantes).

### Tokenizador: composição e linha de análise (15/12/2026)
- **Propostas por composição** (`python/corbo_tokenizer/compose.py`): forma confirmada + sufixos/enclíticos das
  análises confirmadas (*itaidukare* → `i=aidu-ka=re`, *joruduwawo* → `joruduwa=wo`). Valem no inventário (1.207 formas
  passam de sem análise a proposta; tokens sem análise de 31,1% para 28,4%) e, no site e no pacote, também para palavras
  fora dele. Sempre `proposed`. Paridade site × pacote: `tests/test_compose_parity.py`.
- **Site:** a análise na notação do `Morph=` aparece embaixo de cada palavra analisada (confirmada ou proposta).
- `corbo-tokenizer` 0.7.0.

### Tokenizador: revisão por frequência, 2.º bloco (15/12/2026)
- 157 decisões de FFG (planilha de revisão e chat) em `tokenizer_revisao_frequencia.tsv`: as 203 linhas da planilha
  estão decididas. O inventário v6 tem 196 formas decididas; cobertura confirmada do corpus documental de 42,7% para
  62,7% dos tokens. Nenhuma diverge do `Morph=` do CoNLL-U. *-do* final de *pemegado*, *pegado*, *eruduwado*, *kurido*,
  *kado*, *tudo* é sufixo (`pega-do`); *eimejera* = `e=imejera`, *eimejerage* = `e=imejera-ge`, *pemegawo* =
  `pemega=wo`, *aregodumode* = `0=are-godu-modu=re`, *pegareu* = `pega=re-wu`, *pegamode* = `pega-modu=re`, *uwari* =
  `u=bari`, *cei* = `ce=ji`, *cristo* indivisível.
- Bloco 3 da planilha (as 53 formas seguintes): 50 decisões de FFG (ex.: *judeudoge* `judeu-doge`, *tumugudo*
  `tu=mugu-do`, *pagimejera* e *pagimijera* `pa=imejera`, *itaidure* `i=aidu=re`, *ewagai* `e=bagai`). Cobertura
  confirmada: 65,3% dos tokens. *ui* fica sem análise.
- ***boeji* → *boe ji*, *ewiagai* → *ewiaga ji*, *pagimijera* → *pagimejera*** (FFG): 1.026 trocas nos textos pela
  planilha de variantes, que `apply_grafia_variantes.py` passou a ler; `boe-ji` > `boe ji` na *Enciclopédia II*; no
  CoNLL-U, 16 tokens *boeji* divididos em *boe* + *ji* (15 sentenças, nenhuma gold; `scripts/apply_boeji_split.py`).
- **Sufixo *-godu*** (decisão de FFG): `0=are=godu=re` → `0=are-godu=re` e `ce=are=godu=re` → `ce=are-godu=re`
  (335 tokens, 46 sentenças gold; `scripts/apply_godu_suffix.py`; registro `morph_godu_sufixo_20261215.tsv`).
- **Grafias corrigidas nos textos** (decisão de FFG): *nou* → *nowu*, *eimijera(ge)* → *eimejera(ge)*, *pemegareu* →
  *pemegarewu*, *kurireu* → *kurirewu*, *akoino* → *ako oino*, também em nomes e títulos (*Aroe Pemegarewu*, *Pao
  Kurirewu*, *Aroia Kurirewu*): *Pao Kurirewu Bataru Kurirewu* (3.699, texto-fonte adaptado), coluna `reviewed` dos TSV
  (1.405, quase todas no *Bakaru Maiwu*), Coqueiro (18), JSON bíblicos (5) e *Enciclopédia II* (normalização,
  `WU_IN_NAMES`) (`scripts/apply_grafia_variantes.py`; registro `grafia_variantes_20261215.tsv`). As grafias antigas
  ficam no tokenizador como variantes gráficas (`tokenizer_variantes_graficas.tsv`; `variant_of` no v6, no site e no
  pacote).
- **Sufixo *-modu*** (decisão de FFG): no `Morph=`, `kodu=modu=re` → `kodu-modu=re` e `rekodu=modu=re` →
  `rekodu-modu=re` (18 tokens, 4 sentenças gold; `scripts/apply_modu_suffix.py`; registro
  `morph_modu_sufixo_20261215.tsv`); *pemegamode* `pemega-modu=re` confirmada. Erros de validação: 657.

### Tokenizador e *du-* (15/12/2026)
- **Prefixo *du-*** (decisão de FFG): no `Morph=`, `du=keje=re` → `du-keje=re` (153 tokens, 10 sentenças gold) e
  `0-kae_` → `0-kae` (`scripts/apply_du_prefix.py`; registro `morph_du_prefixo_20261215.tsv`). Erros de validação: 657.
- **Pré-tokenização igual à do CoNLL-U** no site e no pacote (`...`, `..`, `!!`, `***`, `2.000` como um token):
  sentenças com tokens idênticos ao CoNLL-U de 92,3% para 97,8% (`tests/test_pretokenization.py`, que também confere
  site × pacote). As 270 restantes são divergências de dados `# text` × FORM, listadas em
  `pretokenizacao_texto_tokens_20261215.tsv` (`scripts/report_pretokenization_diffs.py`).
- **Pacote `corbo-tokenizer` 0.6.0:** inventário v6 (antes v5) e a mesma escolha de análise do site; `Token.morph`;
  licença CC BY 4.0 no `pyproject.toml` (estava CC BY-NC-SA 4.0).
- **Inventário v6 com todas as formas do corpus documental:** +16.135 formas como `unanalysed` (antes fora do
  inventário: 16,6% dos tokens) e `doc_frequency` em todas. O v6 passa a ser reconstruído pelo `build-corbo-indexes.yml`
  (nenhum fluxo o reconstruía).
- **Gerador de sugestões de segmentação** (`scripts/suggest_tokenizer_segmentations.py`), com avaliação deixando cada
  forma confirmada de fora (`--eval`); preenche 35 sugestões novas na planilha de frequência (`fonte_sugestao`).

### CoNLL-U: revisão manual de FFG (13/12/2026)
- A revisão manual de FFG (cópia de 21/11) entra no `CorBo.conllu` por mesclagem em três vias, sem desfazer as
  correções por regra, as decisões posteriores e o Evangelho de Marcos (`scripts/merge_conllu_ffg.py`; detalhes no
  `docs/ANNOTATION_GUIDE.md`). 3.926 sentenças com mudanças de FFG; 132 conflitos listados para conferência.
- Camada anotada: 12.769 unidades (antes 12.771), 95.874 tokens (antes 95.188), 1.910 sentenças gold (antes 1.900),
  9.862 tokens gold (antes 9.802). Erros de validação: 706 → 657.
- Índices, estatísticas, painel lexical, divisões gold/silver e tokenizador v6 regenerados.

### Aprendizagem: percurso por complexidade (09/12/2026)
- Nova `percurso.html`: as frases gold em 9 degraus, com leitura paginada, prática de 10 questões (tradução nos
  dois sentidos, montar a frase, lacuna) e liberação do degrau seguinte com 8 acertos; opção de liberar todos.
- Regras de FFG, calculadas pela árvore gold em `scripts/build_learning_data.py` (`degrau`): 1a sintagma nominal e
  1b predicação nominal (raiz não verbal; 1b se a forma da raiz termina em -re); 2–4 oração verbal simples com 0, 1
  ou 2+ argumentos nucleares (nsubj, obj, iobj; obl não conta); 5 discurso citado (ccomp de *ako*/*mako*);
  6 coordenação/parataxe; 7 outra oração dependente; 8 complexa. Textos dos degraus em
  `CorBo_vNext/learning/degraus.json` (rascunho); saída `docs/data/aprendizagem-degraus.json`.
- Traduções possivelmente deslocadas (1–2 frases) em documentos numerados do Coqueiro: os documentos listados em
  `CorBo_vNext/learning/traducoes_em_revisao.txt` (120, detectados por frases-âncora) ficam fora das atividades com
  tradução (52 frases gold); no percurso aparecem como «tradução em revisão».

### Aprendizagem (07/12/2026)
- **Só frases gold.** Os exercícios sorteavam entre todas as frases de `ud-sentences.json`, inclusive as silver
  (`Auto=`); agora usam somente `splits/CorBo.gold.conllu` (1.900 frases, 1.813 com tradução), em três níveis
  (até 5 palavras, 6 a 10, mais de 10).
- `exercicios.html` reescrita: tradução nos dois sentidos (alternativas de tamanho parecido), montar a frase, lacuna,
  classe de palavra, pessoa do verbo e análise morfológica (alternativas = análises `Morph` atestadas do mesmo lema);
  revisão dos erros, progresso salvo no navegador, atalhos de teclado, link para a análise completa (`ud.html`) e
  painel lexical nas palavras.
- `vocabulario-tematico.html` passa a ser o **Vocabulário**: cartões com repetição espaçada (5 caixas), exercício e
  consulta, a partir do dicionário público inteiro (decisão de FFG); filtros por classe, imagem, nome científico,
  exemplo, registro ritual e morfemas.
- Nova `licoes.html`: 7 lições (pessoa no verbo, -re, posposições, causativo, imperativo, negação, inceptivo) com
  exemplos gold escolhidos pela anotação e prática curta. **Textos em rascunho**, a revisar por FFG
  (`CorBo_vNext/learning/licoes.json`).
- `aprendizagem.html` com percurso sugerido e resumo do progresso; seletor de terminologia (português ou UD) nas
  páginas do módulo; menu "Aprender" com Lições e Vocabulário.
- Dados: `scripts/build_learning_data.py` gera `docs/data/aprendizagem-{frases,vocabulario,licoes}.json`; o fluxo
  `build-corbo-indexes.yml` roda o script depois de `split_gold_silver.py`.

### Dicionário: linguagem ritual/do canto
- 105 formas da linguagem ritual/do canto (Albisetti & Venturelli, *Enciclopédia Bororo* v. II, pp. 273–277),
  vindas do `data/dictionary.tsv` do Boe Enomoto (commit 1370f81), entram no índice público do dicionário como
  entradas próprias, ao lado dos homógrafos comuns (*baka*, *iro*, *marido*…); *aromeri*, *imaiari* e *Orowaribo*
  recebem a marca e o comentário novos. Script `scripts/merge_dictionary_ritual.py`; registro em
  `CorBo/validation/dicionario_linguagem_ritual_20261206.tsv`. O resto do índice não muda.
- O painel lexical mostra essas entradas com o selo "linguagem ritual", a forma comum e a fonte; as expressões
  rituais (*marido koda*, *akuruie eimejera*) aparecem também na primeira palavra. Nos 9 cantos da
  *Enciclopédia Bororo III*, as formas com entrada no painel passam de 246 para 289 (3.083 → 3.787 ocorrências);
  75 formas (1.563 ocorrências) mostram uma entrada ritual.
- `scripts/export_dictionary_public.py` lê também o TSV do Boe Enomoto (número de homônimo em coluna própria) e
  marca o registro ritual pelo comentário; grava o JSON no formato compacto já publicado.

## [0.11.0] — 2026-12-05

Resumo: três coleções novas ou completadas (*Enciclopédia Bororo II*, lendas 1–36; *Textos escritos*;
*Enciclopédia Bororo III*, 9 cantos), o Evangelho de Marcos na camada anotada (silver), a grafia *oino* e o
tokenizador v6. Corpus documental: 22.772 unidades, 567.404 tokens, 22.343 formas, 39 coleções (sem os textos
bíblicos: 5.658 unidades, 112.812 tokens). Camada anotada: 12.771 unidades, 95.188 tokens; gold 1.900 sentenças
(9.802 tokens), silver 9.731, a revisar 880; 706 erros de validação. Notas: `docs/RELEASE_NOTES_v0.11.0.md`.

### Enciclopédia Bororo III · Cantos (05/12/2026)
- Nova coleção **Enciclopédia Bororo III** (`CorBo_vNext/texts/enciclopedia-bororo-iii/`): 9 cantos de caça e pesca
  do vol. III, parte I, da *Enciclopédia Bororo* (Albisetti & Venturelli, 1976), em corpus paralelo preparado por FFG:
  1.116 versos (uma unidade por verso, numerados por estrofe e verso como na edição), com a tradução da edição e os
  metadados e notas de cada canto. Importação por `scripts/build_enciclopedia_iii.py` a partir de
  `source/cantos_bororo.html`; IDs `BOR-CORBO-ENC3-<canto>-<verso>`.
- Ortografia (FFG): o texto bororo perde os apóstrofos (*j'akomema* → *jakomema*, *t'abo* → *tabo*; 333 casos);
  "(bis)", "[bis]" e "(seis vezes)" saem do texto bororo para a coluna `repeticao` (33 casos). Registro em
  `enciclopedia_iii_normalizacao.tsv`.
- Leitor `docs/enciclopedia-bororo-iii.html` (palavras clicáveis, com o painel lexical); entra na busca, nas
  estatísticas e no painel lexical. Índice público: 22.772 unidades, 567.404 tokens, 22.343 formas, 39 coleções.

### Grafia de *oino* (04/12/2026)
- Decisão de FFG: *aino* → *oino*, *inagoino* → *inago oino* (*inago* = `i=ako`), por `scripts/apply_grafia_oino.py`:
  2.608 ocorrências no *Pao Kurirewu Bataru Kurirewu* (texto-fonte adaptado), 53 em outras coleções (coluna `reviewed`) e
  38 no CoNLL-U, onde os 24 tokens *inagoino* foram divididos em *inago* + *oino*. Faltam `coqueiro_parallel.tsv` e três
  JSON bíblicos, que têm alterações locais. Erros de validação: 706, como antes.

### Tokenizador (04/12/2026)
- Planilha de revisão por frequência (`scripts/prepare_tokenizer_frequency_review.py` →
  `CorBo/validation/tokenizer_revisao_frequencia.tsv`): as 200 formas mais frequentes sem segmentação confirmada,
  com sugestões; decididas, levam a cobertura confirmada de 16% para cerca de 64% dos tokens. As decisões entram no
  inventário v6 (`build_tokenizer_v6.py`), que o CI passa a reconstruir quando o CoNLL-U ou as planilhas mudam.
  Primeiro bloco (1–50) decidido por FFG: cobertura confirmada de 16% para cerca de 42%.
- `Morph=` copiado para 285 tokens da mesma (forma, lema, UPOS) de análises manuais (`scripts/harmonize_morph.py`;
  102 sentenças gold, lista no registro `morph_harmonizacao_20261204.tsv`). Erros de validação: 706, como antes.

### Textos escritos
- Nova coleção **Textos escritos** (`CorBo_vNext/texts/textos-escritos/`): textos escritos em Bororo por falantes,
  com crédito ao autor (CC BY 4.0). Primeiro texto: *Bai managajewu, Aroe Ewai (Baito)*, de **Fernando Kudoro**
  ("Produção de texto na Língua Materna"), com ortografia revisada por FFG: 11 parágrafos, 21 frases
  (`scripts/import_textos_escritos.py`; documento original em `source/`). Leitor `docs/textos-escritos.html`;
  entra na busca e nas estatísticas. Tradução para o português a fornecer.
- Kudoro: tradução de FFG para o português (parcial, por blocos de parágrafos) e correções de FFG em §§ 1, 3–10 na coluna `reviewed` (ex.: *remawure*, *Baraere*, *oino*, *Dukodire*,
  *joruduiwado*, *Tugaregere*, *etawararegere*, *Ecerae*, *tuioruduwo*, *barogwa to*, *pogubo to*, *eregadukare*, *bai to boe bugai*, *Iwagududoge*, *Bakoro-ecerae*, *Boenure*, *meri rutu*, *nori kori*, *jaogai*); o texto entregue fica em `source`.

### Camada anotada (CoNLL-U)
- **Evangelho de Marcos** do *Bakaru Maiwu* (749 sentenças, 15.641 tokens) acrescentado ao `CorBo.conllu`
  (`scripts/integrate_marcos_ochoa.py`), como **silver** até a revisão fina. Regras já decididas aplicadas
  (correções seguras, *Boe*/*boe*, causativas, *bito*) e `Morph=` em 2.066 tokens, copiado das análises manuais
  existentes. UPOS de *mil* (NUM), *kr* (INTJ) e *sabactani* (X, `Foreign=Yes`) decididas por FFG.
  Camada anotada: 12.769 unidades, 95.162 tokens; gold sem mudança (1.900 sentenças, 0 erros); silver 9.729;
  a revisar 880; erros de validação: 706, como antes.
- Mc 15:32 e 16:18 divididas em duas sentenças (15.32 e 15.32.2; 16.18 e 16.18-2); Mc 15:34, 15:35, 15:47, 16:1, 16:12 e o título de 16:19 corrigidos por FFG
  (dúvidas abertas em `CorBo/validation/marcos_ochoa_pendencias_20261128.tsv`) (`scripts/apply_sentence_corrections.py`, que aplica sentenças inteiras corrigidas
  guardadas em `CorBo_vNext/annotations/correcoes/`).
- `apply_causative_subjects.py` grava `Morph=<pessoa>-do` (sufixo, decisão de 25/11), não mais `=do`.
- `split_gold_silver.py`: numa sentença com `# auto_annotation` e nenhum token com `Auto=`, todos os tokens
  contam como automáticos na cobertura (`pct_tokens_automatic`); sem isso o Marcos baixava a porcentagem de
  69,9% para 58,5%. Valor atual: 74,3%.

### Documentação
- README: coleção *Enciclopédia Bororo II* na lista de coleções e totais do índice público em 01/12/2026 (21.635 unidades, 559.862 tokens, 21.962 formas). Página Sobre: números de reserva atualizados; `build_statistics_summary.py` passa a mantê-los em dia a cada build.
### Tokenizador
- **Inventário v6** (`scripts/build_tokenizer_v6.py` → `docs/data/tokenizer-v6-site.json`), usado pelo site:
  as 50 formas com `Morph=` manual no CoNLL-U passam a confirmadas, com a análise do CoNLL-U (`=` clítico,
  `-` afixo, `0` zero); 42 delas estavam sem análise ou só propostas no v5 (ex.: *ji*, *tabo*, *kae*, *makore*).
  Confirmadas: 82 → 122.
- Hipóteses fracas deixam de aparecer como proposta no tokenizador (ex.: *mare* `ma+re`, *tada* `ta+da`).
- Planilha `CorBo/validation/tokenizer_v6_classe_fechada.tsv` (254 formas de classe fechada com segmentação não
  confirmada) para decidir o que remover.
- `evaluate_tokenizer_gold.py --inventory` avalia os inventários do site; 45 formas do teste da planilha gold
  já estavam confirmadas no desenvolvimento (`tokenizer_gold_teste_vazamento.tsv`).

### Textos
- *Enciclopédia Bororo II*: lenda 2, *Os chefes Baitogogo e Aroia Kurireu lutam contra os Kaiamo-doge* (pp. 25–77),
  181 frases e 70 notas. Lendas 3 (pp. 79–89), 4 (pp. 91–109), 5 (pp. 111–117), 6 (pp. 119–125), 7 (pp. 127–137), 8 (pp. 139–183) e 9 (pp. 185–255, os gêmeos Akaruio Bokodori e Mamuiawuge Eceba, 217 frases e 112 notas), 10 (pp. 257–261), 11 (pp. 263–267), 12 (pp. 271–287), 13 (pp. 289–299), 14 (pp. 303–359, o herói Toribugu, 279 frases e 97 notas), 15 (pp. 363–379, o herói Ki Bakororo, 50 frases e 33 notas; falta a p. 365) 16 a 22 (pp. 381–492; falta a p. 493) 23 a 29 (pp. 495–613, dos arquivos *cut-5.pdf* e *cut-6.pdf*; lenda 29, *O macaco Juko cria os civilizados*, sem as pp. 598, 605 e 611) e 30 a 36 (pp. 615–735, *cut-6.pdf*: *O macaco Juko e a onça Adugo*, 145 frases e 87 notas; os *Contos da onça Adugo*, lendas 31–34; os *Contos das pombas Metugoe*, lenda 35 sem a p. 700 e lenda 36 até a frase 104, p. 735); páginas que faltavam na digitalização transcritas de fotos. Hífens e apóstrofos de formas bororo também saem dos títulos e textos em português (*Kaiamo-doge* → *Kaiamodoge*). Nomes próprios ficam sem *-wu* (*Aroia Kurireure*); contrações com apóstrofo se desfazem (*Adugo-dog'ei* → *Adugodoge ei*, *Bo'ei* → *Boe ji*); *i-aidu-re* → *itaidure*; *et-ore'bo* → *etore ebo*. Palavra que abre a frase segue a regra do *-wu* (*Tuwagowu*); ideofones sem *-wu* (*peu*, *cou*, *pou*, *kau*). *aro'ei* → *aroe ei*; posposição *-to* separada (*pobo-to* → *pobo to*); *rogu* com sufixo ligado à palavra anterior (*nogedu rogu-re* → *nogedurogure*, *rogu-to* → *...rogu to*, *rogu-ce* → *...rogu ce*, *rogu-ji* → *...rogu ji*); *-to-re* fica ligado (*dutore*) e *-to-wu* se separa (*baru towu*); *ka-re* negativo se liga à palavra anterior (*etaregodu ka-re* → *etaregodukare*, *Boe ka-re* → *Boekare*), mas não *kare* "peixes" (FFG, 01/12/2026). Português dos títulos, traduções, notas, glosas e textos editoriais na ortografia atual (*êle* → *ele*, *fêz* → *fez*, *ESTRÊLAS* → *ESTRELAS*, *sòmente* → *somente*, *tranqüilo* → *tranquilo*, *idéia* → *ideia*; `scripts/ortografia_pt.py`; 216 formas listadas em `enciclopedia_ii_ortografia.tsv`; a transcrição guarda a grafia impressa); compostos do português mantêm o hífen (*gaita-colar*, antes *GAITACOLAR*). `build_enciclopedia_ii.py` reconhece cabeçalhos de ciclo (`@ciclo`) e liga *nure*/*rogu*
  também quando vêm com pontuação.

### Textos
- **Nova coleção *Enciclopédia Bororo II* (Lendas)**, do vol. II da *Enciclopédia Bororo* (Albisetti & Venturelli, 1969).
  Primeira lenda: *A grande inundação* (pp. 3–23), 65 frases bororo com a tradução numerada da Enciclopédia, 38 notas,
  introdução, narrativa e duas variantes. Bororo na ortografia do CorBo (sem diacríticos, sem hífens, *-u* após vogal
  = *-wu*; *nure* e *rogu* ligados à palavra anterior); a forma impressa fica em `source`. Transcrição em `CorBo_vNext/texts/enciclopedia-bororo-ii/transcricao/`,
  tabelas geradas por `scripts/build_enciclopedia_ii.py`; leitor em `docs/enciclopedia-bororo-ii.html` (texto paralelo,
  palavras clicáveis, notas, introdução e narrativa, glosas da Enciclopédia opcionais).

## [0.10.2] — 2026-11-25 · DOI [10.5281/zenodo.24539905](https://doi.org/10.5281/zenodo.24539905)

### Anotação (CoNLL-U)
- **Causativo *-do* como sufixo** (decisão de FFG, 25/11/2026): o marcador causativo é sufixo do índice pessoal,
  não clítico. Os 48 pronomes com `Voice=Cau` (47 frases, 4 gold) passam de `Morph=<pessoa>=do` a
  `Morph=<pessoa>-do` (ex.: *edo* `e-do`); FORM, LEMMA, FEATS e relações não mudam, e o `=do` do imperativo
  (*akaiwodo* `a=aiwo=do`) não é tocado (`scripts/apply_causative_suffix_do.py`; registro em
  `CorBo/validation/causative_do_suffix_20261125.tsv`; PR #18).
- Camada anotada sem outras mudanças: 12.020 unidades, 79.521 tokens, 1.900 sentenças gold, 706 erros de validação.

## [0.10.1] — 2026-11-25 · DOI [10.5281/zenodo.24530404](https://doi.org/10.5281/zenodo.24530404)

### Textos
- Novo Testamento ***Pao Kurirewu Bataru Kurirewu*** (© 2019 Wycliffe Bible Translators), com a ortografia
  adaptada à do CorBo: 7.458 unidades de versículo e 823 títulos de seção em
  `CorBo_vNext/texts/pao-kurirewu-bataru/` (`scripts/import_pao_kurirewu_bataru.py`; relatório em
  `CorBo/validation/pao_kurirewu_bataru_import.tsv`). **Licença própria CC BY-NC-ND 4.0**, indicada no
  diretório, nas páginas e nos downloads; fica fora de `downloads/corbo-parallel.tsv` (CC BY 4.0) e tem
  arquivo próprio, `downloads/pao-kurirewu-bataru.tsv`.
- Leitor `pao-kurirewu-bataru.html` e **comparação paralela** `novo-testamento-paralelo.html`: as duas
  traduções do NT lado a lado, alinhadas por versículo (faixas de versículos agrupadas), com dados compactos
  por livro em `docs/data/nt-parallel/`.
- A nova coleção entra na busca e nas estatísticas do corpus documental (19.488 unidades no total).
- Estatísticas: seletor de **recorte** (todo o corpus, sem textos bíblicos, só textos bíblicos, só NT) para
  formas, n-grams, coleções e diversidade lexical (`statistics.html?recorte=nobib`); a seção "Textos bíblicos"
  inclui as duas traduções do NT. Sem os textos bíblicos: 2.374 unidades, 85.753 tokens, 9.588 formas.
- "Sobre" e página inicial: números do corpus lidos do resumo pré-calculado (antes fixos em 11.207 unidades)
  e menção às duas traduções do NT.

### Site
- Leitores: modo **Texto corrido** (Bororo e português lado a lado) além dos cartões; **vista interlinear**
  (forma, segmentação, glosa automática e link para a árvore) nas 346 unidades com sentença anotada
  (`scripts/build_interlinear.py` → `docs/data/interlinear.json`); pontuação colada à palavra na exibição;
  selo "provisória" único quando vale para todas as unidades (`docs/reader-view.js`).
- Painel lexical: contagem "ocorrências nos textos · com anotação linguística", homógrafos com índice
  sobrescrito, exemplos sem números de linha soltos.
- Página inicial: parágrafo sobre a língua e o povo, busca no topo, frase de exemplo em interlinear,
  coleções revistas (cantos Oieigo, textos bíblicos com AT e NT), ferramentas em três grupos (inclui
  árvores UD, tokenizador, cobertura e downloads) e números pré-calculados em vez de 33 arquivos.
- Glosa `onca_pintada` → `onça_pintada` no CoNLL-U.

### Anotação (CoNLL-U)
- **Causativas:** `=do` é o marcador causativo, clítico hospedado pelo índice pessoal; construção monoclausal com
  um só `nsubj` por verbo. O causado `PRON=do` passa a `iobj:agent` (ou `obl:agent`), com `Morph=<pessoa>=do`
  (`scripts/apply_causative_subjects.py`; 48 tokens em 47 frases, 4 gold).
- ***bito* 'matar':** verbo transitivo, `LEMMA=bito` em todo o paradigma, sem `Voice=Cau`
  (`scripts/apply_bito_lemma.py`; 131 tokens).
- Camada anotada sem outras mudanças: 12.020 unidades, 79.521 tokens, 1.900 sentenças gold, 706 erros de validação.

### Língua, fontes e metadados
- Nome da língua: ***Boe Ewadaru***. O Bororo é a única língua ainda falada da família Bororo; a associação ao
  tronco Macro-Jê foi retirada do site, do JSON-LD e do `.zenodo.json`.
- Proveniência do *Bakaru Maiwu* (Ochoa Camargo 1992) e autoria dos textos do Antigo Testamento (Pe. Ochoa com
  membros da comunidade de Meruri) registradas.
- Página inicial com mapa das terras indígenas Bororo.

### Integração contínua
- "Gerar índices do CorBo" voltou a funcionar: registra todos os arquivos gerados (JSON-LD, sitemap, OLAC,
  downloads) e usa `pull --rebase --autostash`; os fluxos que fazem push na `main` compartilham um grupo de
  `concurrency`.

## [0.10.0] — 2026-11-22 · DOI [10.5281/zenodo.24441715](https://doi.org/10.5281/zenodo.24441715)

### Licença e publicação
- Licença unificada em **CC BY 4.0** (README, site, CITATION.cff, OLAC e Zenodo). Até a v0.9.0 o README indicava CC BY-NC-SA 4.0 e o Zenodo, CC BY 4.0.
- `.zenodo.json`: registro do Zenodo passa a ser do tipo *dataset*; arquivo `LICENSE` adicionado.
- DOI conceitual (todas as versões) usado no site e no README: 10.5281/zenodo.12110451.

### Corpus e anotação
- Validação do CoNLL-U (`scripts/validate_conllu.py`) com relatório por linha e linha de base em CI.
- 7.179 correções automáticas sem ambiguidade (`CorBo/validation/safe_fixes.tsv`); erros de 4.893 para 3.706.
- Decisões de anotação de 21/11/2026: `Boe` (PROPN plural × NOUN singular), sufixo *-go* = `Voice=CauInc`,
  `Aspect=IncProg`, `Number=Sgtv` (singulativo), `dukeje` (SCONJ/`mark` × ADV/`advmod`), citações com `ako`
  (`ccomp` × `parataxis`); XPOS `conj` unificado em `cconj`.
- Camadas derivadas gold (1.778 sentenças) e silver (7.264), lista de revisão e painel de cobertura.
- Rascunho das convenções ortográficas e de normalização (`docs/ORTOGRAFIA.md`), com 7 pontos a decidir.
- Decisões ortográficas de 22/11/2026: só oxítonas de duas ou mais sílabas levam acento, que é mantido
  (lista de revisão em `CorBo/validation/acentos_revisao.tsv`); tokens de pontos reproduzem o `# text`
  (`..`, `...`, `.. .` = `..` + `.`; 408 sentenças); a forma decide `Boe` (PROPN, Plur) × `boe` (NOUN, Sing),
  111 tokens ajustados. Registro em `CorBo/validation/orthography_fixes_20261122.tsv`.
- Terceira rodada (22/11/2026): 15 pontuações com HEAD apontando para si mesmas passam a depender da raiz;
  86 FORMs alinhados ao `# text` (caixa e `_` → `-`). Erros de 824 para 792; gold 1.893 sentenças.
  As 202 sentenças em que texto e tokens divergem de fato estão em `CorBo/validation/texto_tokens_revisao.tsv`
  (`scripts/text_token_worksheet.py`), com coluna de decisão.
- Decisões de FFG sobre texto × tokens (22/11/2026, `scripts/apply_text_token_decisions.py`): *imedage* é o plural
  de *metuia* (21 tokens, `Number=Plur`); segue-se o texto em *paganure* (7); as formas com *oino* separadas são
  as corretas: 43 tokens fundidos divididos (*iroino* → *iro* + *oino*) e 7 textos fundidos separados
  (original em `# text_source`). Erros de 792 para 724; gold 1.894 sentenças.
- *Barogwato*/*Barogwatore* divididos em *barogwa* + *to*/*tore* (33 tokens; 26 textos separados); *Baadojeba*
  corrigido no texto (3); *tagaaregodure* → *tagaregodure* (3); rótulos *ref)*/*refl.)* removidos de 8 entradas
  do dicionário; caixa de 12 FORMs alinhada ao texto. Erros de 724 para 706.
- Busca por morfema passa a usar `Morph=` (de 29 para 28.604 ocorrências).

### Tokenizador
- Inventário v5: pré-tokenização, estado de revisão, suporte baixo, superfície × subjacente, suspeita de português.
- Planilha estratificada de 400 formas para o gold de avaliação; `scripts/compare_segmenters.py`
  (Morfessor, SentencePiece) pronto para quando o gold estiver anotado.
- Pacote Python `corbo-tokenizer` (pasta `python/`) e exportação TSV/JSON/CoNLL-U na página do tokenizador.
- Estado das análises indicado também por sublinhado (não só por cor).

### Site
- Painel lexical único (análise, segmentação, dicionário, exemplos, distribuição), com índice pré-calculado.
- Cabeçalho comum a todas as páginas; versão em inglês (início, sobre, como usar, downloads).
- Página de downloads; link permanente e "sugerir correção" em cada unidade dos leitores.
- Fonte Gentium Book Plus para o texto Bororo; estatísticas com visão geral pré-calculada e composição por tipo de material.
- Árvores UD exportáveis em SVG.
- schema.org/Dataset, `sitemap.xml`, `robots.txt` e registro OLAC (`docs/olac.xml`).
- Correções estruturais (22/11/2026): 303 fragmentos de alta confiança unidos à sentença anterior ou IDs renumerados; 94 fragmentos transformados em sentenças próprias (`<sent_id>#N`, `# text` reconstruído e marcado); FORM alinhado à caixa do `# text` em 1.591 sentenças (1.789 tokens, sobretudo Boe/boe); número de linha da fonte movido do `# text` para `# source_line` em 55 sentenças. Erros de 3.706 para 1.341; gold de 1.778 para 1.875 sentenças. Registros em `CorBo/validation/structural_applied_20261122.tsv` e `text_form_fixes_20261122.tsv`.
- Correções de árvore (22/11/2026, segunda rodada, `scripts/propose_tree_fixes.py`): IDs repetidos renumerados com HEADs remapeados (284 sentenças); DEPREL `root` em 180 sentenças cuja raiz estava rotulada com outra relação (verbos e frases de até duas palavras, como *Ca !*); UPOS preenchido em 42 tokens cuja forma tem classe inequívoca no corpus (`Auto=upos`). Erros de 1.341 para 835; gold 1.888 sentenças. Registro em `CorBo/validation/tree_applied_20261122.tsv`; 150 propostas de confiança média aguardam revisão em `tree_proposals.tsv`; demais erros listados em `manual_review.tsv`.
- Busca por padrão na Concordância: curingas `*` e `?`, expressões regulares `/…/` e lacunas `[]`/`[]{m,n}`; sequências destacadas inteiras.
- Correções: o status do visualizador UD ficava em "Carregando…"; dez leitores bíblicos (Salmos, Amós, Joel etc.) interrompiam o script por causa de um painel antigo inexistente.

### Documentação
- Guia de anotação, inventário de rótulos, mapa do tokenizador, ética e governança, proveniência das sentenças.

## [0.9.0] — 2026-10-17 · DOI [10.5281/zenodo.23441622](https://doi.org/10.5281/zenodo.23441622)
- Atualização do CoNLL-U a partir do arquivo de trabalho de 17/10/2026.
- Reconstrução dos índices públicos, do modelo lexical do tokenizador e do índice gramatical (ver `docs/RELEASE_NOTES_v0.9.0.md`).

## [0.8.0] — 2026-10-06 · DOI [10.5281/zenodo.23187959](https://doi.org/10.5281/zenodo.23187959)
- Índice público ampliado para 10.268 unidades, 242.229 tokens e 17.026 formas.
- Integração de Pemo–Coqueiro (261 unidades), Archive additions (226) e Archive parallel witnesses (305) após colação.
- Visualização UD restrita às sentenças anotadas no CoNLL-U autoritativo.
