#!/usr/bin/env python3
"""Copia o texto atual do corpus documental para os arquivos das páginas dos livros bíblicos (docs/data/<livro>.json).

Essas páginas têm arquivos próprios, que não acompanhavam as correções feitas em corbo-units.json (editor, regras, revisões). Só muda
o campo `text`; `source_text_original` fica. A unidade é achada pelo id ou, onde a página usa outro id (jonas_fonte_0001 e
BOR-CORBO-BIB-JON-0001), pelo número final; o livro só é tocado se tiver as mesmas unidades no corpus.
Livros que não estão no corpus documental ficam como estão.

Uso: python3 scripts/sync_paginas_biblicas.py [--check]     (depois de build_corpus_indexes.py)
"""
import collections
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'docs/data'


def numero(i):
    return int(re.search(r'(\d+)(?:_s\d+)?$', i)[1])


def main():
    livros = collections.defaultdict(list)
    for u in json.loads((DATA / 'corbo-units.json').read_text(encoding='utf-8')):
        livros[u['collection']].append(u)
    total = 0
    for p in sorted(DATA.glob('*.json')):
        bruto = p.read_text(encoding='utf-8')
        if '"source_text_original"' not in bruto[:20000]:
            continue
        d = json.loads(bruto)
        us = d.get('units') if isinstance(d, dict) else None
        corpus = livros.get(us[0].get('book'), []) if us else []
        if not corpus:
            continue
        por_id = {u['id']: u for u in corpus}
        if all(x['id'] in por_id for x in us):
            pares = [(x, por_id[x['id']]) for x in us]
        else:
            num = {numero(u['id']): u for u in corpus}
            assert len(num) == len(us) == len(corpus) and all(numero(x['id']) in num for x in us), p.name
            pares = [(x, num[numero(x['id'])]) for x in us]
        n = 0
        for x, u in pares:
            if x['text'] != u['b']:
                x['text'] = u['b']
                n += 1
        if n:
            total += n
            print(f'{p.name}: {n} unidades')
            if '--check' not in sys.argv:
                recuo = re.match(r'\{\n( +)"', bruto)
                p.write_text(json.dumps(d, ensure_ascii=False, indent=len(recuo[1]) if recuo else None,
                                        separators=None if recuo or '": ' in bruto[:200] else (',', ':'))
                             + ('\n' if bruto.endswith('\n') else ''), encoding='utf-8')
    print(total, 'unidades atualizadas nas páginas bíblicas')


if __name__ == '__main__':
    main()
