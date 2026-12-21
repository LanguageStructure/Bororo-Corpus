#!/usr/bin/env python3
"""Acertos depois da revisão de FFG do lote de UPOS 3 (21/12/2026).

- 495-9, token 3 '...': HEAD '2_' → '2' (digitação).
- 464-18: a frase em Bororo estava em # text_por e a tradução que FFG escreveu ficou em
  # text_eng. O Bororo passa para # text, a tradução para # text_por e # text_eng fica vazio.
- 837-4 (lote 2): a tradução nova de FFG ("Começaram a gritar, ka, ka...") estava em
  # text_eng; passa para # text_por, no lugar da antiga ("Depois eles partiram com as
  foices."), e # text_eng fica vazio. É o mesmo deslocamento de campo da 464-18.

Uso:
    python3 scripts/fix_validacao_upos3_20261221.py            # simulação
    python3 scripts/fix_validacao_upos3_20261221.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/validacao_upos3_20261221_acertos.tsv'


def val(lines, key):
    return next((l.split('=', 1)[1].strip() for l in lines if l.startswith(f'# {key} =') or l == f'# {key} ='), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    blocks = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log = []
    for bi, b in enumerate(blocks):
        L = b.split('\n')
        sid = val(L, 'sent_id')
        if sid == '495-9':
            for i, l in enumerate(L):
                c = l.split('\t')
                if len(c) == 10 and c[0] == '3' and c[6] == '2_':
                    c[6] = '2'
                    L[i] = '\t'.join(c)
                    log.append(dict(sent_id=sid, campo='token 3 HEAD', antes='2_', depois='2'))
        if sid == '464-18' and val(L, 'text') is None:
            bor, por = val(L, 'text_por'), val(L, 'text_eng')
            out = []
            for l in L:
                if l.startswith('# text_por'):
                    out += [f'# text = {bor}', f'# text_por = {por}']
                elif l.startswith('# text_eng'):
                    out.append('# text_eng =')
                else:
                    out.append(l)
            L = out
            log.append(dict(sent_id=sid, campo='# text', antes='', depois=bor))
            log.append(dict(sent_id=sid, campo='# text_por', antes=bor, depois=por))
            log.append(dict(sent_id=sid, campo='# text_eng', antes=por, depois=''))
        if sid == '837-4' and val(L, 'text_eng') == 'Começaram a gritar, ka, ka...':
            old = val(L, 'text_por')
            L = ['# text_por = Começaram a gritar, ka, ka...' if l.startswith('# text_por') else
                 ('# text_eng =' if l.startswith('# text_eng') else l) for l in L]
            log.append(dict(sent_id=sid, campo='# text_por', antes=old, depois='Começaram a gritar, ka, ka...'))
            log.append(dict(sent_id=sid, campo='# text_eng', antes='Começaram a gritar, ka, ka...', depois=''))
        blocks[bi] = '\n'.join(L)
    for x in log:
        print(x)
    if a.apply:
        CONLLU.write_text('\n\n'.join(blocks), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'campo', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
