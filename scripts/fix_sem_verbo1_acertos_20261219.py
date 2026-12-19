#!/usr/bin/env python3
"""Acertos mecânicos depois da revisão de FFG das 10 frases sem verbo (19/12/2026).

- 402-7 e 459-3: o token com HEAD=0 (que FFG manteve como raiz) recebe DEPREL root
  (*marigudu*: advmod → root; *Missare*: nmod → root).
- MISC com '_' solto entre os atributos ('Morph=oino=re|_', '_|AutoLowConf=Yes'):
  o '_' sai. Vale para o corpus inteiro.

Mudanças por regra, sem Auto=.

Uso:
    python3 scripts/fix_sem_verbo1_acertos_20261219.py            # simulação
    python3 scripts/fix_sem_verbo1_acertos_20261219.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/sem_verbo1_20261219_acertos.tsv'
ROOTS = {('402-7', '3', 'marigudu'), ('459-3', '4', 'Missare')}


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
        if len(c) != 10 or not c[0].isdigit():
            continue
        if (sid, c[0], c[1]) in ROOTS and c[6] == '0' and c[7] != 'root':
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], coluna='DEPREL', antes=c[7], depois='root'))
            c[7] = 'root'
        parts = c[9].split('|')
        if len(parts) > 1 and '_' in parts:
            new = '|'.join(p for p in parts if p != '_')
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], coluna='MISC', antes=c[9], depois=new))
            c[9] = new
        lines[i] = '\t'.join(c)
    for x in log:
        print(x)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
