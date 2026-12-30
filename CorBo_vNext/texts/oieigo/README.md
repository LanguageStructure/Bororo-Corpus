# Oieigo

Uma tabela por documento; lista em `manifest.tsv`. Colunas: `source` (fonte), `portuguese`, `reviewed` (texto lido no site,
quando preenchido), `editorial_note`.

Do acervo do Pe. Gonçalo Ochoa Camargo, importados por `python scripts/build_oieigo_ochoa.py --apply` (publicação autorizada
por FFG em 28/12/2026): `finado-coqueiro-g87`, `garcas-1988`, `texto-interpretado` e `esquema-de-nomes`. Fontes em `source/`;
mudanças de grafia em `ochoa_normalizacao.tsv`; casos a conferir em `ochoa_conferir.tsv`. Nestes quatro, `reviewed` é o
texto com as regras de grafia de FFG aplicadas por script, não uma revisão manual. O sufixo `-P` no ID indica a paráfrase em
bororo corrente da estrofe de mesmo número.
