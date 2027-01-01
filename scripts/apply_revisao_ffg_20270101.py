#!/usr/bin/env python3
"""Aplica a revisão manual de FFG de 01/01/2027 (arquivo CorBo.conllu enviado por ele, sobre a versão que enviou em 31/12/2026).

1. Frases revistas: como FFG as enviou, em CorBo/validation/revisao_ffg_20270101.conllu (16 mudadas e NT-OCH-Mc-11.33-2, nova, dividida
   de NT-OCH-Mc-11.33; 839-16 e 839-17 vieram coladas na conversa). Cada uma só entra se a do corpus ainda for a do commit BASE. FORMA traz os acertos que não são de análise
   e os que FFG confirmou depois.
2. *imedu*: lema ime, Number=Sgtv (também onde estava Number=Sing ou sem traço). No arquivo as formas estavam com maiúscula (*Imedu*), sem mudança no texto;
   a forma do corpus fica.
3. *tugerabararedo* -> *tugera bararedo*: *tugera* NOUN, lema era, `obj` de *bararedo*; *bararedo* VERB, lema barare, com a relação da
   palavra inteira.
4. *jokuji* -> *joku ji*: *joku* NOUN, lema joku, `obl` (raiz onde a palavra era a raiz); *ji* ADP, `case`.

Uso: python3 scripts/apply_revisao_ffg_20270101.py [--apply]
"""
import argparse
import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
REVISAO = ROOT / 'CorBo/validation/revisao_ffg_20270101.conllu'
LOG = ROOT / 'CorBo/validation/revisao_ffg_20270101.tsv'
BASE = '52e951c'
DEPOIS_DE = {'NT-OCH-Mc-11.33-2': 'NT-OCH-Mc-11.33'}
FORMA = {
    'NT-OCH-Mc-7.12': [('Number=Plur|Person=2|Polarity=Neg\t9\troot\t', 'Number=Plur|Person=2|Polarity=Neg\t9\tnsubj\t')],
    'NT-OCH-Mc-7.15': [('\timedu\timedu\tVERB\tv\tNumber=Sing|Person=3\t', '\timedu\time\tNOUN\tn\tNumber=Sgtv\t'),
                       ('\tto\tto\tVERB\tv\tNumber=Sing|Person=3\t4\tcase\t_\t_', '\tto\tto\tADP\tposp\tNumber=Sing|Person=3\t4\tcase\t_\tMorph=0-to')],
    'NT-OCH-Mc-10.13-tit': [('\n1\tJesus', '\n# note = título de perícope\n1\tJesus')],
    'NT-OCH-Mc-11.33': [('ceruduwakare . Icare Jesus akore ei imi jamedu imagomodukare tai kodiba iro oino .', 'ceruduwakare .')],
    'NT-OCH-Mc-12.38': [('Person=2|Number=Plur', 'Number=Plur|Person=2')],
    'NT-OCH-Mc-12.41-tit': [('\t_\troot\t', '\t0\troot\t')],
}


def blocos(s):
    return [b.strip('\n') for b in s.split('\n\n') if b.strip()]


def sid(b):
    m = re.search(r'^# sent_id = (.*)$', b, re.M)
    return m[1] if m else None


def metadados(k, b, velho):
    """text_port -> text_por (vazio sai); trecho da tradução na ordem original; Morph= das palavras que já tinham."""
    b = re.sub(r'^# text_port *=[ \t]*\n', '', b, flags=re.M)
    b = re.sub(r'^# text_port *= *(.*?) *$', r'# text_por = \1', b, flags=re.M)
    m = re.search(r'^# text_por_trecho = .*$', velho, re.M)
    n = re.search(r'^# text_por_trecho = (.*?\S) {3,}.*$', b, re.M)
    if m and n:
        b = b.replace(n[0], f'# text_por = {n[1]}\n{m[0]}')
    mor = {t[1].lower(): x for l in velho.split('\n') if l.count('\t') == 9 for t in [l.split('\t')] for x in t[9].split('|') if x.startswith('Morph=')}
    out = []
    for l in b.split('\n'):
        t = l.split('\t')
        if len(t) == 10 and 'Morph=' not in t[9] and t[1].lower() in mor:
            t[9] = mor[t[1].lower()] if t[9] == '_' else t[9] + '|' + mor[t[1].lower()]
        out.append('\t'.join(t))
    return '\n'.join(out)


