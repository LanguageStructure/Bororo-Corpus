#!/usr/bin/env python3
"""*goia* não existe: é variante de *koia* depois de índice de pessoa (decisão de FFG, 01/01/2027).

*eigoia* (e=koia), *igoia*/*iigoia*, *ceigoia*, *taigoia*, com ou sem *-re*: ADP, lema koia, com a pessoa do índice e Morph=.
Com nome antes (*marenaruie eigoia*, *barae eigoia*), o nome é `obl` do verbo e a posposição é `case` dele; sem nome, é `obl` do verbo.
Com *karega* (*Mare igoia karega*) é o predicado e a relação não muda. ARVORE: {frase: {token: (núcleo, relação)}}.
Ficam: *goia* isolado (276-2, hm-AIJF.062-2), *inagoia* (hm-GBAK.032) e *egoia* (hm-BARU.032-1), a decidir; *dukoia(re)*.

Uso: python3 scripts/apply_koia_flexionado_20270101.py [--apply]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/koia_flexionado_20270101.tsv'
FORMA = re.compile(r'(e(?=i)|i|ce(?=i)|ta(?=i))(i?)goia(re)?', re.I)
PESSOA = {'e': ('e', 'Number=Plur|Person=3'), 'i': ('i', 'Number=Sing|Person=1'), 'ce': ('ce', 'Clusivity=Ex|{m}Number=Plur|Person=1'),
          'ta': ('ta', 'Number=Plur|Person=2')}
ARVORE = {'AdugoBiri-2.10-24': {17: (15, 'case'), 18: (13, 'punct')},
          '293-5': {11: (10, 'obl'), 12: (14, 'obl'), 13: (12, 'case')},
          '716-5': {1: (3, 'obl')}, '716-6': {1: (3, 'obl')}, '741-16': {1: (3, 'obl'), 3: (0, 'root')},
          '897-6': {9: (7, 'case')}, '963-2': {8: (5, 'obl'), 9: (8, 'case'), 10: (5, 'punct')},
          'NT-OCH-Mc-6.26': {16: (19, 'obl'), 17: (16, 'case')}, 'NT-OCH-Mc-13.9': {24: (20, 'obl')},
          'NT-OCH-Mc-16.17': {5: (10, 'obl'), 6: (5, 'case')},
          'hm-AROC.014-2': {1: (3, 'obl'), 2: (1, 'case'), 8: (10, 'obl'), 9: (8, 'case')}, 'hm-AROC.014-3': {1: (3, 'obl'), 2: (1, 'case')},
          'hm-ARUA.004-3': {1: (4, 'obl'), 2: (1, 'case')}, 'hm-FAC.032-3': {8: (5, 'parataxis'), 9: (8, 'case'), 10: (8, 'punct')},
          'hm-JAKO.013-9': {1: (4, 'obl'), 4: (0, 'root')}, 'hm-JAKO.013-10': {1: (4, 'obl'), 4: (0, 'root')},
          'hm-PAND.016-2': {2: (7, 'obl'), 3: (2, 'case'), 4: (2, 'aux')}, 'hm-CIR.006-9': {1: (4, 'cc'), 2: (4, 'obl')},
          'hm-AIJF.041-9': {1: (5, 'obl'), 2: (1, 'case')}, 'hm-AIJF.071-3': {4: (6, 'obl'), 5: (4, 'case')}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), []
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        tok = {l.split('\t')[0]: (k, l.split('\t')) for k, l in enumerate(linhas) if l.count('\t') == 9}
        alvo = [t for _, t in tok.values() if FORMA.fullmatch(t[1]) and not (t[2] == 'koia' and t[3] == 'ADP')]
        if not m or not alvo:
            continue
        antes = list(linhas)
        for t in alvo:
            f = FORMA.fullmatch(t[1])
            ind, tr = PESSOA[f[1].lower()]
            tr = tr.format(m='Mood=Ind|' if f[3] else '') if '{m}' in tr else ('Mood=Ind|' if f[3] else '') + tr
            auto = [c for x in t[9].split('|') if x.startswith('Auto=') for c in x[5:].split('+') if c in ('head', 'deprel')]
            t[2:6] = ['koia', 'ADP', 'posp', tr]
            t[9] = '|'.join(x for x in ('Morph=' + ind + '=koia' + ('=re' if f[3] else ''), 'Auto=' + '+'.join(auto) if auto else '') if x)
        for k, (h, r) in ARVORE.get(m[1], {}).items():
            tok[str(k)][1][6:8] = [str(h), r]
        for k, t in tok.values():
            linhas[k] = '\t'.join(t)
        T = [t for _, t in tok.values()]
        assert sum(t[6] == '0' for t in T) <= 1, m[1]
        partes[i] = '\n'.join(linhas)
        log.append(dict(id=m[1], antes=' ¶ '.join(l for l in antes if l not in linhas).replace('\t', ' '), depois=' ¶ '.join(l for l in linhas if l not in antes).replace('\t', ' ')))
        print('  ', m[1], ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in T)[:330] if len(T) < 14 else [' '.join(t[:8]) for t in alvo])
    print(len(log), 'frases')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    if log:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], 'FFG', 'koia flexionado, ADP', x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
