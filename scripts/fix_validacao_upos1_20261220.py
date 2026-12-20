#!/usr/bin/env python3
"""Acerto mecânico depois da revisão de FFG do lote de validação (20/12/2026).

- boe_ero_01_34, token 10: FORM 'ioga' → 'Ioga', como no # text (maiúscula/minúscula:
  a FORM segue o texto; FFG autorizou Claude a corrigir esses casos).

Uso:
    python3 scripts/fix_validacao_upos1_20261220.py            # simulação
    python3 scripts/fix_validacao_upos1_20261220.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/validacao_upos1_20261220_acertos.tsv'
FIXES = [('boe_ero_01_34', '10', 'ioga', 'Ioga')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    want = {(s, t): (x, y) for s, t, x, y in FIXES}
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) == 10 and (sid, c[0]) in want and c[1] == want[(sid, c[0])][0]:
            x, y = want[(sid, c[0])]
            c[1] = y
            lines[i] = '\t'.join(c)
            log.append(dict(sent_id=sid, token=c[0], coluna='FORM', antes=x, depois=y))
    print(log)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
