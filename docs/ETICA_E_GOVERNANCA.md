# Ética, consentimento e governança dos dados

> **Estado: modelo a preencher.** Este documento foi estruturado para o CorBo, mas
> **nenhuma informação factual foi presumida**. Todos os trechos entre
> **[A PREENCHER: …]** dependem de informações que só o responsável pelo projeto
> (e, quando for o caso, a comunidade Boe) pode fornecer. Até ser preenchido, não
> deve ser citado como declaração do projeto.

## 1. A língua e a comunidade

O Boe-Bororo (ISO 639-3 `bor`) é falado pelo povo Boe em Mato Grosso, Brasil. O CorBo é desenvolvido no âmbito da iniciativa **Boe eno moto**.

- Comunidades envolvidas: Aldeia Meruri (TI Meruri), Tadarimana e Córrego Grande.
- Parceiros Boe do projeto: Mariel Kujibo Ekureu e Fernando Kudoro (parceiros, não autores dos materiais).
- Associações, lideranças ou escolas com que o projeto se relaciona: **[A PREENCHER]**
- Como a comunidade é informada sobre o uso e a publicação dos dados: **[A PREENCHER]**

## 2. Origem dos materiais e base de publicação

Os autores do Boe Ero (*Vida Bororo*) e de outros materiais do corpus são missionários salesianos que viveram em Meruri. A **Missão Salesiana é parceira do projeto**. Não há restrições de circulação para os materiais do corpus.

A coluna "O que o repositório registra" foi preenchida a partir de `CorBo_vNext/metadata/collections.tsv`, `CorBo_vNext/source-manifest/` e do README; as demais colunas dependem do responsável pelo projeto.

| Material | O que o repositório registra | Base para publicação | Restrições |
|---|---|---|---|
| Bakarudoge | coleção narrativa; Frederico Coqueiro; Meruri; ca. 1982–1984 | **[A PREENCHER]** | nenhuma |
| Coqueiro | compilação Bororo–Português autobiográfica/histórica, 34 seções (`CorBo/Corpus_Files/biografia/`) | **[A PREENCHER]** | nenhuma |
| Boe Ero – *Vida Bororo* | obra publicada de autoria de missionários salesianos que viveram em Meruri; 8 textos, 276 registros paralelos | parceria com a Missão Salesiana | nenhuma |
| História Mítica, Adugo Biri, Marigudu, Kleber–Tiago | textos narrativos e de discurso, com testemunhos paralelos | **[A PREENCHER]** | nenhuma |
| Materiais de arquivo (Pemo–Coqueiro, Archive additions, Archive parallel witnesses) | 18 arquivos TXT de um arquivo Bororo local, triados em `archive_source_triage.tsv`; *História de Aije e o funeral bororo* (`AijeFuneral.txt`): publicação autorizada por FFG em 30/12/2026 | **[A PREENCHER: acervo de origem, autorização ou domínio público]** | nenhuma |
| Bakaru Maiwu (Novo Testamento) | OCHOA CAMARGO, Gonçalo, SDB (Gonçalo Ochoa C. Cibaeikare). *Bakaru Maiwu: Novo Testamento em língua bororo*. Campo Grande: Missão Salesiana de Mato Grosso; FUCMT, 1992. 450 p. (`CorBo_vNext/texts/bakaru-maiwu/README.md`) | obra publicada pela Missão Salesiana de Mato Grosso, parceira do projeto. **[A CONFIRMAR: autorização da Missão Salesiana para redistribuição sob CC BY 4.0]** | nenhuma |
| Textos bíblicos (Antigo Testamento) | tradução do Pe. Gonçalo Ochoa Camargo, SDB, com membros da comunidade de Meruri; arquivos `*_2-orthophon.txt` em `CorBo/Corpus_Files/bíblia/` (`CorBo_vNext/texts/biblicos/README.md`) | trabalho salesiano (Missão Salesiana, parceira do projeto). **[A CONFIRMAR: dados de publicação e autorização para redistribuição sob CC BY 4.0]** | nenhuma |
| Cantos rituais: Roia Kurirewu, Ekeroia, Oieigo | Boe Eke Roia: 735 estrofes, publicação autorizada por FFG em 28/12/2026; casos a conferir listados na coleção. Aroe Etawujedu (40 rituais, Frederico Coqueiro): publicação autorizada por FFG em 28/12/2026. Cantos fúnebres (25 documentos) e Cantos festivos (26 documentos) e quatro documentos de Oieigo, acervo do Pe. Gonçalo Ochoa Camargo: publicação autorizada por FFG em 28/12/2026 | **[A PREENCHER]** | nenhuma |
| Etnobotânica e fauna | vocabulário temático só publica entradas expressamente autorizadas, com planilha fora do repositório (`docs/VOCABULARIO_TEMATICO.md`) | **[A PREENCHER]** | conforme autorização por entrada |
| Sentenças anotadas sem coleção identificada (10.550 com ID numérico, 971 `dic_`) — dados a fornecer pelo autor | origem não registrada no repositório (ver `CorBo/validation/sent_id_groups.tsv`) | **[A PREENCHER]** | nenhuma |

