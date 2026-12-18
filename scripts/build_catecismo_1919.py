#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Noções de Catecismo em lingua Boróro (Missão Salesiana, Cuyabá: Calhão & Filho, 1919): tabelas da coleção.

Entradas (CorBo_vNext/texts/catecismo-1919/transcricao/):
  pNNN.txt                         transcrição do impresso, um arquivo por par de páginas (bororo nas pares,
                                   português nas ímpares), lida das imagens do PDF
  00_abertura.txt, 99_final.txt    páginas só em português (capa, portaria, prefácio; índice, advertência)
  catecismo_1919_revisao_ffg.txt   revisão de FFG: o texto paralelo (# seção, depois pares "P. bororo" /
                                   "P. português") com a ortografia bororo revista e o português atualizado

Saídas (na pasta da coleção):
  catecismo_1919_parallel.tsv      uma linha por unidade: impresso (source, portuguese_source) e revisão de FFG
                                   (bororo, portuguese)
  catecismo_1919_editorial.tsv     blocos editoriais (capa, rosto, dedicatória, portaria, prefácio, índice, advertência)
  catecismo_1919_caixa.tsv         maiúsculas/minúsculas da revisão que voltaram às do impresso (ver abaixo)

Marcação do impresso
  @bororo N / @portugues N   início de página (N = número impresso)
  @titulo TEXTO              título de seção (só nas páginas bororo)
  P.— R.— N.— O.—            pergunta, resposta, item numerado (mandamentos, preceitos), parágrafo de oração
  P*.— R*.—                  rótulo corrigido (impresso trocado; registrado em `nota`)
  +texto                     continuação da unidade anterior na página seguinte (hífen final: junta sem espaço)

Alinhamento: por sequência. O script para se o número ou o tipo (P/R/N/O) das unidades do bororo, do português
e da revisão divergirem.

Caixa (registrada em catecismo_1919_caixa.tsv; só muda maiúscula/minúscula, nunca a grafia):
  pt-meio      maiúscula no meio da palavra criada pela troca elle → Ele (aquEles → aqueles, pEle → pele)
  pt-ele       Ele/Eles/Ela/Elas com maiúscula onde o impresso tem minúscula (elle = pessoas; Elle = Deus)
  bor-inicio   início de frase com minúscula onde o impresso tem maiúscula (Xe re → ce re → Ce re)

