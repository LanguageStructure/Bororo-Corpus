#!/usr/bin/env python3
"""Uma só raiz por frase (pedido de FFG, 01/01/2027).

A primeira raiz fica. A segunda passa a depender dela: `parataxis` (outro turno de fala ou outra oração, como no resto do corpus), ou a
relação de CASOS: `ccomp` quando é a fala de *ako*, `conj` com *mare*, `case` para posposição, e *moto (to)* `obl` do verbo.

Uso: python3 scripts/fix_raizes_duplas_20270101.py [--apply]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/raizes_duplas_20270101.tsv'
# frase: {token: (núcleo, relação)}
CASOS = {'47-1': {5: (4, 'case')}, '426-6': {3: (1, 'ccomp'), 6: (3, 'parataxis')}, '615-18': {3: (1, 'ccomp')}, '615-19': {3: (1, 'ccomp')},
         '731-17': {3: (1, 'ccomp')}, '781-13': {3: (1, 'ccomp')}, 'dic_1274': {4: (1, 'ccomp')}, '580-10': {7: (3, 'conj')},
         '183-10': {10: (9, 'obl')}, '434-6': {9: (7, 'obl')}, '486-8': {21: (19, 'obl')},
         'boe_ero_04_19': {26: (27, 'nsubj'), 27: (2, 'parataxis')}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), []
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        tok = {l.split('\t')[0]: (k, l.split('\t')) for k, l in enumerate(linhas) if l.count('\t') == 9}
        raizes = [t for _, t in tok.values() if t[6] == '0']
        if len(raizes) < 2:
            continue
        mud = {str(k): (str(h), r) for k, (h, r) in CASOS.get(m[1], {}).items()} or {t[0]: (raizes[0][0], 'parataxis') for t in raizes[1:]}
        for k, (h, r) in mud.items():
            lin, t = tok[k]
            velho = f'{t[1]} {t[7]}>{t[6]}'
            t[6], t[7] = h, r
            linhas[lin] = '\t'.join(t)
            log.append(dict(id=m[1], antes=velho, depois=f'{t[1]} {r}>{tok[h][1][1]}'))
        assert sum(t[6] == '0' for _, t in tok.values()) == 1, m[1]
        partes[i] = '\n'.join(linhas)
    print(len({x['id'] for x in log}), 'frases')
    for x in log:
        if not x['depois'].split()[1].startswith('parataxis') or not re.match('[Aa]kore', x['antes']):
            print('  ', x['id'], x['antes'], '->', x['depois'])
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    if log:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], 'FFG', 'raiz única', x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
