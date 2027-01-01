#!/usr/bin/env python3
"""*kabi* "lavar, limpar" é sempre VERB; não existe *kabi* ADP (decisão de FFG, 01/01/2027, 18:43).

O verbo fica com o lugar que o objeto tinha na árvore: *ure oto kabi* -> *kabi* raiz, *ure* `nsubj`, *oto* `obj`. Ligado a outra oração,
é `parataxis`; fala ou desejo na mesma oração (*Akore …*, *Aidure …*), `ccomp`. O que dependia do objeto e não é parte dele (advérbio,
pontuação) passa ao verbo. ARVORE: frases acertadas à mão. Frases sem árvore (424-3, 686-1): só a classe.
*ekabi* "lavá-los" (383-1) e *ikabi* "limpar-me" (Mc 1.40) são o mesmo verbo, com a pessoa do objeto. *edo* (e-do, causativo) é `iobj:agent`: *ure edo iage kabi* "mandou-os limpar". *ceru kabi* "lamber" é um verbo só: *ceru* núcleo,
*kabi* `flat`; mas em *ire ikeru kabi* (m.40; 18:57) *ikeru* é i=keru "minha língua" (19:02), lema eru (19:03), `obj`, e *kabi* a raiz. *Tae kabi* (698-17; 18:58) "lavai vossos
rostos" = ta=je 0-kabi. Todo *kabi* recebe `Morph=0-kabi` (19:02). Ficam as derivadas *kabida*, *kabidu*, *kabiwu*. Rodar depois de apply_planilha4_20270101.py.

Uso: python3 scripts/apply_kabi_verbo_20270101.py [--apply]
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/kabi_verbo_20270101.tsv'
FALA = re.compile(r'(akore|inagore|egore|aidure|irumode|erore)$', re.I)
PESSOA = {'kabi': '_', 'ekabi': 'Number=Plur|Person=3', 'ikabi': 'Number=Sing|Person=1'}
# {frase: {token: (núcleo, relação)}}
ARVORE = {
    '236-1': {2: (6, 'nsubj'), 5: (6, 'obj'), 6: (7, 'nmod')},
    '257-3': {1: (3, 'nsubj'), 2: (3, 'obj'), 3: (6, 'advcl'), 4: (3, 'case'), 5: (3, 'mark')},
    '383-2': {1: (3, 'advmod'), 2: (3, 'nsubj'), 3: (0, 'root'), 4: (3, 'punct'), 6: (3, 'parataxis'), 7: (3, 'punct')},
    '424-4': {1: (6, 'nsubj'), 3: (5, 'nmod'), 4: (5, 'dep'), 5: (6, 'obj'), 6: (0, 'root'), 7: (6, 'punct')},
    '424-6': {1: (5, 'nsubj'), 2: (4, 'det'), 3: (4, 'dep'), 4: (5, 'obj'), 5: (0, 'root'), 6: (5, 'punct')},
    '442-1': {6: (9, 'nsubj'), 7: (8, 'nmod'), 8: (9, 'obj'), 9: (3, 'parataxis'), 27: (30, 'nsubj'), 28: (29, 'nmod'), 29: (30, 'obj'), 30: (19, 'parataxis'), 31: (30, 'punct')},
    '442-3': {2: (5, 'nsubj'), 3: (4, 'nmod'), 4: (5, 'obj'), 5: (0, 'root'), 6: (5, 'punct')},
    '698-17': {1: (2, 'obj'), 2: (0, 'root'), 3: (2, 'punct')},
    'hm-AIJF.077-1': {13: (15, 'nsubj'), 14: (15, 'obj'), 15: (8, 'parataxis'), 16: (15, 'obl'), 17: (15, 'punct')},
    '383-1': {5: (6, 'nsubj'), 6: (4, 'parataxis')}, 'NT-OCH-Mc-1.40': {22: (23, 'nsubj'), 23: (19, 'parataxis')},
    '442-6': {2: (4, 'nsubj'), 3: (4, 'obj'), 4: (0, 'root'), 5: (4, 'punct'), 7: (9, 'nsubj'), 8: (9, 'obj'), 9: (4, 'parataxis'),
              10: (9, 'punct'), 12: (4, 'parataxis'), 14: (4, 'punct')},
    '445-3': {2: (3, 'dep'), 3: (4, 'nsubj'), 4: (0, 'root'), 5: (4, 'punct'), 7: (4, 'parataxis'), 8: (4, 'punct')},
    '473-7': {14: (17, 'nsubj'), 16: (17, 'obj'), 17: (21, 'parataxis')},
    '517-9': {2: (5, 'advmod'), 3: (5, 'nsubj'), 4: (5, 'obj'), 5: (1, 'ccomp'), 6: (5, 'case'), 7: (5, 'advmod'), 8: (5, 'advmod'), 9: (1, 'punct')},
    '651-11': {5: (8, 'nsubj'), 7: (8, 'obj'), 8: (1, 'ccomp'), 6: (7, 'nmod'), 4: (8, 'nsubj'), 9: (8, 'punct'), 11: (12, 'obj'), 12: (8, 'parataxis'),
               13: (12, 'punct'), 15: (16, 'obj'), 16: (8, 'parataxis'), 17: (1, 'punct')},
    '699-5': {22: (23, 'obj'), 23: (32, 'ccomp'), 24: (23, 'punct'), 26: (29, 'nmod'), 27: (26, 'punct'), 29: (30, 'obj'), 30: (23, 'parataxis'), 31: (23, 'punct')},
    '756-5': {1: (3, 'nsubj'), 2: (3, 'iobj:agent'), 3: (0, 'root'), 4: (3, 'advmod'), 5: (3, 'punct')},
    '756-7': {1: (5, 'advmod'), 2: (5, 'nsubj'), 3: (5, 'iobj:agent'), 4: (5, 'obj'), 5: (0, 'root'), 6: (5, 'punct')},
    '846-13': {6: (7, 'obj'), 7: (1, 'ccomp'), 8: (7, 'dep'), 9: (7, 'obl')},
    '882-3': {2: (1, 'obl'), 4: (5, 'obj'), 5: (1, 'ccomp')},
    '904-13': {1: (2, 'nmod'), 2: (3, 'obj'), 3: (0, 'root'), 4: (3, 'punct')},
    '927-12': {8: (9, 'nsubj'), 9: (6, 'parataxis'), 10: (9, 'punct'), 11: (14, 'advmod'), 13: (14, 'obj'), 14: (9, 'parataxis'), 15: (14, 'dep')},
    'dic_0386': {3: (2, 'flat')}, 'nonato2008-a2-19-08-05m.39': {4: (3, 'flat')},
    'nonato2008-a2-19-08-05m.40': {1: (3, 'nsubj'), 2: (3, 'obj'), 3: (0, 'root'), 4: (3, 'obl')},
    'NT-OCH-Mc-7.2': {9: (10, 'obj'), 10: (7, 'advcl'), 11: (10, 'mark')}, 'NT-OCH-Mc-7.5': {22: (23, 'obj'), 23: (20, 'advcl'), 24: (23, 'mark')},
}
# cantos de abertura de hm-HM001: todas as orações "awo … kabi" são `parataxis` do primeiro verbo
PRIMEIRO = {'hm-HM001-u006-1': 12, 'hm-HM001-u009-2': 2, 'hm-HM001-u010-8': 2, 'hm-HM001-u014-8': 2, 'hm-HM001-u015-8': 2, 'hm-HM001-u020-1': 1,
            'hm-HM001-u022-2': 1, 'hm-PAND.037-3': 1}

DEPOIS = {'hm-HM001-u022-2': {21: (24, 'nsubj'), 23: (24, 'obj')}, 'hm-HM001-u006-1': {30: (31, 'dep'), 31: (32, 'obj')}}

# respostas de FFG, 01/01/2027, 18:54: {frase: {token: {coluna: valor}}}; colunas 2 lema, 3 UPOS, 4 XPOS, 6 núcleo, 7 relação, 9 MISC
OUTROS = {'383-1': {5: {2: 'tu', 3: 'PRON', 4: 'bi'}}, 'nonato2008-a2-19-08-05m.40': {2: {2: 'eru', 9: 'Morph=i=keru'}}, 'dic_0557': {3: {6: '2', 7: 'flat'}},
          '698-17': {1: {2: 'je', 3: 'NOUN', 4: 'n', 9: 'Morph=ta=je'}}}


def regra(tok, k, sid):
    """Oração de tok[k] = kabi; núcleos são os próprios tokens (listas) ou '0'."""
    kabi, ini = tok[k], k
    while ini and tok[ini - 1][3] != 'PUNCT' and tok[ini - 1][1].lower() != 'kabi':
        ini -= 1
    seg = tok[ini:k]
    suj = next((t for t in reversed(seg) if t[3] == 'PRON' and t[7] in ('nsubj', 'root') and (t is not seg[-1] or len(seg) == 1 or t[1].lower().endswith(('re', 'wo')))), None)
    verbo = next((t for t in reversed(seg) if t[3] == 'VERB'), None)
    corte = max([tok.index(x) for x in (suj, verbo) if x is not None], default=ini - 1)
    np = [t for t in tok[corte + 1:k] if t[3] not in ('ADV', 'PUNCT')]
    obj = None
    if np:
        obj = np[-1]
        while isinstance(obj[6], list) and any(obj[6] is x for x in np):
            obj = obj[6]
    grupo = [x for x in (suj, obj, kabi) if x is not None]
    fora = lambda h: not any(h is x for x in grupo)
    lig = [x for x in (obj, suj, kabi) if x is not None and fora(x[6])]
    nucleo = next((x[6] for x in lig if x[6] == '0'), lig[0][6] if lig else '0')
    if sid in PRIMEIRO:
        nucleo = next(t for t in tok if t[0] == str(PRIMEIRO[sid]))
    if verbo is not None and FALA.search(verbo[1]) and nucleo != '0':
        nucleo = verbo
    rel = 'root' if nucleo == '0' else 'ccomp' if verbo is nucleo and FALA.search(nucleo[1]) else 'parataxis'
    for t in tok:
        if t is kabi or any(t is x for x in np) or not any(t[6] is x for x in (obj, suj) if x is not None):
            continue
        if t[3] in ('PUNCT', 'ADV', 'CCONJ') or t[7] in ('nsubj', 'obl', 'parataxis', 'conj', 'dep', 'ccomp') and not (t[6] is suj and t[7] == 'dep'):
            t[6] = kabi
    kabi[6], kabi[7] = nucleo, rel
    if suj is not None:
        suj[6], suj[7] = kabi, 'nsubj'
    if obj is not None:
        obj[6], obj[7] = kabi, 'obj'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    partes, log, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), [], 0
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        pos = [k for k, l in enumerate(linhas) if l.count('\t') == 9]
        tok = [linhas[k].split('\t') for k in pos]
        alvo = [k for k, t in enumerate(tok) if t[1].lower() in PESSOA and (t[3] != 'VERB' or t[2] == '_')]
        outros = OUTROS.get(m[1], {}) if m else {}
        outros = {k: v for k, v in outros.items() if any(tok[k - 1][c] != x for c, x in v.items())}
        sem = [k for k, t in enumerate(tok) if t[1].lower() == 'kabi' and 'Morph=' not in t[9]]
        if not m or not (alvo or outros or sem):
            continue
        antes = list(linhas)
        arvore = sum(t[6] == '_' for t in tok) < 3
        por_id = {t[0]: t for t in tok}
        for t in tok:
            t[6] = por_id.get(t[6], t[6])
        velho = {id(t): (t[6], t[7]) for t in tok}
        if arvore and m[1] in ARVORE:
            for k, (h, r) in ARVORE[m[1]].items():
                por_id[str(k)][6:8] = [por_id[str(h)] if h else '0', r]
        elif arvore:
            for k in alvo:
                regra(tok, k, m[1])
            for k, (h, r) in DEPOIS.get(m[1], {}).items():
                por_id[str(k)][6:8] = [por_id[str(h)], r]
        for k in alvo:
            n += 1
            tok[k][2:6] = ['kabi', 'VERB', 'v', PESSOA[tok[k][1].lower()]]
            tok[k][9] = '_'
        for t in tok:
            v, x = set(), t
            while isinstance(x[6], list):
                assert id(x) not in v, (m[1], 'ciclo', t[1])
                v.add(id(x))
                x = x[6]
            if velho[id(t)] != (t[6], t[7]):
                t[9] = re.sub(r'\+?(head|deprel)\b', '', t[9]).replace('Auto=+', 'Auto=')
                t[9] = re.sub(r'\|?Auto=(?=\||$)', '', t[9]).strip('|') or '_'
        assert not arvore or sum(t[6] == '0' for t in tok) == 1, (m[1], [t[1] for t in tok if t[6] == '0'])
        for t in tok:
            t[6] = t[6][0] if isinstance(t[6], list) else t[6]
        for k, v in outros.items():
            for c, x in v.items():
                tok[k - 1][c] = x
        for k in sem:
            tok[k][9] = 'Morph=0-kabi' if tok[k][9] == '_' else tok[k][9] + '|Morph=0-kabi'
        for k, t in zip(pos, tok):
            linhas[k] = '\t'.join(t)
        partes[i] = '\n'.join(linhas)
        log.append((m[1], 'FFG', 'kabi VERB', ' ¶ '.join(x for x in antes if x not in linhas).replace('\t', ' '), ' ¶ '.join(x for x in linhas if x not in antes).replace('\t', ' ')))
        if not a.apply:
            lo, hi = (0, len(tok)) if len(tok) < 18 else (max(0, (alvo or [0])[0] - 5), min(len(tok), (alvo or [0])[-1] + 4))
            print(' ', m[1], '' if arvore else 'SEM ÁRVORE', ' '.join(f'{t[0]}:{t[1]}/{t[7]}>{t[6]}' for t in tok[lo:hi]))
    print(len(log), 'frases,', n, 'kabi')
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    if log:
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows(log)


if __name__ == '__main__':
    main()
