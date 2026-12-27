#!/usr/bin/env python3
"""Acertos da 7ª fila do Editor do CorBo (27/12/2026): *roguji* -> *rogu ji* onde já estava ligado.

Decisões de FFG:
- nonato2008-a2-19-08-05m.37: *ikerogu* NOUN, lema ke, 1ª pessoa, Degree=Dim, no lugar de *ia* na árvore (*ia* passa a `det`);
  *ji* ADP `case`;
- nonato2008-a3-anta-ZeAnta.60: *dierurogu* NOUN, lema dieru, Degree=Dim, raiz; *jire* é *ji* com Mood=Ind, `case`;
- textos documentais: *-roguto* e *-roguce* também se separam (*baporogu to*, *koborogu ce*); BOR-CORBO-BOE-04-004:
  *tudurogujii* -> *tudurogu jii* (correção da fila que não entrou porque o texto tinha mudado na 6ª fila).

Uso: python3 scripts/fix_fila_editor_roguji_20261227.py [--apply]   (depois de integrar a fila e de build_corpus_indexes.py)
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/fila_editor_roguji_20261227.tsv'
# (frase, forma): lema, UPOS, XPOS, traços, HEAD, DEPREL, MISC
ANALISE = {
    ('nonato2008-a2-19-08-05m.37', 'ikerogu'): ('ke', 'NOUN', 'n', 'Degree=Dim|Number=Sing|Person=1', '2', 'obl', '_'),
    ('nonato2008-a2-19-08-05m.37', 'ji'): ('ji', 'ADP', 'posp', 'Number=Sing|Person=3', '4', 'case', 'Morph=0-ji'),
    ('nonato2008-a2-19-08-05m.37', 'ia'): ('ia', 'DET', 'det', 'Definite=Ind|PronType=Art', '4', 'det', 'Auto=lemma+upos+xpos+feats'),
    ('nonato2008-a3-anta-ZeAnta.60', 'dierurogu'): ('dieru', 'NOUN', 'n', 'Degree=Dim', '0', 'root', '_'),
    ('nonato2008-a3-anta-ZeAnta.60', 'jire'): ('ji', 'ADP', 'posp', 'Mood=Ind|Number=Sing|Person=3', '1', 'case', '_'),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = re.sub(r'(?<=\w)rogu(to|ce)\b', r'rogu \1', u['b'])
        if u['id'] == 'BOR-CORBO-BOE-04-004':
            s = s.replace('tudurogujii', 'tudurogu jii')
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False,
                                       descs=['posposição separada de rogu'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c), *sorted(mud))
    blocos = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    n = 0
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in {i for i, _ in ANALISE}:
            continue
        linhas = b.split('\n')
        for i, l in enumerate(linhas):
            t = l.split('\t')
            v = ANALISE.get((m[1], t[1])) if len(t) == 10 else None
            if not v:
                continue
            nova = '\t'.join([t[0], t[1], *v[:4], v[4], v[5], t[8], v[6]])
            if nova != l:
                log.append(dict(id=m[1], decisao='FFG', correcao='análise da divisão', antes=l, depois=nova))
                linhas[i] = nova
                n += 1
        blocos[k] = '\n'.join(linhas)
        print(blocos[k])
    print(n, 'tokens acertados')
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
