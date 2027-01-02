#!/usr/bin/env python3
"""A posposição *ji* escreve-se separada: *paruji* -> *paru ji*, *okwaji* -> *okwa ji*, *Cristoji* -> *Cristo ji* (FFG, 02/01/2027).

CorBo/validation/planilha_ji_20270102.tsv junta as folhas "ji - lista" e "ji - dúvidas", conferidas por ele:
`separar` (também *otobiji* -> *oto biji*, *okwabiji* -> *okwa biji*: *biji* é *piji*), `inteira` (*duji*, *kodaji*, *rekodaiji*), `erro`
(*dyji*, *dudji* -> *duji*; *pji* -> *piji*) e `em aberto` (*inoduji*, *jituji*, *kejeduji* e parecidas: nada muda nelas). *piji*, *rekodaji*
e as formas com índice (*epiji*, *eregodaji*) terminam de fato em *-ji* e não estão na lista.

Nas frases anotadas, *ji* é ADP, lema ji, `case` da palavra anterior, `Morph=0-ji`. A primeira parte recebe a análise mais comum da mesma
forma no corpus, de preferência antes de *ji*; é automática (Auto=). Relação:
  - se a palavra inteira era `case` de um nome, a primeira parte toma o lugar dele e o nome passa a `nmod` (determinante: `det`);
  - se era `case`, `nsubj`, `obj`, `advmod` de um verbo (ou `ccomp` de *mako*), passa a `obl`; nas outras relações, fica a que tinha;
  - *flat* continua `flat`, e *ji* é `case` do núcleo do nome.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_ji_separado_20270102.py [--apply]
"""
import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LISTA = ROOT / 'CorBo/validation/planilha_ji_20270102.tsv'
LOG = ROOT / 'CorBo/validation/ji_separado_20270102.tsv'
PAL = re.compile(r'[^\W\d_]+')
NOMES = ('NOUN', 'PROPN', 'PRON', 'NUM', 'X', 'DET')


def caixa(nova, velha):
    if velha.isupper():
        return nova.upper()
    return nova[0].upper() + nova[1:] if velha[0].isupper() else nova


