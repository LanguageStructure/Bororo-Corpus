#!/usr/bin/env python3
"""*Bako...roro*, *Ba... ko... roro*, *Bako ro ro* (sílabas cantadas) -> *Bakororo*, PROPN (decisão de FFG, 01/01/2027).

*roro* não existe aí: é o nome Bakororo. Entre as sílabas há pontos ou espaços, ou uma vogal cantada: *Bako...ho...ro.ro* (276-2) e
*Bako... o roro* (FES-16-012), confirmados por FFG. Ficam *Bako'o-roro* (FUN-06-025) e *Bako'o... roro'o* (FES-26-016, -035).
Em 397-7 (*Akore Ro, roro roro ro roro ro ro!*), *roro* é som imitado: X.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_bakororo_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/bakororo_20270101.tsv'
NOME = re.compile(r'\b(?!bakororo\b)ba[.… ]*ko[.… ]*(?:h?o[.… ]+)?ro[.… ]*ro\b', re.I)
FRASES = ('239-4', '276-2', 'hm-AIJF.062-3', 'hm-AIJF.067-3')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = NOME.sub('Bakororo', u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['Bakororo'])
            print('  ', u['id'], len(NOME.findall(u['b'])), sorted(set(NOME.findall(u['b']))))
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if m and m[1] == '397-7':
            q = '\n'.join('\t'.join([*t[:2], 'roro', 'X', 'x', '_', *t[6:9], 'Auto=head+deprel']) if len(t) == 10 and t[1] == 'roro' and t[3] != 'X' else '\t'.join(t)
                          for t in (l.split('\t') for l in p.split('\n')))
            if q != p:
                partes[i], n = q, n + 1
                log.append(dict(id=m[1], decisao='FFG', correcao='roro X', antes='roro VERB, ADV, ADV', depois='roro X'))
            continue
        if not m or m[1] not in FRASES or not NOME.search(re.search(r'^# text = (.*)$', p, re.M)[1]):
            continue
        linhas = p.strip('\n').split('\n')
        com = ['# text = ' + NOME.sub('Bakororo', l[9:]) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        tok = [l.split('\t') for l in linhas if l[0] != '#']
        k = next(k for k, t in enumerate(tok) if t[1] in ('Ba', 'Bako'))
        f = next(j for j in range(k + 1, len(tok)) if re.fullmatch('ba(ko)(ro)(ro)|bakohororo', ''.join(t[1] for t in tok[k:j + 1] if t[3] != 'PUNCT').lower()))
        arvore = tok[k][6] != '_'
        novo = ['', 'Bakororo', 'Bakororo', 'PROPN', 'propn', '_', '_', '_', '_', '_']
        if arvore:
            novo[6], novo[7], novo[9] = '0', 'root', 'Auto=head+deprel'
        velhos = {t[0] for t in tok[k:f + 1]}
        por_id = {t[0]: t for t in tok}
        tok[k:f + 1] = [novo]
        nuc = [novo if t[6] in velhos and t is not novo else por_id.get(t[6]) for t in tok]
        for j, t in enumerate(tok, 1):
            t[0] = str(j)
        for t, h in zip(tok, nuc):
            t[6] = h[0] if h else t[6]
        N = com + ['\t'.join(t) for t in tok]
        partes[i] = p.replace('\n'.join(linhas), '\n'.join(N))
        n += 1
        log.append(dict(id=m[1], decisao='FFG', correcao='Bakororo', antes=next(l for l in linhas if l.startswith('# text = ')), depois=next(l for l in N if l.startswith('# text = '))))
        print('  ', m[1], ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok)[-260:])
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
