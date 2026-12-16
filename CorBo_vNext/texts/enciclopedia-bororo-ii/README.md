# Enciclopédia Bororo, vol. II — Lendas

Fonte: ALBISETTI, César; VENTURELLI, Ângelo Jayme. *Enciclopédia Bororo*, vol. II: *Lendas e antropônimos*.
Campo Grande: Museu Regional Dom Bosco, 1969. (Dados bibliográficos a conferir.)

Cada lenda da Enciclopédia tem: introdução; narrativa em português; variantes em prosa; texto bororo interlinear
em frases numeradas (bororo em cima, glosa palavra por palavra embaixo); tradução numerada; notas de rodapé;
legendas de ilustrações.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `transcricao/lendaNN.txt` | transcrição marcada, feita a partir das imagens das páginas (fonte desta coleção) |
| `enciclopedia_ii_parallel.tsv` | uma linha por frase: `source` (forma impressa), `bororo` (ortografia do CorBo), `portuguese` (tradução numerada) |
| `enciclopedia_ii_lendaNN_paralelo.txt` | texto paralelo simples, linha bororo / linha portuguesa |
| `enciclopedia_ii_interlinear.tsv` | células do interlinear: forma impressa, forma normalizada, glosa, nota |
| `enciclopedia_ii_notas.tsv` | notas, com as frases que as chamam |
| `enciclopedia_ii_editorial.tsv` | introdução, narrativa, variantes, cabeçalhos de seção, legendas |
| `enciclopedia_ii_normalizacao.tsv` | forma normalizada × impressa, ocorrências, se já é atestada no CorBo |

Todas as tabelas são geradas por `python scripts/build_enciclopedia_ii.py` (use `--check` para só conferir).
Não as edite à mão: corrija a transcrição e gere de novo.

## Convenções (decisões de FFG, 25/11/2026)

