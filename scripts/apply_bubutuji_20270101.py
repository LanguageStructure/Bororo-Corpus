#!/usr/bin/env python3
"""*bubutuji* -> *bubutu ji* (decisão de FFG, 01/01/2027): *bubutu* NOUN `obl`, *ji* ADP `case`, nos textos e em 510-10 e 495-6.

510-10 não tem árvore: DEPREL preenchido, HEAD vazio. Em 495-6, *bubutu* depende de *bu*, como a palavra inteira.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_bubutuji_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/bubutuji_20270101.tsv'
JUNTO = re.compile(r'\b(bubutu)ji\b', re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = JUNTO.sub(r'\1 ji', u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['bubutu ji'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c), [k[2:] for k in mud])
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        if not re.search(r'^\d+\tbubutuji\t', p, re.M | re.I):
            continue
        linhas = p.strip('\n').split('\n')
        com = [JUNTO.sub(r'\1 ji', l) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        tok = [l.split('\t') for l in linhas if l[0] != '#']
        por_id, out = {t[0]: t for t in tok}, []
        for t in tok:
            t[6] = por_id.get(t[6], t[6])
        for t in tok:
            out.append(t)
            if t[1].lower() == 'bubutuji':
                auto = 'Auto=head' if 'head' in t[9] else '_'
                t[1:6], t[7:] = [t[1][:-2], 'bubutu', 'NOUN', 'n', '_'], ['obl', '_', auto]
                out.append(['', 'ji', 'ji', 'ADP', 'posp', 'Number=Sing|Person=3', t if t[6] != '_' else '_', 'case', '_', 'Morph=0-ji'])
        for k, t in enumerate(out, 1):
            t[0] = str(k)
        for t in out:
            t[6] = t[6][0] if isinstance(t[6], list) else t[6]
        N = com + ['\t'.join(t) for t in out]
        partes[i] = p.replace('\n'.join(linhas), '\n'.join(N))
        n += 1
        sid = re.search(r'^# sent_id = (.*)$', p, re.M)[1]
        log.append(dict(id=sid, decisao='FFG', correcao='bubutu ji', antes='bubutuji', depois='bubutu NOUN obl; ji ADP case'))
        print('  ', sid, ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in out)[-200:])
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
