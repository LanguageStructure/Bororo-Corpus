#!/usr/bin/env python3
"""Planilha "palavras que faltam", 3ª parte (decisões de FFG, 01/01/2027, a partir das 18:35).

*kaire* = *kai* + *=re*: ADP, lema kai, `Mood=Ind`, Morph=kai=re, em todo o corpus. Em hm-PAND.018-10 (*Nowu kaire Boere…*), que
estava NOUN, passa a `case` de *nowu*, e *nowu* a `obl` do verbo.
*ewudore* (265-4) = *e-* + *butore* (chocalho de unhas): NOUN, lema butore, 3PL.

TOKEN: palavras sem classe respondidas na planilha (lida às 18:41); lema e traços da mesma forma no corpus, quando há.

Uso: python3 scripts/apply_planilha4_20270101.py [--apply]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/planilha4_20270101.tsv'
# em todo o corpus: {forma: [lema, UPOS, XPOS, traços, Morph]}
FORMA = {'kaire': ['kai', 'ADP', 'posp', 'Mood=Ind|Number=Sing|Person=3', 'kai=re'],
         'ewudore': ['butore', 'NOUN', 'n', 'Number=Plur|Person=3', '']}
# só onde faltava a classe: {(frase, forma): [lema, UPOS, XPOS, traços, Morph]}
TOKEN = {('boe_ero_02_42', 'iwoganure'): ['iwoganure', 'VERB', 'v', 'Aspect=Prog|Mood=Ind|Number=Sing|Person=1', ''],
         ('265-4', 'kiadodu'): ['kia', 'NOUN', 'n', '_', ''],
         ('442-2', 'tudadu'): ['tudadu', 'NOUN', 'n', '_', ''],
         ('441-10', 'mugu'): ['mugu', 'NOUN', 'n', 'Number=Sing', '']}
TOKEN |= {(f, 'wo'): ['wo', 'INTJ', 'intj', '_', ''] for f in ('239-4', '308-6', '331-9', '331-9#2')}
TOKEN |= {(f, 'kabi'): ['kabi', 'VERB', 'v', '_', ''] for f in ('441-10', '442-2')}
# {frase: {token: (núcleo, relação)}}
ARVORE = {'hm-PAND.018-10': {1: (5, 'obl'), 2: (1, 'case')}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), []
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        antes = list(linhas)
        for k, l in enumerate(linhas):
            t = l.split('\t')
            if not m or len(t) != 10:
                continue
            x = FORMA.get(t[1].lower()) or (TOKEN.get((m[1], t[1].lower())) if t[3] == '_' else None)
            if x:
                auto = [y for z in t[9].split('|') if z.startswith('Auto=') for y in z[5:].split('+') if y in ('head', 'deprel')]
                t[2:6] = x[:4]
                t[9] = '|'.join(y for y in (x[4] and f'Morph={x[4]}', auto and 'Auto=' + '+'.join(auto)) if y) or '_'
            h = ARVORE.get(m[1], {}).get(int(t[0]) if t[0].isdigit() else 0)
            if h:
                t[6:8] = [str(h[0]), h[1]]
                t[9] = re.sub(r'\|?Auto=head\+deprel$', '', t[9]) or '_'
            linhas[k] = '\t'.join(t)
        if linhas != antes:
            partes[i] = '\n'.join(linhas)
            log.append((m[1], 'FFG', 'planilha 4', ' ¶ '.join(x for x in antes if x not in linhas).replace('\t', ' '),
                        ' ¶ '.join(x for x in linhas if x not in antes).replace('\t', ' ')))
            print('  ', m[1], log[-1][4])
    print(len(log), 'frases')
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
