#!/usr/bin/env python3
"""Planilha "palavras sem classe" (1ª parte) e *bato* -> *ba to* (decisões de FFG, 01/01/2027).

1. PLANILHA: classe dada por FFG a 20 palavras. Lema e traços são os mais comuns da forma com essa classe no corpus (LEMA, quando a
   forma não tem exemplo com a classe). HEAD e DEPREL continuam vazios.
2. *bato* "para a aldeia" -> *ba to*: *ba* NOUN, lema ba, `obl` do verbo; *to* ADP, lema to, `case` de *ba*; nos textos e nas frases.
   O que dependia de *bato* e vem depois dele (pontuação, *kodi*, outra oração) passa ao verbo. Ficam como estão: *bato* "mangaba",
   o verbo *ere bato (pui)* "reunir-se, acampar", os cantos de FES-11-458 e os casos a decidir por FFG (FICA, FICA_TEXTO).
3. hm-PC.247-1: a raiz era *bato*; passa a ser *eturte* (VERB, como *eture*).

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_planilha_bato_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/planilha_bato_20270101.tsv'
PLANILHA = {('boe_ero_01_40', '5'): ('aregodu', 'VERB'), ('boe_ero_01_40', '11'): ('Ioga', 'NOUN'), ('boe_ero_01_40', '13'): ('aregodu', 'VERB'),
            ('boe_ero_01_40', '20'): ('amugudo', 'VERB'), ('boe_ero_01_40', '22'): ('amugudo', 'VERB'), ('boe_ero_01_40', '24'): ('amugudo', 'VERB'),
            ('boe_ero_02_34', '15'): ('boe', 'NOUN'), ('boe_ero_02_38', '35'): ('Parago', 'NOUN'), ('boe_ero_02_38', '41'): ('Ituie', 'NOUN'),
            ('boe_ero_04_09', '18'): ('kodo', 'NOUN'), ('boe_ero_04_09', '76'): ('du', 'X'), ('AdugoBiri-2.10-54', '7'): ('Aaa', 'INTJ'),
            ('204-12', '12'): ('M', 'X'), ('204-12#2', '2'): ('M', 'X'), ('239-4', '30'): ('wa', 'X'), ('265-4', '7'): ('arowe', 'NOUN'),
            ('331-9', '49'): ('jorubore', 'NOUN'), ('683-17', '27'): ('cemeru', 'VERB'), ('764-13', '6'): ('Inodoguru', 'NOUN'),
            ('839-14', '11'): ('Tamearudu', 'NOUN')}
LEMA = {'parago': ('parago', '_'), 'aaa': ('aaa', '_'), 'jorubore': ('jorubore', '_'), 'cemeru': ('meru', 'Clusivity=Ex|Number=Plur|Person=1')}
FICA = {'boe_ero_02_32', '6-1#2', 'dic_0015', 'dic_0236', 'nonato2008-a2-20-08-05m.133',   # mangaba; verbo
        '752-19', '852-10', '681-4'}                                                      # a decidir
FICA_TEXTO = re.compile(r'BOE-02-032|ENC2-|SIE-FRU-006|FES-11-458|PKB-|COQ-S02-p00[34]|COQ-S32-p006|COQ-S34-p048|COQ-S34-p037|COQ-S29-p032|AET-36-108')
BATO = re.compile(r'\b([Bb]a)to\b(?! pui)')


def separa(tok):
    mapa, out, notas = {t[0]: t for t in tok}, [], []
    for t in tok:
        t[6] = mapa.get(t[6], t[6])
    for t in list(tok):
        out.append(t)
        if t[1].lower() != 'bato':
            continue
        h, antes = t[6], tok[:tok.index(t)]
        if h == '0' or (isinstance(h, list) and (h[3] == 'PUNCT' or h not in antes)):
            v = next((x for x in reversed(antes) if x[3] == 'VERB' or x[1] == 'eturte'), None)
            notas.append(f'núcleo {h if h == "0" else h[1]} -> {v[1]}')
            if h == '0':
                v[6], v[7] = '0', 'root'
            h = v
        for x in tok:
            if x[6] is t and (tok.index(x) > len(antes) or t[7] == 'root') and isinstance(h, list):
                x[6] = h
        auto = 'Auto=head' if re.search(r'Auto=\S*head', t[9]) and not notas else '_'
        t[1:] = [t[1][:2], 'ba', 'NOUN', 'n', '_', h, 'obl' if h != '_' else '_', '_', auto]
        out.append(['', 'to', 'to', 'ADP', 'posp', 'Number=Sing|Person=3', t if h != '_' else '_', 'case' if h != '_' else '_', '_', '_'])
        notas.append('ba to')
    for i, t in enumerate(out, 1):
        t[0] = str(i)
    for t in out:
        t[6] = t[6][0] if isinstance(t[6], list) else t[6]
    return out, notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log, n = {}, [], collections.Counter()
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = u['b'] if FICA_TEXTO.search(u['id']) else BATO.sub(r'\1 to', u['b'])
        if s != u['b']:
            n['bato nos textos'] += len(BATO.findall(u['b']))
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['bato > ba to'])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    usos, xpos = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for l in '\n'.join(partes).split('\n'):
        t = l.split('\t')
        if len(t) == 10 and t[3] != '_':
            usos[t[1].lower(), t[3]][t[2], t[5]] += 1
            xpos[t[3]][t[4]] += 1
    gold = []
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        if not m:
            continue
        sid, linhas = m[1], p.strip('\n').split('\n')
        com = [l for l in linhas if l[0] == '#']
        tok, notas = [l.split('\t') for l in linhas if l[0] != '#'], []
        for t in tok:
            k = PLANILHA.get((sid, t[0]))
            if k and t[3] == '_':
                assert t[1] == k[0], (sid, t)
                lema, tr = LEMA.get(t[1].lower()) or usos[t[1].lower(), k[1]].most_common(1)[0][0]
                t[2:6] = [lema, k[1], xpos[k[1]].most_common(1)[0][0], tr]
                n['planilha'] += 1
                notas.append(f'{t[1]} {k[1]} {lema} {tr}')
        if sid not in FICA and any(t[1].lower() == 'bato' for t in tok):
            if sid == 'hm-PC.247-1':
                e = next(t for t in tok if t[1] == 'eturte')
                e[2:6] = [*usos['eture', 'VERB'].most_common(1)[0][0][:1], 'VERB', 'v', usos['eture', 'VERB'].most_common(1)[0][0][1]]
                next(t for t in tok if t[1] == 'ebo')[7] = 'obl'
            com = ['# text = ' + BATO.sub(r'\1 to', l[9:]) if l.startswith('# text = ') else l for l in com]
            tok, x = separa(tok)
            notas += x
            n['bato nas frases'] += x.count('ba to')
        novo, velho = '\n'.join(com + ['\t'.join(t) for t in tok]), '\n'.join(linhas)
        if novo != velho:
            A, N = velho.split('\n'), novo.split('\n')
            log.append(dict(id=sid, decisao='FFG', correcao='; '.join(notas), antes=' ¶ '.join(l for l in A if l not in N).replace('\t', ' '),
                            depois=' ¶ '.join(l for l in N if l not in A).replace('\t', ' ')))
            partes[i] = p.replace(velho, novo)
            if 'Auto=' not in p and '# auto_annotation' not in p:
                gold.append(sid)
            if notas != ['ba to'] or sid in ('172-2', '503-1', '551-3', '200-3'):
                print('  ', sid, notas, '|', ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok)[-260:] if 'ba to' in notas else '')
    print(dict(n), 'sem Auto:', gold)
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if any(x['antes'] for x in log):
        fila.CONLLU.write_text('\n\n'.join(partes), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
