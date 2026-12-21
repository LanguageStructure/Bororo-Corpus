#!/usr/bin/env python3
"""*Ecerae* é PROPN (decisão de FFG, 21/12/2026).

Todo token com lema *Ecerae* e UPOS NOUN passa a PROPN, XPOS propn. LEMMA, FEATS, HEAD,
DEPREL e MISC não mudam. (*Deu*, também perguntado, fica NOUN por decisão de FFG.)

Mudança por regra, sem Auto=.

Uso:
    python3 scripts/fix_ecerae_propn_20261221.py            # simulação
    python3 scripts/fix_ecerae_propn_20261221.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/ecerae_propn_20261221.tsv'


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
        if len(c) == 10 and c[0].isdigit() and c[2] == 'Ecerae' and c[3] == 'NOUN':
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], antes=f'{c[3]} {c[4]}', depois='PROPN propn'))
            c[3:5] = ['PROPN', 'propn']
            lines[i] = '\t'.join(c)
    for x in log:
        print('\t'.join(x.values()))
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
