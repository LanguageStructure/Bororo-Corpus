#!/usr/bin/env python3
"""Aplica a revisão manual de FFG de 31/12/2026 (arquivo CorBo.conllu enviado por ele, feito sobre o commit 2e8ac75).

As frases revistas estão, como FFG as enviou, em CorBo/validation/revisao_ffg_20261231.conllu: 13 frases mudadas e hm-PC.088-1-2,
nova, dividida de hm-PC.088-1. hm-HM001-u196-1 (*Egore E!*) sai do corpus. Cada frase só entra se a do corpus ainda for a de
2e8ac75. Acertos de forma, sem mudar a análise (FORMA): número repetido em hm-PC.113-10; em hm-PC.088-1, o texto da segunda frase sai
do `# text` e *biapagare*, sem HEAD e núcleo de todas as outras palavras, fica como raiz.
Respostas de FFG no mesmo dia: *ji* em hm-PC.088-1 é ADP; hm-PC.113-10 volta a ter o trecho original em `text_por_trecho` e ganha
`text_por`; o `Morph=` que as palavras tinham antes da revisão é reposto.

Uso: python3 scripts/apply_revisao_ffg_20261231.py [--apply]
"""
import argparse
import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
REVISAO = ROOT / 'CorBo/validation/revisao_ffg_20261231.conllu'
LOG = ROOT / 'CorBo/validation/revisao_ffg_20261231.tsv'
BASE = '2e8ac75'
APAGAR = {'hm-HM001-u196-1'}
DEPOIS_DE = {'hm-PC.088-1-2': 'hm-PC.088-1'}
FORMA = {
    'hm-PC.113-10': [('\n5\tji\t', '\n6\tji\t')],
    'hm-PC.088-1': [('mako ji .      Icare mearudu pegare okwa bataru ji.', 'mako ji .'),
                    ('ji\tVERB\tv\tNumber=Sing|Person=3\t7\tcase\t_\t_', 'ji\tADP\tposp\tNumber=Sing|Person=3\t7\tcase\t_\tMorph=0-ji'),
                    ('\tbiapaga\tNOUN\tn\tMood=Ind\t_\tnmod\t', '\tbiapaga\tNOUN\tn\tMood=Ind\t0\troot\t')],
}


def blocos(s):
    return [b.strip('\n') for b in s.split('\n\n') if b.strip()]


def sid(b):
    m = re.search(r'^# sent_id = (.*)$', b, re.M)
    return m[1] if m else None


def morph(novo, velho):
    """Repõe o Morph= das palavras que continuam na frase (mesma forma, sem contar a maiúscula)."""
    m = {}
    for l in velho.split('\n'):
        t = l.split('\t')
        if len(t) == 10:
            m[t[1].lower()] = next((x for x in t[9].split('|') if x.startswith('Morph=')), None)
    out = []
    for l in novo.split('\n'):
        t = l.split('\t')
        if len(t) == 10 and 'Morph=' not in t[9] and m.get(t[1].lower()):
            t[9] = m[t[1].lower()] if t[9] == '_' else t[9] + '|' + m[t[1].lower()]
        out.append('\t'.join(t))
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    git = subprocess.run(['git', 'show', f'{BASE}:CorBo/Corpus_Files/CorBo.conllu'], cwd=ROOT, capture_output=True, check=True)
    base = {sid(b): b for b in blocos(git.stdout.decode('utf-8'))}
    rev = {sid(b): b for b in blocos(REVISAO.read_text(encoding='utf-8'))}
    for k, trocas in FORMA.items():
        for x, y in trocas:
            assert rev[k].count(x) == 1, (k, x)
            rev[k] = rev[k].replace(x, y)
    trecho = re.search(r'^# text_por_trecho = .*$', base['hm-PC.113-10'], re.M)[0]
    rev['hm-PC.113-10'] = re.sub(r'^# text_por_trecho = .*$', lambda m: '# text_por = Eu serei o encarregado dela mesmo.\n' + trecho,
                                 rev['hm-PC.113-10'], flags=re.M)
    rev = {k: morph(b, base[DEPOIS_DE.get(k, k)]) for k, b in rev.items()}
    s, log = CONLLU.read_text(encoding='utf-8'), []
    atual = {sid(b): b for b in blocos(s)}
    for k in [*rev, *APAGAR]:
        if k in DEPOIS_DE or atual.get(k) == rev.get(k):
            continue
        assert atual[k] == base[k], f'{k}: mudou no corpus depois de {BASE}'
        if k in APAGAR:
            s = s.replace(atual[k] + '\n\n', '', 1)
            log.append((k, 'FFG', 'frase apagada', atual[k], ''))
            continue
        novo = rev[k] + ''.join('\n\n' + rev[n] for n, d in DEPOIS_DE.items() if d == k)
        s = s.replace(atual[k], novo, 1)
        log.append((k, 'FFG', 'frase revista', atual[k], novo))
    print(len(log), 'mudanças:', *[f'{x[0]} ({x[2]})' for x in log], sep='\n  ')
    if not a.apply:
        print('Simulação: nada foi gravado.')
    elif log:
        CONLLU.write_text(s, encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((*x[:3], *(y.replace('\n', ' ¶ ').replace('\t', ' ') for y in x[3:])) for x in log)


if __name__ == '__main__':
    main()
