#!/usr/bin/env python3
"""Lemas isolados e *ai*/*ei* (decisões de FFG, 21/12/2026).

1. Lemas isolados. FFG: os lemas minoritários de formas frequentes são erros, e Claude
   pode corrigi-los. Regra: forma (sem distinção de maiúscula) com pelo menos 10
   ocorrências anotadas; um lema dominante com 90% ou mais delas; o lema minoritário
   tem no máximo 3 ocorrências e no máximo 5% do total; o token tem a mesma UPOS da
   análise dominante. O token recebe o lema dominante. Ficam de fora o par *Boe*/*boe*
   (decidido pela forma escrita) e os casos em que a UPOS difere, que vão para revisão.

2. *ai* e *ei* são sempre ADP (FFG). Todo token *ai*/*ei* passa a LEMMA ji, UPOS ADP,
   XPOS posp; dos traços ficam só Number e Person. HEAD e DEPREL não mudam.

Mudanças por regra, sem Auto=.

Uso:
    python3 scripts/fix_lemas_ai_ei_20261221.py            # simulação
    python3 scripts/fix_lemas_ai_ei_20261221.py --apply    # grava e registra
"""
import argparse
import collections
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/lemas_ai_ei_20261221.tsv'
EMPTY = ('_', '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')

    # 1. lemas isolados: calculados sobre o arquivo antes de qualquer mudança
    by = collections.defaultdict(list)
    for i, l in enumerate(lines):
        c = l.split('\t')
        if len(c) == 10 and c[0].isdigit() and c[2] not in EMPTY and c[3] != 'PUNCT':
            by[c[1].lower()].append(i)
    fix = {}
    for f, idx in by.items():
        if f in ('ai', 'ei'):
            continue
        rows = [lines[i].split('\t') for i in idx]
        n = len(rows)
        if n < 10:
            continue
        d = collections.Counter(c[2] for c in rows)
        dom, k = d.most_common(1)[0]
        if k / n < 0.9:
            continue
        dom_upos = collections.Counter(c[3] for c in rows if c[2] == dom).most_common(1)[0][0]
        for i, c in zip(idx, rows):
            lem = c[2]
            if lem == dom or 'Boe' in (lem, dom):
                continue
            if d[lem] <= 3 and d[lem] / n <= 0.05 and c[3] == dom_upos:
                fix[i] = dom

    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) != 10 or not c[0].isdigit():
            continue
        if i in fix:
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], regra='lema isolado', antes=c[2], depois=fix[i]))
            c[2] = fix[i]
        if c[1].lower() in ('ai', 'ei'):
            feats = '|'.join(p for p in c[5].split('|') if p.split('=')[0] in ('Number', 'Person')) or '_'
            new = ['ji', 'ADP', 'posp', feats]
            if c[2:6] != new:
                log.append(dict(sent_id=sid, token=c[0], forma=c[1], regra='ai/ei = ADP',
                                antes=' '.join(c[2:6]), depois=' '.join(new)))
                c[2:6] = new
        lines[i] = '\t'.join(c)
    print(collections.Counter(x['regra'] for x in log))
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'regra', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
