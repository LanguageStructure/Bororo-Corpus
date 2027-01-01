#!/usr/bin/env python3
"""*je* "rosto" com índice de pessoa (paradigma de FFG, 01/01/2027, 19:01).

ie meu rosto, ae teu, je dele/a, cee nosso (excl.), pae nosso (incl.), tae vosso, ee deles/as, tuie dele/a(s) mesmo/a(s).
Todas: NOUN, lema `je`, pessoa do índice, `Morph=i=je` etc. Aplicado antes de *kabi* "lavar" e nas frases de ROSTO, em que a tradução ou o
verbo (*codo* "pintar o rosto") mostra o sentido. As mesmas formas são também outras palavras (*ie* "nome dele", *ae* ADP) e não mudam.
*tuie* tem hoje o lema `ja`: fica para FFG decidir. Rodar depois de apply_kabi_verbo_20270101.py.

Uso: python3 scripts/apply_je_rosto_20270101.py [--apply]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/je_rosto_20270101.tsv'
FORMAS = {'ie': ('Number=Sing|Person=1', 'i=je'), 'ae': ('Number=Sing|Person=2', 'a=je'), 'cee': ('Clusivity=Ex|Number=Plur|Person=1', 'ce=je'),
          'pae': ('Clusivity=In|Number=Plur|Person=1', 'pa=je'), 'tae': ('Number=Plur|Person=2', 'ta=je'), 'ee': ('Number=Plur|Person=3', 'e=je')}
ROSTO = {'dic_0412', 'dic_0413', 'dic_0414', 'dic_1011', 'boe_ero_05_07', 'nonato2008-a2-20-08-05t.1.61', '434-4', '198-6', '714-22', '925-3', 'hm-HM001-u184-1'}
RELACAO = {'198-6': {'tae': 'obj'}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), []
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        pos = [k for k, l in enumerate(linhas) if l.count('\t') == 9]
        for n, k in enumerate(pos):
            t = linhas[k].split('\t')
            f = t[1].lower()
            kabi = n + 1 < len(pos) and linhas[pos[n + 1]].split('\t')[1].lower() == 'kabi'
            if not m or f not in FORMAS or not (kabi or m[1] in ROSTO):
                continue
            feats, morph = FORMAS[f]
            v = list(t)
            t[2:6] = ['je', 'NOUN', 'n', feats]
            t[7] = RELACAO.get(m[1], {}).get(f, t[7])
            misc = []
            for x in t[9].split('|'):
                if x.startswith('Auto='):
                    sobra = [c for c in x[5:].split('+') if c not in ('lemma', 'upos', 'xpos', 'feats', 'morph') and not (c == 'deprel' and t[7] != v[7])]
                    x = 'Auto=' + '+'.join(sobra) if sobra else ''
                if x and x != '_' and not x.startswith('Morph='):
                    misc.append(x)
            if not any(x.startswith('Auto=') for x in misc):
                misc = [x for x in misc if x != 'AutoLowConf=Yes']
            t[9] = '|'.join(misc + ['Morph=' + morph])
            if t != v:
                linhas[k] = '\t'.join(t)
                log.append((m[1], 'FFG', 'je rosto', ' '.join(v), ' '.join(t)))
                print(' ', m[1], ' '.join(v), ' -> ', ' '.join(t))
        partes[i] = '\n'.join(linhas)
    print(len(log), 'palavras')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    if log:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows(log)


if __name__ == '__main__':
    main()
