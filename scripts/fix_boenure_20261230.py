#!/usr/bin/env python3
"""*boenure* é NOUN, lema boe, Aspect=Prog|Mood=Ind|Number=Sing (decisão de FFG, 30/12/2026).

Acerta boe_ero_08_19 (PROPN), 327-8 e 696-1 (VERB), como nas 8 frases de fix_fila_editor_nure_20261230.py. HEAD e DEPREL não mudam.
Lema, UPOS, XPOS e traços saem do Auto=, porque foram decididos por FFG; head e deprel continuam marcados onde estavam.

Uso: python3 scripts/fix_boenure_20261230.py [--apply]
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/boenure_20261230.tsv'
FRASES = {'boe_ero_08_19', '327-8', '696-1'}


def misc(m):
    out = []
    for x in m.split('|'):
        if x.startswith('Auto='):
            c = [y for y in x[5:].split('+') if y in ('head', 'deprel')]
            x = 'Auto=' + '+'.join(c) if c else ''
        if x and x != '_':
            out.append(x)
    if not any(x.startswith('Auto=') for x in out):
        out = [x for x in out if x != 'AutoLowConf=Yes']
    return '|'.join(out) or '_'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    linhas, sid, log = CONLLU.read_text(encoding='utf-8').split('\n'), None, []
    for i, l in enumerate(linhas):
        m = re.match(r'# sent_id = (.*)$', l)
        sid = m[1] if m else sid
        t = l.split('\t')
        if sid not in FRASES or len(t) != 10 or t[1].lower() != 'boenure':
            continue
        t[2:6], t[9] = ['boe', 'NOUN', 'n', 'Aspect=Prog|Mood=Ind|Number=Sing'], misc(t[9])
        novo = '\t'.join(t)
        if novo != l:
            log.append((sid, 'FFG', l.replace('\t', ' '), novo.replace('\t', ' ')))
            linhas[i] = novo
            print(*log[-1], sep='\n   ')
    print(len(log), 'tokens')
    if not a.apply:
        print('Simulação: nada foi gravado.')
    elif log:
        CONLLU.write_text('\n'.join(linhas), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'antes', 'depois'))
            w.writerows(log)


if __name__ == '__main__':
    main()
