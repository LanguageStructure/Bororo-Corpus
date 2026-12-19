#!/usr/bin/env python3
"""Preenche tokens sem UPOS com a análise da mesma forma no resto do corpus (19/12/2026).

É anotação automática, não correção por regra: os campos preenchidos recebem
Auto=, e as frases ficam silver até FFG revisar.

Critério: a forma (exata, ou em minúscula se a exata não aparece) tem pelo
menos 2 ocorrências anotadas no corpus, e uma UPOS responde por 90% ou mais
delas. Entra a análise completa (LEMMA, UPOS, XPOS, FEATS) mais frequente
com essa UPOS. Só células vazias são preenchidas; HEAD e DEPREL não mudam.
Se a UPOS não é unânime, o token recebe também AutoLowConf=Yes.

Os demais tokens sem UPOS (formas raras ou ambíguas) ficam para FFG.

Uso:
    python3 scripts/fill_upos_lookup_20261219.py            # simulação
    python3 scripts/fill_upos_lookup_20261219.py --apply    # grava e registra
"""
import argparse
import collections
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/upos_preenchidos_20261219.tsv'
EMPTY = ('_', '')
MIN_N, MIN_SHARE = 2, 0.9


def add_auto(misc, fields, low):
    parts = [] if misc in EMPTY else misc.split('|')
    auto = [p for p in parts if p.startswith('Auto=')]
    old = auto[0][5:].split('+') if auto else []
    new = old + [f for f in fields if f not in old]
    parts = [p for p in parts if not p.startswith('Auto=')] + ['Auto=' + '+'.join(new)]
    if low and 'AutoLowConf=Yes' not in parts:
        parts.append('AutoLowConf=Yes')
    return '|'.join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')

    upos = collections.defaultdict(collections.Counter)
    full = collections.defaultdict(collections.Counter)
    for l in lines:
        c = l.split('\t')
        if len(c) == 10 and c[0].isdigit() and c[3] not in EMPTY:
            for key in {c[1], c[1].lower()}:
                upos[key][c[3]] += 1
                full[key][(c[2], c[3], c[4], c[5])] += 1

    log, left, sid = [], collections.Counter(), None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) != 10 or not c[0].isdigit() or c[3] not in EMPTY:
            continue
        key = c[1] if c[1] in upos else c[1].lower()
        d = upos.get(key)
        n = sum(d.values()) if d else 0
        if not d or n < MIN_N:
            left['forma rara ou nunca anotada'] += 1
            continue
        top, k = d.most_common(1)[0]
        if k / n < MIN_SHARE:
            left['forma ambígua'] += 1
            continue
        lemma, up, xpos, feats = next(t for t, _ in full[key].most_common() if t[1] == top)
        fields = []
        for col, val, name in ((2, lemma, 'lemma'), (3, up, 'upos'), (4, xpos, 'xpos'), (5, feats, 'feats')):
            if c[col] in EMPTY and val not in EMPTY:
                c[col] = val
                fields.append(name)
        c[9] = add_auto(c[9], fields, k < n)
        lines[i] = '\t'.join(c)
        log.append(dict(sent_id=sid, token=c[0], forma=c[1], lema=c[2], upos=c[3], xpos=c[4], feats=c[5],
                        ocorrencias=n, parcela=f'{k / n:.2f}'))
    print(f'{len(log)} tokens preenchidos; ficam sem UPOS: {dict(left)}')
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'lema', 'upos', 'xpos', 'feats', 'ocorrencias', 'parcela'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
