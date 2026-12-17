#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Saberes Indígenas na Escola, vol. 1 (Bororo): da transcrição marcada às tabelas da coleção.

Fonte: ADUGOENAU, Félix Rondon (org.). *Boe Erudu Iware Jiboe, Iage, "Boe Erudu Iwadu Eda Bai" Kaedu Bapera: Ação
Saberes Indígenas na Escola - ASIE, Ó Maragodae Keje Bapera Reo*. Cuiabá: EdUFMT, 2019 (Coleção Saberes Indígenas
na Escola, vol. 1). Textos de professoras, professores e alunos bororo de Meruri, Córrego Grande, Piebaga,
Tadarimana e Pobore.

Entrada:  CorBo_vNext/texts/saberes-indigenas-2019/transcricao/saberes_indigenas_2019.txt
Saída (na pasta da coleção):
  saberes_indigenas_parallel.tsv   uma unidade por verso (cantos; um por metade, Cebegiwuge/Cobugiwuge),
                                   por verbete (frutas, aves e animais) ou por parágrafo (histórias), com a versão
                                   em português do próprio livro quando há (por verbete; pp. 123–131)
  saberes_indigenas_textos.tsv     um texto por linha: seção (aldeia), título, tipo, páginas, metadados e, para
                                   Juko Ro, a tradução do livro (As façanhas do macaco), por parágrafo
  saberes_indigenas_editorial.tsv  vocabulários, notas, títulos e o que ficou de fora

Marcação da transcrição (páginas = numeração impressa):
  @secao NOME                 seção do livro (aldeia)
  @texto COD | título | tipo | páginas      tipo = canto, verbetes ou prosa
  @meta chave = valor          metadados do texto (fonte, autores, grupo, tradução...)
  @colunas A | B               metades de um canto em duas colunas
  @v N | página | verso A [| verso B]       " / " separa as linhas de um mesmo verso
  @e TÍTULO | página           verbete; a linha seguinte é o texto bororo
  @autor NOME                  autor do verbete
  @pt TÍTULO PT | página | texto            versão em português do verbete (seção final do livro)
  @p página                    parágrafo; a linha seguinte é o texto bororo
  @pt_texto página | texto     parágrafo da tradução do texto inteiro (Juko Ro)
  @editorial tipo | página | texto
O texto bororo fica como impresso (sem normalização); a coluna `reviewed` fica para a revisão de FFG e é preservada
quando o script roda de novo.