def palavras(b):
    """Regras 2 a 4. Devolve (bloco, notas)."""
    linhas = b.split('\n')
    com, tok = [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#']
    notas, out, mapa = [], [], {}
    for t in tok:
        f = t[1].lower()
        if f == 'imedu' and t[2:4] == ['imedu', 'NOUN'] and t[5] in ('Number=Sgtv', 'Number=Sing', '_'):
            t[2], t[5] = 'ime', 'Number=Sgtv'
            t[9] = re.sub(r'(?<=Auto=)(\S+)', lambda m: '+'.join(c for c in m[1].split('|')[0].split('+') if c not in ('lemma', 'feats')) + m[1][len(m[1].split('|')[0]):], t[9])
            notas.append('imedu: lema ime')
        auto = [c for x in t[9].split('|') if x.startswith('Auto=') for c in x[5:].split('+')]
        if f == 'tugerabararedo':
            a, v = t[1][:-len('bararedo')], t[:]
            out.append(['', a, 'era', 'NOUN', 'n', 'Person=3|Reflex=Yes', v, 'obj', '_', '_'])
            v[1:6] = ['bararedo', 'barare', 'VERB', 'v', 'Number=Sing|Person=3|Voice=Cau']
            v[9] = 'Auto=head+deprel' if 'head' in auto else '_'
            out.append(v)
            mapa[t[0]] = v
            notas.append('tugerabararedo > tugera bararedo')
        elif f == 'jokuji':
            n = t[:]
            n[1:6] = [t[1][:-2], 'joku', 'NOUN', 'n', 'Number=Sing|Person=3']
            n[7] = 'root' if t[7] == 'root' else 'obl'
            n[9] = 'Auto=head' if 'head' in auto else '_'
            out += [n, ['', 'ji', 'ji', 'ADP', 'posp', 'Number=Sing|Person=3', n, 'case', '_', 'Morph=0-ji']]
            mapa[t[0]] = n
            notas.append('jokuji > joku ji')
        else:
            out.append(t)
            mapa[t[0]] = t
    if not notas:
        return b, notas
    for t in out:
        if not isinstance(t[6], list) and t[6] not in ('0', '_'):
            t[6] = mapa[t[6]]
    for i, t in enumerate(out, 1):
        t[0] = str(i)
    for t in out:
        t[6] = t[6][0] if isinstance(t[6], list) else t[6]
    com = [re.sub(r'(?i)(tugera)(bararedo)', r'\1 \2', re.sub(r'(?i)\b(joku)ji\b', r'\1 ji', l)) if l.startswith('# text = ') else l for l in com]
    return '\n'.join(com + ['\t'.join(t) for t in out]), notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    git = subprocess.run(['git', 'show', f'{BASE}:CorBo/Corpus_Files/CorBo.conllu'], cwd=ROOT, capture_output=True, check=True)
    base = {sid(b): b for b in blocos(git.stdout.decode('utf-8'))}
    rev = {}
    for b in blocos(REVISAO.read_text(encoding='utf-8')):
        k = sid(b)
        for x, y in FORMA.get(k, []):
            assert b.count(x) == 1, (k, x, b.count(x))
            b = b.replace(x, y)
        b = re.sub(r'\tImedu(\time\tNOUN\tn\tNumber=Sgtv)', lambda m: ('\tImedu' if k.endswith('13.24-tit') else '\timedu') + m[1], b)
        rev[k] = palavras(metadados(k, b, base[DEPOIS_DE.get(k, k)]))[0]
    partes, log, n = CONLLU.read_text(encoding='utf-8').split('\n\n'), [], {}
    for i, p in enumerate(partes):
        b = p.strip('\n')
        k = sid(b)
        if not k or k in DEPOIS_DE:
            continue
        if k in rev and b != rev[k]:
            assert b == base[k], f'{k}: mudou no corpus depois de {BASE}'
            novo, notas = rev[k] + ''.join('\n\n' + rev[x] for x, d in DEPOIS_DE.items() if d == k), ['frase revista']
        else:
            # FFG corrigiu a grafia desta frase no arquivo: tugerabraredo -> tugerabararedo
            novo, notas = palavras(b.replace('tugerabraredo', 'tugerabararedo') if k == 'hm-GBAK.043-6' else b)
        for x in notas:
            n[x] = n.get(x, 0) + 1
        if novo != b:
            log.append((k, 'FFG', '; '.join(dict.fromkeys(notas)), b, novo))
            partes[i] = p.replace(b, novo)
    print(len(log), 'frases;', n)
    if not a.apply:
        print('Simulação: nada foi gravado.')
    elif log:
        CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((*x[:3], *(y.replace('\n', ' ¶ ').replace('\t', ' ') for y in x[3:])) for x in log)


if __name__ == '__main__':
    main()
