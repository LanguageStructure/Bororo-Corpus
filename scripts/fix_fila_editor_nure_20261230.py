#!/usr/bin/env python3
"""Análise da 11ª fila do Editor do CorBo (30/12/2026), por decisão de FFG.

1. *-rewuji* -> *-rewu ji*: *-rewu* é NOUN, Mood=Ind|Nomzr=Rel, com os lemas de LEMAS ('_' onde FFG ainda não sabe); *ji* é ADP.
   Se a palavra inteira era `case` do nome anterior (*joku kurirewuji*), o nome continua núcleo, *-rewu* é `nmod` dele e *ji* é
   `case` dele, como em *ba kurirewurogu to* (Mc 8.26) e na maioria das frases. Nos outros casos, *-rewu* fica com a relação da
   palavra inteira (`advmod` passa a `obl`) e *ji* é `case` de *-rewu*.
2. *bakaruji* -> *bakaru ji*: *bakaru* NOUN com a relação da palavra inteira, *ji* `case`.
3. *nure* sempre ligado à palavra anterior: a palavra ligada fica com lema, classe e traços da palavra principal, mais
   Aspect=Prog|Mood=Ind, e com a relação que o conjunto tinha; marcas Auto= das colunas herdadas mantidas. O estado anterior das
   frases é lido do git (ANTES).
4. Textos documentais: também com maiúscula (*Bakaru ji*, *Eimejeranure*); *nure* não se liga à pontuação (volta o espaço).

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/fix_fila_editor_nure_20261230.py [--apply]
     (depois de integrar a fila)
"""
import argparse
import collections
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

ANTES = 'f49f8e4'
LOG = ROOT / 'CorBo/validation/fila_editor_nure_20261230.tsv'
LEMAS = {'kurirewu': 'kuri', 'amirewu': 'amirewu', 'rakarewu': 'raka', 'juirewu': 'juirewu', 'ururewu': 'uru',
         'ikurewu': '_', 'iworewu': '_', 'akorewu': 'ako', 'takorewu': 'tako', 'cerewu': 'ce', 'oecerewu': 'oecerewu',
         'bapoarewu': 'bapoarewu', 'motorewu': 'moto', 'riboarewu': 'riboarewu', 'pegagodurewu': 'pega'}


def texto(s, n=None):
    s, a = re.subn(r'([,)])nure\b', r'\1 nure', s)
    s, b = re.subn(r'\bBakaruji\b', 'Bakaru ji', s)
    s, c = re.subn(r'(?<=[^\W\d_]) +[Nn]ure\b', 'nure', s)
    if n is not None:
        n.update({'espaço depois de vírgula ou parêntese': a, 'Bakaru ji': b, 'nure ligado': c})
    return s


def rewu_ji(tok):
    notas = []
    for n, j in zip(tok, tok[1:]):
        f = n[1].lower()
        if j[1] != 'ji' or j[3] != '_' or not (f in LEMAS or f == 'bakaru'):
            continue
        nucleo = n[0]
        if f == 'bakaru':
            n[2:6] = ['bakaru', 'NOUN', 'n', '_']
        else:
            n[2:6] = [LEMAS[f], 'NOUN', 'n', 'Mood=Ind|Nomzr=Rel']
            if n[7] == 'case':
                nucleo, n[7] = n[6], 'nmod'
            elif n[7] == 'advmod':
                n[7] = 'obl'
        n[9] = '_'
        sem = n[6] == '_'
        j[2:] = ['ji', 'ADP', 'posp', 'Number=Sing|Person=3', '_' if sem else nucleo, '_' if sem else 'case', '_', 'Morph=0-ji']
        notas.append((n[1] + 'ji', f'{n[1]} ji {n[2]} {n[7]}'))
    return notas


