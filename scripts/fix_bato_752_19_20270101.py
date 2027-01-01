#!/usr/bin/env python3
"""*bato* -> *ba to* em 752-19 (e COQ-S32-p006) e em AET-36-108 (respostas de FFG, 01/01/2027).

752-19 *Itaidure iwo towuje ba to*: *towuje* `ccomp` de *itaidure*; *ba* `obl` de *towuje*; *to* `case`. Em 852-10 *Bato bogai*, FFG
confirma a mangaba. Ficam sem decisão, como estavam: 853-8 (*batoji*), 681-4 (*bato to ipo kae*) e FES-11-458 (*okwa bato jiwu*).

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/fix_bato_752_19_20270101.py [--apply]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/bato_752_19_20270101.tsv'
TEXTOS = ('COQ-S32-p006', 'AET-36-108')
ARVORE = {'iwo': ('3', 'nsubj'), 'towuje': ('1', 'ccomp')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        if u['id'].endswith(TEXTOS) and re.search(r'\bbato\b', u['b']):
            s = re.sub(r'\bbato\b', 'ba to', u['b'])
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['bato > ba to'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        if not re.search(r'^# sent_id = 752-19$', p, re.M) or '\tbato\t' not in p:
            continue
        linhas = p.strip('\n').split('\n')
        com = [l.replace('bato', 'ba to') if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        tok = [l.split('\t') for l in linhas if l[0] != '#']
        for t in tok:
            t[6:8] = ARVORE.get(t[1], t[6:8])
        tok[3] = ['4', 'ba', 'ba', 'NOUN', 'n', '_', '3', 'obl', '_', '_']
        tok[4][0], tok[4][6] = '6', '1'
        tok.insert(4, ['5', 'to', 'to', 'ADP', 'posp', 'Number=Sing|Person=3', '4', 'case', '_', '_'])
        N = com + ['\t'.join(t) for t in tok]
        partes[i] = p.replace('\n'.join(linhas), '\n'.join(N))
        n += 1
        log.append(dict(id='752-19', decisao='FFG', correcao='ba to', antes=' ¶ '.join(l for l in linhas if l not in N).replace('\t', ' '),
                        depois=' ¶ '.join(l for l in N if l not in linhas).replace('\t', ' ')))
        print('\n'.join(N))
    print(n, 'frases')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if n:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
