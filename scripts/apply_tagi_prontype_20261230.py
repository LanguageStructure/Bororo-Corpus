#!/usr/bin/env python3
"""tagi: PronType=Plur → PronType=Prs, isto é, Number=Plur|Person=2|PronType=Prs (FFG, 30/12/2026).

Uso: python3 scripts/apply_tagi_prontype_20261230.py [--apply]
Registro: CorBo/validation/tagi_prontype_20261230.tsv. Depois: validate_conllu.py e split_gold_silver.py.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/tagi_prontype_20261230.tsv'
linhas, log, sid = CONLLU.read_text(encoding='utf-8').split('\n'), [], ''
for i, l in enumerate(linhas):
    if l.startswith('# sent_id ='):
        sid = l.split('=', 1)[1].strip()
    c = l.split('\t')
    if len(c) == 10 and c[1].lower() == 'tagi' and 'PronType=Plur' in c[5].split('|'):
        novo = 'Number=Plur|Person=2|PronType=Prs'
        log.append('\t'.join([sid, c[0], c[1], c[5], novo]))
        c[5] = novo
        linhas[i] = '\t'.join(c)
print(len(log), 'tokens'), print('\n'.join(log))
if '--apply' in sys.argv and log:
    CONLLU.write_text('\n'.join(linhas), encoding='utf-8')
    LOG.write_text('sent_id\ttoken\tforma\tantes\tdepois\n' + '\n'.join(log) + '\n', encoding='utf-8')
    print('gravado')
