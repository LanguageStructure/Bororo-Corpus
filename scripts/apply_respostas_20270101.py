#!/usr/bin/env python3
"""Respostas de FFG (01/01/2027, 12:52) e segunda leitura da planilha de palavras sem classe.

1. *atu...goia* -> *atugoia*, uma palavra (como *Iro atugoia Bakororo*, FUN-07-006): NOUN, lema atugoia, nos textos e em 276-2 e
   hm-AIJF.062-2.
2. *hm*, *hmm* são X, como *m*.
3. *kuricigore* é ADV (lema kuricigo, Mood=Ind), também como predicado; HEAD e DEPREL não mudam.
4. PLANILHA: classe dada por FFG; lema e traços da mesma forma no corpus, quando há.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_respostas_20270101.py [--apply]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/respostas_20270101.tsv'
ATU = re.compile(r'\batu\.{2,} ?goia\b')
PLANILHA = {('boe_ero_01_40', 'ioga'): ['oga', 'NOUN', 'n', 'Number=Sing|Person=1'],        # a outra, na mesma frase, é NOUN
            ('boe_ero_04_09', 'turijodu'): ['turijodu', 'NOUN', 'n', '_'],
            ('AdugoBiri-2.10-54', 'kujagudodu'): ['kujagudodu', 'VERB', 'v', '_'],
            ('239-4', 'iroia'): ['iroia', 'NOUN', 'n', '_'],
            ('240-1', 'dukeje'): ['dukeje', 'SCONJ', 'sconj', '_'],
            ('300-2', 'kana'): ['kana', 'PART', 'prcl', '_'],
            ('308-6', 'iwuodo'): ['iwuodo', 'NOUN', 'n', '_'],
            ('331-9#2', 'jorubore'): ['jorubore', 'NOUN', 'n', '_'],                         # como em 331-9
            ('619-23', 'tuginoi'): ['tuginoi', 'NOUN', 'n', 'Reflex=Yes'],
            ('764-13', 'iogi'): ['iogi', 'ADP', 'posp', 'Number=Sing|Person=1']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = ATU.sub('atugoia', u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['atugoia'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c), [k[2:] for k in mud])
    partes = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m:
            continue
        linhas = p.strip('\n').split('\n')
        com = [l for l in linhas if l[0] == '#']
        tok, notas = [l.split('\t') for l in linhas if l[0] != '#'], []

        def poe(t, analise):
            auto = [x for y in t[9].split('|') if y.startswith('Auto=') for x in y[5:].split('+') if x in ('head', 'deprel')]
            notas.append(f'{t[1]} {t[3]} -> {analise[1]}')
            t[2:6], t[9] = analise, 'Auto=' + '+'.join(auto) if auto else '_'
        for t in tok:
            w = t[1].lower()
            if re.fullmatch('hm+', w) and t[3] != 'X':
                poe(t, [w, 'X', 'x', '_'])
            elif w == 'kuricigore' and t[3] == 'VERB':
                poe(t, ['kuricigo', 'ADV', 'adv', 'Mood=Ind'])
            elif t[3] == '_' and (m[1], w) in PLANILHA:
                poe(t, list(PLANILHA[m[1], w]))
        j = next((k for k in range(len(tok) - 2) if [x[1] for x in tok[k:k + 3]] == ['atu', '...', 'goia']), None)
        if j is not None:
            g, por_id = tok[j + 2], {t[0]: t for t in tok}
            fora = {tok[j][0], tok[j + 1][0], g[0]}
            nuc = {id(t): g if t[6] in fora else por_id.get(t[6]) for t in tok}
            g[1] = 'atugoia'
            poe(g, ['atugoia', 'NOUN', 'n', '_'])
            tok[j:j + 2] = []
            for k, t in enumerate(tok, 1):
                t[0] = str(k)
            for t in tok:
                t[6] = nuc[id(t)][0] if nuc[id(t)] else t[6]
            com = [ATU.sub('atugoia', l) if l.startswith('# text = ') else l for l in com]
        N = com + ['\t'.join(t) for t in tok]
        if N != linhas:
            partes[i] = p.replace('\n'.join(linhas), '\n'.join(N))
            log.append(dict(id=m[1], decisao='FFG', correcao='; '.join(notas), antes=' ¶ '.join(l for l in linhas if l not in N).replace('\t', ' '),
                            depois=' ¶ '.join(l for l in N if l not in linhas).replace('\t', ' ')))
            print('  ', m[1], notas, ' '.join(f'{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok) if j is not None else '')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if log:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