def auto(t, campos, baixa=False):
    """Junta os campos a Auto=."""
    resto, c = [], []
    for x in t[9].split('|'):
        if x.startswith('Auto='):
            c = x[5:].split('+')
        elif x not in ('_', 'AutoLowConf=Yes') and x:
            resto.append(x)
    c += [x for x in campos if x not in c]
    t[9] = '|'.join(resto + ['Auto=' + '+'.join(c)] + (['AutoLowConf=Yes'] if baixa else []))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    sep, erro = {}, {}
    for r in csv.DictReader(LISTA.open(encoding='utf-8'), delimiter='\t'):
        if r['decisao'] == 'separar':
            sep[r['forma']] = len(r['vira'].split(' ')[0])
        elif r['decisao'] == 'erro':
            erro[r['forma']] = r['vira']

    def troca(m):
        w = m[0]
        if w.lower() in sep:
            return w[:sep[w.lower()]] + ' ' + w[sep[w.lower()]:]
        return caixa(erro[w.lower()], w) if w.lower() in erro else w

    mud, textos = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = PAL.sub(troca, u['b'] or '')
        if s != (u['b'] or ''):
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['ji separado'])
    saidas, c = fila.integrar_textos(mud, textos)
    print(len(mud), 'textos', dict(c))
    log = [(x['id'], x['decisao'], x['antes'], x['depois']) for x in textos]

    partes = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    blocos = [[l.split('\t') for l in p.split('\n') if l.count('\t') == 9] for p in partes]
    modelo, antes_ji = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for tok in blocos:
        for k, t in enumerate(tok):
            if t[3] in ('_', 'ADP', 'PUNCT') or t[1].lower() in sep:
                continue
            v = tuple(t[2:6])
            n = 1 if 'Auto' in t[9] else 3      # a análise revista pesa mais
            modelo[t[1].lower()][v] += n
            if k + 1 < len(tok) and tok[k + 1][1].lower() in ('ji', 'biji'):
                antes_ji[t[1].lower()][v] += n
    nf = np_ = 0
    conta = collections.Counter()
    for i, (p, tok) in enumerate(zip(partes, blocos)):
        if not any(t[1].lower() in sep or t[1].lower() in erro for t in tok):
            continue
        s = re.search(r'^# sent_id = (.*)$', p, re.M)[1]
        linhas = p.split('\n')
        com = [PAL.sub(troca, l) if l.startswith('# text = ') else l for l in linhas if l.startswith('#')]
        fim = [l for l in linhas if not l.startswith('#') and l.count('\t') != 9]
        velhas = {id(t): '\t'.join(t) for t in tok}
        por_id = {t[0]: t for t in tok}
        for t in tok:
            t[6] = por_id.get(t[6], t[6])

        def verbo(x):
            while isinstance(x, list) and x[3] != 'VERB':
                x = x[6]
            return x if isinstance(x, list) else None

        out = []
        for t in tok:
            out.append(t)
            w = t[1].lower()
            if w in erro:
                t[1] = caixa(erro[w], t[1])
                if w == 'dudji':
                    t[2:6], t[7], t[9] = ['duji', 'X', 'x', '_'], 'dep', 'Auto=head'
            if w not in sep:
                continue
            np_ += 1
            b, pos = t[1][:sep[w]], t[1][sep[w]:]
            m = antes_ji[b.lower()] or modelo[b.lower()]
            nome = b[0].isupper() and out[0] is not t
            if m:
                v = m.most_common(1)[0][0]
                if nome and (prop := [x for x, _ in m.most_common() if x[1] == 'PROPN']):
                    v = prop[0]
            else:
                v = (b, 'PROPN', 'propn', '_') if nome else (b.lower(), 'NOUN', 'n', '_')
            h, rel = t[6], t[7]
            nh, nr, caso = h, rel, t
            if isinstance(h, list):
                if rel == 'case' and h[3] in NOMES and int(h[0]) < int(t[0]):
                    nh, nr = h[6], h[7]
                    if nr in ('nsubj', 'obj', 'iobj', 'det', 'case', 'advmod', 'punct', 'dep', 'flat'):
                        nh, nr = verbo(h[6]) or h[6], 'obl'
                    if nh == '0':
                        nr = 'root'
                    h[6], h[7] = t, 'det' if h[3] == 'DET' else 'nmod'
                    auto(h, ['head', 'deprel'])
                elif rel in ('case', 'nsubj', 'obj', 'iobj', 'advmod', 'det') or rel == 'obl' and h[3] == 'ADP' or rel == 'ccomp' and h[2] == 'mako':
                    nh, nr = verbo(h) or h, 'obl'
                elif rel == 'flat':
                    caso = h
                    while caso[7] == 'flat' and isinstance(caso[6], list):
                        caso = caso[6]
            mudou = nh is not h or nr != rel
            velho_auto = [x for x in ('head', 'deprel') if re.search(r'Auto=[^|]*' + x, t[9])]
            t[1:] = [b, *v, nh, nr, '_', '_']
            auto(t, ['lemma', 'upos', 'xpos', 'feats'] + (['head', 'deprel'] if mudou else velho_auto), baixa=not m)
            out.append(['', pos, 'ji' if pos.lower() == 'ji' else 'piji', 'ADP', 'posp', 'Number=Sing|Person=3', caso, 'case', '_',
                        'Morph=0-ji' if pos.lower() == 'ji' else '_'])
            conta[v[1], nr] += 1
        for k, t in enumerate(out, 1):
            t[0] = str(k)
        for t in out:   # sem ciclos
            v, x = set(), t
            while isinstance(x[6], list):
                if id(x) in v:
                    raise SystemExit(f'ciclo em {s}: {t[1]}')
                v.add(id(x))
                x = x[6]
        for t in out:
            if isinstance(t[6], list):
                t[6] = t[6][0]
        nf += 1
        partes[i] = '\n'.join(com + ['\t'.join(t) for t in out] + fim)
        log.append((s, 'FFG', ' '.join(velhas[id(t)].split('\t')[1] for t in tok),
                    ' '.join(f'{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in out)))
    print(nf, 'frases,', np_, 'palavras', conta.most_common(25))
    if not a.apply:
        for x in [x for x in log if '/case>' in x[3]][:60]:
            print('  ', x[0], '|', x[3])
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
    with LOG.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(('id', 'decisao', 'antes', 'depois'))
        w.writerows(log)
    print('gravado:', LOG.relative_to(ROOT), len(log))


if __name__ == '__main__':
    main()
