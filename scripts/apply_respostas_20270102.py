#!/usr/bin/env python3
"""Respostas de FFG, 02/01/2027, 08:31.

1. 888-8 *Akire are akeno to co akeroguto to*: a raiz é o primeiro *to* (VERB).
2. "saber": o lema é `joruduiwa` em todas as formas (*ioruduiware*, *aerudiware*, *ceeruduware*, *eeruduwado* ...). Muda só o lema. Ficam de fora
   as derivadas com lema próprio (*joruduwadowu-*, *joruduwarewugere*, *joruduiwabokwa*) e *amearuduiwakare*.
3. 678-8 *ceedu* VERB.
4. *Joku kurirewu* é PROPN: *Joku* fica com o lugar do nome e *kurirewu* é `flat`; também *jokukurirewu(ge)*, escrito junto.
Rodar depois de apply_planilha5_20270102.py.

Uso: python3 scripts/apply_respostas_20270102.py [--apply]
"""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/respostas_20270102.tsv'
SABER = re.compile(r'(tu)?(i|a|ce|e|pa|ta|j)?[ie]*o?rudu?i?wa(re|kare|do|dodu|wo|mode|moduie|modukare|godure|godunure|dowugei|dowuge)?$', re.I)
DERIVADA = {'joruduwadowu', 'joruduwarewu', 'joruduiwabokwa'}
ARVORE = {1: ('2', 'dep'), 2: ('4', 'nsubj'), 3: ('4', 'obj'), 4: ('0', 'root'), 6: ('4', 'obl'), 8: ('4', 'punct')}   # 888-8


def grava(t, i, v, campo):
    if t[i] == v:
        return
    t[i] = v
    misc = []
    for c in t[9].split('|'):
        if c.startswith('Auto='):
            s = [y for y in c[5:].split('+') if y != campo]
            c = 'Auto=' + '+'.join(s) if s else ''
        if c and c != '_':
            misc.append(c)
    if not any(y.startswith('Auto=') for y in misc):
        misc = [y for y in misc if y != 'AutoLowConf=Yes']
    t[9] = '|'.join(misc) or '_'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log, lemas, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), [], Counter(), Counter()
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m:
            continue
        linhas = p.split('\n')
        pos = [k for k, l in enumerate(linhas) if l.count('\t') == 9]
        tok = [linhas[k].split('\t') for k in pos]
        antes, notas = [list(t) for t in tok], set()

        def classe(t, lema, upos, xpos, feats):
            for c, v, nome in ((2, lema, 'lemma'), (3, upos, 'upos'), (4, xpos, 'xpos'), (5, feats, 'feats')):
                grava(t, c, v, nome)

        for k, t in enumerate(tok):
            f = t[1].lower()
            if SABER.match(f) and t[2] not in DERIVADA and t[2] != 'joruduiwa' and t[3] not in ('ADP', 'X', '_'):
                lemas[(t[1].lower(), t[2], t[3])] += 1
                grava(t, 2, 'joruduiwa', 'lemma')
                notas.add('joruduiwa')
            plural = 'Number=Plur' if f.endswith('ge') else '_'
            if f in ('jokukurirewu', 'jokukurirewuge') and t[3] != 'PROPN':
                classe(t, 'jokukurirewu', 'PROPN', 'propn', plural)
                notas.add('Joku kurirewu')
            if f in ('kurirewu', 'kurirewuge') and k and tok[k - 1][1].lower() == 'joku' and (t[3] != 'PROPN' or t[7] != 'flat'):
                j = tok[k - 1]
                classe(j, 'joku', 'PROPN', 'propn', '_')
                classe(t, 'kurirewu', 'PROPN', 'propn', plural)
                if t[6] != '_' or j[6] != '_':
                    if j[6] == t[0]:
                        grava(j, 7, t[7], 'deprel')
                        grava(j, 6, t[6], 'head')
                    for x in tok:
                        if x[6] == t[0]:
                            grava(x, 6, j[0], 'head')
                    grava(t, 6, j[0], 'head')
                    grava(t, 7, 'flat', 'deprel')
                notas.add('Joku kurirewu')
            if m[1] == '678-8' and f == 'ceedu' and t[3] != 'VERB':
                classe(t, 'ceedu', 'VERB', 'v', 'Clusivity=Ex|Number=Plur|Person=1')
                notas.add('ceedu')
            if m[1] == '888-8':
                if t[0] == '4':
                    classe(t, 'to', 'VERB', 'vt', 'Number=Sing|Person=3')
                if int(t[0]) in ARVORE:
                    grava(t, 6, ARVORE[int(t[0])][0], 'head')
                    grava(t, 7, ARVORE[int(t[0])][1], 'deprel')
        if tok == antes:
            continue
        notas = notas or {'raiz'}
        n.update(notas)
        dif = [(x, y) for x, y in zip(antes, tok) if x != y]
        log.append((m[1], 'FFG', '; '.join(sorted(notas)), ' ¶ '.join(' '.join(x) for x, _ in dif), ' ¶ '.join(' '.join(y) for _, y in dif)))
        if notas != {'joruduiwa'}:
            print('  ', m[1], ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t, v in zip(tok, antes) if t != v))
        for k, t in zip(pos, tok):
            linhas[k] = '\t'.join(t)
        partes[i] = '\n'.join(linhas)
    if not a.apply:
        print(' '.join(f'{f}({l},{u}){q}' for (f, l, u), q in sorted(lemas.items())))
    print(len(log), 'frases', dict(n), sum(lemas.values()), 'lemas')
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
