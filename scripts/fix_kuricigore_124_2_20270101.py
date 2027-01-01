#!/usr/bin/env python3
"""124-2, *iera barare kuricigore ei* (decisão de FFG, 01/01/2027): *kuricigore* é ADV, lema kuricigo, e é ele que leva Mood=Ind;
*barare* fica VERB sem Mood. Com isso, *barare* toma o lugar de *kuricigore* na árvore, *kuricigore* é `advmod` de *barare*, e *ei* e
a vírgula passam a depender de *barare*.

Uso: python3 scripts/fix_kuricigore_124_2_20270101.py [--apply]
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/kuricigore_124_2_20270101.tsv'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    s = CONLLU.read_text(encoding='utf-8')
    b = next(x for x in s.split('\n\n') if re.search(r'^# sent_id = 124-2$', x, re.M))
    linhas = b.split('\n')
    tok = {l.split('\t')[1]: l.split('\t') for l in linhas if l.count('\t') == 9 and l.split('\t')[1] in ('barare', 'kuricigore')}
    v, k = tok['barare'], tok['kuricigore']
    log = []
    for i, l in enumerate(linhas):
        t = l.split('\t')
        if len(t) != 10 or k[3] == 'ADV':
            continue
        if t[0] == v[0]:
            t[6], t[7] = k[6], k[7]
        elif t[0] == k[0]:
            t[2:6], t[6], t[7] = ['kuricigo', 'ADV', 'adv', 'Mood=Ind'], v[0], 'advmod'
        elif t[6] == k[0]:
            t[6] = v[0]
        novo = '\t'.join(t)
        if novo != l:
            log.append(('124-2', 'FFG', l.replace('\t', ' '), novo.replace('\t', ' ')))
            linhas[i] = novo
            print(*log[-1], sep='\n   ')
    print(len(log), 'tokens')
    if not a.apply:
        print('Simulação: nada foi gravado.')
    elif log:
        CONLLU.write_text(s.replace(b, '\n'.join(linhas)), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'antes', 'depois'))
            w.writerows(log)


if __name__ == '__main__':
    main()