def nure(tok):
    """Liga nure e renumera; HEAD viram referências aos tokens."""
    for t in tok:
        t[6] = tok[int(t[6]) - 1] if t[6] not in ('0', '_') else t[6]

    def acima(t):
        r = []
        while isinstance(t[6], list) and not any(t[6] is x for x in r):
            t = t[6]
            r.append(t)
        return r
    notas, i = [], 1
    while i < len(tok):
        p, t = tok[i - 1], tok[i]
        if t[1].lower() != 'nure' or not p[1][-1].isalpha():
            i += 1
            continue
        rel = t if any(x is t for x in acima(p)) else p
        assert rel is t or any(x is p for x in acima(t)), p[1]
        notas.append((f'{p[1]} {t[1]}', f'{p[1]}nure'))

        def auto(x):
            return next((y[5:].split('+') for y in x[9].split('|') if y.startswith('Auto=')), [])
        a = [c for c in auto(p) if c not in ('head', 'deprel')] + [c for c in ('head', 'deprel') if c in auto(rel)]
        resto = [y for y in p[9].split('|') if y != '_' and not y.startswith('Auto')]
        baixa = any('AutoLowConf=Yes' in x[9] for x in ((p, t) if rel is t else (p,)))
        d = dict(y.split('=') for y in p[5].split('|') if y != '_')
        d.update(Aspect='Prog', Mood='Ind')
        p[1] += 'nure'
        p[5] = '|'.join(f'{k}={v}' for k, v in sorted(d.items()))
        p[6], p[7] = rel[6], rel[7]
        p[9] = '|'.join(['Auto=' + '+'.join(a)] * bool(a) + ['AutoLowConf=Yes'] * baixa + resto) or '_'
        for x in tok:
            if x[6] is t and x is not p:
                x[6] = p
        del tok[i]
        notas[-1] += (p,)
    for i, t in enumerate(tok, 1):
        t[0] = str(i)
    for t in tok:
        t[6] = t[6][0] if isinstance(t[6], list) else t[6]
    return notas


def sid(b):
    m = re.search(r'^# sent_id = (.*)$', b, re.M)
    return m[1] if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log, n = {}, [], collections.Counter()
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = texto(u['b'], n)
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['nure ligado; Bakaru ji'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c), dict(n))
    git = subprocess.run(['git', 'show', f'{ANTES}:CorBo/Corpus_Files/CorBo.conllu'], cwd=ROOT, capture_output=True, check=True)
    velho = {sid(b): b for b in git.stdout.decode('utf-8').split('\n\n') if re.search(r'^\d+\t[Nn]ure\t', b, re.M)}
    blocos, nf = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for k, b in enumerate(blocos):
        s = sid(b)
        if not s or not (s in velho or re.search(r'^\d+\t\w+(rewu|bakaru)\t.*\n\d+\tji\t_\t_', b, re.M | re.I)
                         or re.search(r'^\d+\tbakaru\t.*\n\d+\tji\t_\t_', b, re.M | re.I)):
            continue
        atual = b.strip('\n').split('\n')
        fonte = velho[s].strip('\n').split('\n') if s in velho else atual
        com, tok = [l for l in fonte if l[0] == '#'], [l.split('\t') for l in fonte if l[0] != '#']
        notas = nure(tok) if s in velho else rewu_ji(tok)
        if s in velho:
            com = ['# text = ' + texto(l[9:]) if l.startswith('# text = ') else l for l in com]
            assert ''.join(t[1] for t in tok).lower() == ''.join(l.split('\t')[1] for l in atual if l[0] != '#').lower(), s
        novo = com + ['\t'.join(t) for t in tok]
        if novo == atual:
            continue
        nf += 1
        blocos[k] = b.replace('\n'.join(atual), '\n'.join(novo))
        for x in notas:
            log.append(dict(id=s, decisao='FFG', correcao='camada anotada', antes=x[0], depois=x[1]))
        print('  ', s, '|', ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok)[:420], '|',
              *[f'{t[1]} {t[2]} {t[5]} {t[9]}' for x in notas for t in x[2:]])
    print(nf, 'frases')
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
