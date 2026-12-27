#!/usr/bin/env python3
"""Análise das divisões da 2ª fila do Editor do CorBo (27/12/2026).

As substituições "bataruji" -> "bataru ji", "awu meriji" -> "awu meri ji" e "awuji" -> "awu ji" (também dentro de
*remawuji*) deixaram *ji* sem análise e a primeira parte com a análise da palavra inteira. Decisões de FFG (27/12/2026):
- *ji*: ADP, posp, lema ji, Number=Sing|Person=3, Morph=0-ji, case da palavra anterior;
- *jire*: *ji* com indicativo (lema ji, Mood=Ind|Number=Sing|Person=3);
- *meri*, *bataru*: NOUN, n, lemas meri e bataru; *awu* sem nome: PRON, lema awu, Deixis=Prox|PronType=Dem;
- *remawuji* -> *remawu ji*; *remawu* ADV, advmod, a análise mais comum no corpus.
- *awu merijituduji* -> *awu meri jituduji* (nonato2008-a2-x10-05.20): *jituduji* ADP, case, como nas outras frases.
Relações: a palavra inteira passa a sua à primeira parte. Se ela era `case` do nome anterior (jawu/NOUN + meriji/case),
o nome novo toma o lugar desse nome na árvore, e o anterior passa a depender dele (*jawu*: DET, det; outros: nmod).
*jawu*/*awu* logo antes de *meri* é sempre DET, det de *meri*.
Sem Auto= nos tokens acertados. Só mexe nas frases do registro CorBo/validation/editor_20261227_editor.tsv.

Uso: python3 scripts/fix_fila_editor_ji_20261227.py [--apply]
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
FILA = ROOT / 'CorBo/validation/editor_20261227_editor.tsv'
LOG = ROOT / 'CorBo/validation/fila_editor_ji_20261227.tsv'
NOMES = {'meri': ('meri', 'NOUN', 'n', '_'), 'bataru': ('bataru', 'NOUN', 'n', 'Number=Sing'),
         'awu': ('awu', 'PRON', 'pron', 'Deixis=Prox|PronType=Dem'), 'remawu': ('remawu', None, None, '_')}


def analisar(t, lema, upos, xpos, feats, morph=None):
    t[2], t[3], t[4], t[5] = lema, upos or t[3], xpos or t[4], feats
    m = [x for x in t[9].split('|') if x != '_' and not re.match(r'Auto=|AutoLowConf=|PosMorphAnnot=AI|Morph=', x)]
    t[9] = '|'.join(m + ([f'Morph={morph}'] if morph else [])) or '_'


def det_modelo(blocos, forma):
    """Análise mais comum da forma como DET no corpus."""
    c = {}
    for b in blocos:
        for l in b.split('\n'):
            x = l.split('\t')
            if len(x) == 10 and x[1] == forma and x[3] == 'DET':
                c[tuple(x[2:6])] = c.get(tuple(x[2:6]), 0) + 1
    return max(c, key=c.get)


def acertar(tok, det):
    for t in tok:
        if t[6].isdigit() and t[6] != '0':
            t[6] = tok[int(t[6]) - 1]
    for i, t in enumerate(tok):
        if t[1] == 'jituduji' and i and tok[i - 1][1] == 'meri' and tok[i - 1][3] == '_':  # nonato2008-a2-x10-05.20
            n = tok[i - 1]
            analisar(n, *NOMES['meri'])
            n[6], n[7] = t[6], t[7]
            for y in tok:
                if y[6] is t:
                    y[6] = n
            analisar(t, 'jituduji', 'ADP', 'posp', 'Number=Sing|Person=3')
            t[6], t[7] = n, 'case'
            continue
        if t[1] not in ('ji', 'jire') or t[3] != '_' or not i or tok[i - 1][1].lower() not in NOMES:
            continue
        n = tok[i - 1]
        f = n[1].lower()
        era_case = n[7] == 'case'
        if f == 'remawu':
            if n[3] == 'ADP':
                analisar(n, 'remawu', 'ADV', 'adv', '_')
                n[7] = 'advmod'
            else:
                analisar(n, 'remawu', None, None, '_')
        else:
            analisar(n, *NOMES[f])
            x = n[6]
            if era_case and isinstance(x, list):
                n[6], n[7] = x[6], x[7]
                x[6], x[7] = n, 'nmod'
                for y in tok:
                    if y is not n and y is not x and y[6] is x and tok.index(y) > i:
                        y[6] = n
            if f == 'meri' and i > 1 and tok[i - 2][1] in ('awu', 'jawu'):
                d = tok[i - 2]
                if (d[3], d[7]) != ('DET', 'det') or d[6] is not n:
                    analisar(d, *det[d[1]])
                    d[6], d[7] = n, 'det'
        if t[1] == 'ji':
            analisar(t, 'ji', 'ADP', 'posp', 'Number=Sing|Person=3', '0-ji')
        else:
            analisar(t, 'ji', 'ADP', 'posp', 'Mood=Ind|Number=Sing|Person=3')
        t[6], t[7] = n, 'case'
    num = {id(t): str(i) for i, t in enumerate(tok, 1)}
    for t in tok:
        if isinstance(t[6], list):
            t[6] = num[id(t[6])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    ids = {r['id'] for r in csv.DictReader(open(FILA, encoding='utf-8'), delimiter='\t') if r['camada'] == 'frase'}
    blocos = CONLLU.read_text(encoding='utf-8').split('\n\n')
    det = {f: det_modelo(blocos, f) for f in ('awu', 'jawu')}
    log, n = [], 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in ids:
            continue
        linhas = b.strip('\n').split('\n')
        com, tok = [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#']
        acertar(tok, det)
        novo = com + ['\t'.join(t) for t in tok]
        if novo == linhas:
            continue
        n += 1
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(novo))
        log += [(m[1], x, y) for x, y in zip(linhas, novo) if x != y]
        print(m[1], '|', ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok[:14]))
    print(n, 'frases acertadas')
    if a.apply and n:
        CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('sent_id', 'antes', 'depois'))
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
