#!/usr/bin/env python3
"""Segunda planilha, "palavras que faltam" (decisões de FFG, 01/01/2027).

1. boe_ero_02_38, *oino j* -> *oino ji* (letra que faltava), no texto e na frase: *ji* ADP, `case`, como nas outras falas da frase.
2. 11 palavras com a classe dada por FFG na folha "Palavras"; lema e traços da mesma forma no corpus. *iwororaere* só aparece aqui:
   lema iwororae, `Mood=Ind` pelo *-re*.
3. *kudawuce*, *ukudawuce* -> *kudawu ce*, *ukudawu ce*, nos textos e nas frases: *kudawu* NOUN, `obl`; *ce* ADP, `case` (como em
   AdugoBiri-1.9). Em 394-9, *itao* passa a `nmod` de *kudawu*.
4. *Paje* "nossa mãe" e *Ituie* "minha irmã mais velha" são NOUN em todo o corpus (estavam PROPN, e *Paje* também PRON e ADV), com a
   pessoa da forma. Em 827-4 (*Paje Maria*), *Paje* passa a `nmod` de *Maria*.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_planilha2_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/planilha2_20270101.tsv'
NOME = {'paje': 'Clusivity=In|Number=Plur|Person=1', 'ituie': 'Number=Sing|Person=1'}
KUDAWUCE = re.compile(r'\b(u?kudawu)ce\b')
# texto do site: {id: (padrão, troca)}; frase: {sent_id: (padrão do # text, troca)}
TEXTO = {'BOR-CORBO-BOE-02-038': (r'\boino j\b', 'oino ji')}
FRASE = {'boe_ero_02_38': (r'\boino j\b', 'oino ji')}
# {(frase, forma sem classe): [forma, lema, UPOS, XPOS, traços, DEPREL ou None, MISC]}
TOKEN = {('boe_ero_02_38', 'j'): ['ji', 'ji', 'ADP', 'posp', 'Number=Sing|Person=3', 'case', 'Morph=0-ji'],
         ('boe_ero_02_34', 'iwororaere'): ['iwororaere', 'iwororae', 'VERB', 'v', 'Mood=Ind', None, '_'],
         ('boe_ero_02_38', 'ituie'): ['Ituie', 'ituie', 'NOUN', 'n', 'Number=Sing|Person=1', None, '_'],
         ('boe_ero_02_38', 'paje'): ['Paje', 'paje', 'NOUN', 'n', 'Clusivity=In|Number=Plur|Person=1', None, '_'],
         ('300-2', 'jiboe'): ['jiboe', 'jiboe', 'NOUN', 'n', 'Number=Sing', None, '_'],
         ('318-8', 'ca'): ['ca', 'ca', 'ADV', 'adv', '_', None, '_'],
         ('334-1', 'arowe'): ['arowe', 'arowe', 'NOUN', 'n', 'Number=Plur', None, '_'],
         ('611-7', 'ukiga'): ['Ukiga', 'ukiga', 'NOUN', 'n', '_', None, '_'],
         ('619-23', 'cegiarigodu'): ['cegiarigodu', 'arigodu', 'NOUN', 'n', 'Clusivity=Ex|Number=Plur|Person=1', None, '_'],
         ('839-14', 'tai'): ['tai', 'ai', 'ADP', 'posp', 'Number=Plur|Person=2', None, '_'],
         ('945-6', 'kuri'): ['kuri', 'kuri', 'ADV', 'adv', '_', None, '_'],
         ('967-5', 'towu'): ['towu', 'towu', 'ADP', 'posp', 'Nomzr=Rel', None, '_']}


def divide(linhas, sid):
    com = [KUDAWUCE.sub(r'\1 ce', l) if l.startswith('# text = ') else l for l in linhas if l.startswith('#')]
    tok, fim = [l.split('\t') for l in linhas if l.count('\t') == 9], [l for l in linhas if not l.startswith('#') and l.count('\t') != 9]
    por_id, out = {t[0]: t for t in tok}, []
    for t in tok:
        t[6] = por_id.get(t[6], t[6])
    for k, t in enumerate(tok):
        out.append(t)
        if t[1] == 'kudawuce':
            arvore = t[6] != '_'
            if sid == '394-9':   # itao kudawuce: itao obl do verbo, kudawuce case de itao
                itao = tok[k - 1]
                t[6], itao[6], itao[7] = itao[6], t, 'nmod'
            t[1:6], t[7:] = ['kudawu', 'kudawu', 'NOUN', 'n', '_'], ['obl' if arvore else '_', '_', '_']
            out.append(['', 'ce', 'ce', 'ADP', 'posp', 'Number=Sing|Person=3', t if arvore else '_', 'case', '_', '_'])
    for k, t in enumerate(out, 1):
        t[0] = str(k)
    for t in out:
        t[6] = t[6][0] if isinstance(t[6], list) else t[6]
    return com + ['\t'.join(t) for t in out] + fim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = KUDAWUCE.sub(r'\1 ce', re.sub(*TEXTO[u['id']], u['b']) if u['id'] in TEXTO else u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['planilha'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes, n = fila.CONLLU.read_text(encoding='utf-8').split('\n\n'), 0
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m:
            continue
        linhas, notas = p.split('\n'), []
        for k, l in enumerate(linhas):
            if l.startswith('# text = ') and m[1] in FRASE:
                linhas[k] = re.sub(*FRASE[m[1]], l)
            t = l.split('\t')
            if len(t) == 10 and t[1].lower() in NOME and t[3] not in ('NOUN', '_'):
                auto = [c for y in t[9].split('|') if y.startswith('Auto=') for c in y[5:].split('+') if c in ('head', 'deprel')]
                notas.append(f'{t[1]} {t[3]} -> {t[1]} NOUN')
                t[2:6], t[9] = [t[1].lower(), 'NOUN', 'n', NOME[t[1].lower()]], 'Auto=' + '+'.join(auto) if auto else '_'
                if m[1] == '827-4':
                    t[6:8] = ['2', 'nmod']
                linhas[k] = '\t'.join(t)
            x = TOKEN.get((m[1], t[1].lower())) if len(t) == 10 and t[3] == '_' else None
            if x:
                linhas[k] = '\t'.join([t[0], *x[:5], t[6], x[5] or t[7], '_', x[6]])
                notas.append(f'{t[1]} -> {x[0]} {x[2]}')
        if re.search(r'\tkudawuce\t', p):
            notas += ['kudawuce -> kudawu NOUN, ce ADP'] * len(re.findall(r'^\d+\tkudawuce\t', p, re.M))
            linhas = divide(linhas, m[1])
        if '\n'.join(linhas) != p:
            partes[i], n = '\n'.join(linhas), n + 1
            log.append(dict(id=m[1], decisao='FFG', correcao='planilha 2', antes='; '.join(x.split(' -> ')[0] for x in notas), depois='; '.join(x.split(' -> ')[1] for x in notas)))
            print('  ', m[1], notas)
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
