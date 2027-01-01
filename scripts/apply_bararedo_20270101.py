#!/usr/bin/env python3
"""*(-era)brare-* -> *(-era) barare-*: *tugera bararedo*, *iera bararere* (decisão de FFG, 01/01/2027).

*tugerabraredo*, *tugera braredo*, *akerabararedo*… -> *tugera bararedo*, *akera bararedo*, nos textos documentais e no CorBo.conllu.
Na camada anotada, *-era* é NOUN, lema era, com a pessoa da forma, `obj` de *bararedo*; *bararedo* é VERB, lema barare, com a relação
da palavra inteira (como em apply_revisao_ffg_20270101.py). Nas formas sem *-do* (*bararere*, *bararewo*, *bararemode*, *barare*),
*-era* é `nsubj`, como já era em 670-5 e Mc 6.20 (*iera brarere*). As marcas Auto= de head e deprel são mantidas.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_bararedo_20270101.py [--apply]
"""
import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/bararedo_20270101.tsv'
JUNTO = re.compile(r'\b(\w*era)ba?rare', re.I)
PESSOA = {'ikera': 'Number=Sing|Person=1', 'akera': 'Number=Sing|Person=2', 'tugera': 'Person=3|Reflex=Yes',
          'pagera': 'Clusivity=In|Number=Plur|Person=1', 'tagera': 'Number=Plur|Person=2', 'cegera': 'Clusivity=Ex|Number=Plur|Person=1',
          'iera': 'Number=Sing|Person=3', 'ekera': 'Number=Plur|Person=3'}
TRACOS = {'bararedo': 'Number=Sing|Person=3|Voice=Cau', 'bararere': 'Mood=Ind|Number=Sing|Person=3', 'barare': 'Number=Sing|Person=3',
          'bararewo': 'Mood=Sub|Number=Sing|Person=3', 'bararemode': 'Mood=Ind|Number=Sing|Person=3|Status=Irr'}


def texto(s):
    s = JUNTO.sub(r'\1 barare', s.replace('ieraba rarere', 'iera bararere'))  # 131-5 tinha a divisão no lugar errado
    return re.sub(r'\b([Bb])rare', r'\1arare', s)


def frase(tok):
    out, mapa, notas = [], {}, []
    for t in tok:
        m = re.fullmatch(r'(\w*era)(ba?rare\w*)', t[1], re.I)
        mapa[t[0]] = t
        if m:
            f = 'barare' + re.sub('^ba?rare', '', m[2])
            notas.append((t[1], f'{m[1]} {f}'))
            auto = [c for x in t[9].split('|') if x.startswith('Auto=') for c in x[5:].split('+')]
            out.append(['', m[1], 'era', 'NOUN', 'n', PESSOA[m[1].lower()], t, 'obj' if f == 'bararedo' else 'nsubj', '_', '_'])
            t[1:6] = [f, 'barare', 'VERB', 'v', TRACOS[f]]
            fica = [c for c in ('head', 'deprel') if c in auto]
            t[9] = 'Auto=' + '+'.join(fica) if fica else '_'
        elif re.fullmatch(r'brare\w*', t[1], re.I):
            notas.append((t[1], t[1][0] + 'a' + t[1][1:]))
            t[1], t[2] = t[1][0] + 'a' + t[1][1:], 'barare'
            if out and out[-1][1].lower() in PESSOA and out[-1][5] == '_':
                out[-1][5] = PESSOA[out[-1][1].lower()]
        out.append(t)
    for t in out:
        if not isinstance(t[6], list) and t[6] not in ('0', '_'):
            t[6] = mapa[t[6]]
    for i, t in enumerate(out, 1):
        t[0] = str(i)
    for t in out:
        t[6] = t[6][0] if isinstance(t[6], list) else t[6]
    return out, notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log, n = {}, [], collections.Counter()
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = texto(u['b'])
        if s != u['b']:
            n.update(x.lower() for x in re.findall(r'\w*era(?: ?brare|barare)\w*|\bbrare\w*', u['b'], re.I))
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['braredo > bararedo'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c), dict(n))
    blocos, nf = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for k, b in enumerate(blocos):
        if not re.search(r'^\d+\t(\w*eraba?rare\w*|brare\w*)\t', b, re.M | re.I):
            continue
        linhas = b.strip('\n').split('\n')
        com = ['# text = ' + texto(l[9:]) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        tok, notas = frase([l.split('\t') for l in linhas if l[0] != '#'])
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(com + ['\t'.join(t) for t in tok]))
        sid = re.search(r'^# sent_id = (.*)$', b, re.M)[1]
        log += [dict(id=sid, decisao='FFG', correcao='camada anotada', antes=x, depois=y) for x, y in notas]
        nf += 1
        print('  ', sid, '|', ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok)[-330:])
    print(nf, 'frases')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if nf:
        fila.CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
