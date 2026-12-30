#!/usr/bin/env python3
"""*doge* ligado à palavra anterior, *pemegarewu ji* e *moto ji* (decisões de FFG, 30/12/2026).

1. *bope doge*, *Israel dogei*, *Judeu Doge*… -> *bopedoge*, *Israeldogei*, *Judeudoge*, nos textos documentais e no CorBo.conllu.
   Com aspas, elas passam para depois da palavra ligada: 'saco' doge -> 'sacodoge'.
   Na camada anotada, a palavra ligada fica com a análise da palavra principal, mais Number=Plur, e com a relação que o conjunto
   tinha (a de *doge*, que era o núcleo; as marcas Auto= de head e deprel são mantidas).
2. *pemegarewuji*, *Pegarewuji* -> *pemegarewu ji*, *Pegarewu ji* (só há nos textos documentais).
3. 10ª fila do editor, *motoji* -> *moto ji*: em Mc 9.18, *moto* NOUN, lema moto, com a relação da palavra inteira; *ji* ADP `case`.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_doge_ligado_20261230.py [--apply]
     (depois de integrar a fila)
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

LOG = ROOT / 'CorBo/validation/doge_ligado_20261230.tsv'
DOGE = re.compile(r'''(?<=[^\W\d_])(['"”’]?) +[Dd](oge(?:i|bo|ce|wo|do|re|nure|ie|ire|iwu|iwuge)?)(?!\w)''')
PEGA = re.compile(r'\b((?:pem|p)egarewu)ji\b', re.I)


def trocar(s, n=None):
    s, a = DOGE.subn(r'd\2\1', s)
    s, b = PEGA.subn(r'\1 ji', s)
    if n is not None:
        n.update({'doge': a, 'egarewuji': b})
    return s


def misc(principal, nucleo):
    """Auto= de lema, UPOS, XPOS e traços vem da palavra principal; de head e deprel, de doge."""
    def ler(t):
        return next((x[5:].split('+') for x in t[9].split('|') if x.startswith('Auto=')), [])
    auto = [c for c in ler(principal) if c not in ('head', 'deprel')] + [c for c in ler(nucleo) if c in ('head', 'deprel')]
    resto = [x for x in principal[9].split('|') if x != '_' and not x.startswith('Auto')]
    return '|'.join(['Auto=' + '+'.join(auto)] * bool(auto) + ['AutoLowConf=Yes'] * ('AutoLowConf=Yes' in principal[9]) + resto) or '_'


def frase(sid, tok):
    """Liga doge e anota moto ji. HEAD viram referências aos tokens e voltam a números no fim."""
    for t in tok:
        t[6] = tok[int(t[6]) - 1] if t[6] not in ('0', '_') else t[6]
    notas, i = [], 1
    while i < len(tok):
        p, t = tok[i - 1], tok[i]
        if re.fullmatch(r'doge\w*', t[1], re.I):
            assert t in (p[6], p[6][6]), (sid, p[1])  # doge é o núcleo, direto ou pelo nome anterior (Aroe pegarewu doge)
            notas.append((f'{p[1]} {t[1]}', p[1] + t[1]))
            p[1] += t[1]
            d = dict(x.split('=') for x in p[5].split('|') if x != '_')
            d['Number'] = 'Plur'
            p[5] = '|'.join(f'{k}={v}' for k, v in sorted(d.items()))
            p[9] = misc(p, t)
            p[6], p[7] = t[6], t[7]
            for x in tok:
                if x[6] is t:
                    x[6] = p
            del tok[i]
            continue
        if sid == 'NT-OCH-Mc-9.18' and p[1] == 'moto' and t[1] == 'ji' and t[3] == '_':
            notas.append(('motoji', 'moto ji'))
            p[2:6], p[9] = ['moto', 'NOUN', 'n', '_'], '_'
            t[2:] = ['ji', 'ADP', 'posp', 'Number=Sing|Person=3', p, 'case', '_', 'Morph=0-ji']
        i += 1
    for i, t in enumerate(tok, 1):
        t[0] = str(i)
    for t in tok:
        t[6] = t[6][0] if isinstance(t[6], list) else t[6]
    return notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log, n = {}, [], collections.Counter()
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = trocar(u['b'], n)
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False,
                                       descs=['doge ligado; ji separado de (pem)egarewu'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c), dict(n))
    blocos, nf = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for k, b in enumerate(blocos):
        if not re.search(r'^\d+\tdoge|^# sent_id = NT-OCH-Mc-9\.18$', b, re.M | re.I):
            continue
        sid = re.search(r'^# sent_id = (.*)$', b, re.M)[1]
        linhas = b.strip('\n').split('\n')
        com, velho = [l for l in linhas if l[0] == '#'], [l for l in linhas if l[0] != '#']
        tok = [l.split('\t') for l in velho]
        notas = frase(sid, tok)
        if not notas:
            continue
        nf += 1
        com = ['# text = ' + trocar(l[9:]) if l.startswith('# text = ') else l for l in com]
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(com + ['\t'.join(t) for t in tok]))
        log += [dict(id=sid, decisao='FFG', correcao='camada anotada', antes=x, depois=y) for x, y in notas]
        print('  ', sid, com[1][:150], '|', *[' '.join(t) for t in tok if any(t[1] in y.split() for _, y in notas)], sep='\n      ')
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