## 3. Consentimento

- Procedimento de consentimento usado no trabalho de campo: consentimento **oral**. Está prevista a obtenção de consentimento por escrito. **[A PREENCHER: idioma, quem registrou e onde o registro fica arquivado]**
- Aprovação ética institucional, se houver (comitê, número do parecer, instituição): **[A PREENCHER ou "não se aplica", com justificativa]**
- Autorizações de órgãos competentes, se aplicável: **[A PREENCHER]**
- Identificação de falantes: **[A PREENCHER: nomes publicados com autorização / pseudônimos / anonimização]**
- Como um falante ou a comunidade pode pedir retirada ou restrição de um material: **[A PREENCHER: contato e procedimento]**

## 4. Princípios de governança

O projeto se orienta por:

- **FAIR** — dados localizáveis, acessíveis, interoperáveis e reutilizáveis: DOI por versão no Zenodo, formato CoNLL-U, metadados e licença explícitos;
- **CARE** (Global Indigenous Data Alliance) — *Collective benefit*, *Authority to control*, *Responsibility*, *Ethics*. Como o projeto os aplica: **[A PREENCHER: p. ex. retorno de materiais às escolas, decisões de publicação tomadas com a comunidade, uso didático]**.

Práticas já adotadas no repositório:

- a fonte documental não é alterada; correções e análises ficam em camadas separadas;
- o vocabulário temático só é publicado com autorização expressa por entrada, a partir de planilha mantida fora do repositório;
- coleções com revisão humana pendente só são publicadas com autorização de FFG e com a indicação "em preparação" (ex.: Boe Eke Roia);
- o gerador experimental não produz Bororo livremente: só realiza combinações licenciadas por análise humana.

## 5. Licença e usos

Dados e conteúdos sob **CC BY 4.0**, salvo indicação específica. Não há itens de acesso restrito. **[A PREENCHER: a comunidade foi consultada sobre a licença? Há usos que o projeto pede que não sejam feitos?]**

## 6. Créditos

- Mariel Kujibo Ekureu — parceiro do projeto
- Fernando Kudoro — parceiro do projeto
- Missão Salesiana — parceira do projeto; missionários salesianos que viveram em Meruri são autores do Boe Ero (*Vida Bororo*) e de outros materiais
- Jussila — narrador das narrativas coletadas por Fabrício Ferraz Gerardi (grupo `Jussila` do CoNLL-U)
- Fabrício Ferraz Gerardi — trabalho de campo (FFG-FW), anotação manual e correção do CoNLL-U
- Outros falantes, consultores, transcritores e tradutores: **[A PREENCHER]**

## 7. Contato

**[A PREENCHER: e-mail para dúvidas, correções e pedidos de retirada.]**
