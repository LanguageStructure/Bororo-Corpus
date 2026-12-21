#!/usr/bin/env python3
"""Coluna DEPS (9) com conteúdo deslocado (21/12/2026).

O CorBo não usa dependências enriquecidas: DEPS deve ser "_". Quatro tokens tinham ali
o conteúdo de outra coluna, e o validador do UD acusa erro de formato (invalid-deps).

- Se DEPS repete HEAD, DEPREL ou FEATS do próprio token, passa a "_".
- Se DEPS tem traços diferentes de FEATS (514-3, *eto*: FEATS Number=Sing|Person=3,
  DEPS Number=Plur|Person=3), os traços foram digitados na coluna errada: vão para FEATS
  e DEPS passa a "_". *eto* tem Number=Plur|Person=3 em 13 das 16 ocorrências.

Erro de formato (autorizado por FFG), sem Auto=.

Uso:
    python3 scripts/fix_deps_20261221.py            # simulação
    python3 scripts/fix_deps_20261221.py --apply    # grava e registra
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/deps_20261221.tsv'
FEATS = re.compile(r'^[A-Z][A-Za-z0-9]*(\[[a-z0-9]+\])?=[A-Za-z0-9,]+(\|[A-Z][A-Za-z0-9]*(\[[a-z0-9]+\])?=[A-Za-z0-9,]+)*$')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) != 10 or c[8] == '_':
            continue
        antes = f'FEATS {c[5]} | DEPS {c[8]}'
        if c[8] in (c[6], c[7], c[5]):
            regra = 'DEPS repetia outra coluna'
        elif FEATS.match(c[8]):
            regra = 'traços em DEPS vão para FEATS'
            c[5] = c[8]
        else:
            regra = 'DEPS inválido apagado'
        c[8] = '_'
        log.append(dict(sent_id=sid, token=c[0], forma=c[1], regra=regra, antes=antes,
                        depois=f'FEATS {c[5]} | DEPS _'))
        lines[i] = '\t'.join(c)
    for x in log:
        print('\t'.join(x.values()))
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'regra', 'antes', 'depois'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