- Bororo sem acentos e sem diacríticos subscritos (ẹ ọ ụ → e o u; k̲ d̲ t̲ → k d t; č → c; ǰ → j).
- Texto paralelo = frase bororo + tradução numerada da Enciclopédia (não as glosas).
- Sem hífens e sem apóstrofos no texto paralelo; *-u* depois de vogal = sufixo *-wu*, também antes de sufixo (*kurireu-re* → *kurirewure*; *ekureu-ge* → *ekurewuge*). Só depois de *a*, *e*, *o*: *kakodiu* (lenda 5), palavra própria da língua das lendas, fica como impressa. Ideofones (*peu*, *cou*, *pou*, *kau*; "f." nas notas) ficam sem *-wu*.
- Nomes próprios ficam como impressos, sem *-wu* (FFG, 26/11/2026): *Aroia Kurireu-re* → *Aroia Kurireure*, *Jakomea Kujagureu*, *Eigawa Enawureu*, *Pogubo Cereu*. Critério do script: palavra com maiúscula inicial que não abre frase, citação ou período. Assim *Aipobureu*, *Ipocereu* e *Pobogoreu-ge* com maiúscula (personagens da lenda 9) ficam como impressos, e *aipobureu* com minúscula (lista de animais) recebe *-wu* (confirmado por FFG). A palavra que abre a frase segue a regra do *-wu*, mesmo que a forma apareça com maiúscula em português (FFG, 01/12/2026: "prefiro com -wu"): *Tuwagowu* (lenda 23, frase 30), *Uwaborewu* (lenda 16, frases 9 e 32), *Batararewu* (lenda 34, frase 4).
- Contrações com apóstrofo que se desfazem (FFG, 26/11/2026): *Adugo-dog'ei* → *Adugodoge ei*; *Adugo-dog'ebo* → *Adugodoge ebo*; *Korog'ebo* → *Koroge ebo*; *arem'ei* → *areme ei*; *Bo'ei* → *Boe ji* (*Bo'ei-boe* → *Boe ji boe*). Generalizado a consoante + *'ei*/*'ebo* (*kugur'ei* → *kugure ei*; *batarareu-g'ei* → *batararewuge ei*; *pa-dugareg'ei* → *padugarege ei*). Vogal + *'ei*: *ki'ei* → *kie ei*; *aro'ei* → *aroe ei* (FFG, 01/12/2026, como na nota 18 da lenda 15); *Aroro'e'bo* → *Aroroe ebo*, como *ime ebo*. Também vogal *e* + *'bo*: *et-ore'bo* → *etore ebo* (FFG, 01/12/2026). Outras formas com apóstrofo (*biag'ai*, *mak'ai*, *in'ai-re*) só perdem o apóstrofo.
- *i-aidu-re* → *itaidure*; *i-aidu-ka-re* → *itaidukare* (FFG, 26/11/2026; como no CorBo).
- Hífens de formas bororo também saem dos títulos e dos textos em português (traduções, narrativa, notas, glosas):
  *Kaiamo-doge* → *Kaiamodoge*, *KAIAMO-DOGE JI-WU BAKARU* → *KAIAMODOGE JIWU BAKARU*. Os hífens do português ficam
  (*cipó-imbé*, *atiraram-se*, *cana-de-vassoura*). A transcrição guarda a forma impressa.
- Formas contraídas que se separam (tabela `SPLIT` no script): *ime'bo*/*im'e'bo* → *ime ebo*; *ipare'bo*/*ipar'e'bo* →
  *ipare ebo*; *mano-to* → *mano to*.
- *nure* e *rogu* se escrevem ligados à palavra anterior (*Boe nure* → *Boenure*; *nogedu rogu* → *nogedurogu*). No interlinear, a célula ligada tem `ligada=1`; no leitor, as glosas aparecem juntas ("menino + (com) pequenez"). Também *rogu* com sufixo (FFG, 01/12/2026): *nogedu rogu-re* → *nogedurogure*; mas *ce* e *ji* ficam separados: *iwabo rogu-ce* → *iwaborogu ce*, *nogedu rogu-ji* → *nogedurogu ji* (FFG, 01/12/2026: "-rogu ce, -rogu ji, -rogure"). *rogu-do* (lenda 14) e *rogu-boe* (lenda 25) ficam ligados (a conferir).
- *ka-re* negativo (*ka* 'não' + *re* indicativo) é sufixo e se liga à palavra anterior (FFG, 01/12/2026): *etaregodu ka-re* → *etaregodukare* (lenda 22), *Boe ka-re!* → *Boekare!*, *modu ka-re* → *modukare*. O script só liga quando a glosa traz "não"; *kare* 'peixes' (plural de *karo*) e *ka-re* "sua moqueação" (lenda 30, frase 129, a conferir) ficam separados. Depois de vírgula *ka-re* fica separado e vai para o relatório (lenda 16, frase 9; lenda 36, frase 36). *karega*, *karegao*, *kareganu* (palavras próprias) e *ka-iagu*, *ka-e*, *ka-do*, *ka-rade* não mudam (a conferir).
- Posposição *-to* escrita separada (FFG, 01/12/2026): *pobo-to* → *pobo to*, *baa-to* → *baa to*; *uwai rogu-to* → *uwairogu to*. Não se separam *e-to* "sua ida" (com o prefixo pessoal *e-*), *a-wajiku-to* (lenda 8, a conferir) nem *-to* seguido de *-re* (*du-to-re* → *dutore*, *paru-to-re* → *parutore*; FFG, 01/12/2026). *-to-wu* separa-se: *baru-to-wu* → *baru towu* (lenda 24; FFG, 01/12/2026: "re é diferente de wu"). *Du-to-wo* (lenda 30, frase 94) fica *Dutowo* (a conferir).
- Nomes bororo dentro do português sem diacríticos (Meriri Poro). Português na ortografia atual (FFG, 01/12/2026; `scripts/ortografia_pt.py`): títulos, traduções, notas, glosas e textos editoriais saem sem o circunflexo diferencial e sem o acento grave de 1943 (*êle* → *ele*, *fêz* → *fez*, *sôbre* → *sobre*, *ESTRÊLAS* → *ESTRELAS*, *sòmente* → *somente*), sem trema (*tranqüilo* → *tranquilo*) e com as mudanças de 1990 (*idéia* → *ideia*, *vôo* → *voo*). Ficam *pôde*, *pôr*, *têm*, *vêm*, a crase e os acentos exigidos hoje (*gêmeos*, *gênio*, *você*). A transcrição guarda a grafia impressa; a lista das 225 formas atualizadas está em `enciclopedia_ii_ortografia.tsv`. Compostos do português (*gaita-colar*, *marmelada-de-cachorro*, *porta-voz*) mantêm o hífen. Os exemplos de erro impresso citados abaixo (sic) estão na grafia original.
- Erros de impressão mantidos (ex.: "aldeia cm"), salvo o hífen entre nome e sobrenome em *Aroia-Kurireu-ji* (lenda 2, frase 45), transcrito *Aroia Kurireu-ji* para não juntar os nomes.
- As notas citam as formas bororo como impressas (com hífens, sem diacríticos).

## Estado

- Lenda 1, *A grande inundação* (pp. 3–23): 65 frases (1–41 texto principal; 42–50 variante 1; 51–65 variante 2),
  38 notas.
- Lenda 2, *Os chefes Baitogogo e Aroia Kurireu lutam contra os Kaiamo-doge* (pp. 25–77; abre o ciclo do chefe
  Baitogogo): 181 frases, 70 notas. As notas 1 e 36 não têm chamada impressa no texto bororo. Divergências do
  original mantidas: nota 16 (*čáči*) × texto (*čái*); nota 40 (*kajéje*) × texto (*bukéje*); *ičái* (frases 57, 95, 138).
- Lenda 3, *Os chefes Baitogogo e Aroia Kurireu embelezam os rios* (pp. 79–89): completa, 19 frases e 13 notas
  (pp. 85–86 transcritas de fotos enviadas por FFG).
- Lenda 4, *O chefe Baitogogo batiza o morro Kudorori* (pp. 91–109): completa, 85 frases (variante 65–85) e
  70 notas; pp. 99–102 transcritas de fotos enviadas por FFG. A nota 55 não tem chamada impressa.
- Lenda 5, *O chefe Baitogogo e as flechas* (pp. 111–117): completa, 15 frases e 17 notas (pp. 111–112 de fotos).
- Lenda 6, *O chefe Baitogogo apodera-se do espírito Aije* (pp. 119–125): completa, 14 frases e 22 notas.
- Lenda 7, *Os chefes Baitogogo e Akaruio Boroge cedem seus poderes* (pp. 127–137): completa, 21 frases e 38 notas
  (a nota 2 não tem chamada impressa). O ideofone *peu* (som do tambor) fica sem *-wu*.
- Lenda 8, *Os chefes Baitogogo e Akaruio Boroge vão chefiar o reino dos mortos* (narrativa pp. 139–142; texto bororo
  pp. 144–182, do arquivo *cut-2.pdf*; p. 143 só com ilustrações; p. 183, com a tradução das frases 168–170 e as
  notas 86–89, do arquivo *cut-3.pdf*): completa, 170 frases e 89 notas. A nota 89 não tem chamada impressa.
  Ideofones *cou* e *peu* sem *-wu*.
- Lenda 9, *Os gêmeos Akaruio Bokodori e Mamuiawuge Eceba* (abre o ciclo do chefe Akaruio Bokodori, p. 185;
  introdução e narrativa pp. 187–191; texto bororo *Bakororo-doge e-ro* pp. 192–255, seções a–k, do arquivo
  *cut-3.pdf*): completa, 217 frases e 112 notas. Divergências do original mantidas:
  - notas 71, 72 e 97 sem chamada própria: a chamada da frase 141 (*podoja-to*) está impressa como (70), a da frase
    192 (primeiro *taci*) como (96), e a frase 142 (*to-iado apo*) não traz chamada;
  - p. 238, frase 158: a última célula traz só as glosas "fará" / "ao.", sem forma bororo (registrado como lacuna);
  - frase 70 *ino* (nas frases paralelas: *oino*); frase 84 *bukeje* (letra inicial falhada na impressão);
    frase 124 *ae* (impresso *ác*); frase 173 célula *u-re* com glosa "sôbre"; frase 22 *i-vidodu* (com *v*);
  - *apekura arege* (frases 94 e 180) × *Apegura Arege* (frases 126 e 128);
  - erros da tradução portuguesa mantidos: "(de) sua) viagem" (26), parêntese aberto em 125, "supergície" (84),
    "palvra" (128), "tue ôlho" (207); glosa "(sou) em mesmo" (55).
  - O ideofone *pou* (pancada) fica sem *-wu*, como *peu* e *cou*.
- Lenda 10, *O chefe Akaruio Bokodori e as tabas bororo* (pp. 257–261): completa, 14 frases e 15 notas.
- Lenda 11, *O chefe Akaruio Bokodori e as onças* (pp. 263–267): completa, 10 frases e 13 notas. Na frase 4 a
  célula *po-to.* tem a glosa "(da) água" (impresso assim).
- Lenda 12, *O chefe Jerigi Otojiwu derrota a tribo dos Koroge* (abre o ciclo do chefe Jerigi Otojiwu; pp. 271–287;
  p. 286 com o fim do texto bororo e metade em branco): completa, 55 frases e 28 notas. Divergências mantidas:
  introdução *Jerigo Otojiwu* e narrativa *Jerigi Otowu* (sic); frase 13 "três" = *pobe ma jewu metuia bokware*
  numa só célula.
- Lenda 13, *O chefe Jerigi Otojiwu generaliza um costume do clã dos Bokodori Ecerae* (pp. 289–299; p. 291 em
  branco): completa, 24 frases e 15 notas. A nota 3 é chamada duas vezes (frases 2 e 10) e a nota 8 duas vezes na
  frase 14, como no original. *Ao Kureuge* e *Kumo-doge* ficam como impressos (sem hífen antes de *-ge*, a regra
  -wu não se aplica); narrativa "travalhavam" e "coupana" (sic).
- Lenda 14, *Lenda do herói Toribugu* (pp. 303–359; intro e narrativa pp. 303–307, texto bororo pp. 308–359):
  completa, 279 frases e 97 notas. Como no original: a frase 265 traz (90) em *Toribugu*, por (89), e a nota 89 fica
  sem chamada; a frase 275 traz (95) em *"taci"*; a p. 332 traz *awu (44)* por (45). As traduções 214 e 223 vêm
  impressas dentro das traduções 213 e 222 e foram separadas. Na frase 162, *tudu-re* está depois de *j'e-to* por causa
  da diagramação; na frase 163 falta *ako-re* no impresso. Sic: narrativa "soberto"; traduções 37 "farezes", 66
  "folha", 99 "Ê se colocou"; nota 29 "onaregedu filho"; glosa "meu imão maior" (frase 216).
- Lenda 15, *O herói Ki Bakororo apodera-se dos espíritos Bokwojeba e Bure Ikabeo* (pp. 363–379; p. 378 só com o
  fim do texto bororo): 50 frases e 33 notas. A narrativa da p. 364 termina sem fechar as aspas da fala (a p. 365 é imagem ou está em branco).
  A nota 3 é chamada quatro vezes (frases 2, 4 e 5) e a nota 25 duas vezes (frases 31 e 35), como no original. Na
  frase 44, a glosa de *e-meru* é "palavra fêz:" (sic); glosa "Sua chagada" (frase 5) e nota 31 "folíodo" (sic).
  *Aroroed'ae* (frase 50) fica *Aroroedae*, sem regra de contração (a conferir por FFG).
- Páginas em branco ou só com imagens, não incluídas nos PDFs (FFG, 01/12/2026): 300–302, 360–362, 365, 380, 382, 385, 497, 512, 518, 520–521, 532, 576, 579, 597, 614, 619, 662, 664, 667, 676, 684, 690, 696, 698 e 708. Pela numeração, faltam páginas com texto: 493 (lenda 22, traduções 57–60 e notas 32–33), 598 (lenda 29, frases 1–5 e começo da 6), 605 (lenda 29, traduções 31–42 e notas 19–24), 611 (lenda 29, traduções 67–72 e notas 35–38), 700 (lenda 35, título do texto bororo e frases 1–6) e 736–738 (resto da lenda 36, frases 105 em diante). O arquivo *cut-8.pdf* (15/12/2026) vai da p. 739 à 851; não traz as pp. 741, 754, 760, 766, 774–776, 781 e 830, em branco ou só com imagens (FFG, 15/12/2026); a p. 815 está em branco. Depois da p. 851 faltam o resto da lenda 43 e as lendas seguintes.
- Lenda 16, *Encontro dos dois chefes Uwaboreu-doge* (pp. 381–399; p. 381 com o título da lenda, introdução e
  narrativa pp. 383–384, texto bororo pp. 386–399): completa, 43 frases e 25 notas. A nota 22 (*u-ke-ji*) não tem
  chamada própria: a frase 38 traz (23) em *u-ke-je*, e a frase 42 traz (23) outra vez.
- Lenda 17, *Excursão do índio Nonogo Pori* (pp. 403–423): completa, 61 frases e 29 notas. Na frase 56, *nure*
  vem depois de vírgula e fica separado.
- Lenda 18, *Origem da gaita-colar, lembrança das almas* (pp. 427–435): completa, 9 frases e 15 notas. Na frase 9
  a célula *tui-edaga, bogai.* está impressa sem glosa. Nota 13 "Jakomea Ekureu" (sic, por Jakomea Okwoda).
- Lenda 19, *Origem dos cães* (pp. 437–449): completa, 31 frases e 34 notas. A nota 7 (*nowu*) não tem chamada.
- Lenda 20, *Origem da coroa de folhas de acumã* (pp. 451–461): completa, 31 frases e 11 notas.
- Lenda 21, *Origem de alguns peixes* (pp. 463–471): completa, 22 frases e 14 notas. Tradução 18 "Bokodori
  Eceare" (sic).
- Lenda 22, *Origem das estrelas e de certos animais* (pp. 473–492): 60 frases; faltam a p. 493 (tradução das
  frases 57–60 e notas 32–33). Tradução 43 "lígua" e 56 "tamaduá" (sic).
- Lenda 23, *Origem do nome das estrelas* (pp. 495–511): 43 frases e 25 notas. A nota 23
  (*Jekurireu, Vênus*) não tem chamada. No início da frase 30, *Tuwagou* recebe
  *-wu* (*Tuwagowu*), como as outras palavras que abrem frase (FFG, 01/12/2026).
- Lenda 24, *Origem dos morros* (pp. 513–517): 8 frases e 4 notas. A nota 3 (*jamedu*) não tem
  chamada.
- Lenda 25, *Origem dos nós dos taquaris e de uma viseira* (pp. 519–531; inclui a estória de Baitogogo e a viseira de
  penas, frases 33–40): 40 frases e 24 notas. 
- Lenda 26, *Origem de certos colares e de alguns vegetais* (pp. 533–563; p. 562 só com o fim do texto bororo):
  completa, 88 frases e 86 notas.
- Lenda 27, *Encontro do tatu-canastra* (pp. 564–575): 37 frases e 14 notas. 
- Lenda 28, *Origem das doenças* (pp. 577–591): 48 frases e 24 notas. Na frase 40, *Bo'ei*
  segue a regra (*Boe ji*).
- Lenda 29, *O macaco Juko cria os civilizados* (abre os *Contos do macaco Juko*, p. 593; pp. 595–613): 70 frases
  (6–75) e 30 notas. Faltam as pp. 598 (frases 1–5 e começo da 6), 605 (traduções 31–42, notas 19–24) e 611
  (traduções 67–72, notas 35–38). A chamada (5) aparece em *"pao"* várias vezes, como no original.
- Lenda 30, *O macaco Juko e a onça Adugo* (pp. 615–661): completa, 145 frases e 87 notas; as frases 128–145 são a
  variante impressa com o título "[Substitui os números de 51 a 54, inclusive]". Na frase 11 a glosa "íno | meu"
  fica como no original.
- Lenda 31, *A onça Adugo e o tamanduá Buke* (abre os *Contos da onça Adugo*; pp. 663–675): completa, 27 frases e
  20 notas.
- Lenda 32, *A onça Adugo e a cigarra Konorigi* (pp. 677–683): completa, 17 frases e 10 notas. A introdução da
  p. 677 termina em "tímidos", sem ponto, como no original.
- Lenda 33, *A onça Adugo e o caracol Ruwo* (pp. 685–689): completa, 15 frases e 9 notas. O texto da nota 7 está
  truncado no original ("i.e., na").
- Lenda 34, *A onça Adugo e a lagartixa Batarareu* (pp. 691–695): completa, 10 frases e 7 notas.
- Lenda 35, *As pombas Metugoe e a viúva* (abre os *Contos das pombas Metugoe*; pp. 697–707): frases 6–24 e
  12 notas; falta a p. 700 (título do texto bororo, frases 1–5 e começo da 6).
- Lenda 36, *As pombas Metugoe e o índio Magurereu* (pp. 709–735): introdução, narrativa completa e texto bororo
  até a frase 104 (notas 1–50); o resto está depois da p. 735, fora dos PDFs enviados. Chamadas numeradas errado
  no original e mantidas: frase 11 *aiwo-re* (18), por (12); frase 67 *tu-ragoja-to* (39), por (36). Tradução 2
  "guru guru" para *goro goro* e nota 10 "Mugurereu" (sic).
- Lenda 37, *A raia Meru* (pp. 739–753): completa, 42 frases e 22 notas. A tradução 10 está corrompida no original
  e a célula *kowuj (20)* sai como impressa.
- Lenda 38, *O menino guloso* (pp. 755–759): completa, 17 frases e 11 notas.
- Lenda 39, *A pedra Tori e a taquara Kado* (pp. 761–765): completa, 13 frases e 11 notas.
- Lenda 40, *Interpretação popular do nome de alguns animais* (pp. 767–773): completa, 18 frases e 9 notas.
- Lenda 41, *A mulher Aturuarodo e o monstro Butoriku* (pp. 777–811): completa, 116 frases e 65 notas. Narrativa
  com as variantes 1 e 2 em prosa; o texto bororo *Butoriku* tem as seções a–c (frases 1–100) e duas variantes
  interlineares: *Variante 1* (frases 101–114, "[Substitui os N.os 4 a 36, inclusive]") e *Variante 2* (frases
  115–116, "[Substitui o N.o 100]"), registradas como seções. Como no original: a frase 4 traz (17) por (7); a frase
  65 traz (16) por (46); a nota 29 não tem chamada; a frase 29 traz (28) duas vezes; a frase 114 chama a nota (66),
  que não está impressa. Na frase 104, *Tu-puredu-/godu-i*, partido na linha, fica *Tu-puredugodu-i* (como
  *puredugodu* no CorBo). Na frase 114 a glosa ",ao) monstro" foi lida "(ao) monstro"; a palavra da nota 55,
  manchada no impresso, foi completada pela frase 99 (*mori-ce*). Sic: tradução 93 "novamentente".
- Lenda 42, *A mulher Cibairago e seu marido Jure* (pp. 813–829; p. 815 em branco): completa, 40 frases e 31 notas.
  *Cobugiwuge* (sub-clã de Cibairago) e *Cebegiwuge* como impressos; a introdução escreve *Butao doge* e a narrativa
  *Butao-doge*. A nota 15 é chamada de novo na frase 12 e a nota 18 nas frases 16–18, como no original.
- Lenda 43, *A mulher Merirodo e seu marido Kuieje Kuri* (pp. 831–851): introdução, narrativa completa e texto bororo
  até a frase 59 (notas 1–35); a frase 59 continua na p. 852, fora do PDF. Como no original: a nota 6 cita
  *tu-gogu iagi*, e o texto traz *j'agi*; a nota 29 é chamada de novo na frase 51 e a nota 32 nas frases 41 e 56; o
  texto da nota 34 termina em "ensinamentos", sem ponto. Sic: nota 9 "é fecundade"; glosa "(d)êles causa semelhante"
  (frase 31); tradução 59 "êle etendeu".
- Contração *awug'e'bo* (lenda 17, frase 9) → *awuge ebo*, como *im'e'bo* → *ime ebo*.
- Transcrição provisória, a conferir por FFG.
