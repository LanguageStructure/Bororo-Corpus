#!/usr/bin/env python3
"""Tira as marcas de anotação automática das frases que FFG revisou por inteiro.

Convenção (FFG, 19–20/12/2026): quando FFG devolve um lote sem as linhas
`# auto_annotation`, `# auto_fields` e `# auto_tokens` de uma frase, a frase
inteira foi revisada. Este script, para cada frase do arquivo de FFG que não
tem `# auto_annotation`, retira dos tokens dessa frase no CorBo.conllu os
atributos de MISC `Auto=…`, `AutoLowConf=…` e `PosMorphAnnot=AI…` (os outros
atributos, como Morph=, ficam). Sem erros de validação, a frase passa ao gold.

Uso:
    python3 scripts/promote_reviewed_ffg.py ARQUIVO_DE_FFG --tag NOME            # simulação
    python3 scripts/promote_reviewed_ffg.py ARQUIVO_DE_FFG --tag NOME --apply    # grava e registra
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
AUTO = re.compile(r'^(Auto=|AutoLowConf=|PosMorphAnnot=AI)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ffg')
    ap.add_argument('--tag', required=True)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()

    reviewed = []
    for b in Path(a.ffg).read_text(encoding='utf-8').split('\n\n'):
        lines = b.strip('\n').split('\n')
        sid = next((l.split('=', 1)[1].strip() for l in lines if l.startswith('# sent_id =')), None)
        if sid and not any(l.startswith('# auto_annotation') for l in lines):
            reviewed.append(sid)
    want = set(reviewed)

    lines = CONLLU.read_text(encoding='utf-8').split('\n')
    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        if sid not in want:
            continue
        if l.startswith('# auto_'):
            raise SystemExit(f'{sid}: o corpus ainda tem {l!r}; integre primeiro o lote de FFG')
        c = l.split('\t')
        if len(c) == 10 and c[0].isdigit() and c[9] != '_':
            parts = c[9].split('|')
            keep = [p for p in parts if not AUTO.match(p)]
            if len(keep) != len(parts):
                new = '|'.join(keep) or '_'
                log.append(dict(sent_id=sid, token=c[0], forma=c[1], misc_antes=c[9], misc_depois=new))
                c[9] = new
                lines[i] = '\t'.join(c)
    print(f'{len(want)} frases revisadas por inteiro; {len(log)} tokens perdem as marcas automáticas')
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        out = ROOT / f'CorBo/validation/{a.tag}_promovidas.tsv'
        with open(out, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'misc_antes', 'misc_depois'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', out.relative_to(ROOT))


if __name__ == '__main__':
    main()
