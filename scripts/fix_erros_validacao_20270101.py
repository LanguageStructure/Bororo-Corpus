#!/usr/bin/env python3
"""Reduz os erros do validador (decisões de FFG, 01/01/2027).

1. Ciclos: 373-6, *kuru* `nmod` de *koborogu*; 710-5, *boe* `nmod` de *eke*, e *eke* `obl` de *itaregodure*; 986-4, *padrenure* `nsubj` de
   *aruduiwado*, e este `ccomp` de *akore*.
2. Ko<U+F087>are (letra perdida na conversão da fonte) -> *Kocare*, ADV, lema kocare, em boe_ero_02_27, boe_ero_02_35 e nos textos.
3. *pogodawu* -> *pogodawo*, NOUN, lema pogodawo, nas frases e nos textos.
4. Palavras sem classe que têm sempre (ou quase sempre) a mesma no corpus: CLASSE. *jewu*, antes de nome, é DET com Deixis=Nvis.
   HEAD e DEPREL continuam vazios.
5. Raiz única com outra relação: DEPREL passa a `root`, menos onde a raiz é um pronome (`nsubj` não pode ser raiz: FFG dá o verbo
   depois) e onde a frase ainda não tem árvore (SEM_ARVORE). As marcas Auto= ficam.
6. Duas raízes: pontuação e pronome `nsubj` não podem ser raiz. Em DUAS_RAIZES, a falsa raiz passa a depender da verdadeira, com a
   relação que já tinha; em 111-9, também o que dependia da pontuação.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/fix_erros_validacao_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/erros_validacao_20270101.tsv'
PUA = '\uf087'
CICLOS = {'373-6': {'kuru': ('koborogu', 'nmod')}, '710-5': {'eke': ('Itaregodure', 'obl')},
          '986-4': {'padrenure': ('aruduiwado', 'nsubj'), 'aruduiwado': ('akore', 'ccomp')}}
CLASSE = {'icai': ('icai', 'ADV', 'adv', '_'), 'jewu': ('jewu', 'DET', 'dem', 'Deixis=Nvis'), 'pogodawo': ('pogodawo', 'NOUN', 'n', '_')}
DO_CORPUS = {'bukorire', 'pajarugo', 'tonaregeduji', 'oko', 'apeo', 'tumugui', 'paci'}   # a análise mais comum da forma
SEM_ARVORE = {'486-11', '812-4', '961-9'}


DUAS_RAIZES = {'111-9': '...', '385-1': 'barogwa', '508-16': 'Emagere', '657-12': 'Emagere', '767-13': 'Emagere', '941-2': 'Emare'}


def texto(s):
    s = s.replace(f'Ko{PUA}are', 'Kocare')
    return re.sub(r'\b([Pp]ogodaw)u\b', r'\1o', s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = texto(u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['Kocare; pogodawo'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    usos = {}
    for l in '\n'.join(partes).split('\n'):
        t = l.split('\t')
        if len(t) == 10 and t[3] != '_' and t[1].lower() in DO_CORPUS:
            k = tuple(t[2:6])
            usos.setdefault(t[1].lower(), {}).setdefault(k, 0)
            usos[t[1].lower()][k] += 1
    classe = {**CLASSE, **{w: max(v, key=v.get) for w, v in usos.items()}}
    n = {}

    def conta(x):
        n[x] = n.get(x, 0) + 1
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m:
            continue
        sid, linhas = m[1], p.strip('\n').split('\n')
        com = ['# text = ' + texto(l[9:]) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
        tok = [l.split('\t') for l in linhas if l[0] != '#']
        notas = []
        if sid in CICLOS:
            num = {t[1]: t[0] for t in tok}
            for t in tok:
                if t[1] in CICLOS[sid]:
                    t[6], t[7] = num[CICLOS[sid][t[1]][0]], CICLOS[sid][t[1]][1]
            notas.append('ciclo')
        if sid == 'boe_ero_02_27' and [t[1] for t in tok[:3]] == ['Ko', PUA, 'are']:
            alvo = tok[0] if tok[0][6] not in ('2', '3') else tok[2]
            k = ['1', 'Kocare', 'kocare', 'ADV', 'adv', '_', alvo[6], alvo[7], '_', '_']
            for t in tok[3:] + [k]:
                if t[6] not in ('0', '_'):
                    t[6] = str(max(1, int(t[6]) - 2))
            for t in tok[3:]:
                t[0] = str(int(t[0]) - 2)
            tok = [k] + tok[3:]
            notas.append('Kocare')
        for t in tok:
            if t[1] == f'Ko{PUA}are':
                t[1:6], t[9] = ['Kocare', 'kocare', 'ADV', 'adv', '_'], '_'
                notas.append('Kocare')
            if re.fullmatch('pogodawu', t[1], re.I):
                t[1], t[2] = t[1][:-1] + 'o', 'pogodawo' if t[2] != '_' else '_'
                notas.append('pogodawo')
            if t[3] == '_' and t[1].lower() in classe:
                t[2:6] = list(classe[t[1].lower()])
                notas.append('classe')
        raiz = [t for t in tok if t[6] == '0']
        if sid in DUAS_RAIZES and len(raiz) == 2:
            falsa = next(t for t in raiz if t[1] == DUAS_RAIZES[sid])
            certa = next(t for t in raiz if t is not falsa)
            for t in tok:
                if falsa[3] == 'PUNCT' and t[6] == falsa[0]:
                    t[6] = certa[0]
            falsa[6] = certa[0]
            raiz = [certa]
            notas.append('duas raízes')
        if len(raiz) == 1 and raiz[0][7] != 'root' and raiz[0][3] != 'PRON' and sid not in SEM_ARVORE:
            raiz[0][7] = 'root'
            notas.append('raiz')
        novo = '\n'.join(com + ['\t'.join(t) for t in tok])
        velho = '\n'.join(linhas)
        if novo != velho:
            for x in notas:
                conta(x)
            A, N = velho.split('\n'), novo.split('\n')
            log.append(dict(id=sid, decisao='FFG', correcao='; '.join(dict.fromkeys(notas)),
                            antes=' ¶ '.join(l for l in A if l not in N).replace('\t', ' '), depois=' ¶ '.join(l for l in N if l not in A).replace('\t', ' ')))
            partes[i] = p.replace(velho, novo)
            if notas != ['raiz']:
                print('  ', sid, notas, log[-1]['depois'][:230])
    print(n, {w: v for w, v in classe.items() if w in DO_CORPUS})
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
