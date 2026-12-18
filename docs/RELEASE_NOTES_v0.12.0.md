# CorBo v0.12.0 — notas de lançamento

Data: 18 de dezembro de 2026. DOI desta versão: [10.5281/zenodo.25393533](https://doi.org/10.5281/zenodo.25393533).
DOI de todas as versões: [10.5281/zenodo.12110451](https://doi.org/10.5281/zenodo.12110451).
Versão anterior: v0.11.0, [10.5281/zenodo.24878967](https://doi.org/10.5281/zenodo.24878967).

## O que muda

### Corpus documental: coleções novas e ampliadas

- ***Saberes Indígenas na Escola*, vol. 1.** Os textos em bororo do livro organizado por Félix Rondon Adugoenau
  (*Boe Erudu Iware Jiboe…*, EdUFMT, 2019), de professoras, professores e alunos de Meruri, Córrego Grande, Piebaga,
  Tadarimana e Pobore: 14 textos e 318 unidades. Entre eles estão as duas versões do canto *Kuiada Paru*, textos sobre
  as frutas do cerrado, as aves, os peixes e os animais dos clãs, *Juko Ro* e o mito narrado por Maria José dos Anjos.
  Leitor: `docs/saberes-indigenas.html`.
- ***Nonato 2008*.** As quatro narrativas do Apêndice 3 da dissertação de Rafael Bezerra Nonato (*Ainore Boe egore*,
  IEL-UNICAMP, 2008), com 155 frases Bororo–Português e as linhas de análise do autor. Leitor:
  `docs/nonato-2008.html`.
- ***Noções de Catecismo* (1919).** O catecismo da Missão Salesiana (Cuiabá: Calhão & Filho, 1919), com 484 unidades
  em 14 seções (perguntas e respostas, mandamentos e orações). Cada unidade traz o texto impresso e a revisão
  ortográfica de FFG, ainda em andamento. Leitor: `docs/catecismo-1919.html`.
- ***Enciclopédia Bororo II*.** Entram as lendas 37–43 (pp. 739–851), com 305 frases novas. A coleção passa a 43
  lendas e 2.452 frases.

### Grafia (decisões de FFG)

- Correções aplicadas nos textos e, quando a forma aparece no CoNLL-U, também nele:
  - *pegareu* → *pegarewu*, *pemegareu* → *pemegarewu*, *kurireu* → *kurirewu*, *nou* → *nowu*;
  - *eimijera(ge)* → *eimejera(ge)*, *pagimijera* → *pagimejera*;
  - *akoino* → *ako oino*, *boeji* → *boe ji*, *ewiagai* → *ewiaga ji*, *boebo* → *boe bo*.
- As mesmas correções valem no início de palavras derivadas (*pemegareuji* → *pemegarewuji*).
- As grafias antigas ficam no tokenizador como variantes gráficas.

### Camada anotada (CoNLL-U)

- **Revisão manual de FFG** (cópia de 21/11), mesclada em três vias sem desfazer as correções por regra: 3.926
  sentenças com mudanças de FFG. O gold passa de 1.900 para 1.910 sentenças.
- **Nonato (2008):** 1.458 sentenças silver (Apêndices 2 e 3), com as primeiras correções de FFG.
- **Morfologia (`Morph=`):** prefixo *du-* (`du-keje=re`), sufixos *-godu* (`0=are-godu=re`) e *-modu*
  (`kodu-modu=re`). As sentenças gold alteradas por regra estão nos registros em `CorBo/validation/`.
- Erros de validação: de 706 para 657.

### Tokenizador

- O inventário v6 passa a cobrir todas as formas do corpus documental. Há também propostas por composição (forma
  confirmada + sufixos e enclíticos confirmados) e as decisões de FFG da revisão por frequência e da revisão das
  propostas por composição.
- A cobertura confirmada sobe de cerca de 42% para 67,8% dos tokens do corpus documental.
- A pré-tokenização segue a do CoNLL-U, e o pacote `corbo-tokenizer` chega à versão 0.7.0, sob CC BY 4.0.

### Site

- **Aprendizagem:** exercícios só com frases gold; percurso em 9 degraus de complexidade (`percurso.html`); lições
  (`licoes.html`, textos em rascunho) e vocabulário com repetição espaçada.
- **Dicionário:** 105 formas da linguagem ritual e do canto (Albisetti & Venturelli, vol. II, pp. 273–277), com selo
  próprio no painel lexical.

## Números

| Camada | v0.11.0 | v0.12.0 |
|---|---|---|
| Corpus documental: unidades | 22.772 | 24.034 |
| Corpus documental: tokens | 567.404 | 583.187 |
| Formas gráficas distintas | 22.343 | 23.232 |
| Coleções | 39 | 42 |
| Sem textos bíblicos: unidades / tokens | 5.658 / 112.812 | 6.920 / 127.501 |
| Camada anotada: unidades | 12.771 (12.511 tokenizadas + 260 a tokenizar) | 14.227 (13.968 tokenizadas + 259 a tokenizar) |
| Camada anotada: tokens | 95.188 | 101.374 |
| Sentenças gold / silver / a revisar | 1.900 / 9.731 / 880 | 1.910 / 11.244 / 814 |
| Tokens gold | 9.802 | 9.862 |
| Erros de validação | 706 | 657 |

Na camada anotada, 75,5% dos tokens têm algum valor atribuído automaticamente.

## Limitações

- Parte das traduções em português da camada anotada está desalinhada e em revisão.
- A camada silver é anotação automática. Os 657 erros de validação estão listados em `CorBo/validation/`.
- *Enciclopédia Bororo II*: faltam as pp. 736–738 (fim da lenda 36) e as de 852 em diante (resto da lenda 43 e
  lendas seguintes).
- *Noções de Catecismo*: a revisão ortográfica do bororo está em andamento, e o apêndice datilografado (pp. 138–160)
  não foi incluído.
- *Textos escritos*: a tradução portuguesa do texto de Kudoro é parcial.
- Mateus 1:12–23 falta na fonte do *Pao Kurirewu Bataru Kurirewu*.

## Licença

CC BY 4.0, com a exceção do diretório `CorBo_vNext/texts/pao-kurirewu-bataru/` e dos dados derivados dele
(CC BY-NC-ND 4.0), como desde a v0.10.1.
