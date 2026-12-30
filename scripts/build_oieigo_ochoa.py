#!/usr/bin/env python3
"""Oieigo: importa quatro documentos do acervo do Pe. Gonçalo Ochoa Camargo para CorBo_vNext/texts/oieigo/.

Fontes: CorBo_vNext/texts/oieigo/source/*.docx (o script não as altera). Saídas: <slug>.tsv, com as colunas da coleção,
as linhas correspondentes do manifest.tsv, ochoa_normalizacao.tsv e ochoa_conferir.tsv. Os outros documentos da
coleção não são tocados.

`source` guarda a linha da fonte. `reviewed` traz o texto com as regras já decididas por FFG para o acervo do Pe. Ochoa
(-reu → -rewu etc.; ver scripts/build_cantos_ochoa.py), nomes em caixa alta passados a inicial maiúscula e as indicações
entre parênteses levadas para `editorial_note`. Não é revisão manual.
IDs: BOR-CORBO-OIE-<SLUG>-<nnn>; sufixo -P = paráfrase em bororo corrente da estrofe de mesmo número.

Uso:  python scripts/build_oieigo_ochoa.py [--apply]
"""
from __future__ import annotations

import argparse
import csv
import re

import build_boe_ekeroia as B
import build_cantos_ochoa as C

DIR = B.ROOT / 'CorBo_vNext/texts/oieigo'
COLS = ['id', 'source', 'portuguese', 'reviewed', 'portuguese_reviewed', 'segmentation', 'gloss', 'editorial_note']
NOTA = 'Regras de grafia de FFG aplicadas por script; sem revisão manual.'
DOCS = [
    ('finado-coqueiro-g87', 'Oieigo para o finado Coqueiro', 'canto', 'Garças, 1987', 'O título da fonte traz 1978; o nome do arquivo e o Esquema de nomes trazem 1987. ' + NOTA),
    ('garcas-1988', 'Oieigo — Garças, 1988', 'canto', 'Garças, 1988', NOTA),
    ('texto-interpretado', 'Oieigo interpretado', 'canto com interpretação', 'Frederico Coqueiro, Meruri, 1986', 'Cada estrofe vem com a paráfrase em bororo corrente e a tradução. ' + NOTA),
    ('esquema-de-nomes', 'Esquema de nomes para um Oieigo', 'esquema explicativo', 'Garças, 1987', 'Nomes que variam em cada estrofe do Oieigo para o finado Coqueiro. ' + NOTA),
]
N_INI = re.compile(r'^\s*(\d{1,2})\s*(?:\.[\s.,]*|(?=\s[A-Z]))(?!\d)')
CAIXA = re.compile(r"(?<![^\W\d_])[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3,}(?![^\W\d_])")
ABREV = re.compile(r'\s*[({]\s*([^(){}]*?)\s*[)}|]+')


class Doc:
    def __init__(self, slug):
        self.slug, self.rows, self.check = slug, [], []
        self.o = C.Obra('', set())

    def bororo(self, t, uid):
        """texto lido no site: sem número nem parênteses; devolve (texto, indicações)"""
        ind = []

        def sai(m):
            x = m[1].strip()
            if re.fullmatch(r'\d\s*x?', x):
                ind.append(f'repete {x[0]}×')
            elif x:
                antes = [CAIXA.sub(lambda k: k[0].capitalize(), w) for w in re.findall(r"[^\W\d_]+", t[:m.start()])[-2:]]
                ind.append(f"{' '.join(w for w in antes if w[0].isupper())} ({x})")
            return ' '
        t = ABREV.sub(sai, t)
        t = CAIXA.sub(lambda m: m[0].capitalize(), t)
        t = re.sub(r'([.!?,])(?=[^\W\d_])', r'\1 ', re.sub(r'(?<!\.)\.\.(?!\.)', '.', t))
        return self.o.grafia(C.tidy(t), uid), '; '.join(dict.fromkeys(ind))

    def add(self, fonte, bo='', pt='', nota='', uid=''):
        n = sum(not r['id'].endswith('-P') for r in self.rows) + 1
        uid = uid or f'BOR-CORBO-OIE-{self.slug.upper()}-{n:03d}'
        rev, ind = self.bororo(bo, uid) if bo else ('', '')
        self.rows.append({'id': uid, 'source': B.squeeze(fonte), 'portuguese': B.squeeze(pt), 'reviewed': rev,
                          'editorial_note': '; '.join(x for x in (nota, ind) if x)})
        if rev and B.pt_share(rev) > .1:
            self.check.append({'id': uid, 'motivo': 'português no texto bororo?', 'fonte': fonte, 'proposta': rev})
        return uid


