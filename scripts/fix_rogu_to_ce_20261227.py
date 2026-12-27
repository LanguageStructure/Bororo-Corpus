#!/usr/bin/env python3
"""Divide *-roguto* e *-roguce* na camada anotada (27/12/2026), por decisão de FFG.

- NT-OCH-Mc-8.26: *bakurirewuroguto* -> *ba kurirewurogu to*, com a árvore de Mc 1.9: *aremo* `parataxis` de *utudo*,
  *ba* `obl` de *aremo*, *kurirewurogu* `nmod` de *ba*, *to* `case` de *ba*;
- dic_0838: *riruroguto* -> *rirurogu to* (NOUN, lema riru, Degree=Dim, raiz; *to* `case`);
- 843-2: *awuroguce* -> *awurogu ce* (PRON, lema awu, como nas outras frases; *awurogu* não pode ser NOUN).
À espera de FFG: Mc 11.2 (*boturoguto*) e 888-8 (*akeroguto to*).

Uso: python3 scripts/fix_rogu_to_ce_20261227.py [--apply]
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/rogu_to_ce_20261227.tsv'
TO = ('to', 'to', 'ADP', 'posp', 'Number=Sing|Person=3')
CE = ('ce', 'ce', 'ADP', 'posp', 'Number=Sing|Person=3')
# frase: (forma, partes [(forma, lema, UPOS, XPOS, traços, relação, núcleo, MISC)], outros tokens {forma: (núcleo, relação)})
# núcleo: '=' herda HEAD e DEPREL; +n / -n: posição em relação à primeira parte; senão, forma do token
CASOS = {
    'NT-OCH-Mc-8.26': ('bakurirewuroguto', [
        ('ba', 'ba', 'NOUN', 'n', '_', 'obl', 'aremo', '_'),
        ('kurirewurogu', 'kuri', 'NOUN', 'n', 'Degree=Dim|Mood=Ind|Nomzr=Rel', 'nmod', 0, '_'),
        (*TO, 'case', 0, 'Morph=0-to')], {'aremo': ('utudo', 'parataxis')}),
    'dic_0838': ('riruroguto', [
        ('rirurogu', 'riru', 'NOUN', 'n', 'Degree=Dim', '=', '=', 'Auto=deprel+head'),
        (*TO, 'case', 0, 'Morph=0-to')], {}),
    '843-2': ('awuroguce', [
        ('awurogu', 'awu', 'PRON', 'pron', 'Degree=Dim|PronType=Dem', '=', '=', 'Auto=deprel+head'),
        (*CE, 'case', 0, '_')], {}),
}


def dividir(bloco, forma, partes, outros):
    linhas = bloco.split('\n')
    com = [l for l in linhas if l.startswith('#')]
    tok = [l.split('\t') for l in linhas if l and l[0] != '#']
    p = next(i for i, t in enumerate(tok) if t[1] == forma)
    n = len(partes) - 1
    velho = tok[p]

    def ren(h):
        return str(int(h) + n) if h.isdigit() and int(h) > p + 1 else h
    for t in tok:
        t[0], t[6] = ren(t[0]), ren(t[6])
    pos = {t[1]: t[0] for t in tok}
    novos = []
    for k, (f, lema, upos, xpos, feats, rel, nuc, misc) in enumerate(partes):
        h = velho[6] if nuc == '=' else str(p + 1 + nuc) if isinstance(nuc, int) else pos[nuc]
        novos.append([str(p + 1 + k), f, lema, upos, xpos, feats, h, velho[7] if rel == '=' else rel, '_', misc])
    for t in tok:
        if t[1] in outros:
            t[6], t[7] = pos[outros[t[1]][0]], outros[t[1]][1]
    tok[p:p + 1] = novos
    com = [l.replace(forma, ' '.join(x[0] for x in partes)) if l.startswith('# text = ') else l for l in com]
    return '\n'.join(com + ['\t'.join(t) for t in tok]) + bloco[len(bloco.rstrip('\n')):]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    blocos = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log = []
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in CASOS or f'\t{CASOS[m[1]][0]}\t' not in b:
            continue
        blocos[k] = dividir(b, *CASOS[m[1]])
        log.append((m[1], 'FFG', CASOS[m[1]][0], ' '.join(x[0] for x in CASOS[m[1]][1])))
        print(blocos[k], '\n')
    print(len(log), 'frases')
    if not a.apply:
        print('Simulação: nada foi gravado.')
    elif log:
        CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'antes', 'depois'))
            w.writerows(log)


if __name__ == '__main__':
    main()
