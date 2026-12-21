#!/usr/bin/env python3
"""Morph= de *joruduwadowuge* (FFG, 21/12/2026).

FFG segmentou *joruduwadowuge* como `joruduwa-do-wu-ge`. Os tokens com essa forma (sem distinção de maiúscula),
lema *joruduwadowu* e sem `Morph=` no MISC recebem `Morph=joruduwa-do-wu-ge`. Nada mais muda no token.

Mudança por regra, sem Auto=.

Uso:
    python3 scripts/add_morph_joruduwadowuge_20261221.py            # simulação
    python3 scripts/add_morph_joruduwadowuge_20261221.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/morph_joruduwadowuge_20261221.tsv'
FORM, LEMMA, MORPH = 'joruduwadowuge', 'joruduwadowu', 'joruduwa-do-wu-ge'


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
        if len(c) != 10 or not c[0].isdigit() or c[1].lower() != FORM or c[2] != LEMMA:
            continue
        misc = [] if c[9] == '_' else c[9].split('|')
        if any(m.startswith(('Morph=', 'MORPH=')) for m in misc):
            continue
        antes = c[9]
        misc.append('Morph=' + MORPH)
        c[9] = '|'.join(sorted(misc, key=str.lower))
        lines[i] = '\t'.join(c)
        log.append(dict(sent_id=sid, token=c[0], forma=c[1], antes=antes, depois=c[9]))
    print(len(log), 'tokens')
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
