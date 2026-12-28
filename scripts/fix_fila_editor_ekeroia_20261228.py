#!/usr/bin/env python3
"""8ª fila do Editor do CorBo (28/12/2026) e regras já decididas nas duas coleções novas.

1. Análise de *eke roia (ji)* no CorBo.conllu, por decisão de FFG: *eke* NOUN, lema ke, 3ª pessoa do plural, `nmod` de *roia*;
   *roia* NOUN, lema roia, com a relação da palavra inteira; *ji* ADP `case`. Se a palavra inteira era `case` do nome anterior,
   *roia* toma o lugar dele e o nome passa a `nmod` (regra de fix_fila_editor_ji_20261227.py).
2. Boe Eke Roia e Aroe Etawujedu entraram no corpus depois das filas anteriores: aplica a elas as mesmas regras de FFG (REGRAS):
   sem dois-pontos depois de *ako(re)* e *mako*; *rogu* ligado à palavra anterior e com a posposição separada; *baru to*,
   *moto to*; *barae*; *aeruduw-*; *imedu ji*, *bataru ji*, *aredu ji*…; *Uu!*; *eke roia*.
   No Boe Eke Roia, a tabela de versos (página de leitura) muda junto.

Rodar de novo depois de build_boe_ekeroia.py ou build_aroe_etawujedu.py, que regravam as tabelas.
Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/fix_fila_editor_ekeroia_20261228.py [--apply]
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
import apply_aeruduwo_maku_20261227 as aer  # noqa: E402
import apply_dois_pontos_fala_20261227 as fala  # noqa: E402
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/fila_editor_ekeroia_20261228.tsv'
COLECOES = {'Boe Eke Roia', 'Aroe Etawujedu'}
BEK = ROOT / 'CorBo_vNext/texts/boe-ekeroia'
FRASES = {'boe_ero_01_31', '947-6', '970-6'}
REGRAS = [
    ('dois-pontos depois de verbo de fala', lambda s: fala.FALA.sub(lambda m: m[1] + (' ' if m[2] else ''), s)),
    ('rogu ligado', lambda s: re.sub(r'(?<=[^\W\d_]) rogu', 'rogu', s)),
    ('posposição separada de rogu', lambda s: re.sub(r'(?<=[^\W\d_])rogu(ji|to|ce)\b', r'rogu \1', s)),
    ('baru to, moto to', lambda s: re.sub(r'\b(baru|moto)to\b', r'\1 to', s, flags=re.I)),
    ('brae > barae', lambda s: re.sub(r'\bbrae', 'barae', s)),
    ('aerduw- > aeruduw-, maku inai', lambda s: aer.trocar('', s)),
    ('ji separado', lambda s: re.sub(r'\b(wadaru|bataru|meri|imedu|aredu)ji\b', r'\1 ji', s)),
    ('U! > Uu!', lambda s: re.sub(r'(?<!\w)([Uu])!', r'\1u!', s)),
    ('eke roia', lambda s: re.sub(r'\bekeroia(ji\b)?', lambda m: 'eke roia' + (' ji' if m[1] else ''), s)),
]


def regras(s):
    quais = []
    for nome, f in REGRAS:
        n = f(s)
        if n != s:
            quais.append(nome)
        s = n
    return s, quais


def versos(mudadas):
    """Tabela de versos do Boe Eke Roia, com as mesmas regras; a estrofe tem de continuar igual à junção dos versos."""
    t = fila.Tabela(BEK / 'boe_ekeroia_versos.tsv')
    estrofes, n = collections.defaultdict(list), 0
    for r in t.linhas:
        novo = regras(r['bororo'])[0]
        n += novo != r['bororo']
        r['bororo'] = novo
        estrofes[r['estrofe']].append(novo)
    for uid, texto in mudadas.items():
        if uid in estrofes:
            assert ' / '.join(estrofes[uid]) == texto, uid
    return t, n


def frase(tok):
    """Anota eke + roia (+ ji); HEAD viram referências aos tokens (os números já são os novos)."""
    for i, r in enumerate(tok):
        if r[1] != 'roia' or tok[i - 1][1] != 'eke' or tok[i - 1][3] != '_':
            continue
        eke, ji = tok[i - 1], tok[i + 1] if tok[i + 1][1] == 'ji' else None
        if r[7] == 'case':
            nome = tok[int(r[6]) - 1]
            r[6], r[7] = nome[6], nome[7]
            nome[6], nome[7] = r[0], 'nmod'
        r[2:6], r[9] = ['roia', 'NOUN', 'n', '_'], '_'
        eke[2:] = ['ke', 'NOUN', 'n', 'Number=Plur|Person=3', r[0], 'nmod', '_', '_']
        if ji:
            ji[2:] = ['ji', 'ADP', 'posp', 'Number=Sing|Person=3', r[0], 'case', '_', 'Morph=0-ji']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log, n, nomes = {}, [], collections.Counter(), {}
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        if u['collection'] in COLECOES:
            s, q = regras(u['b'])
            if s != u['b']:
                n.update(q)
                nomes[u['id']] = s
                mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=q)
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'unidades', dict(c), dict(n))
    vs, nv = versos(nomes)
    print(nv, 'versos do Boe Eke Roia')

    blocos, nf = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in FRASES:
            continue
        linhas = b.split('\n')
        idx = [i for i, l in enumerate(linhas) if l.count('\t') == 9]
        tok = [linhas[i].split('\t') for i in idx]
        frase(tok)
        for i, t in zip(idx, tok):
            novo = '\t'.join(t)
            if novo != linhas[i]:
                log.append(dict(id=m[1], decisao='FFG', correcao='análise de eke roia', antes=linhas[i], depois=novo))
                linhas[i] = novo
                nf += 1
        blocos[k] = '\n'.join(linhas)
        print('  ', m[1], ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok))
    print(nf, 'tokens anotados')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if nv:
        vs.path.write_bytes(vs.texto().encode('utf-8'))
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
