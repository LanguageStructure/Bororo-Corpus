#!/usr/bin/env python3
"""Pontuação repetida que sobrou da 12ª fila do editor (31/12/2026, aval de FFG).

- quatro ou mais pontos seguidos -> `...`, nos textos documentais (na camada anotada não há). Ficam as sequências de 50 pontos ou mais,
  que são linhas de preenchimento (BOR-CORBO-FES-04-007 e BOR-CORBO-OIE-ANTONIO-CAIO-G96-078);
- `!!` e `! !` -> `!`, nos textos e nas frases anotadas: o token `!!` passa a `!`, e o segundo de dois tokens `!` sai;
- a tabela de versos do Boe Eke Roia (página de leitura) recebe a mesma regra.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/fix_pontuacao_repetida_20261231.py [--apply]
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

LOG = ROOT / 'CorBo/validation/pontuacao_repetida_20261231.tsv'
VERSOS = ROOT / 'CorBo_vNext/texts/boe-ekeroia/boe_ekeroia_versos.tsv'


def regra(s):
    s = re.sub(r'\.{4,}', lambda m: m[0] if len(m[0]) >= 50 else '...', s)
    return re.sub(r'!(?: ?!)+', '!', s)


def frase(tok):
    """Tira o `!` repetido e renumera; nenhum desses tokens tem dependentes."""
    fora = [i for i in range(1, len(tok)) if tok[i][1] in ('!', '!!') and tok[i - 1][1] in ('!', '!!')]
    assert not {tok[i][0] for i in fora} & {t[6] for t in tok}
    novo = {t[0]: str(int(t[0]) - sum(i < int(t[0]) - 1 for i in fora)) for t in tok}
    out = [t for i, t in enumerate(tok) if i not in fora]
    for t in out:
        t[0], t[6] = novo[t[0]], novo.get(t[6], t[6])
        if t[1] == '!!':
            t[1] = t[2] = '!'
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = regra(u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['pontuação repetida'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    vs, nv = fila.Tabela(VERSOS), 0
    for r in vs.linhas:
        s = regra(r['bororo'])
        nv += s != r['bororo']
        r['bororo'] = s
    print(nv, 'versos')
    blocos, nf = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for k, b in enumerate(blocos):
        t = re.search(r'^# text = (.*)$', b, re.M)
        if not t or not (regra(t[1]) != t[1] or re.search(r'^\d+\t!!\t', b, re.M)):
            continue
        linhas = b.strip('\n').split('\n')
        tok = frase([l.split('\t') for l in linhas if l[0] != '#'])
        com = ['# text = ' + regra(l[9:]) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        blocos[k] = b.replace('\n'.join(linhas), '\n'.join(com + ['\t'.join(x) for x in tok]))
        sid = re.search(r'^# sent_id = (.*)$', b, re.M)[1]
        log.append(dict(id=sid, decisao='FFG', correcao='pontuação repetida', antes=t[1], depois=regra(t[1])))
        nf += 1
        print('  ', sid, regra(t[1])[-50:], [' '.join(x[:2] + x[6:8]) for x in tok if x[1] == '!'])
    print(nf, 'frases')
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


if __name__ == '__main__':
    main()
