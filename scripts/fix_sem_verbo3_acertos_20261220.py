#!/usr/bin/env python3
"""Acertos mecânicos depois da revisão de FFG das 5 frases sem verbo, lote 3 (20/12/2026).

- 517-7, token 1 'Barogwa': HEAD 1 (ele mesmo) → 2, a raiz *kododu*, com o DEPREL nsubj
  (regra dos ciclos de um token, decidida por FFG em 19/12).
- 517-7, token 5 'kododu': HEAD 1 → 2 (parataxis da raiz, o primeiro *kododu*; FFG).
- 544-12, token 4 'kimo': DEPREL advmod → root (o token que FFG manteve com HEAD=0).
- 585-3, token 9 'ewu': havia uma coluna vazia a mais depois da FORM (11 colunas);
  ela sai e o lema *bu* volta para a coluna LEMMA.

Mudanças por regra, sem Auto=.

Uso:
    python3 scripts/fix_sem_verbo3_acertos_20261220.py            # simulação
    python3 scripts/fix_sem_verbo3_acertos_20261220.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/sem_verbo3_20261220_acertos.tsv'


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
        if not c[0].isdigit():
            continue
        if sid == '585-3' and c[0] == '9' and len(c) == 11 and c[2] == '':
            del c[2]
            log.append(dict(sent_id=sid, token='9', forma=c[1], coluna='colunas', antes='11 (coluna vazia depois da FORM)', depois='10'))
        elif sid == '517-7' and c[0] == '1' and c[1] == 'Barogwa' and c[6] == '1':
            c[6] = '2'
            log.append(dict(sent_id=sid, token='1', forma=c[1], coluna='HEAD', antes='1', depois='2'))
        elif sid == '517-7' and c[0] == '5' and c[1] == 'kododu' and c[6] == '1':
            c[6] = '2'
            log.append(dict(sent_id=sid, token='5', forma=c[1], coluna='HEAD', antes='1', depois='2'))
        elif sid == '544-12' and c[0] == '4' and c[1] == 'kimo' and c[6] == '0' and c[7] == 'advmod':
            c[7] = 'root'
            log.append(dict(sent_id=sid, token='4', forma=c[1], coluna='DEPREL', antes='advmod', depois='root'))
        lines[i] = '\t'.join(c)
    for x in log:
        print(x)
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        if LOG.exists():   # acertos aplicados numa execução anterior continuam no registro
            with open(LOG, encoding='utf-8') as f:
                old = list(csv.DictReader(f, delimiter='\t'))
            log = old + [x for x in log if x not in old]
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'coluna', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
