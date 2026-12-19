#!/usr/bin/env python3
"""Integra no CorBo.conllu um lote de frases revisado à mão por FFG.

Mescla em três vias, por frase:
  B = o lote como foi entregue a FFG (base),
  F = o lote que FFG devolveu,
  H = o estado atual do CorBo.conllu.

- F == B: a frase não muda.
- F != B e H == B: a frase de F substitui a do corpus inteira (comentários,
  tokens e MISC, como FFG deixou).
- F != B e H != B: o corpus mudou depois da entrega; a frase não é tocada e
  vai para o registro como conflito, para ser resolvida à mão.

Os dois arquivos ficam guardados em CorBo/validation/revisao_ffg/ para a
mescla poder ser refeita.

Uso:
    python3 scripts/merge_ffg_revision.py BASE NOVO --tag NOME            # simulação
    python3 scripts/merge_ffg_revision.py BASE NOVO --tag NOME --apply    # grava
"""
import argparse
import csv
import difflib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
KEEP = ROOT / 'CorBo/validation/revisao_ffg'


def sid_of(block):
    return next((l.split('=', 1)[1].strip() for l in block.split('\n') if l.startswith('# sent_id =')), None)


def load(path):
    out = {}
    for b in Path(path).read_text(encoding='utf-8').split('\n\n'):
        b = b.strip('\n')
        s = sid_of(b)
        if s:
            out[s] = b
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('novo')
    ap.add_argument('--tag', required=True, help='nome do lote, ex.: ciclos_raizes_20261219')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()

    B, F = load(a.base), load(a.novo)
    if set(B) != set(F):
        raise SystemExit(f'os lotes têm frases diferentes: {sorted(set(B) ^ set(F))}')
    text = CONLLU.read_text(encoding='utf-8')
    blocks = text.split('\n\n')
    pos = {sid_of(b.strip('\n')): i for i, b in enumerate(blocks)}

    log, merged, conflicts = [], 0, 0
    for s in B:
        if F[s] == B[s]:
            continue
        i = pos.get(s)
        if i is None:
            log.append(dict(sent_id=s, decisao='conflito: frase ausente do corpus', linha_antes='', linha_depois=''))
            conflicts += 1
            continue
        h = blocks[i].strip('\n')
        if h != B[s]:
            log.append(dict(sent_id=s, decisao='conflito: o corpus mudou depois da entrega',
                            linha_antes='', linha_depois=''))
            conflicts += 1
            continue
        lead = blocks[i][:len(blocks[i]) - len(blocks[i].lstrip('\n'))]
        blocks[i] = lead + F[s]
        merged += 1
        old, new = B[s].split('\n'), F[s].split('\n')
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new).get_opcodes():
            if op == 'equal':
                continue
            for k in range(max(i2 - i1, j2 - j1)):
                log.append(dict(sent_id=s, decisao='FFG',
                                linha_antes=old[i1 + k] if i1 + k < i2 else '',
                                linha_depois=new[j1 + k] if j1 + k < j2 else ''))

    print(f'{len(B)} frases no lote; {merged} revisadas por FFG integradas; {conflicts} conflitos')
    for x in log:
        if x['decisao'].startswith('conflito'):
            print('  ', x['sent_id'], x['decisao'])
    if a.apply:
        CONLLU.write_text('\n\n'.join(blocks), encoding='utf-8')
        KEEP.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(a.base, KEEP / f'{a.tag}_base.conllu')
        shutil.copyfile(a.novo, KEEP / f'{a.tag}_ffg.conllu')
        out = ROOT / f'CorBo/validation/{a.tag}_revisao_ffg.tsv'
        with open(out, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'decisao', 'linha_antes', 'linha_depois'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', CONLLU.relative_to(ROOT), ',', out.relative_to(ROOT), 'e', KEEP.relative_to(ROOT))


if __name__ == '__main__':
    main()
