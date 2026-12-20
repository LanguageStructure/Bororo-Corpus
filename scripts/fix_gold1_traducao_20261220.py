#!/usr/bin/env python3
"""104-5: tradução corrigida por FFG (20/12/2026).

A frase *Icare akore hm !* tinha a tradução da 104-6 ("Filho, foi à toa que você
cansou para vir a mim."). FFG deu a tradução certa: "Então eu disse: hm!".

Uso:
    python3 scripts/fix_gold1_traducao_20261220.py            # simulação
    python3 scripts/fix_gold1_traducao_20261220.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/gold1_20261220_traducao.tsv'
SID = '104-5'
ANTES = '# text_por = Filho, foi à toa que você cansou para vir a mim.'
DEPOIS = '# text_por = Então eu disse: hm!'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    sid, log = None, []
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
        elif sid == SID and l == ANTES:
            lines[i] = DEPOIS
            log.append(dict(sent_id=SID, campo='# text_por', antes=ANTES[13:], depois=DEPOIS[13:]))
    print(log)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'campo', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
