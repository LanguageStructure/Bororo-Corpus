#!/usr/bin/env python3
"""Análise das divisões da 3ª fila do Editor do CorBo (27/12/2026): *baruto* -> *baru to*, *mototo* -> *moto to*.

Decisões de FFG (27/12/2026): *to* é ADP, posp, lema to, Number=Sing|Person=3, Morph=0-to, `case` da palavra anterior;
*baru*, *moto* e *urubaru* são NOUN e guardam o núcleo e a relação da palavra inteira. Sem Auto= nos tokens acertados.
Só mexe nas frases do registro CorBo/validation/editor_20261227b_editor.tsv.

Uso: python3 scripts/fix_fila_editor_to_20261227.py [--apply]
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
FILA = ROOT / 'CorBo/validation/editor_20261227b_editor.tsv'
LOG = ROOT / 'CorBo/validation/fila_editor_to_20261227.tsv'


def analisar(t, lema, upos, xpos, feats, morph=None):
    t[2:6] = [lema, upos, xpos, feats]
    m = [x for x in t[9].split('|') if x != '_' and not re.match(r'Auto=|AutoLowConf=|PosMorphAnnot=AI|Morph=', x)]
    t[9] = '|'.join(m + ([f'Morph={morph}'] if morph else [])) or '_'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    ids = {r['id'] for r in csv.DictReader(open(FILA, encoding='utf-8'), delimiter='\t') if r['camada'] == 'frase'}
    blocos = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log, n = [], 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in ids:
            continue
        linhas = b.strip('\n').split('\n')
        com, tok = [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#']
        for ant, t in zip(tok, tok[1:]):
            if t[1] == 'to' and t[3] == '_' and ant[1].lower() in ('baru', 'moto', 'urubaru'):
                analisar(ant, ant[1].lower(), 'NOUN', 'n', '_')
                analisar(t, 'to', 'ADP', 'posp', 'Number=Sing|Person=3', '0-to')
                t[6], t[7] = ant[0], 'case'
                n += 1
        novo = com + ['\t'.join(t) for t in tok]
        log += [(m[1], x, y) for x, y in zip(linhas, novo) if x != y]
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(novo))
    print(n, 'divisões anotadas')
    if a.apply and n:
        CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('sent_id', 'antes', 'depois'))
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
