#!/usr/bin/env python3
"""Acertos da 6ª fila do Editor do CorBo (27/12/2026): *rogu* ligado à palavra anterior (*jumento rogu* -> *jumentorogu*).

Decisões de FFG:
1. A palavra ligada fica com lema, UPOS, XPOS e traços da palavra principal, mais Degree=Dim (e Mood=Ind em *-rogure*), e com a
   relação que o conjunto tinha: a do elemento que era núcleo do outro; se nenhum era, a da palavra principal.
   Um nome que receberia `advmod` (de *rogure* ADV) fica `obl`. As marcas Auto= das colunas herdadas são mantidas.
2. *roguji*, *roguto*, *roguce* ligados agora têm a posposição separada: *kururogu ji*, *kururogu to*, *kururogu ce*.
3. Também se liga *rogu* a pronomes e verbos (*iworogu*, *urerogu*, *pijirerogu*).
Nos textos, *rogu* não se liga à pontuação: volta o espaço em BM-LUK-012-033 e BM-JAS-003-005; COQ-S30-p024 fica 'Sacolarogu" ji.

O estado anterior à fila é lido do git (ANTES), só para as unidades do registro CorBo/validation/editor_20261227e_editor.tsv.
Uso: python3 scripts/fix_fila_editor_rogu_20261227.py [--apply]   (depois de integrar a fila e de build_corpus_indexes.py)
"""
import argparse
import collections
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

ANTES = '7c4a174'
FILA = ROOT / 'CorBo/validation/editor_20261227e_editor.tsv'
LOG = ROOT / 'CorBo/validation/fila_editor_rogu_20261227.tsv'
JI = ['ji', 'ji', 'ADP', 'posp', 'Number=Sing|Person=3', None, 'case', '_', 'Morph=0-ji']


def git(p):
    return subprocess.run(['git', 'show', f'{ANTES}:{p}'], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8')


def texto(s):
    s = re.sub(r'''(\w)(["”]) rogu(ji|to|ce)?\b''', lambda m: f'{m[1]}rogu{m[2]}' + (' ' + m[3] if m[3] else ''), s)
    return re.sub(r'(?<=\w) rogu(?:(ji|to|ce)\b)?', lambda m: 'rogu' + (' ' + m[1] if m[1] else ''), s)


def tracos(f, *novos):
    d = dict(x.split('=') for x in f.split('|') if x != '_')
    d.update(x.split('=') for x in novos)
    return '|'.join(f'{k}={v}' for k, v in sorted(d.items(), key=lambda x: x[0].lower()))


def misc(principal, rel):
    """Auto= de cada coluna herdada, na ordem usada pela palavra principal."""
    def ler(t):
        d = dict(x.split('=', 1) for x in t[9].split('|') if x != '_')
        return d, d.pop('Auto', '').split('+'), d.pop('AutoLowConf', None)
    dp, ap, lp = ler(principal)
    dr, ar, lr = ler(rel)
    auto = [c for c in dict.fromkeys(ap + ar) if c and c in (ar if c in ('head', 'deprel') else ap)]
    out = [f'Auto={"+".join(auto)}'] * bool(auto) + ['AutoLowConf=Yes'] * bool(lp or (lr and rel is not principal))
    return '|'.join(out + [f'{k}={v}' for k, v in dp.items()]) or '_'


def frase(tok):
    """Liga rogu* ao token anterior e renumera. Devolve (tokens, notas)."""
    out, de, notas = [], {}, []
    for t in tok:
        t = t[:]
        m = re.match(r'rogu(ji|to|ce)?', t[1])
        if not (m and out):
            out.append([t, [t[0]]])
            de[t[0]] = out[-1]
            continue
        x, ids = out[-1]
        xid, tid, antes = x[0], t[0], x[1] + ' ' + t[1]
        assert x[1][-1].isalpha()
        if m[1]:                                   # posposição: rogu + ji
            assert m[1] == 'ji' and t[1] == 'roguji'
            x[1] += 'rogu'
            x[5] = tracos(x[5], 'Degree=Dim')
            n = [t[0]] + JI[:]
            n[6] = xid
            out.append([n, [tid]])
            de[tid] = out[-1]
            notas.append(antes + ' > ' + x[1] + ' ji')
            continue
        rel = t if x[6] in (tid,) else x
        x[9] = misc(x, rel)
        x[1] += t[1]
        if x[3] != '_':
            x[5] = tracos(x[5], 'Degree=Dim', *(['Mood=Ind'] if t[1] == 'rogure' else []))
            x[6], x[7] = rel[6], rel[7]
            if x[7] == 'advmod' and x[3] == 'NOUN':
                x[7] = 'obl'
        ids.append(tid)
        de[tid] = out[-1]
        notas.append(f'{antes} > {x[1]} {x[3]} {x[7]}')
    novo = {id(o): str(i) for i, o in enumerate(out, 1)}
    for o in out:
        t, ids = o
        if t[6] not in ('_', '0'):
            assert t[6] not in ids, (t, ids)
            t[6] = novo[id(de[t[6]])]
    for o in out:
        o[0][0] = novo[id(o)]
    return [o[0] for o in out], notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    reg = list(csv.DictReader(open(FILA, encoding='utf-8'), delimiter='\t'))
    ids = {c: {r['id'] for r in reg if r['camada'] == c} for c in ('frase', 'texto')}
    antes = {u['id']: u['b'] for u in json.loads(git('docs/data/corbo-units.json')) if u['id'] in ids['texto']}
    mud, c2 = {}, collections.Counter()
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        if u['id'] not in ids['texto']:
            continue
        s = texto(antes[u['id']])
        assert s.replace(' ', '') == u['b'].replace(' ', '') or 'Sacola' in s, u['id']
        if s != u['b']:
            c2['a acertar'] += 1
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False,
                                       descs=['posposição separada de rogu; espaço depois da pontuação'])
    log = []
    saidas, c = fila.integrar_textos(mud, log)
    print(len(ids['texto']), 'textos na fila;', dict(c2), dict(c))

    velho = {re.search(r'^# sent_id = (.*)$', b, re.M)[1]: b for b in git('CorBo/Corpus_Files/CorBo.conllu').split('\n\n') if '# sent_id' in b}
    blocos = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    n = 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in ids['frase']:
            continue
        atual = b.strip('\n').split('\n')
        v = velho[m[1]].strip('\n').split('\n')
        tok, notas = frase([l.split('\t') for l in v if l[0] != '#'])
        com = ['# text = ' + texto(l[9:]) if l.startswith('# text = ') else l for l in v if l[0] == '#']
        assert ''.join(t[1] for t in tok) == ''.join(l.split('\t')[1] for l in atual if l[0] != '#'), m[1]
        novo = com + ['\t'.join(t) for t in tok]
        n += 1
        print('  ', m[1], '|', '; '.join(notas))
        for x in notas:
            log.append(dict(id=m[1], decisao='FFG', correcao='análise da palavra ligada', antes=x.split(' > ')[0], depois=x.split(' > ')[1]))
        blocos[k] = b.replace('\n'.join(atual), '\n'.join(novo))
    print(n, 'frases acertadas')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    fila.CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
    with open(LOG, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
        w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)
    print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