def paragrafos(slug):
    B.SRC = DIR / 'source' / f'{slug}.docx'
    return [(i, B.squeeze(s)) for i, s, _ in B.paragraphs() if s.strip()]


def execucao(d):
    """finado Coqueiro e Garças 1988: uma estrofe por unidade; uma linha sem número continua a estrofe se esta ainda não fechou"""
    blocos = []
    for i, t in paragrafos(d.slug)[1:]:
        if t.startswith('GARÇAS'):                          # fim do título
            continue
        if t.startswith(('OIEIGO', 'II.')):
            blocos.append(['titulo', t])
            continue
        m = N_INI.match(t)
        # estrofe sem número (a fonte pula alguns): começa e acaba com o mesmo estribilho
        ini = B.words(t)[:2]
        propria = not m and d.slug == 'finado-coqueiro-g87' and len(B.words(t)) > 8 or not m and len(ini) == 2 and t.startswith('Onowagoro')
        if m or propria or not blocos or blocos[-1][0] == 'titulo':
            blocos.append(['estrofe', t])
        else:
            blocos[-1][1] += ' ' + t
    for tipo, t in blocos:
        if tipo == 'titulo':
            m = re.search(r'\(([^)]*)\)', t)
            d.add(t, re.sub(r'\([^)]*\)', '', t).replace(' AO', ' Ao') if 'OIEIGO' in t else '', m[1] if m else '' if 'OIEIGO' in t else '2ª parte', 'título de seção')
            continue
        m = N_INI.match(t)
        uid = d.add(t, t[m.end():] if m else t, '', f'nº {m[1]} na fonte' if m else 'sem número na fonte')
        if len(B.words(t)) < 12:
            d.check.append({'id': uid, 'motivo': 'estrofe incompleta na fonte?', 'fonte': t, 'proposta': ''})


def separa(t):
    """interpretação: paráfrase em bororo = tradução"""
    t = re.sub(r'^\s*:\s*', '', t)
    if '=' in t:
        bo, pt = t.split('=', 1)
        if B.pt_share(bo) < .2:
            return bo.strip(), pt.strip(' .') + ('.' if pt.strip().endswith('.') else ''), True
    fr = re.findall(r'[^.!?]+[.!?]*\s*', t)              # sem "=": a tradução começa na primeira frase em português
    for k, f in enumerate(fr):
        if k and B.pt_share(f) > .3 and sum(map(B.pt_share, fr[k:])) / len(fr[k:]) > .3:
            return ''.join(fr[:k]).strip(), ''.join(fr[k:]).strip(), False
    return t, '', False


def interpretado(d):
    bl, modo, num = [], '', ''
    for i, t in paragrafos(d.slug)[2:]:
        if re.fullmatch(r'\d{1,2}\s*[.,\s]*', t):
            num, modo = re.match(r'\d+', t)[0], ''
            continue
        m = re.match(r'^I\w*terpreta\w+\s*:\s*', t)
        if m:
            bl[-1]['i'].append(t[m.end():]); bl[-1]['fi'].append(t); modo = 'i'
            continue
        if re.match(r'^Vocabul', t):
            modo = 'v'; continue
        if modo == 'v':
            bl[-1]['v'].append(t); modo = ''; continue
        if modo == 'v2' or t.startswith(('OBSERVA', 'Esta lista')):
            bl.append({'t': t, 'tipo': 'nota'}); modo = ''; continue
        if t.startswith('OIEIGO'):
            bl.append({'t': t, 'tipo': 'titulo'}); modo = 'lista' if 'BUKEJEWU' in t else ''; num = ''; continue
        curto = len(B.words(t)) <= 6 and '(2)' not in t and i > 200
        if curto and modo != 'i' and not (bl[-1].get('tipo') == 'canto' and not bl[-1]['i']) or curto and re.match(r'^(Oieigo|Mano jia|Iwo jia|Ipare ekuie meriri|Jure bu puwugeje mato)$', t) or re.match(r'^\d\. ', t):
            bl.append({'t': t, 'tipo': 'titulo'}); num = ''; modo = ''; continue
        if modo == 'i':
            sep = ' ' if len(B.words(t)) > 9 or not bl[-1]['i'][0] or i < 200 else ' '
            bl[-1]['i'].append(t); bl[-1]['fi'].append(t)
            continue
        if modo == 'c' and bl[-1].get('tipo') == 'canto':
            if i < 200:                                    # linha partida no meio da palavra: "Marigurubo" + "reu"
                cola = '' if re.match(r'^reu\b', t) else ' '
                bl[-1]['c'][-1] += cola + t
            else:
                bl[-1]['c'].append(t)
            continue
        bl.append({'tipo': 'canto', 'n': num, 'c': [t], 'i': [], 'fi': [], 'v': []}); modo = 'c'; num = ''
    for b in bl:
        if b['tipo'] == 'nota':
            d.add(b['t'], '', b['t'], 'nota do Pe. Ochoa')
        elif b['tipo'] == 'titulo':
            m = re.search(r'\(([^)]*)\)', b['t'])
            d.add(b['t'], re.sub(r'\([^)]*\)|^\d\.', '', b['t']).replace(' AO', ' Ao'), m[1] if m else '', 'título de seção' if b['t'].startswith('OIEIGO') else 'título de canto')
        else:
            uid = d.add(' / '.join(b['c']), ' / '.join(b['c']), '', f"nº {b['n']} na fonte" if b['n'] else '')
            if b['v']:
                d.rows[-1]['editorial_note'] += '; vocabulário: ' + ' '.join(b['v'])
            if not b['i']:
                d.check.append({'id': uid, 'motivo': 'sem interpretação na fonte', 'fonte': b['c'][0], 'proposta': ''})
                continue
            bo, pt, certo = separa(' '.join(b['i']))
            u = d.add(' '.join(b['fi']), bo, pt, 'paráfrase em bororo corrente', uid + '-P')
            if not certo or not pt:
                d.check.append({'id': u, 'motivo': 'limite entre paráfrase e tradução posto pelo script' if pt else 'sem tradução separada', 'fonte': ' '.join(b['fi']), 'proposta': f'{bo} ‖ {pt}'})


