#!/usr/bin/env python3
"""Acertos mecânicos depois da revisão de FFG do lote de UPOS 2 (21/12/2026).

- 597-14, token 3: FORM 'inhe' → 'Inhe', como no # text (maiúscula/minúscula).
- 269-1: o primeiro token tinha ID 11 → 1.
- 837-4: IDs 1 2 3 5 6 → 1 2 3 4 5 (FFG tirou um token); HEADs renumerados junto.

Uso:
    python3 scripts/fix_validacao_upos2_20261221.py            # simulação
    python3 scripts/fix_validacao_upos2_20261221.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/validacao_upos2_20261221_acertos.tsv'
RENUMBER = {'269-1', '837-4'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    blocks = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log = []
    for bi, b in enumerate(blocks):
        lines = b.split('\n')
        sid = next((l.split('=', 1)[1].strip() for l in lines if l.startswith('# sent_id =')), None)
        if sid == '597-14':
            for i, l in enumerate(lines):
                c = l.split('\t')
                if len(c) == 10 and c[0] == '3' and c[1] == 'inhe':
                    c[1] = 'Inhe'
                    lines[i] = '\t'.join(c)
                    log.append(dict(sent_id=sid, token='3', coluna='FORM', antes='inhe', depois='Inhe'))
        if sid in RENUMBER:
            toks = [(i, l.split('\t')) for i, l in enumerate(lines) if l and l[0].isdigit()]
            old = [c[0] for _, c in toks]
            new = {o: str(k + 1) for k, o in enumerate(old)}
            if old != list(new.values()):
                for i, c in toks:
                    c[0] = new[c[0]]
                    if c[6] in new:
                        c[6] = new[c[6]]
                    lines[i] = '\t'.join(c)
                log.append(dict(sent_id=sid, token='', coluna='ID', antes=' '.join(old), depois=' '.join(new.values())))
        blocks[bi] = '\n'.join(lines)
    for x in log:
        print(x)
    if a.apply:
        CONLLU.write_text('\n\n'.join(blocks), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
