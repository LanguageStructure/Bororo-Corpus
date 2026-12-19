#!/usr/bin/env python3
"""Acertos mecânicos depois da revisão de FFG das 18 frases com erros estruturais (19/12/2026).

Aprovados por FFG:
- dic_0271-2, token 'ire': ID 71 → 1.
- 652-15, token 11 'ereore': colunas deslocadas. LEMMA reo, UPOS AUX, XPOS aux,
  DEPS _ (antes: UPOS 'reo', XPOS 'AUX', DEPS 'aux'). HEAD, DEPREL e MISC ficam.
- dic_1319, token 3 'tumagu': HEAD 2 → 1 (ccomp de *akore*), o que desfaz o ciclo
  com *uie*.

Uso:
    python3 scripts/fix_erros18_acertos_20261219.py            # simulação
    python3 scripts/fix_erros18_acertos_20261219.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/erros18_20261219_acertos.tsv'
NAMES = ['ID', 'FORM', 'LEMMA', 'UPOS', 'XPOS', 'FEATS', 'HEAD', 'DEPREL', 'DEPS', 'MISC']

# sent_id, ID do token, forma, {coluna: (antes, depois)}
FIXES = [
    ('dic_0271-2', '71', 'ire', {0: ('71', '1')}),
    ('652-15', '11', 'ereore', {3: ('reo', 'AUX'), 4: ('AUX', 'aux'), 8: ('aux', '_')}),
    ('dic_1319', '3', 'tumagu', {6: ('2', '1')}),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    want = {f[0]: f for f in FIXES}
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        if sid not in want:
            continue
        _, tid, form, cols = want[sid]
        c = l.split('\t')
        if len(c) == 10 and c[0] == tid and c[1] == form:
            for k, (antes, depois) in cols.items():
                if c[k] != antes:
                    raise SystemExit(f'{sid} token {tid}: {NAMES[k]} é {c[k]!r}, esperado {antes!r}')
                c[k] = depois
                log.append(dict(sent_id=sid, token=tid, forma=form, coluna=NAMES[k], antes=antes, depois=depois))
            lines[i] = '\t'.join(c)
    for x in log:
        print(x)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'coluna', 'antes', 'depois'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
