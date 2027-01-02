#!/usr/bin/env python3
"""Folha "Raízes e letras" da planilha "palavras que faltam": respostas de FFG lidas em 02/01/2027.

A raiz de cada frase é a que ele deu; as outras relações seguem dela. Também: *ceerudiware* -> *ceeruduiware* (486-11, texto corrigido por
ele), *Joku kurirewu* PROPN (922-4) e a letra perdida de BOE-08-003, *boe co to*. Precisa de docs/data/corbo-units.json atual
(build_corpus_indexes.py).

Uso: python3 scripts/apply_planilha5_20270102.py [--apply]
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

LOG = ROOT / 'CorBo/validation/planilha5_20270102.tsv'
VERBO3 = 'Number=Sing|Person=3'
# {frase: {token: (núcleo, relação)}}
ARVORE = {
    '590-3': {1: (4, 'nsubj'), 3: (4, 'obj'), 4: (0, 'root'), 5: (4, 'punct')},
    '678-8': {1: (2, 'advmod'), 2: (0, 'root'), 3: (2, 'nsubj'), 4: (2, 'punct')},
    '705-3': {1: (4, 'advmod'), 2: (4, 'nsubj'), 3: (4, 'iobj:agent'), 4: (0, 'root'), 5: (4, 'punct')},
    '726-2': {2: (0, 'root')},
    '735-4': {1: (2, 'dep'), 2: (0, 'root'), 3: (2, 'nsubj'), 4: (2, 'punct')},
    '818-2': {1: (2, 'nsubj'), 2: (0, 'root')},
    '856-11': {3: (0, 'root')},
    '922-4': {1: (3, 'advmod'), 2: (3, 'advmod'), 3: (0, 'root'), 4: (3, 'flat'), 5: (3, 'nsubj'), 6: (3, 'punct')},
    'dic_0968': {1: (0, 'root'), 3: (1, 'nsubj'), 4: (1, 'obl'), 5: (1, 'punct')},
    '486-11': {1: (2, 'nsubj'), 2: (0, 'root'), 3: (2, 'obl'), 4: (3, 'case'), 5: (2, 'advmod'), 6: (2, 'punct'), 7: (10, 'advmod'), 8: (10, 'nsubj'),
               9: (10, 'obj'), 10: (2, 'parataxis'), 11: (12, 'det'), 12: (10, 'obl'), 13: (12, 'case'), 14: (2, 'punct')},
    '812-4': {1: (2, 'advmod'), 2: (0, 'root'), 3: (2, 'obl'), 4: (3, 'case'), 5: (2, 'punct')},
    '961-9': {1: (2, 'dep'), 2: (4, 'nsubj'), 3: (4, 'obj'), 4: (0, 'root'), 5: (4, 'obl'), 6: (5, 'case'), 7: (4, 'advmod'), 8: (4, 'punct')},
}
# {frase: {token: (lema, UPOS, XPOS, FEATS)}}: a análise que a forma já tem no corpus como verbo; 922-4 é resposta de FFG
CLASSE = {
    '590-3': {4: ('oiko', 'VERB', 'v', VERBO3)}, '735-4': {2: ('reore', 'VERB', 'v', 'Mood=Ind|' + VERBO3)},
    '961-9': {4: ('etugu', 'VERB', 'v', 'Number=Plur|Person=3')}, '922-4': {4: ('kurirewu', 'PROPN', 'propn', '_')},
    '486-11': {8: ('ce', 'PRON', 'bi', 'Clusivity=Ex|Mood=Ind|Number=Plur|Person=1|Polarity=Neg|Status=Irr')},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = u['b'].replace('boe\uf087oto', 'boe co to')
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['boe co to'])
    saidas, c = fila.integrar_textos(mud, log) if mud else ({}, {})
    print(len(mud), 'textos', dict(c), [v['novo']['b'] for v in mud.values()])
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m or m[1] not in ARVORE:
            continue
        sid, velho = m[1], p.split('\n')
        novo = p.replace('ceerudiware', 'ceeruduiware').split('\n') if sid == '486-11' else list(velho)
        for k, l in enumerate(novo):
            t = l.split('\t')
            if len(t) != 10:
                continue
            x, muda = int(t[0]), set()
            if x in ARVORE[sid]:
                h, r = ARVORE[sid][x]
                muda = {c_ for c_, v, w in (('head', t[6], str(h)), ('deprel', t[7], r)) if v != w}
                t[6], t[7] = str(h), r
            if x in CLASSE.get(sid, {}) and tuple(t[2:6]) != CLASSE[sid][x]:
                t[2:6] = CLASSE[sid][x]
                muda |= {'lemma', 'upos', 'xpos', 'feats'}
            if muda:
                misc = []
                for c_ in t[9].split('|'):
                    if c_.startswith('Auto='):
                        s = [y for y in c_[5:].split('+') if y not in muda]
                        c_ = 'Auto=' + '+'.join(s) if s else ''
                    if c_ and c_ != '_':
                        misc.append(c_)
                if not any(y.startswith('Auto=') for y in misc):
                    misc = [y for y in misc if y != 'AutoLowConf=Yes']
                t[9] = '|'.join(misc) or '_'
            novo[k] = '\t'.join(t)
        if novo != velho:
            n += 1
            partes[i] = '\n'.join(novo)
            log.append(dict(id=sid, decisao='FFG', correcao='raiz', antes=' ¶ '.join(l for l in velho if l not in novo).replace('\t', ' '),
                            depois=' ¶ '.join(l for l in novo if l not in velho).replace('\t', ' ')))
            print('  ', sid, ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in (l.split('\t') for l in novo) if len(t) == 10))
    print(n, 'frases')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if n:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
