#!/usr/bin/env python3
"""História mítica: importa o que faltava dos arquivos enviados por FFG em 30/12/2026 (Bororo_Corpus.zip).

1. AijeFuneral.txt: cap. XIII, *História de Aije e o funeral bororo* → unidades AIJF.nnn em archive-additions.
2. butoriku.txt, partes 2 e 3 (parágrafos 31 a 60; o importador antigo parava no 30) → BUT.030 em diante.
3. ciriloDiscurso.txt: a abertura em bororo do discurso (CIR.001 só tinha o português).

Nada repetido (FFG): a unidade cujo texto já está noutra unidade do índice (≥ 90% dos trechos de 14 letras) entra na colação
como `confirmed`, com a unidade correspondente, e fica fora do site. As grafias já decididas por FFG entram aplicadas
(-reu → -rewu e as regras das filas do editor); registro em archive_additions_normalizacao_20261230.tsv. As fontes ficam em source/.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/import_historia_mitica_20261230.py [--apply]
"""
import argparse
import collections
import csv
import json
import re
import unicodedata

import apply_doge_ligado_20261230 as doge
import build_boe_ekeroia as B
import build_cantos_ochoa as C
import fix_fila_editor_nure_20261230 as nure

ROOT = B.ROOT
D = ROOT / 'CorBo_vNext/texts/archive-additions'
PAR = ROOT / 'CorBo_vNext/texts/historia-mitica/archive_parallel_witnesses.tsv'
NUM = re.compile(r'^(\d{1,3})\s*\.?\s*(?=\S)')
TITULO = re.compile(r'^\d+\s*\.\s*[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-ZÁÉÍÓÚÂÊÔÃÕÇ ,.\-]{7,}$')
PT = re.compile(r"[fhlqsvxz]|ç|ã|õ|ê|[^aeiou\W\d_]$|(?:^|\W)(?:um|uma|o|os|as|eles|que|não|para|com|depois)(?=\W|$)", re.I)


def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
    s = re.sub(r'[^a-z]', '', s).replace('y', 'u').replace('o', 'u').replace('ewu', 'eu')
    return re.sub(r'(.)\1+', r'\1', s)


def grams(s, n=14):
    s = norm(s)
    return [s[i:i + n] for i in range(len(s) - n + 1)]


def pt(s):
    ws = [w for w in B.words(s) if len(w) > 1]
    return sum(bool(PT.search(w)) or B.is_pt(w) for w in ws) / max(1, len(ws))


def grafia(t, uid, log):
    o = C.Obra('', set())
    x = '\n'.join(o.grafia(l, uid) for l in t.split('\n'))
    for r in o.norm:
        log.append({'id': uid, 'fonte': r['fonte'][:200], 'corbo': r['corbo'][:200], 'regra': r['regra']})
    y = nure.texto(doge.trocar(re.sub(r'(?<=[^\W\d_])rewuji\b', 'rewu ji', re.sub(r'\bmotoji\b', 'moto ji', x))))
    if y != x:
        log.append({'id': uid, 'fonte': x[:200], 'corbo': y[:200], 'regra': '10ª e 11ª filas do editor'})
    return y


def ler(nome, inicio=None):
    """parágrafos numerados: bororo e, sob o mesmo número, português"""
    sec, un = '', []
    ls = (D / 'source' / nome).read_text(encoding='utf-8').split('\n')
    if inicio:
        ls = ls[next(i for i, l in enumerate(ls) if inicio in l):]
    for l in map(str.strip, ls):
        if not l or l.startswith('CAPÍTULO'):
            continue
        if TITULO.match(l):
            sec = B.squeeze(re.sub(r'^\d+\s*\.\s*', '', l)).rstrip('.')
            un.append(None)
            continue
        m = NUM.match(l)
        u = un[-1] if un else None
        if m and u and not u['por'] and (m[1] == u['n'] or pt(l) > .45 or not u['n']):
            u['por'].append(l[m.end():])
            u['n'] = u['n'] or m[1]
        elif m or u is None:
            un.append({'n': m[1] if m else '', 'sec': sec, 'bor': [l[m.end():] if m else l], 'por': [], 'nota': []})
        elif u['por']:
            u['por'].append(l)
        elif l.startswith('(') and pt(l) > .4 or re.fullmatch(r'\(De [^)]*\)', l):
            u['nota'].append(l.strip('()'))
        else:
            u['bor'].append(l)
    return [u for u in un if u]


