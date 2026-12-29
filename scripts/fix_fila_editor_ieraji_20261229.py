#!/usr/bin/env python3
"""Análise das divisões da 9ª fila do Editor do CorBo (29/12/2026), por decisão de FFG. Tokens acertados ficam sem Auto=.

- *ieraji* -> *iera ji* (boe_ero_02_41, Mc 8.23, Mc 9.27): *iera* NOUN, lema era, 3ª pessoa do singular;
- *baperaji* -> *bapera ji* (648-8, 756-9): *bapera* NOUN, lema bapera;
- *pegarewuji* -> *pegarewu ji* (179-1): *pegarewu* NOUN, lema pega, Mood=Ind|Nomzr=Rel;
- *ji*: ADP, `case`; o nome fica com a relação da palavra inteira. Se ela era `case` do nome anterior (Mc 8.23, *joku*), o nome
  novo toma o lugar dele, que passa a `nmod` (regra de fix_fila_editor_ji_20261227.py);
- boe_ero_07_60 e BOR-CORBO-BOE-07-060: *Du ko□are* -> *Dukoiare*, uma palavra, X, lema dukoia, `dep` de *kedore*, que é a raiz.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/fix_fila_editor_ieraji_20261229.py [--apply]
     (depois de integrar a fila)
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

LOG = ROOT / 'CorBo/validation/fila_editor_ieraji_20261229.tsv'
NOMES = {'iera': ('era', 'Number=Sing|Person=3'), 'bapera': ('bapera', '_'), 'pegarewu': ('pega', 'Mood=Ind|Nomzr=Rel')}
FRASES = {'boe_ero_02_41', 'NT-OCH-Mc-8.23', 'NT-OCH-Mc-9.27', '648-8', '756-9', '179-1'}
DUKOIARE = 'boe_ero_07_60'


def nome_ji(tok):
    """nome + ji recém-divididos: ji ainda está sem análise."""
    for n, j in zip(tok, tok[1:]):
        if n[1] not in NOMES or j[1] != 'ji' or j[3] != '_':
            continue
        if n[7] == 'case':
            antes = tok[int(n[6]) - 1]
            n[6], n[7] = antes[6], antes[7]
            antes[6], antes[7] = n[0], 'nmod'
        n[2:6], n[9] = [NOMES[n[1]][0], 'NOUN', 'n', NOMES[n[1]][1]], '_'
        j[2:] = ['ji', 'ADP', 'posp', 'Number=Sing|Person=3', n[0], 'case', '_', 'Morph=0-ji']


def dukoiare(tok):
    """Du + koiare -> Dukoiare; kedore passa a raiz."""
    if [t[1] for t in tok[:2]] != ['Du', 'koiare']:
        return tok
    ked = next(t for t in tok if t[1] == 'kedore')
    for t in tok[2:]:
        if t[6] not in ('0', '_'):
            t[6] = str(int(t[6]) - 1)
        t[0] = str(int(t[0]) - 1)
    ked[6], ked[7] = '0', 'root'
    return [['1', 'Dukoiare', 'dukoia', 'X', 'x', 'Mood=Ind', ked[0], 'dep', '_', '_']] + tok[2:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    log, mud = [], {}
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        if u['id'] == 'BOR-CORBO-BOE-07-060' and 'Du koiare' in u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': u['b'].replace('Du koiare', 'Dukoiare'), 'p': u['p']},
                                       quebra=False, descs=['Dukoiare'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'texto', dict(c))
    blocos, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in FRASES | {DUKOIARE}:
            continue
        linhas = b.strip('\n').split('\n')
        com, velho = [l for l in linhas if l[0] == '#'], [l for l in linhas if l[0] != '#']
        tok = [l.split('\t') for l in velho]
        if m[1] == DUKOIARE:
            tok = dukoiare(tok)
            com = [l.replace('Du koiare', 'Dukoiare') if l.startswith('# text =') else l for l in com]
        else:
            nome_ji(tok)
        novo = ['\t'.join(t) for t in tok]
        if novo != velho:
            n += 1
            log.append(dict(id=m[1], decisao='FFG', correcao='análise da divisão', antes=' ¶ '.join(x for x in velho if x not in novo).replace('\t', ' '),
                            depois=' ¶ '.join(x for x in novo if x not in velho).replace('\t', ' ')))
            blocos[k] = b.replace('\n'.join(linhas), '\n'.join(com + novo))
            print('  ', m[1], ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok))
    print(n, 'frases')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if n:
        fila.CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
