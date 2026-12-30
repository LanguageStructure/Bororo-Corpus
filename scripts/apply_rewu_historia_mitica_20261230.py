#!/usr/bin/env python3
"""-reu → -rewu nas narrativas da História Mítica (decisão de FFG, 30/12/2026).

Vale também antes de outros sufixos (-ge, -re, -gere, -gei, -nure, -rema, -do, -to…): kurireunure → kurirewunure. -reuji separa-se:
kurireuji → kurirewu ji. A fonte (`source`) não muda; a grafia nova vai para `reviewed`. archive_parallel_witnesses.tsv ganha essa
coluna, preenchida só onde o texto muda. Palavras portuguesas (morreu) ficam.

Uso: python3 scripts/apply_rewu_historia_mitica_20261230.py [--apply]
Registro: CorBo/validation/rewu_historia_mitica_20261230.tsv
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / 'CorBo_vNext/texts'
PAR = T / 'historia-mitica/archive_parallel_witnesses.tsv'
ARQUIVOS = [(PAR, 'witness_id'), (T / 'archive-additions/archive_additions_editorial.tsv', 'id'),
            (T / 'pemo-coqueiro/pemo_coqueiro_editorial.tsv', 'id')]
LOG = ROOT / 'CorBo/validation/rewu_historia_mitica_20261230.tsv'
PALAVRA = re.compile(r'[^\W\d_]*[^\W\d_]reu[^\W\d_]*', re.I)
FICAM = {'morreu', 'ureure', 'pureure', 'torureure'}


def troca(m):
    w = m.group(0)
    if w.lower() in FICAM:
        return w
    w = re.sub(r'(re)(u)', lambda k: k[1] + ('W' if k[2] == 'U' else 'w') + k[2], w, flags=re.I)
    return re.sub(r'(?<=rewu)(ji)$', r' \1', w, flags=re.I)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    log = []
    for p, chave in ARQUIVOS:
        bruto = p.read_bytes().decode('utf-8')
        fim = '\r\n' if '\r\n' in bruto else '\n'
        with p.open(encoding='utf-8', newline='') as f:
            r = csv.DictReader(f, delimiter='\t')
            campos, linhas = list(r.fieldnames), list(r)
        if 'reviewed' not in campos:
            campos.insert(campos.index('source') + 1, 'reviewed')
        for x in linhas:
            base = (x.get('reviewed') or '').strip() or x['source']
            novo = PALAVRA.sub(troca, base)
            x.setdefault('reviewed', '')
            if novo != base:
                x['reviewed'] = novo
                for m in PALAVRA.finditer(base):
                    if troca(m) != m.group(0):
                        log.append(dict(arquivo=p.name, id=x[chave], documento=x.get('document') or 'Pemo–Coqueiro',
                                        antes=m.group(0), depois=troca(m)))
        if a.apply:
            with p.open('w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, campos, delimiter='\t', lineterminator=fim)
                w.writeheader()
                w.writerows(linhas)
    print(len(log), 'formas em', len({x['id'] for x in log}), 'trechos')
    print('; '.join(sorted({f"{x['antes']}→{x['depois']}" for x in log})))
    if a.apply and log:
        with LOG.open('w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, list(log[0]), delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado')


if __name__ == '__main__':
    main()