def esquema(d):
    bl = []
    for i, t in paragrafos(d.slug):
        m = re.match(r'^\s*(\d{1,2})(?:\s*\.[\s.]*|\s+)(?=\S)', t)
        if m:
            bl.append([t, t[m.end():], m[1]])
        elif re.match(r'^-?\s*[A-Z]\w+ Bakororo(rodo)?$', t) and bl[-1][2]:
            bl[-1][0] += ' / ' + t; bl[-1][1] += ' / ' + t.strip('- ')
        else:
            bl.append([t, t, 's' if ' – ' in t or B.pt_share(t) < .1 else ''])
    for f, t, n in bl:
        if not n:
            d.add(f, '', f)
        else:
            m = re.match(r'(.*?) – (não tem)\.', t)
            d.add(f, m[1] if m else t, m[2] if m else '', f'nº {n} na fonte' if n != 's' else '')


def grava(p, rows, cols):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n', restval='')
        w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true', help='grava (sem isto, só simula)')
    a = ap.parse_args()
    norm, check, man = [], [], []
    for slug, tit, tipo, lugar, nota in DOCS:
        d = Doc(slug)
        {'texto-interpretado': interpretado, 'esquema-de-nomes': esquema}.get(slug, execucao)(d)
        assert len({r['id'] for r in d.rows}) == len(d.rows)
        norm += d.o.norm; check += d.check
        man.append(dict(slug=slug, title=tit, type=tipo, place_date=lugar, units=len(d.rows), file=f'{slug}.tsv', status='importado por script', note=nota))
        print(f"{slug}: {len(d.rows)} linhas, {sum(r['id'].endswith('-P') for r in d.rows)} paráfrases, {sum(bool(r['portuguese']) for r in d.rows)} com português, "
              f"{sum(len(B.words(r['reviewed'])) for r in d.rows)} palavras em bororo, {len(d.o.norm)} mudanças de grafia, {len(d.check)} a conferir")
        if a.apply:
            grava(DIR / f'{slug}.tsv', d.rows, COLS)
    if a.apply:
        p = DIR / 'manifest.tsv'
        with open(p, encoding='utf-8', newline='') as f:
            r = csv.DictReader(f, delimiter='\t'); cols = r.fieldnames; velhos = [x for x in r if x['slug'] not in {m['slug'] for m in man}]
        grava(p, velhos + man, cols)
        grava(DIR / 'ochoa_normalizacao.tsv', norm, ['id', 'fonte', 'corbo', 'regra'])
        grava(DIR / 'ochoa_conferir.tsv', check, ['id', 'motivo', 'fonte', 'proposta'])
        print('gravado em', DIR.relative_to(B.ROOT))
    else:
        print('Simulação: nada gravado (use --apply).')


if __name__ == '__main__':
    main()