def tabela(p):
    with open(p, encoding='utf-8', newline='') as f:
        r = csv.DictReader(f, delimiter='\t')
        return r.fieldnames, list(r)


def grava(p, cols, rows):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n', restval='', extrasaction='ignore')
        w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    ed_cols, ed = tabela(D / 'archive_additions_editorial.tsv')
    co_cols, co = tabela(D / 'archive_additions_collation.tsv')
    velhas = {f'BUT.{i:03d}' for i in range(1, 30)}
    novo = lambda r: r['id'].startswith('AIJF.') or r['id'].startswith('BUT.') and r['id'] not in velhas
    ed, co = [r for r in ed if not novo(r)], [r for r in co if not novo(r)]
    onde = collections.defaultdict(set)
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        if not novo(u) and u['id'] != 'CIR.001':
            for g in grams(u['b']):
                onde[g].add(u['id'])
    log, res = [], collections.Counter()
    for nome, chave, titulo, inicio, n0 in (('AijeFuneral.txt', 'AIJF', 'História de Aije e o funeral bororo', None, 1),
                                           ('butoriku.txt', 'BUT', 'Parijura mata o monstro Butoriku', '2.AROGIAREUDO', 30)):
        for i, u in enumerate(ler(nome, inicio), n0):
            uid = f'{chave}.{i:03d}'
            src = grafia('\n'.join(u['bor']), uid, log)
            g = grams(src)
            c = collections.Counter(x for k in g for x in onde.get(k, ()))
            rep = min(c.items(), key=lambda x: (-x[1], x[0])) if c else ('', 0)
            igual = bool(g) and rep[1] / len(g) >= .9
            for k in g:
                onde[k].add(uid)
            ed.append({'id': uid, 'document': titulo, 'source_file': nome, 'source_number': u['n'], 'section': u['sec'],
                       'source': src.replace('\n', '\\n'), 'reviewed': '', 'portuguese': '\\n'.join(u['por']),
                       'editorial_note': '; '.join(u['nota'])})
            co.append({'id': uid, 'status': 'confirmed' if igual else 'unique', 'corbo_match_id': rep[0] if igual else '',
                       'decision_note': 'Texto já presente na unidade indicada (30/12/2026).' if igual else 'Sem duplicata no corpus público (30/12/2026).'})
            res[chave, 'repetida' if igual else 'nova'] += 1
            res[chave, 'palavras'] += 0 if igual else len(B.words(src))
            if not u['por']:
                print('  sem português:', uid, u['bor'][0][:80])
    pc, par = tabela(PAR)
    r = next(x for x in par if x['witness_id'] == 'CIR.001')
    ls = (D / 'source/ciriloDiscurso.txt').read_text(encoding='utf-8').split('\n')
    i0 = next(i for i, l in enumerate(ls) if l.startswith('Pao rakojere oino woje.'))
    i1 = next(i for i, l in enumerate(ls) if i > i0 and re.match(r'^\s*1\s*\.', l))
    bor = [l.strip() for l in ls[i0:i1] if l.strip()]
    print('CIR.001:', len(bor), 'linhas em bororo;', bor[-1][:90])
    r['source'] = grafia('\n'.join(bor), 'CIR.001', log).replace('\n', '\\n')
    r['collation_status'], r['editorial_note'] = 'unique', 'Abertura em bororo recuperada da fonte e alinhada com o parágrafo 1 da tradução (30/12/2026).'
    print(dict(res), f'{len(log)} mudanças de grafia')
    if a.apply:
        grava(D / 'archive_additions_editorial.tsv', ed_cols, ed)
        grava(D / 'archive_additions_collation.tsv', co_cols, co)
        grava(D / 'archive_additions_normalizacao_20261230.tsv', ['id', 'fonte', 'corbo', 'regra'], log)
        grava(PAR, pc, par)
        print('gravado')
    else:
        print('Simulação: nada gravado (use --apply).')


if __name__ == '__main__':
    main()
