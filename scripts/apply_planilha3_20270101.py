#!/usr/bin/env python3
"""Segunda planilha, "palavras que faltam", 2ª parte: classe dada por FFG (01/01/2027, 13:29).

Lema e traços são os da mesma forma no corpus ou, em *akagoiwado*, os de *aroiwado* e *arduwado*, na mesma frase.

*manoto* -> *mano to* ("no caeté"), *keoto* -> *keo to* ("no junco"): *mano*, *keo* NOUN, `obl`; *to* ADP, `case`; nas frases e nos
textos. Nos cantos (CANTOS), a série toda se separa: *jure to*, *kaia to*, *marido to*, *reruia to*, *woroio to*, *iwo to*, *roia to*,
como já em EKE-KIE-016. *roiaoji* -> *roiao ji*: *roiao* NOUN, `obl`; *ji* ADP, `case`.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_planilha3_20270101.py [--apply]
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

LOG = ROOT / 'CorBo/validation/planilha3_20270101.tsv'
# {(frase, forma): [lema, UPOS, XPOS, traços]}
TOKEN = {('boe_ero_03_01', 'akagoiwado'): ['akagoiwa', 'VERB', 'v', 'Number=Sing|Person=2|Voice=Cau'],
         ('boe_ero_04_09', 'akoredu'): ['akoredu', 'NOUN', 'n', '_'],
         ('boe_ero_04_09', 'micigu'): ['micigu', 'NOUN', 'n', '_'],
         ('291-1', 'kodo'): ['kodo', 'NOUN', 'n', '_'],
         ('291-1', 'ecewu'): ['cewu', 'DET', 'dem', '_'],
         ('293-2', 'eiaoro'): ['eiaoro', 'NOUN', 'n', '_']}

MANOTO = re.compile(r'\b([Mm]ano|[Kk]eo)to\b')
JUNTO = re.compile(r'\b(mano|keo|roiao)(to|ji)\b', re.I)
SERIE = re.compile(r'\b(jure|kaia|mano|marido|reruia|woroio|iwo|roia)to\b')
CANTOS = ('EKE-KIE-030', 'FUN-10-101', 'FES-03-023', 'FES-26-070')


def divide(linhas):
    com = [JUNTO.sub(r'\1 \2', l) if l.startswith('# text = ') else l for l in linhas if l.startswith('#')]
    tok, fim = [l.split('\t') for l in linhas if l.count('\t') == 9], [l for l in linhas if not l.startswith('#') and l.count('\t') != 9]
    por_id, out = {t[0]: t for t in tok}, []
    for t in tok:
        t[6] = por_id.get(t[6], t[6])
    for t in tok:
        out.append(t)
        if JUNTO.fullmatch(t[1]):
            pos = t[1][-2:]
            auto = 'Auto=head' if 'head' in t[9] else '_'
            t[1:6], t[7:] = [t[1][:-2], t[1][:-2].lower(), 'NOUN', 'n', '_'], ['obl', '_', auto]
            out.append(['', pos, pos, 'ADP', 'posp', 'Number=Sing|Person=3', t if t[6] != '_' else '_', 'case', '_', '_'])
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
        s = (SERIE if u['id'].endswith(CANTOS) else MANOTO).sub(r'\1 to', re.sub(r'\b([Rr]oiao)ji\b', r'\1 ji', u['b']))
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['mano to'])
    textos = []
    saidas, c = fila.integrar_textos(mud, textos)
    log = [(x['id'], x['decisao'], 'nome + posposição', x['antes'], x['depois']) for x in textos]
    print(len(mud), 'textos', dict(c), [k[2:] for k in mud])
    partes = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    for i, p in enumerate(partes):
        m = re.search(r'^# sent_id = (.*)$', p, re.M)
        linhas = p.split('\n')
        for k, l in enumerate(linhas):
            t = l.split('\t')
            x = TOKEN.get((m[1], t[1].lower())) if m and len(t) == 10 and t[3] == '_' else None
            if x:
                linhas[k] = '\t'.join(t[:2] + x + t[6:])
                log.append((m[1], 'FFG', 'planilha 2', t[1], f'{t[1]} {x[1]} {x[0]} {x[3]}'))
                print('  ', *log[-1])
        if m and re.search(r'^\d+\t(manoto|keoto|roiaoji)\t', p, re.M):
            linhas = divide(linhas)
            log.append((m[1], 'FFG', 'planilha 2', ', '.join(re.findall(r'^\d+\t(manoto|keoto|roiaoji)\t', p, re.M)), 'NOUN obl + ADP case'))
            print('  ', *log[-1])
        partes[i] = '\n'.join(linhas)
    print(len(log), 'registros')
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
