#!/usr/bin/env python3
"""HEAD e DEPREL trocados (colunas 7 e 8) no CorBo.conllu (FFG, 19/12/2026).

Um token tem as colunas trocadas quando a coluna HEAD traz um rótulo (não é
número nem '_') e a coluna DEPREL traz um número ou '_'. As duas colunas
trocam de lugar. Em 19/12/2026 eram 26 tokens, todos *Oino* em frases ainda sem
árvore (HEAD 'advmod', DEPREL '_'), que ficam com HEAD '_' e DEPREL advmod.

Mudança por regra, sem Auto=.

Uso:
    python3 scripts/fix_swapped_head_deprel_20261219.py            # simulação
    python3 scripts/fix_swapped_head_deprel_20261219.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/head_deprel_trocados_20261219.tsv'


def swapped(c):
    return (not c[6].isdigit() and c[6] != '_') and (c[7].isdigit() or c[7] == '_')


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
        if len(c) == 10 and c[0].isdigit() and swapped(c):
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], head_antes=c[6], deprel_antes=c[7],
                            head_depois=c[7], deprel_depois=c[6]))
            c[6], c[7] = c[7], c[6]
            lines[i] = '\t'.join(c)
    print(f'{len(log)} tokens com HEAD e DEPREL trocados')
    for x in log[:5]:
        print('  ', x)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, list(log[0].keys()) if log else ['sent_id'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
