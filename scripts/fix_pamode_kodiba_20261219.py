#!/usr/bin/env python3
"""pamode e kodiba (decisões de FFG, 19/12/2026).

- *pamode* (PRON): Number é sempre Plur. Todos os traços passam a
  Clusivity=In|Mood=Ind|Number=Plur|Person=1|Status=Irr, inclusive o token com
  FEATS corrompido ('Cƒ', 162-5) e os 51 com Number=Sing. O lema não muda.
- *kodiba* (ADV): FEATS = PronType=Int em todas as ocorrências (antes: '_', 'Int'
  ou 'Int=Yes').

Mudanças por regra, sem Auto=.

Uso:
    python3 scripts/fix_pamode_kodiba_20261219.py            # simulação
    python3 scripts/fix_pamode_kodiba_20261219.py --apply    # grava e registra
"""
import argparse
import collections
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/pamode_kodiba_20261219.tsv'
LEMMA = {('pamode', 'PRON'): 'pa'}
NEW = {
    ('pamode', 'PRON'): 'Clusivity=In|Mood=Ind|Number=Plur|Person=1|Status=Irr',
    ('kodiba', 'ADV'): 'PronType=Int',
}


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
        if len(c) == 10 and c[0].isdigit():
            key = (c[1].lower(), c[3])
            for col, nome, table in ((2, 'LEMMA', LEMMA), (5, 'FEATS', NEW)):
                new = table.get(key)
                if new and c[col] != new:
                    log.append(dict(sent_id=sid, token=c[0], forma=c[1], coluna=nome, antes=c[col], depois=new))
                    c[col] = new
            lines[i] = '\t'.join(c)
    print(collections.Counter((x['forma'].lower(), x['coluna'], x['antes']) for x in log))
    print(f'{len(log)} tokens')
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
