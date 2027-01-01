#!/usr/bin/env python3
"""*poboto* -> *pobo to*, *jureto* -> *jure to*, *kurugato*, *kurugugato*, *nowato*, *kugaruto* -> nome + *to* (FFG, 01/01/2027, 16:24).

O nome é NOUN, `obl` do verbo; *to* ADP, `case`, como nas 79 ocorrências de *pobo to* que já havia. Se o núcleo não era um verbo
(*Jore poboto co!*), passa a ser o verbo anterior. Fala inteira (*akore Poboto!*) continua `ccomp`. ARVORE corrige à mão três frases.
Nos textos também *pobotowu* -> *pobo towu* e *pobotodu* -> *pobo todu*, como *baru towu*, *baru todu*. Ficam *juretora* e *oijureto*.

*Roiao* (canto) é sempre NOUN: 189-5, 413-6, 858-2 (estava PROPN) e 860-1 (estava VERB). Em 860-1, *Icare cere roiao ta*, a árvore é
a de 859-16: *ta* VERB, raiz, e *roiao* `obj`.
 Rodar depois de apply_planilha3_20270101.py.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_to_separado_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/to_separado_20270101.tsv'
FORMA = re.compile(r'\b(pobo|jure|kuruga|kuruguga|nowa|kugaru)(to)\b', re.I)
TA = 'Number=Sing|Person=3'   # traços de *ta* em 859-16
# {frase: {forma: (forma do núcleo, relação)}}
ARVORE = {'hm-AIJF.031-4': {'kuruguga': ('uture', 'obl'), 'mano': ('kuruguga', 'conj'), 'nowa': ('kuruguga', 'conj'), 'kugaru': ('kuruguga', 'conj')},
          'hm-AIJF.054-7': {'kuruga': ('pobo', 'conj')},
          'hm-AIJF.073-1': {'etugu': ('emerure', 'parataxis'), 'pobo': ('etugu', 'obl'), 'du': ('etugu', 'dep'), 'kejere': ('du', 'case')}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, textos = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = re.sub(r'\b([Pp]obo)(to[wd]u)\b', r'\1 \2', FORMA.sub(r'\1 \2', u['b']))
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['nome + to'])
    saidas, c = fila.integrar_textos(mud, textos)
    log = [(x['id'], x['decisao'], 'nome + to', x['antes'], x['depois']) for x in textos]
    print(len(mud), 'textos', dict(c))
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        tok = [l.split('\t') for l in linhas if l.count('\t') == 9]
        if m and m[1] in ('189-5', '413-6', '858-2', '860-1') and any(t[1].lower() == 'roiao' and t[3] != 'NOUN' for t in tok):
            for t in tok:
                auto = 'Auto=' + '+'.join(x for x in ('head', 'deprel') if x in t[9]) if 'head' in t[9] else '_'
                if t[1].lower() == 'roiao':
                    log.append((m[1], 'FFG', 'Roiao NOUN', f'{t[1]} {t[3]}', f'{t[1]} NOUN'))
                    t[2:6], t[9] = ['roiao', 'NOUN', 'n', '_'], auto
                    if m[1] == '860-1':
                        t[6:8] = ['4', 'obj']
                elif m[1] == '860-1' and t[0] == '4':
                    t[2:8] = ['ta', 'VERB', 'vt', TA, '0', 'root']
                    t[9] = '_'
                elif m[1] == '860-1' and t[6] == '3':
                    t[6] = '4'
            partes[i], n = '\n'.join([l for l in linhas if l.startswith('#')] + ['\t'.join(t) for t in tok] + [l for l in linhas if not l.startswith('#') and l.count('\t') != 9]), n + 1
            continue
        if not m or not any(FORMA.fullmatch(t[1]) for t in tok):
            continue
        fim = [l for l in linhas if not l.startswith('#') and l.count('\t') != 9]
        com = [FORMA.sub(r'\1 \2', l) if l.startswith('# text = ') else l for l in linhas if l.startswith('#')]
        por_id, out, notas = {t[0]: t for t in tok}, [], []
        for t in tok:
            t[6] = por_id.get(t[6], t[6])
        for k, t in enumerate(tok):
            out.append(t)
            if not FORMA.fullmatch(t[1]):
                continue
            h, rel, antes = t[6], t[7], f'{t[1]} {t[7]}>{t[6][1] if isinstance(t[6], list) else t[6]}'
            if isinstance(h, list) and rel != 'ccomp' or rel == 'ccomp' and h[1].lower() != 'akore':
                if h[3] != 'VERB':
                    h = next((x for x in reversed(tok[:k]) if x[3] == 'VERB' and x[6] is not t), h)
                rel = 'obl'
            auto = [x for x in ('head', 'deprel') if x in t[9]] if (h, rel) == (t[6], t[7]) else []
            t[1:] = [t[1][:-2], t[1][:-2].lower(), 'NOUN', 'n', '_', h, rel, '_', 'Auto=' + '+'.join(auto) if auto else '_']
            out.append(['', 'to', 'to', 'ADP', 'posp', 'Number=Sing|Person=3', t, 'case', '_', '_'])
            notas.append((antes, f'{t[1]} {rel}>{h[1] if isinstance(h, list) else h}; to case'))
        for f, (h, r) in ARVORE.get(m[1], {}).items():
            t = next(x for x in out if x[1].lower() == f)
            t[6], t[7] = next(x for x in out if x[1].lower() == h and x is not t), r
            notas.append((f, f'{t[1]} {r}>{h}'))
        if m[1] == 'hm-AIJF.073-1':   # a vírgula acompanha *etugu*
            pobo = next(x for x in out if x[1] == 'pobo')
            for x in out:
                if x[6] is pobo and x[3] == 'PUNCT':
                    x[6] = next(y for y in out if y[1] == 'etugu')
        for k, t in enumerate(out, 1):
            t[0] = str(k)
        for t in out:   # sem ciclos
            v, x = set(), t
            while isinstance(x[6], list):
                assert x[0] not in v, (m[1], t)
                v.add(x[0])
                x = x[6]
        for t in out:
            t[6] = t[6][0] if isinstance(t[6], list) else t[6]
        partes[i], n = '\n'.join(com + ['\t'.join(t) for t in out] + fim), n + 1
        log.append((m[1], 'FFG', 'nome + to', '; '.join(x[0] for x in notas), ' | '.join(x[1] for x in notas)))
        print('  ', m[1], notas)
    print(n, 'frases')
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
            w.writerows(log)


if __name__ == '__main__':
    main()
