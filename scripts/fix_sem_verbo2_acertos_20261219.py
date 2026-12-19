#!/usr/bin/env python3
"""Acertos depois da revisão de FFG das 5 frases sem verbo, lote 2 (19/12/2026). Aprovados por FFG.

- 496-19, token 1 'Boe': HEAD 2 → 4 (nsubj de *poboe*), o que desfaz o ciclo com *kimo*
  (como na 92-6: *Boe* depende do predicado, *kimo* é flat de *Boe*).
- 502-19, token 6: FORM e LEMMA '.' → '!', como no # text (FORM segue o texto).

Uso:
    python3 scripts/fix_sem_verbo2_acertos_20261219.py            # simulação
    python3 scripts/fix_sem_verbo2_acertos_20261219.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/sem_verbo2_20261219_acertos.tsv'
NAMES = ['ID', 'FORM', 'LEMMA', 'UPOS', 'XPOS', 'FEATS', 'HEAD', 'DEPREL', 'DEPS', 'MISC']
FIXES = [  # sent_id, token, forma atual, {coluna: (antes, depois)}
    ('496-19', '1', 'Boe', {6: ('2', '4')}),
    ('502-19', '6', '.', {1: ('.', '!'), 2: ('.', '!')}),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    want = {(s, t): (f, cols) for s, t, f, cols in FIXES}
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) == 10 and (sid, c[0]) in want and c[1] == want[(sid, c[0])][0]:
            for k, (x, y) in want[(sid, c[0])][1].items():
                if c[k] != x:
                    raise SystemExit(f'{sid} token {c[0]}: {NAMES[k]} é {c[k]!r}, esperado {x!r}')
                log.append(dict(sent_id=sid, token=c[0], coluna=NAMES[k], antes=x, depois=y))
                c[k] = y
            lines[i] = '\t'.join(c)
    for x in log:
        print(x)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
