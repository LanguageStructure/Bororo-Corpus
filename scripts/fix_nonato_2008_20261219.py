#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Correções pontuais em cinco frases de Nonato (2008) depois da mescla de 19/12/2026 (merge_nonato_2008_ffg.py).

O arquivo de FFG de 19/12 tinha # text e tokens divergentes ou árvores incompletas em cinco frases. As correções
ficam só no CorBo.conllu; nonato2008_anotado.conllu (a base da próxima mescla) fica como FFG o exportou, de modo
que a próxima rodada não as desfaz enquanto FFG não mudar estas células no editor.

  ZePesq.22  FORM iraroguji > irarogu (o # text de FFG é "irarogu ji .")                       FFG, 19/12
  ZePesq.28  FORM imuga > imugarogu (o # text de FFG é "… imugarogu keje .")                    FFG, 19/12
  ZePesq.38  UPOS NUN > NOUN em "ki"; "." no fim do # text (o token "." existe)                 FFG, 19/12
  ZeAnta.34  "ko": HEAD _ > 0, DEPREL nsubj > root (a frase não tinha raiz)                     suposição, a conferir
  ZePesq.26  "kiarire": DEPREL root > parataxis (a frase tinha duas raízes)                     suposição, a conferir

Os campos mudados contam como manuais (saem do Auto= do token).

Uso: python3 scripts/fix_nonato_2008_20261219.py [--apply]
Registro: CorBo/validation/nonato2008_correcoes_20261219.tsv
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/nonato2008_correcoes_20261219.tsv'
P = 'nonato2008-a3-'
# (sent_id, forma atual, coluna, valor esperado, valor novo, campo do Auto=, origem)
FIXES = [
    (P + 'pesq-ZePesq.22', 'iraroguji', 1, 'iraroguji', 'irarogu', None, 'FFG, 19/12'),
    (P + 'pesq-ZePesq.28', 'imuga', 1, 'imuga', 'imugarogu', None, 'FFG, 19/12'),
    (P + 'pesq-ZePesq.38', 'ki', 3, 'NUN', 'NOUN', 'upos', 'FFG, 19/12'),
    (P + 'anta-ZeAnta.34', 'ko', 6, '_', '0', 'head', 'suposição, a conferir por FFG'),
    (P + 'anta-ZeAnta.34', 'ko', 7, 'nsubj', 'root', 'deprel', 'suposição, a conferir por FFG'),
    (P + 'pesq-ZePesq.26', 'kiarire', 7, 'root', 'parataxis', 'deprel', 'suposição, a conferir por FFG'),
]
TEXT_FIXES = [(P + 'pesq-ZePesq.38', 'imode ikera bararedo boe jice jewu ki ji',
               'imode ikera bararedo boe jice jewu ki ji .', 'FFG, 19/12')]
NAMES = ['id', 'form', 'lemma', 'upos', 'xpos', 'feats', 'head', 'deprel', 'deps', 'misc']


def drop_auto(misc, field):
    if not field or misc == '_':
        return misc
    out = []
    for kv in misc.split('|'):
        if kv.startswith('Auto='):
            keep = [f for f in kv[5:].split('+') if f != field]
            if keep:
                out.append('Auto=' + '+'.join(keep))
        else:
            out.append(kv)
    return '|'.join(out) or '_'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    parts = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log = []
    for n, b in enumerate(parts):
        m = re.search(r'^#\s*sent_id\s*=\s*(\S+)', b, re.M)
        if not m:
            continue
        sid = m.group(1)
        fixes = [f for f in FIXES if f[0] == sid]
        tfix = [f for f in TEXT_FIXES if f[0] == sid]
        if not fixes and not tfix:
            continue
        lines = b.split('\n')
        for k, line in enumerate(lines):
            cols = line.split('\t')
            if len(cols) == 10 and re.fullmatch(r'\d+', cols[0]):
                for _, form, c, old, new, field, origem in fixes:
                    if cols[1] == form or (c == 1 and cols[1] == old):
                        if cols[c] != old:
                            raise SystemExit(f'{sid} {form}: {NAMES[c]} = {cols[c]!r}, esperado {old!r}')
                        cols[c] = new
                        cols[9] = drop_auto(cols[9], field)
                        log.append((sid, form, NAMES[c], old, new, origem))
                lines[k] = '\t'.join(cols)
            for _, old, new, origem in tfix:
                if line == f'# text = {old}':
                    lines[k] = f'# text = {new}'
                    log.append((sid, '', '# text', old, new, origem))
        parts[n] = '\n'.join(lines)
    expected = len(FIXES) + len(TEXT_FIXES)
    for r in log:
        print('\t'.join(r))
    if len(log) != expected:
        raise SystemExit(f'{len(log)} correções feitas, {expected} esperadas')
    if not a.apply:
        print('(simulação; use --apply para gravar)')
        return
    CONLLU.write_text('\n\n'.join(parts), encoding='utf-8')
    with LOG.open('w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['sent_id', 'token', 'campo', 'antes', 'depois', 'origem'])
        w.writerows(log)
    print(f'gravado: {len(log)} correções')


if __name__ == '__main__':
    main()
