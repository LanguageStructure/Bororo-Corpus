#!/usr/bin/env python3
"""Espaço no fim da linha `# text` (21/12/2026).

O validador do UD exige que `# text` não termine com espaço (text-trailing-whitespace).
O espaço final é apagado. Erro de formato (autorizado por FFG); só a linha `# text` muda.

Uso:
    python3 scripts/fix_text_espaco_final_20261221.py            # simulação
    python3 scripts/fix_text_espaco_final_20261221.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/text_espaco_final_20261221.tsv'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
        elif l.startswith('# text = ') and l != l.rstrip():
            lines[i] = l.rstrip()
            log.append(dict(sent_id=sid, linha='# text', antes=repr(l[9:]), depois=repr(lines[i][9:])))
    for x in log:
        print('\t'.join(x.values()))
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'linha', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
