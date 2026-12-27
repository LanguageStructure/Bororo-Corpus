#!/usr/bin/env python3
"""Dois-pontos depois de verbos de fala nos textos documentais (decisão de FFG, 27/12/2026).

1. Repara 12 unidades em que a 3ª fila do Editor do CorBo colou *Egore* à palavra seguinte ("EgoreUre" -> "Egore Ure");
   em duas delas repõe também o apóstrofo que saiu.
2. Tira os dois-pontos depois de todas as formas de ako(re) "dizer" e de mako "falar", como FFG fez com "Egore:" no editor. O
   travessão ou hífen de fala que vem logo depois, na mesma linha ("akore: - Mato!"), sai junto, também como no editor.
3. O mesmo nas frases do CorBo.conllu: sai o sinal do texto e o token, e os HEAD são renumerados.
Só o texto bororo; as traduções e as fontes não mudam. Parte dos textos exibidos no site
(docs/data/corbo-units.json, gerado antes por build_corpus_indexes.py) e grava nas tabelas de cada coleção.

Rodar de novo depois de um importador que regrave as tabelas (Enciclopédia II, Catecismo 1919, Pajé Maria Pedrosa).

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_dois_pontos_fala_20261227.py [--apply]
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

LOG = ROOT / 'CorBo/validation/dois_pontos_fala_20261227.tsv'
COLADAS = ('FAC.019 FAC.023 BOR-CORBO-HM001-u077 BOR-CORBO-BM-REV-011-015 PAND.028 PAND.040 PAND.041 PAND.044 PAND.066 '
           'PAND.072 BOR-CORBO-COQ-S27-p016 BOR-CORBO-COQ-S34-p137').split()
INI = r'(?:(?<![^\W\d_])|(?<=\\n))'  # alguns textos têm "\n" escrito com barra e n; "24akore" traz o número do versículo
# formas de ako(re) "dizer" e de mako "falar": pessoa + modo
MODO = r'(?:re|r|ie|iagu|ia|ino|i|e|do|wo|modukare|mode|kare|nure)?'
VERBO = (r'(?:inago|akago|ako|cenago|pagago|tagago|tago|e?ego)' + MODO + r'|agore|'
         r'(?:imago|amago|cemago|pamago|tamago|emago|mako)(?:godu(?:re)?|' + MODO + ')')
FALA = re.compile(INI + rf'({VERBO})[ \t]?:(?:[ \t]*[-–—](?=[\s\w]|$))?(?=(\w?))', re.I)
# aqui "ako" é parte do nome de um canto (Jure Ika Ako), não o verbo
FORA = {'BOR-CORBO-COQ-S16-p053', '264-1'}


def reparar(uid, s):
    if uid not in COLADAS:
        return s
    if uid.endswith('S27-p016'):
        return s.replace("EgoreA 'A", "Egore 'A 'A", 1)
    if uid.endswith('S34-p137'):
        return s.replace("Egorem'm", "Egore 'm'm", 1)
    return re.sub(INI + r'Egore(?=[A-Z])', 'Egore ', s)


def frases(log):
    """Tira ":" depois de ako(re) e mako no CorBo.conllu."""
    blocos = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    n = 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] in FORA:
            continue
        linhas = b.strip('\n').split('\n')
        com, tok = [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#']
        fora = [j for j in range(1, len(tok)) if tok[j][1] == ':' and re.fullmatch(VERBO, tok[j - 1][1], re.I)]
        if not fora:
            continue
        assert not any(t[6] == tok[j][0] for t in tok for j in fora), m[1]
        num = {t[0]: str(i) for i, t in enumerate((t for j, t in enumerate(tok) if j not in fora), 1)} | {'0': '0', '_': '_'}
        tok = [t for j, t in enumerate(tok) if j not in fora]
        for t in tok:
            t[0], t[6] = num[t[0]], num[t[6]]
        com = [FALA.sub(lambda q: q[1] + (' ' if q[2] else ''), c) if c.startswith('# text =') else c for c in com]
        novo = '\n'.join(com + ['\t'.join(t) for t in tok])
        blocos[k] = b.replace('\n'.join(linhas), novo)
        n += len(fora)
        t0, t1 = (next(l for l in x if l.startswith('# text =')) for x in (linhas, com))
        log.append(dict(id=m[1], decisao='FFG', correcao='frase anotada: dois-pontos depois de verbo de fala'
                        + (' (sem marca automática)' if fila.eh_gold('\n'.join(linhas)) else ''), antes=t0, depois=t1))
        print('  ', m[1], '|', t1[9:109], '| sem marca automática' if fila.eh_gold('\n'.join(linhas)) else '')
    return '\n\n'.join(blocos), n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, n, rep = {}, collections.Counter(), 0
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        r = reparar(u['id'], u['b'])
        rep += r != u['b']
        novo = r
        if u['id'] not in FORA:
            for m in FALA.finditer(r):
                n[m[1].lower()] += 1
            novo = FALA.sub(lambda m: m[1] + (' ' if m[2] else ''), r)
        if novo != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': novo, 'p': u['p']}, quebra=False,
                                       descs=['dois-pontos depois de verbo de fala' if r == u['b'] else 'repara Egore colado'])
    print(rep, 'unidades reparadas;', sum(n.values()), 'dois-pontos em', len(mud), 'unidades', dict(n))
    log = []
    saidas, c = fila.integrar_textos(mud, log)
    print(dict(c))
    for x in log:
        if x['decisao'].startswith('conflito'):
            print('  ', x['id'], x['decisao'])
    conllu, nf = frases(log)
    print(nf, 'dois-pontos retirados das frases anotadas')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if nf:
        fila.CONLLU.write_text(conllu, encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)
        print('gravado:', LOG.relative_to(ROOT), 'e', len(saidas), 'arquivos de texto')


if __name__ == '__main__':
    main()
