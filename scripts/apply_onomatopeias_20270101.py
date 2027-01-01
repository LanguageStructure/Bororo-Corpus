#!/usr/bin/env python3
"""Sons imitados são X (regra de FFG, 01/01/2027): "*m* sozinho ou outras coisas do tipo […] são X, pois são algo como onomatopeias".

1. *m*, *mm*… em qualquer contexto (também os que eram INTJ ou PROPN).
2. SEM_CLASSE: sílabas soltas que estavam sem classe.
3. SONS: formas que já são X na maior parte do corpus (e *no*, marcado X por FFG na planilha), só quando a mesma forma se repete ao
   lado ou está sozinha entre pontuação. As marcadas INTJ ficam, e também *hm* INTJ (a confirmar por FFG).
Lema = forma; HEAD e DEPREL não mudam.

Uso: python3 scripts/apply_onomatopeias_20270101.py [--apply]
"""
import argparse
import collections
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/onomatopeias_20270101.tsv'
SEM_CLASSE = {'230-1': 'no', '268-13': 'm o', '268-15': 'o mu', '285-6': 'io', '310-1': 'm', '430-11': 'ta', '431-28': 'tuku', '451-25': 'ta',
              '526-6': 'pr', '555-7': 'ra', '748-14': 'ps', '764-13': 'jooo', '903-18': 'm', '926-15': 'piii', '929-17': 'hm', '934-7': 'kur', '944-2': 'm'}
FORA = {'390-5', '820-5'}   # *ka* que pode não ser som
SONS = set('tbr ka hu ga ru go jo hum wi pr ps pss ruru cuku fs brr br kr kb krai grai turi hm no'.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), [], collections.Counter()
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m or m[1] in FORA:
            continue
        linhas = p.split('\n')
        pos = [k for k, l in enumerate(linhas) if l.count('\t') == 9]
        tok = [linhas[k].split('\t') for k in pos]
        antes = [t[3] for t in tok]
        for j, t in enumerate(tok):
            w = t[1].lower()
            viz = [x for x in (j - 1, j + 1) if 0 <= x < len(tok)]
            solto = any(tok[x][1].lower() == w for x in viz) or all(antes[x] == 'PUNCT' for x in viz)
            if t[3] == 'X' or not (re.fullmatch('m+', w) or (t[3] == '_' and w in SEM_CLASSE.get(m[1], '').split())
                                   or (w in SONS and solto and t[3] not in ('INTJ', '_'))):
                continue
            velho = f'{t[1]} {t[3]}'
            auto = [c for c in re.findall(r'Auto=([^|]*)', t[9])[:1] for c in c.split('+') if c in ('head', 'deprel')]
            t[2:6], t[9] = [w, 'X', 'x', '_'], 'Auto=' + '+'.join(auto) if auto else '_'
            linhas[pos[j]] = '\t'.join(t)
            n[velho.lower()] += 1
            ouro = 'Auto=' not in p and '# auto_annotation' not in p
            log.append(dict(id=m[1], decisao='FFG', correcao='som imitado', antes=velho, depois=f'{t[1]} X',
                            ctx=('* ' if ouro else '') + ' '.join(x[1] for x in tok[max(0, j - 3):j + 4])))
        partes[i] = '\n'.join(linhas)
    print(len(log), 'tokens em', len({x['id'] for x in log}), 'frases;', dict(n.most_common()))
    if not a.apply:
        for x in log:
            if not re.match('m+ ', x['antes'], re.I):
                print('  ', x['id'], x['antes'], '|', x['ctx'])
        print('gold:', [(x['id'], x['antes'], x['ctx']) for x in log if x['ctx'][0] == '*'])
        print('Simulação: nada foi gravado.')
        return
    if log:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
