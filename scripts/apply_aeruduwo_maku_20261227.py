#!/usr/bin/env python3
"""*aerduw-* -> *aeruduw-*, *mak'inai*/*mak'akai* -> *maku inai*/*maku akai*, *Bope Jao* (decisões de FFG, 27/12/2026).

Completa a 4ª fila do Editor do CorBo nos textos documentais e no CorBo.conllu:
- aerduw-, taerduw-, paerduw- -> aeruduw-, taeruduw-, paeruduw- em todas as formas (aeruduwa, taeruduware, paeruduwado...);
- mak'inai, makinai -> maku inai; mak'akai, makakai -> maku akai (qualquer apóstrofo);
- "bope jao", como ficou na fila, volta a nome próprio: Bope Jao (6-3 e BOR-CORBO-COQ-S02-p004).
Análise no CorBo.conllu, sem Auto= nos tokens acertados:
- aeruduwo, taeruduwo, paeruduwo: VERB, lema jorudu; paeruduwo é 1ª pessoa do plural inclusiva;
- maku: VERB, vt, lema maku; inai: ADP, lema ai, 1ª pessoa, obl de maku; akai: ADP, lema a, 2ª pessoa, obl de maku
  (as análises dominantes no corpus). Mc 6.25: maku é o predicado (ccomp), com awo como sujeito e aora como objeto;
- Bope Jao: PROPN + PROPN flat.

Parte dos textos exibidos no site; rodar build_corpus_indexes.py antes.
Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_aeruduwo_maku_20261227.py [--apply]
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

LOG = ROOT / 'CorBo/validation/aeruduwo_maku_20261227.tsv'
INI = r'(?:(?<![^\W\d_])|(?<=\\n))'  # "\n" escrito com barra e n em alguns textos
AERUDU = re.compile(INI + r'([tp]?aer)(duw)', re.I)
MAKU = re.compile(INI + r"(mak)['’`´]?(inai|akai)(?!\w)", re.I)
BOPE = {'6-3', 'BOR-CORBO-COQ-S02-p004'}


def trocar(uid, s):
    s = AERUDU.sub(r'\1u\2', s)
    s = MAKU.sub(r'\1u \2', s)
    return s.replace('bope jao', 'Bope Jao') if uid in BOPE else s


def analisar(t, lema, upos, xpos, feats):
    t[2:6] = [lema, upos, xpos, feats]
    t[9] = '|'.join(x for x in t[9].split('|') if not re.match(r'Auto=|AutoLowConf=|PosMorphAnnot=AI|Morph=', x)) or '_'


def tokens(sid, tok):
    """Divide makakai e anota; HEAD viram referências aos tokens e voltam a números no fim."""
    for t in tok:
        if t[6].isdigit() and t[6] != '0':
            t[6] = tok[int(t[6]) - 1]
    i = 0
    while i < len(tok):
        t = tok[i]
        t[1] = AERUDU.sub(r'\1u\2', t[1])
        if re.fullmatch(r'[tp]?aeruduwo', t[1], re.I) and t[2] != 'jorudu':
            t[2] = 'jorudu'
            m = [('Auto=' + '+'.join(y for y in x[5:].split('+') if y != 'lemma')) if x.startswith('Auto=') else x
                 for x in t[9].split('|')]
            t[9] = '|'.join(x for x in m if x != 'Auto=') or '_'
        if t[1] == 'Aeruduwo' and t[3] == 'NOUN':  # 23-3, 23-4, 23-5
            analisar(t, 'jorudu', 'VERB', 'v', t[5])
        if t[1].lower() == 'paeruduwo':
            analisar(t, 'jorudu', 'VERB', 'v', 'Clusivity=In|Mood=Sub|Number=Plur|Person=1')
        m = MAKU.fullmatch(t[1])
        if m:  # makakai ainda inteiro (946-9)
            novo = ['', m[2], '_', '_', '_', '_', t, '_', '_', '_']
            t[1] = m[1] + 'u'
            tok.insert(i + 1, novo)
            t[3], t[7] = '_', 'ccomp'
        if t[1] == 'maku' and t[3] == '_' and i + 1 < len(tok) and tok[i + 1][1] in ('inai', 'akai'):
            p = tok[i + 1]
            analisar(t, 'maku', 'VERB', 'vt', 'Number=Sing|Person=3')
            if sid == 'NT-OCH-Mc-6.25':
                obj = tok[i - 1]
                assert obj[1] == 'aora'
                t[6], t[7] = obj[6], 'ccomp'
                obj[6], obj[7] = t, 'obj'
                awo = next(x for x in tok if x[1] == 'awo' and x[6] is obj)
                awo[6] = t
            analisar(p, *(('ai', 'ADP', 'posp', 'Number=Sing|Person=1') if p[1] == 'inai' else
                          ('a', 'ADP', 'posp', 'Number=Sing|Person=2')))
            p[6], p[7] = t, 'obl'
        if t[1] == 'bope' and sid == '6-3' and tok[i + 1][1] == 'jao':
            j = tok[i + 1]
            t[1], j[1] = 'Bope', 'Jao'
            analisar(t, 'Bope', 'PROPN', 'propn', '_')
            analisar(j, 'Jao', 'PROPN', 'propn', '_')
            j[6], j[7] = t, 'flat'
        i += 1
    n = {id(t): str(i) for i, t in enumerate(tok, 1)}
    for i, t in enumerate(tok, 1):
        t[0], t[6] = str(i), n[id(t[6])] if isinstance(t[6], list) else t[6]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, n = {}, collections.Counter()
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        novo = trocar(u['id'], u['b'])
        if novo != u['b']:
            n['aeruduw-'] += len(AERUDU.findall(u['b']))
            n['maku'] += len(MAKU.findall(u['b']))
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': novo, 'p': u['p']}, quebra=False,
                                       descs=['aeruduw-, maku, Bope Jao'])
    log = []
    saidas, c = fila.integrar_textos(mud, log)
    print('textos:', len(mud), dict(n), dict(c))
    for x in log:
        if x['decisao'].startswith('conflito'):
            print('  ', x['id'], x['decisao'])
    blocos = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    nf = 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m:
            continue
        linhas = b.strip('\n').split('\n')
        com, tok = [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#']
        com = [trocar(m[1], l) if l.startswith('# text =') else l for l in com]
        tokens(m[1], tok)
        novo = com + ['\t'.join(t) for t in tok]
        if novo == linhas:
            continue
        nf += 1
        gold = fila.eh_gold('\n'.join(linhas))
        print('  ', m[1], '(sem marca automática)' if gold else '')
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(novo))
        for x, y in fila.difs('\n'.join(linhas), '\n'.join(novo)):
            log.append(dict(id=m[1], decisao='FFG', correcao='frase anotada' + (' (sem marca automática)' if gold else ''), antes=x, depois=y))
    print(nf, 'frases anotadas')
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
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
