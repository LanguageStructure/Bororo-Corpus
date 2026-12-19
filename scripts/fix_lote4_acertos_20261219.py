#!/usr/bin/env python3
"""Acerto depois da revisão de FFG do lote 4 (19/12/2026).

- 68-4, token 3 'atu': DEPREL nsubj → obj ('encheu o embornal com balas'; FFG).

Uso:
    python3 scripts/fix_lote4_acertos_20261219.py            # simulação
    python3 scripts/fix_lote4_acertos_20261219.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/lote4_20261219_acertos.tsv'
FIXES = [('68-4', '3', 'atu', 7, 'nsubj', 'obj')]   # sent_id, token, forma, coluna, antes, depois
NAMES = {7: 'DEPREL'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    want = {(s, t): (f, k, x, y) for s, t, f, k, x, y in FIXES}
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) == 10 and (sid, c[0]) in want:
            f, k, x, y = want[(sid, c[0])]
            if c[1] == f and c[k] == x:
                c[k] = y
                lines[i] = '\t'.join(c)
                log.append(dict(sent_id=sid, token=c[0], forma=f, coluna=NAMES[k], antes=x, depois=y))
    print(log)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, ['sent_id', 'token', 'forma', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
