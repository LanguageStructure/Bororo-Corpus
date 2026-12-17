# Nonato 2008 — frases elicitadas e narrativas

Fonte: NONATO, Rafael Bezerra. *Ainore Boe egore: um estudo descritivo da língua bororo e consequências para a teoria
de caso e concordância*. Dissertação (Mestrado em Linguística), Instituto de Estudos da Linguagem, UNICAMP, Campinas,
27 jan. 2008. Orientadora: Maria Filomena Spatti Sandalo. Financiamento: FAPESP.

- **Apêndice 2 – Frases Elicitadas** (pp. 250–350): sessões de Nonato (set./dez. 2004, ago. 2005, out. 2005 e
  dez. 2007) com Dário (a maior parte), Bruno Tawie, Estevão e Dolor Meri, exportadas do Toolbox (`\ref \tx \mb \gp \ps
  \tp \nt`).
- **Apêndice 3 – Narrativas Analisadas** (pp. 351–364): *História da Pescaria* (Dário Brame) e *História da
  Agricultura*, *História da Anta* e *História dos Pesquisadores* (Zé Upe).

O Apêndice 3 entra no corpus paralelo (coleção *Nonato 2008*, leitor `docs/nonato-2008.html`). Os dois apêndices entram
na camada anotada: estão no `CorBo.conllu` como silver desde 17/12/2026 (ver “Integração” abaixo).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `fonte/nonato2008_apendices_2_3.txt` | texto extraído do PDF da dissertação, sem edição (fonte desta coleção) |
| `nonato2008_registros.tsv` | os 1.595 itens dos dois apêndices: texto da fonte, texto normalizado, `\mb \gp \ps \ph` de Nonato, tradução, notas, julgamento, situação |
| `nonato2008_parallel.tsv` | Apêndice 3, uma linha por frase: `source` (linha `\tx`), `bororo` (normalizado), `portuguese` (`\tp`) |
| `nonato2008_interlinear.tsv` | Apêndice 3: as linhas `\tx \mb \gp \ps` de cada frase, na ordem da fonte |
| `nonato2008_textoNN_paralelo.txt` | texto paralelo simples (linha bororo / linha portuguesa), um por narrativa |
| `nonato2008_normalizacao.tsv` | cada mudança do texto da fonte para o normalizado |

Tudo é gerado por `python3 scripts/build_nonato_2008.py` (`--check` só confere). Não edite as tabelas à mão.

## Como a fonte foi lida

- Linhas sem marcador continuam o campo anterior (quebras de linha do PDF); números de página e cabeçalhos saem.
- Um item = um ou mais `\tx` (com `\mb \gp \ps`) até o `\tp`. Assim as frases longas das narrativas, quebradas em
  vários `\tx`, ficam inteiras.
- `\tp 20-08-05m.114` (p. 338) é um `\ref` mal marcado e é lido como `\ref`.
- Refs com dois itens recebem sufixo (`05-09-04m.44a`, `…44b`); refs repetidas em sessões diferentes recebem `-2`
  (`06-09-04.1-2`, Estevão; `08-12-04.1-2`, Dário). As sessões de 2007 não têm `\ref`: os itens recebem
  `04-12-07m.s1`, `04-12-07t.s1`, `05-12-07.s1`, `07-12-07.s1`… na ordem da fonte.
- 02-09-04.57 repete a mesma frase com outra análise e sem tradução: a segunda análise fica como nota.

## Normalização (só mecânica)

A grafia de Nonato fica como está (*iorudure*, *ioguduba*, *aino*, *bagai*, *adugoji*). Saem os sinais de análise
do texto e muda o trema:

- `_` (índice zero de 3ª pessoa): *_bito* → *bito*, *iwai_ka* → *iwaika* (60 itens);
- ü → u, ö → o, û → u nas sessões de 2007 (decisão de FFG, 17/12/2026);
- hífens e espaços em volta deles: *i- re* → *ire*, *u-wai* → *uwai*, *it-agedu* → *itagedu*;
- Apêndice 2: itens que começam com `*`, `?` ou `??` (julgamento de Nonato/consultor) ficam fora do texto e do
  CoNLL-U (137 itens, lista em `CorBo/validation/nonato2008_fora.tsv`); palavras com `*` no meio de uma lista saem do
  texto (*juko, jukoe, \*jukodoge* → *juko, jukoe*; 6 itens);
- Apêndice 3: `*` marca palavra não analisada por Nonato (glosa `***`) e só o asterisco sai (*\*taratowo* 'trator',
  *\*toce*, *\*aiado*, *\*tu*, *\*kiorore*).

Diferenças de grafia em relação ao CorBo (*aino* × *oino*, *bagai* × *bogai*, posposição colada *adugoji* × *adugo ji*)
**não foram aplicadas**: estão em `CorBo/validation/nonato2008_grafia_propostas.tsv`, coluna `decisao`, para FFG.

## Integração

- `CorBo_vNext/annotations/nonato-2008/nonato2008.conllu`: saída automática de `scripts/annotate_nonato_2008.py`.
- `CorBo_vNext/annotations/nonato-2008/nonato2008_anotado.conllu`: o mesmo com as primeiras correções de FFG.
- `scripts/integrate_nonato_2008.py` acrescentou este último ao `CorBo.conllu` (17/12/2026), como silver, com os
  metadados e as marcas `Auto=` restaurados, XPOS `vt` → `vc` nos causativos de 1sg e ü/ö → u/o. A revisão continua
  no `CorBo.conllu`; os dois arquivos desta pasta não são mais editados.

## A conferir

- 05-09-04m.13 e .14 parecem uma frase só cortada em dois `\ref` (o `\tp` está no .14).
- 2007, 05-12-07.s30: o `\tp` traz uma forma bororo (*erüdüre iwoguidüji*), provavelmente a versão gramatical do item
  com `*`; o item ficou fora.
- Notas `\nt` gerais da sessão (ex. "pogubo é o São Lourenço") ficam presas ao item em que aparecem.
- Direitos: a dissertação é de acesso público na UNICAMP; a redistribuição do texto dos apêndices sob CC BY 4.0
  depende de autorização do autor.
