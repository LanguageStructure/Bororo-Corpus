#!/usr/bin/env python3
"""Acertos da 5ª fila do Editor do CorBo (27/12/2026): *barae*, *wadaru ji*, *bataru ji*, *meri ji*, *imedu ji*, *aredu ji*.

1. Textos documentais que a fila não alcançou, porque mudaram fora do editor (aerduwo -> aeruduwo na 4ª fila): repete neles
   as mesmas trocas de FFG. Lê os conflitos do registro CorBo/validation/editor_20261227d_editor.tsv.
2. Análise das divisões no CorBo.conllu, com a regra já decidida por FFG para *meri ji* e *bataru ji*
   (fix_fila_editor_ji_20261227.py): a primeira parte é NOUN e fica com a relação da palavra inteira; *ji* é ADP, lema ji,
   Number=Sing|Person=3, Morph=0-ji, `case`. As formas possuídas de *bataru* (iwadaru, ewadaru, awadaru, cewadaru) têm lema
   bataru e guardam pessoa e número; *imedu* e *aredu* têm a análise mais comum no corpus (NOUN,
   Number=Sgtv, lemas imedu e are). Se a palavra inteira era `case` do nome anterior, toma o lugar dele, que passa a nmod;
   se era `case` de um verbo, passa a obl.

Uso: python3 scripts/fix_fila_editor_divisoes_20261227.py [--apply]   (depois de build_corpus_indexes.py)
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import fix_fila_editor_ji_20261227 as ji  # noqa: E402
import integrar_fila_editor as fila  # noqa: E402

FILA = ROOT / 'CorBo/validation/editor_20261227d_editor.tsv'
LOG = ROOT / 'CorBo/validation/fila_editor_divisoes_20261227.tsv'
TROCAS = [(r'aerduwa', 'aeruduwa'), (r'braeduji', 'baraedu ji'), (r'(?<!\w)brae', 'barae'), (r'wadaruji', 'wadaru ji'),
          (r'bataruji', 'bataru ji'), (r'meriji', 'meri ji'), (r'imeduji', 'imedu ji'), (r'areduji', 'aredu ji')]
ji.NOMES |= {'imedu': ('imedu', 'NOUN', 'n', 'Number=Sgtv'), 'aredu': ('are', 'NOUN', 'n', 'Number=Sgtv')}


def trocar(s):
    for a, b in TROCAS:
        s = re.sub(a, b, s)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    reg = list(csv.DictReader(open(FILA, encoding='utf-8'), delimiter='\t'))
    conf = {r['id'] for r in reg if r['camada'] == 'texto' and r['decisao'].startswith('conflito')}
    ids = {r['id'] for r in reg if r['camada'] == 'frase'}
    mud = {}
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        if u['id'] in conf and trocar(u['b']) != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': trocar(u['b']), 'p': u['p']}, quebra=False,
                                       descs=['repete a troca da fila'])
    log = []
    saidas, c = fila.integrar_textos(mud, log)
    print(len(conf), 'textos em conflito na fila;', len(mud), 'a acertar', dict(c))

    blocos = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    det = {f: ji.det_modelo(blocos, f) for f in ('awu', 'jawu')}
    n = 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in ids:
            continue
        linhas = b.strip('\n').split('\n')
        com, tok = [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#']
        for x, y in zip(tok, tok[1:]):
            if y[1] == 'ji' and y[3] == '_':
                f = x[1].lower()
                if f.endswith('wadaru'):
                    ji.NOMES[f] = ('bataru', 'NOUN', 'n', x[5])
                h = tok[int(x[6]) - 1] if x[6].isdigit() and x[6] != '0' else None
                if x[7] == 'case' and h and h[3] not in ('NOUN', 'PROPN', 'PRON'):
                    x[7] = 'obl'
        ji.acertar(tok, det)
        ji.NOMES = {f: v for f, v in ji.NOMES.items() if not f.endswith('wadaru')}
        novo = com + ['\t'.join(t) for t in tok]
        if novo == linhas:
            continue
        n += 1
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(novo))
        for x, y in zip(linhas, novo):
            if x != y:
                log.append(dict(id=m[1], decisao='FFG', correcao='análise da divisão', antes=x, depois=y))
        print('  ', m[1], '|', ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok))
    print(n, 'frases acertadas')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if n:
        fila.CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
