#!/usr/bin/env python3
"""Texto paralelo "Pajé Maria Pedrosa" (a onça e o tamanduá).

Narradora: Maria Pedrosa (FFG, 21/12/2026). Narrativa colhida por Fabrício Ferraz Gerardi e Mariel Kujibo Ekureu, que também a
transcreveram e traduziram. Fonte: CorBo_vNext/texts/paje-maria-pedrosa/fonte/
Paje_Maria_Pedrosa.pdf (texto extraído em fonte/Paje_Maria_Pedrosa.txt).

No PDF, cada trecho em Bororo é seguido da tradução portuguesa entre parênteses.
O script separa os pares na ordem do texto: uma unidade = o Bororo até o próximo
parêntese de abertura + a tradução dentro dos parênteses (parênteses internos,
como "bokwadobe ( resina de jatobá)", ficam na tradução).

Ortografia (FFG, 21/12/2026): neste texto todo *y* é *u*. A coluna `source` guarda
o texto do PDF; `bororo` tem o *y* trocado por *u* (e *Y* por *U*). Na tradução, o
único *y* é uma palavra bororo citada (*toky je*), que recebe a mesma troca.

Saída: CorBo_vNext/texts/paje-maria-pedrosa/paje_maria_pedrosa_parallel.tsv
(id, source, bororo, portuguese, editorial_note).

Uso:
    python3 scripts/build_paje_maria_pedrosa.py            # simulação: mostra as unidades
    python3 scripts/build_paje_maria_pedrosa.py --apply    # grava o TSV
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / 'CorBo_vNext/texts/paje-maria-pedrosa'
SRC = DIR / 'fonte/Paje_Maria_Pedrosa.txt'
OUT = DIR / 'paje_maria_pedrosa_parallel.tsv'
TITLE_LINE = 'Paje Maria Pedrosa:'


def units(text):
    text = text.replace('\f', '\n')
    lines = [l.strip() for l in text.split('\n')]
    lines = [l for l in lines if l and l != TITLE_LINE]
    s = ' '.join(lines)
    out, i, n = [], 0, len(s)
    while i < n:
        j = s.find('(', i)
        if j < 0:
            rest = s[i:].strip()
            if rest:
                out.append((rest, ''))
            break
        bor = s[i:j].strip()
        depth, k = 0, j
        while k < n:
            if s[k] == '(':
                depth += 1
            elif s[k] == ')':
                depth -= 1
                if depth == 0:
                    break
            k += 1
        por = s[j + 1:k].strip()
        out.append((bor, por))
        i = k + 1
    return out


def norm_space(t):
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'\s+([.,;:!?])', r'\1', t)
    return t


def y_to_u(t):
    return t.replace('y', 'u').replace('Y', 'U')


NOTES = {
    'BOR-CORBO-PMP-042': 'no PDF, "DyBoe"; FFG (21/12/2026): Duboe',
}

# Correções de FFG ao texto em Bororo, aplicadas depois da troca y → u.
FIXES = {
    'BOR-CORBO-PMP-042': ('DuBoe', 'Duboe'),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    rows = []
    for k, (bor, por) in enumerate(units(SRC.read_text(encoding='utf-8')), 1):
        uid = f'BOR-CORBO-PMP-{k:03d}'
        src = norm_space(bor)
        bor_u = y_to_u(src)
        if uid in FIXES:
            old, new = FIXES[uid]
            assert old in bor_u, (uid, bor_u)
            bor_u = bor_u.replace(old, new)
        rows.append(dict(id=uid, source=src, bororo=bor_u, portuguese=y_to_u(norm_space(por)),
                         editorial_note=NOTES.get(uid, '')))
    for r in rows:
        print(r['id'], '|', r['bororo'], '|', r['portuguese'])
    print(len(rows), 'unidades')
    if a.apply:
        with open(OUT, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['id', 'source', 'bororo', 'portuguese', 'editorial_note'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
        print('gravado:', OUT.relative_to(ROOT))


if __name__ == '__main__':
    main()