Uso: python3 scripts/build_saberes_indigenas.py [--check]
"""
from __future__ import annotations
import csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COL = ROOT / 'CorBo_vNext/texts/saberes-indigenas-2019'
SRC = COL / 'transcricao/saberes_indigenas_2019.txt'
PREFIX = 'BOR-CORBO-SIE'
SECTIONS = {'MERURI BORORO': 'Meruri Bororo', 'KOROGEDU PARU BORORO': 'Korogedu Paru Bororo (Córrego Grande)',
            'BOE ENO BOE AKARU (BAKARU), IAGE': 'Boe Eno Boe Akaru (Bakaru), iage', 'IPIE BAGA BORORO': 'Ipie Baga Bororo (Piebaga)',
            'TADARI UMANA BORORO': 'Tadari Umana Bororo (Tadarimana)', 'POBORE BORORO': 'Pobore Bororo'}
PAR_COLS = ['id', 'secao', 'texto', 'titulo_texto', 'tipo', 'numero', 'coluna', 'titulo', 'autor', 'pagina', 'bororo',
            'reviewed', 'portuguese', 'titulo_pt', 'pagina_pt', 'editorial_note']


def parse(text):
    texts, units, editorial = [], [], []
    sec = txt = None
    pending = None           # ('e', título, página) ou ('p', página) à espera da linha de texto
    autor = ''
    n = 0
    for raw in text.split('\n'):
        line = raw.rstrip()
        if not line or line.startswith('# '):
            continue
        if line.startswith('@secao '):
            sec = SECTIONS[line[7:].strip()]; continue
        if line.startswith('@editorial '):
            kind, pg, body = [x.strip() for x in line[11:].split(' | ', 2)]
            editorial.append({'secao': sec or '', 'texto': txt['code'] if txt else '', 'tipo': kind, 'pagina': pg, 'texto_editorial': body})
            continue
        if line.startswith('@texto '):
            code, title, kind, pages = [x.strip() for x in line[7:].split(' | ')]
            txt = {'code': code, 'secao': sec, 'titulo': title, 'tipo': kind, 'paginas': pages, 'meta': {}, 'colunas': [], 'traducao': []}
            texts.append(txt); n = 0; autor = ''; continue
        if line.startswith('@meta '):
            k, v = line[6:].split(' = ', 1); txt['meta'][k.strip()] = v.strip(); continue
        if line.startswith('@colunas '):
            txt['colunas'] = [x.strip() for x in line[9:].split(' | ')]; continue
        if line.startswith('@v '):
            parts = [x.strip() for x in line[3:].split(' | ')]
            num, pg, verses = parts[0], parts[1], parts[2:]
            for ci, v in enumerate(verses):
                suffix = 'ab'[ci] if len(verses) > 1 else ''
                col = txt['colunas'][ci].split(' (')[0] if txt['colunas'] else ''
                units.append(unit(txt, f'{num}{suffix}', num, col, '', '', pg, v))
            continue
        if line.startswith('@e '):
            title, pg = [x.strip() for x in line[3:].split(' | ')]
            pending = ('e', title, pg); autor = ''; continue
        if line.startswith('@autor '):
            autor = line[7:].strip(); continue
        if line.startswith('@p '):
            pending = ('p', line[3:].strip()); continue
        if line.startswith('@pt_texto '):
            pg, body = line[10:].split(' | ', 1); txt['traducao'].append((pg.strip(), body.strip())); continue
        if line.startswith('@pt '):
            head, pg, body = [x.strip() for x in line[4:].split(' | ', 2)]
            units[-1].update({'portuguese': body, 'titulo_pt': head, 'pagina_pt': pg}); continue
        if line.startswith('@'):
            raise SystemExit(f'Marcação desconhecida: {line[:60]}')
        if pending is None:
            raise SystemExit(f'Texto sem @e/@p antes: {line[:60]}')
        n += 1
        if pending[0] == 'e':
            units.append(unit(txt, f'{n:03d}', str(n), '', pending[1], autor, pending[2], line))
        else:
            units.append(unit(txt, f'{n:03d}', str(n), '', '', txt['meta'].get('narradora', ''), pending[1], line))
        pending = None
    return texts, units, editorial


def unit(txt, key, num, col, title, autor, pg, bororo):
    return {'id': f'{PREFIX}-{txt["code"]}-{key}', 'secao': txt['secao'], 'texto': txt['code'],
            'titulo_texto': txt['titulo'], 'tipo': txt['tipo'], 'numero': num, 'coluna': col, 'titulo': title,
            'autor': autor, 'pagina': pg, 'bororo': bororo, 'reviewed': '', 'portuguese': '', 'titulo_pt': '',
            'pagina_pt': '', 'editorial_note': ''}


def write(path, rows, cols):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore')
        w.writeheader(); w.writerows(rows)


def main():
    texts, units, editorial = parse(SRC.read_text(encoding='utf-8'))
    ids = [u['id'] for u in units]
    if len(ids) != len(set(ids)):
        raise SystemExit('IDs duplicados')
    par = COL / 'saberes_indigenas_parallel.tsv'
    if par.exists():   # preserva revisão e notas já feitas
        with par.open(encoding='utf-8') as f:
            old = {r['id']: r for r in csv.DictReader(f, delimiter='\t')}
        for u in units:
            for k in ('reviewed', 'editorial_note'):
                u[k] = (old.get(u['id'], {}).get(k) or '').strip()
    by_text = {}
    for u in units:
        by_text.setdefault(u['texto'], []).append(u)
    for t in texts:
        us = by_text.get(t['code'], [])
        print(f"{t['code']:5} {t['tipo']:9} {len(us):4} unidades, {sum(1 for u in us if u['portuguese']):3} com português — {t['titulo'][:60]}")
    print(f'{len(texts)} textos, {len(units)} unidades ({sum(1 for u in units if u["portuguese"])} com versão em português); {len(editorial)} itens editoriais')
    if '--check' in sys.argv:
        return
    write(par, units, PAR_COLS)
    trows = [{'texto': t['code'], 'secao': t['secao'], 'titulo': t['titulo'], 'tipo': t['tipo'], 'paginas': t['paginas'],
              'colunas': ' | '.join(t['colunas']), 'metadados': ' ¶ '.join(f'{k}: {v}' for k, v in t['meta'].items()),
              'traducao': ' ¶ '.join(b for _, b in t['traducao']),
              'traducao_paginas': (t['traducao'][0][0] + '–' + t['traducao'][-1][0]) if t['traducao'] else ''} for t in texts]
    write(COL / 'saberes_indigenas_textos.tsv', trows,
          ['texto', 'secao', 'titulo', 'tipo', 'paginas', 'colunas', 'metadados', 'traducao', 'traducao_paginas'])
    write(COL / 'saberes_indigenas_editorial.tsv', editorial, ['secao', 'texto', 'tipo', 'pagina', 'texto_editorial'])
    print('Gravados: saberes_indigenas_parallel.tsv, saberes_indigenas_textos.tsv, saberes_indigenas_editorial.tsv')


if __name__ == '__main__':
    main()
