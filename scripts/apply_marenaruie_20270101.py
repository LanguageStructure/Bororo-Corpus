#!/usr/bin/env python3
"""*Marena...ruie*, *Mare...na...ruie* (sílabas cantadas) -> *Marenaruie* (decisão de FFG, 01/01/2027).

*marena* não existe: a palavra é *marenaru*; *marenaruie* é o nome de um canto, ainda sem segmentação (talvez linguagem ritual). Nos
textos e nas frases 291-1 e 347-2 passa a uma palavra só, NOUN, lema marenaruie, como em AdugoBiri-2.10-24 (gold). HEAD e DEPREL da
palavra continuam vazios: as duas frases não têm árvore.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_marenaruie_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/marenaruie_20270101.tsv'
CANTO = re.compile(r'\b([Mm])are(?:na\.{2,}|\.{2,}na\.{2,})ru(?:\.{2,})?ie\b')
FRASES = ('291-1', '347-2')


def junta(tok):
    out, i = [], 0
    while i < len(tok):
        for n in (5, 3):
            m = CANTO.fullmatch(''.join(t[1] for t in tok[i:i + n]))
            if m:
                out.append(['', m[1] + 'arenaruie', 'marenaruie', 'NOUN', 'n', '_', '_', '_', '_', '_'])
                i += n
                break
        else:
            out.append(tok[i])
            i += 1
    assert all(t[6] in ('_', '0') for t in out)
    for k, t in enumerate(out, 1):
        t[0] = str(k)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = CANTO.sub(r'\1arenaruie', u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['Marenaruie'])
            print('  ', u['id'], '|', s[:170])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m or m[1] not in FRASES or not CANTO.search(p):
            continue
        linhas = p.strip('\n').split('\n')
        com = [CANTO.sub(r'\1arenaruie', l) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        tok = junta([l.split('\t') for l in linhas if l[0] != '#'])
        N = com + ['\t'.join(t) for t in tok]
        partes[i] = p.replace('\n'.join(linhas), '\n'.join(N))
        n += 1
        log.append(dict(id=m[1], decisao='FFG', correcao='Marenaruie', antes=next(l for l in linhas if l.startswith('# text = ')), depois=next(l for l in com if l.startswith('# text = '))))
        print('  ', m[1], ' '.join(f'{t[1]}/{t[3]}' for t in tok))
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