Uso: python3 scripts/build_catecismo_1919.py [--check]
"""
from __future__ import annotations
import argparse, csv, difflib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COL = ROOT / 'CorBo_vNext/texts/catecismo-1919'
SRC = COL / 'transcricao'
REV = SRC / 'catecismo_1919_revisao_ffg.txt'
PREFIX = 'BOR-CORBO-CAT1919'
LABEL = re.compile(r'^([PRNO])(\*?)\.—\s*(.*)$')
COLS = ['id', 'secao_num', 'secao', 'numero', 'tipo', 'pagina_bororo', 'pagina_portugues',
        'source', 'bororo', 'portuguese_source', 'portuguese', 'nota']


def parse_printed():
    units = {'bororo': [], 'portugues': []}
    section = None
    for f in sorted(SRC.glob('p[0-9][0-9][0-9].txt')):
        lang = page = None
        for ln, raw in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            line = raw.rstrip()
            if not line:
                continue
            if line.startswith(('@bororo', '@portugues')):
                tag, num = line[1:].split()
                lang, page = tag, int(num)
                continue
            if line.startswith('@titulo'):
                section = line[len('@titulo'):].strip()
                continue
            if lang is None:
                sys.exit(f'{f.name}:{ln}: texto antes de @bororo/@portugues')
            if line.startswith('+'):
                prev = units[lang][-1]
                cont = line[1:].strip()
                prev['texto'] = prev['texto'][:-1] + cont if prev['texto'].endswith('-') else prev['texto'] + ' ' + cont
                prev['paginas'].append(page)
                continue
            m = LABEL.match(line)
            if not m:
                sys.exit(f'{f.name}:{ln}: linha sem rótulo P/R/N/O: {line[:60]}')
            tipo, star, texto = m.groups()
            units[lang].append({'tipo': tipo, 'corrigido': bool(star), 'texto': texto.strip(), 'paginas': [page],
                                'secao': section if lang == 'bororo' else None, 'fonte': f'{f.name}:{ln}'})
    return units['bororo'], units['portugues']


def parse_revision():
    sec, out, pend = None, [], None
    for ln, raw in enumerate(REV.read_text(encoding='utf-8').splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith('# '):
            sec = line[2:].strip()
            continue
        m = re.match(r'^([PRNO])\. ?(.*)$', line)
        if not m:
            sys.exit(f'{REV.name}:{ln}: linha inesperada: {line[:60]}')
        if pend is None:
            pend = (m.group(1), m.group(2).strip(), ln)
        else:
            if pend[0] != m.group(1):
                sys.exit(f'{REV.name}:{ln}: bororo e português com tipos diferentes')
            out.append({'tipo': pend[0], 'b': pend[1], 'p': m.group(2).strip(), 'secao': sec, 'linha': pend[2]})
            pend = None
    if pend:
        sys.exit(f'{REV.name}: par incompleto no fim')
    return out


def pairs(old, new):
    """Pares de tokens (índice no novo, token antigo) nos trechos alterados de mesmo tamanho."""
    a, b = old.split(), new.split()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op in ('equal', 'replace') and i2 - i1 == j2 - j1:
            for k in range(j2 - j1):
                yield j1 + k, a[i1 + k]


def fix_pt(old, new, uid, log):
    toks = new.split()
    for j, o in pairs(old, new):
        t = toks[j]
        t2 = re.sub(r'(?<=[a-zà-ú])E(?=l)', 'e', t)
        if t2 != t:
            log.append((uid, 'portugues', t, t2, 'pt-meio'))
            t = t2
        if re.match(r'^E(le|les|la|las)\b', t) and re.match(r'^e(lle|lles|lla|llas)\b', o):
            t2 = 'e' + t[1:]
            log.append((uid, 'portugues', t, t2, 'pt-ele'))
            t = t2
        toks[j] = t
    return ' '.join(toks)


def fix_bor(old, new, uid, log):
    if new[:1].islower() and old[:1].isupper():
        t = new.split()[0]
        log.append((uid, 'bororo', t, t[0].upper() + t[1:], 'bor-inicio'))
        new = new[0].upper() + new[1:]
    # depois de . ! ? : as ocorrências são pareadas em ordem (só quando o número delas é igual nos dois textos)
    po = [m.group(1) for m in re.finditer(r'[.!?] +(\S)', old)]
    pn = list(re.finditer(r'[.!?] +(\S)', new))
    if len(po) == len(pn):
        chars = list(new)
        for o, m in zip(po, pn):
            if o.isupper() and m.group(1).islower():
                w = re.match(r'\S+', new[m.start(1):]).group(0)
                log.append((uid, 'bororo', w, w[0].upper() + w[1:], 'bor-inicio'))
                chars[m.start(1)] = m.group(1).upper()
        new = ''.join(chars)
    return new


def editorial():
    ed = []
    for f in sorted(SRC.glob('[0-9][0-9]_*.txt')):
        page = kind = None
        buf = []
        def flush():
            if buf:
                ed.append({'pagina': page, 'tipo': kind, 'texto': ' ¶ '.join(buf)})
        for line in f.read_text(encoding='utf-8').splitlines():
            if line.startswith('@pagina'):
                flush(); buf = []; page = int(line.split()[1]); kind = None
            elif line.startswith('@'):
                flush(); buf = []; kind = line[1:].strip()
            elif line.strip():
                buf.append(line.strip().replace('\t', ' … '))
        flush()
    return ed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true', help='só confere o alinhamento')
    a = ap.parse_args()
    b, p = parse_printed()
    rev = parse_revision()
    tb, tp, tr = (''.join(x['tipo'] for x in xs) for xs in (b, p, rev))
    for name, t in (('português', tp), ('revisão', tr)):
        if t != tb:
            i = next((k for k in range(min(len(tb), len(t))) if tb[k] != t[k]), min(len(tb), len(t)))
            sys.exit(f'bororo impresso × {name} desalinhados na unidade {i + 1}: {tb[i:i + 6]} × {t[i:i + 6]}')
    print(f'alinhado: {len(b)} unidades (P {tb.count("P")}, R {tb.count("R")}, N {tb.count("N")}, O {tb.count("O")})')
    if a.check:
        return

    rows, log, secoes, cur, n = [], [], [], object(), 0
    for xb, xp, xr in zip(b, p, rev):
        if xb['secao'] != cur:
            cur = xb['secao']
            secoes.append(xr['secao'])
            n = 0
        n += 1
        s = len(secoes)
        uid = f'{PREFIX}-{s:02d}-{n:03d}'
        nota = []
        for lab, x in (('bororo', xb), ('português', xp)):
            if x['corrigido']:
                nota.append(f'{lab} impresso com rótulo trocado ({"R" if x["tipo"] == "P" else "P"}.—)')
        rows.append({'id': uid, 'secao_num': s, 'secao': xr['secao'], 'numero': n, 'tipo': xb['tipo'],
                     'pagina_bororo': ','.join(map(str, dict.fromkeys(xb['paginas']))),
                     'pagina_portugues': ','.join(map(str, dict.fromkeys(xp['paginas']))),
                     'source': xb['texto'], 'bororo': fix_bor(xb['texto'], xr['b'], uid, log),
                     'portuguese_source': xp['texto'], 'portuguese': fix_pt(xp['texto'], xr['p'], uid, log),
                     'nota': '; '.join(nota)})

    def write(name, cols, data):
        with (COL / name).open('w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh, delimiter='\t', lineterminator='\n')
            w.writerow(cols)
            w.writerows(data)
    write('catecismo_1919_parallel.tsv', COLS, [[r[c] for c in COLS] for r in rows])
    write('catecismo_1919_caixa.tsv', ['id', 'lingua', 'revisao_ffg', 'publicado', 'regra'], log)
    ed = editorial()
    write('catecismo_1919_editorial.tsv', ['pagina', 'tipo', 'texto'], [[e['pagina'], e['tipo'], e['texto']] for e in ed])
    from collections import Counter
    print(f'{len(rows)} unidades em {len(secoes)} seções; caixa: {dict(Counter(x[4] for x in log))}; '
          f'{len(ed)} blocos editoriais')


if __name__ == '__main__':
    main()
