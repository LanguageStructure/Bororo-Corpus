# CorBo v0.13.0 — notas de lançamento

Data: 30 de dezembro de 2026. DOI desta versão: [10.5281/zenodo.25799316](https://doi.org/10.5281/zenodo.25799316).
DOI de todas as versões: [10.5281/zenodo.12110451](https://doi.org/10.5281/zenodo.12110451).
Versão anterior: v0.12.0, [10.5281/zenodo.25393533](https://doi.org/10.5281/zenodo.25393533).

## O que muda

### Corpus documental: cinco coleções novas

- ***Boe Eke Roia*.** Cantos dos oito clãs, ditados por Frederico Coqueiro e cantados por Antônio Kanajó Brame, recolhidos
  pelo Pe. Gonçalo Ochoa Camargo: 735 estrofes (4.229 versos), 241 paráfrases em bororo corrente, 519 estrofes com
  interpretação em português. Leitor: `docs/boe-ekeroia.html`.
- ***Aroe Etawujedu*.** 40 rituais contados em bororo por Frederico Coqueiro ao Pe. Ochoa (Meruri, 1980–1986): 3.240
  parágrafos e versos. Leitor: `docs/aroe-etawujedu.html`.
- ***Cantos fúnebres*.** 25 documentos, 1.087 estrofes (4.867 versos), 431 com interpretação ou tradução. Inclui o *Roia
  Kurirewu* da *Enciclopédia Bororo* III, com a tradução do Pe. César Albisetti. Leitor: `docs/cantos-funebres.html`.
- ***Cantos festivos*.** 26 documentos, 856 estrofes (4.604 versos), 425 com interpretação. Leitor:
  `docs/cantos-festivos.html`.
- ***Pajé Maria Pedrosa*.** A onça e o tamanduá, narrativa de Maria Pedrosa colhida, transcrita e traduzida por Fabrício
  Ferraz Gerardi e Mariel Kujibo Ekureu: 68 unidades paralelas. Leitor: `docs/paje-maria-pedrosa.html`.

Nos cantos do acervo do Pe. Ochoa, as aspas de repetição e os versos abreviados foram completados e *-reu* passou a
*-rewu*. Cada linha guarda a forma da fonte. Nos *Cantos fúnebres*, os nomes de finados e de seus parentes foram retirados
das notas (`[nome omitido]`).

### Grafia (decisões de FFG)

- *baru to*, *moto to*, *Uu!*, *aeruduw-*, *maku inai*, *eke roia*, *Judeudoge*, *pegarewu ji*, *bapera ji*, *iera ji*,
  *ji tu*, *boe ei*; *rogu* ligado à palavra anterior, com a posposição separada (*tugerogu ji*).
- Sem dois-pontos depois de *ako(re)*, *egore* e *mako*; sem travessões na camada anotada.

### Camada anotada (CoNLL-U)

- **Revisão manual de FFG:** Evangelho de Marcos, Nonato (2008), Jussila-1, AdugoBiri, *Boe Ero*, frases sem verbo e lotes
  de promoção. O gold passa de 1.910 para 2.133 sentenças.
- **Erros de validação:** de 657 para 301.
- **Demonstrativos:** `Deixis` revista (*awu* `Prox`, *nowu* `Med`, *cewu* `Remt`, *jewu* `Nvis`); plurais como PRON.
- *ai*/*ei* são ADP; *Ecerae* é PROPN; lemas unificados por forma.

### Metadados, tokenizador e site

- `CorBo_vNext/metadata/texts.tsv`: uma linha por texto, com narrador, comunidade, data, gênero e referência (em
  preenchimento).
- Tokenizador: segunda rodada da revisão por frequência; a cobertura confirmada dos tokens do corpus documental passa de
  67,4% para 70,9% (medida em 21/12, antes das coleções de cantos).
- Site com desenho próprio, árvores sintáticas redesenhadas e página inicial em inglês igual à portuguesa.

## Números

| Camada | v0.12.0 | v0.13.0 |
|---|---|---|
| Corpus documental: unidades | 24.034 | 30.329 |
| Corpus documental: tokens | 583.187 | 693.254 |
| Formas gráficas distintas | 23.232 | 27.495 |
| Coleções | 42 | 47 |
| Sem textos bíblicos: unidades / tokens | 6.920 / 127.501 | 13.215 / 237.860 |
| Camada anotada: unidades | 14.227 (13.968 tokenizadas + 259 a tokenizar) | 14.234 (13.990 tokenizadas + 244 a tokenizar) |
| Camada anotada: tokens | 101.374 | 101.252 |
| Sentenças gold / silver / a revisar | 1.910 / 11.244 / 814 | 2.133 / 11.226 / 631 |
| Tokens gold | 9.862 | 11.740 |
| Erros de validação | 657 | 301 |

Na camada anotada, 74,6% dos tokens têm algum valor atribuído automaticamente. O número de tokens anotados cai porque sinais
antes separados (como as reticências) passaram a um token só e porque *rogu* foi ligado à palavra anterior.

## Limitações

- Parte das traduções em português da camada anotada está desalinhada e em revisão.
- A camada silver é anotação automática. Os 301 erros de validação estão listados em `CorBo/validation/`.
- Cantos do acervo do Pe. Ochoa: os casos que o script completou ou não resolveu estão nos arquivos `*_conferir.tsv` de cada
  coleção e ainda não foram conferidos.
- *Roia Kurirewu* (*Enciclopédia Bororo* III): faltam na fonte os versos 18 e 152 em bororo.
- *Enciclopédia Bororo II*: faltam as pp. 736–738 e as de 852 em diante.
- *Noções de Catecismo*: a revisão ortográfica está em andamento.
- Mateus 1:12–23 falta na fonte do *Pao Kurirewu Bataru Kurirewu*.

## Licença

CC BY 4.0, com a exceção do diretório `CorBo_vNext/texts/pao-kurirewu-bataru/` e dos dados derivados dele
(CC BY-NC-ND 4.0), como desde a v0.10.1.
