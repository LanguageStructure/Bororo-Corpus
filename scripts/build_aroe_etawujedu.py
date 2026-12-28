#!/usr/bin/env python3
"""Aroe Etawujedu (rituais bororo): importa a descrição de Frederico Coqueiro recolhida pelo Pe. Ochoa.

Fonte: CorBo_vNext/texts/aroe-etawujedu/source/aroe_etawujedu.docx (informante Frederico Coqueiro, documentação do
Pe. Gonçalo Ochoa Camargo, 1980–1986; cópia impressa em 2015) e aroe_kewara.docx (ritual que só está em arquivo
separado). O script não altera as fontes.

Saídas (em CorBo_vNext/texts/aroe-etawujedu/):
  aroe_etawujedu_parallel.tsv      um parágrafo ou verso por linha, na ordem da fonte
  aroe_etawujedu_rituais.tsv       um ritual por linha: metade, título, clã
  aroe_etawujedu_normalizacao.tsv  cada mudança de grafia
  aroe_etawujedu_conferir.tsv      casos a conferir por FFG

`tipo`: texto (prosa, falas e versos em bororo) · interpretacao (paráfrase em bororo com tradução) · titulo · nota (português).
Regras no texto bororo: as mesmas do Boe Eke Roia (scripts/build_boe_ekeroia.py): aspas de repetição e versos abreviados
completados pelo verso-modelo, parênteses para a coluna `glosa`, -reu → -rewu; apóstrofos saem (mak'ai → makai).

Uso:  python scripts/build_aroe_etawujedu.py [--apply]
"""
from __future__ import annotations

import argparse
import re
from collections import Counter

import build_boe_ekeroia as B

ROOT = B.ROOT
DIR = ROOT / 'CorBo_vNext/texts/aroe-etawujedu'
PREFIX = 'BOR-CORBO-AET'
RITUAL = re.compile(r'^\s*(\d{1,2})\s*\.?\s*((?:AROE|OKOGE|IPARECEBA)\b[^a-zà-ú(]*)(.*)$')
VOZ = re.compile(r"^(?:h+[uoóiaáe’'ʼ]*|[a-z]*h[uoóáé]+|m+|pa?siu|psiu|pf|hs|has|w[aou]h?|cof|t[ôo]r[ôo]\w*|kug\w*|ico\w*|ic[óo]\w*|ui[úu]|icare|ícare|ìcare)$", re.I)
_pt = B.is_pt
PT2 = set('''dos das clã como seus suas depois quando os corda ritual canto cantos cantado cantada kanajó coqueiro versão falado fita
tarde noite madrugada dia durante boca observação corpo enfeites representação lado primeiro dança muda grita aclamam todos
fala perto meio beira redor cabeceira pátio terminado tamanduá bandeira sentados versos parte começo fim lugar usa usam dois labrete'''.split())
B.is_pt = lambda w: False if VOZ.match(w) or w.lower() == 'para' else (w.lower() in PT2 or _pt(w))


def source(name):
    B.SRC = DIR / 'source' / name
    return list(B.joined())


def write(name, rows, cols):
    B.DIR = DIR
    B.write(name, rows, cols)


def parse():
    main, kew = source('aroe_etawujedu.docx'), source('aroe_kewara.docx')
    rituals, rows, norm, check = [], [], [], []
    half, cur = None, None
    seen = set()

    def ritual(title, src_no):
        nonlocal cur
        cur = {'ritual': len(rituals) + 1, 'metade': half, 'numero_fonte': src_no, 'titulo': B.squeeze(title), 'cla': '', 'n': 0,
               'model': [], 'last': None, 'mode': ''}
        rituals.append(cur)

    def add(tipo, src, bororo='', por='', glosa=''):
        cur['n'] += 1
        uid = f"{PREFIX}-{cur['ritual']:02d}-{cur['n']:03d}"
        t = bororo
        if t:
            x = re.sub(rf"(?<={B.LET})[\'’‘](?={B.LET})", '', t)
            if x != t:
                for m in re.finditer(rf"{B.LET}+(?:[\'’‘]{B.LET}+)+", t):
                    norm.append({'id': uid, 'fonte': m.group(0), 'corbo': re.sub(r"[\'’‘]", '', m.group(0)), 'regra': 'apóstrofo'})
            t = B.rewu(x, norm, uid)
        rows.append({'id': uid, 'ritual': cur['ritual'], 'titulo_ritual': cur['titulo'], 'n': cur['n'], 'tipo': tipo, 'source': B.squeeze(src),
                     'bororo': t, 'portuguese': por, 'glosa': glosa})
        return uid

    def line(i, raw):
        t = raw.strip()
        gap = cur['last'] is not None and i - cur['last'] > 1
        cur['last'] = i
        if not cur['cla'] and cur['n'] == 0 and re.fullmatch(r'\([^()]*\)', t):
            cur['cla'] = t.strip('()'); return
        m = B.INTERP.match(t) or re.match(r'^\s*Interp\w*[^:]{0,25}:\s*', t)
        if m:
            bo, pt = B.split_gloss(t[m.end():].strip(' )'))
            if B.pt_share(bo) > .12 and not pt:
                bo, pt = '', bo
            add('interpretacao' if bo else 'nota', t, bo, pt)
            cur['mode'] = 'interp'; return
        bare, parens = B.outer_parens(re.sub(r'^\s*[\(]?\d{1,2}[a-z]?\s*\)\s*', '', raw))
        parens = [p for p in map(B.squeeze, parens)]
        if not B.words(bare) and len(parens) == 1 and len(B.words(parens[0])) >= 4 and B.pt_share(parens[0]) < .15:
            bare, parens = parens[0], []                   # frase em bororo entre parênteses: é texto
        for g in parens:
            if len(B.words(g)) >= 5 and B.pt_share(g) < .1:
                check.append({'id': f"{PREFIX}-{cur['ritual']:02d}-{cur['n'] + 1:03d}", 'motivo': 'frase em bororo na glosa?', 'fonte': B.squeeze(t), 'proposta': g})
        parens = [re.sub(r'^(\d+)\s*[xX]?$', r'repete \1×', g) for g in parens]
        ws = B.words(bare)
        if cur['mode'] == 'interp' and not gap and (B.pt_share(bare) > .3 or t.startswith('=')) and not B.HEAD.match(t):
            if ws:
                rows[-1]['portuguese'] = B.squeeze(rows[-1]['portuguese'] + ' ' + t.strip('= '))
                rows[-1]['source'] += ' ' + B.squeeze(t)
            return
        cur['mode'] = ''
        letters = [c for c in bare if c.isalpha()]
        if letters and all(c.isupper() for c in letters) and (len(ws) <= 7) and not any(c in B.DIT for c in bare) and len(letters) > 1:
            cur['model'] = []
            add('titulo', t, '', B.squeeze(t)); return
        voc = re.match(r'^([^=]{2,60}?)\s*=\s*(.+)$', bare)
        if voc and B.pt_share(voc.group(2)) > 0 and B.pt_share(voc.group(1)) < .5:
            add('nota', t, '', B.squeeze(t)); return
        if not ws or re.fullmatch(r'\s*\d+\s*[a-z]?\s*[.)+]*\s*', bare):
            if parens:
                add('nota', t, '', '; '.join(parens))
            elif any(c in B.DIT for c in bare) and cur['model']:
                pass
            else:
                return
            if parens:
                return
        if ws and B.pt_share(bare) > (.3 if len(ws) >= 3 else .49):
            add('nota', t, '', B.squeeze(t)); return
        if gap and not any(c in B.DIT for c in bare):
            cur['model'] = []
        indent = len(raw) - len(raw.lstrip())
        txt, st = B.expand(re.sub(r'\s+$', '', bare), cur['model'][-4:], indent) if any(c in B.DIT for c in bare) and cur['model'] else (bare, 'ok')
        quoted = re.search(rf'“[^“”]*{B.LET}[^“”]*”', bare)
        if quoted and not re.search(rf'“\s+“|“\s*$|^\s*“', bare):                      # aspas de citação, não de repetição
            txt, st = bare, 'ok'
        elif any(c in B.DIT for c in bare):
            txt = B.squeeze(re.sub(rf'[{B.DIT}]', ' ', txt))
        n = f"{PREFIX}-{cur['ritual']:02d}-{cur['n'] + 1:03d}"
        if indent >= 8 and len(ws) <= 2 and ',' not in bare and cur['model'] and txt == bare and max(map(len, cur['model'])) > len(ws):
            cheio = B.ellipsis(B.squeeze(txt), cur['model'][-4:])
            if cheio:
                check.append({'id': n, 'motivo': 'verso completado pelo script', 'fonte': B.squeeze(t), 'proposta': cheio}); txt = cheio
        if st != 'ok':
            check.append({'id': n, 'motivo': 'aspas: proposta do script' if st == 'proposta' else 'aspas: sem expandir', 'fonte': B.squeeze(t), 'proposta': txt})
        txt = re.sub(r'^\s*\d+\s*[a-z]?\s*[.+]+\s*', '', B.squeeze(txt))
        txt = B.squeeze(re.sub(r'\s+([.,;:!?])', r'\1', txt))
        if not B.words(txt):
            return
        if .12 < B.pt_share(txt):
            check.append({'id': n, 'motivo': 'português no texto', 'fonte': B.squeeze(t), 'proposta': txt})
        add('texto', t, txt, '', '; '.join(parens))
        if len(B.words(txt)) <= 14:
            cur['model'].append(B.Model(x for x in B.TOK.findall(txt) if x not in B.DIT))

    def kewara():
        ritual('AROE KEWARA', '')
        for i, s, _ in kew:
            t = s.strip()
            if re.search(r'KEWARA', t) and cur['n'] == 0 and len(t) < 40:
                continue
            line(i, s)

    for i, s, _ in main:
        t = s.strip()
        if 'RITUAIS DA METADE' in t:
            half = 'Ecerae' if 'ECERAE' in t else 'Tugarege'; cur = None; continue
        m = RITUAL.match(t)
        if half and m and (cur is None or len(t) < 60) and (half, m.group(1)) not in seen and m.group(2).strip().isupper():
            if half == 'Ecerae' and int(m.group(1)) >= 10 and not any(r['titulo'] == 'AROE KEWARA' for r in rituals):
                kewara()
            seen.add((half, m.group(1)))
            ritual(m.group(2) + m.group(3), m.group(1))
            continue
        if cur is None:
            continue
        line(i, s)
    return rituals, rows, norm, check


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true', help='grava as tabelas (sem isto, só simula)')
    a = ap.parse_args()
    rituals, rows, norm, check = parse()
    c = Counter(r['tipo'] for r in rows)
    print(f'{len(rituals)} rituais, {len(rows)} linhas {dict(c)}, {len(norm)} mudanças de grafia, {len(check)} a conferir')
    print('Tokens em bororo:', sum(len(B.words(r['bororo'])) for r in rows))
    for r in rituals:
        x = [y for y in rows if y['ritual'] == r['ritual']]
        r['linhas'] = len(x)
        print(f"  {r['ritual']:2} {r['metade']:9} {r['numero_fonte']:>2} {r['titulo']} · {r['cla']} · {len(x)} linhas, {sum(len(B.words(y['bororo'])) for y in x)} tokens")
    if not a.apply:
        print('Simulação: nada gravado (use --apply).')
        return
    write('aroe_etawujedu_parallel.tsv', rows, ['id', 'ritual', 'titulo_ritual', 'n', 'tipo', 'source', 'bororo', 'portuguese', 'glosa'])
    write('aroe_etawujedu_rituais.tsv', rituals, ['ritual', 'metade', 'numero_fonte', 'titulo', 'cla', 'linhas'])
    write('aroe_etawujedu_normalizacao.tsv', norm, ['id', 'fonte', 'corbo', 'regra'])
    write('aroe_etawujedu_conferir.tsv', check, ['id', 'motivo', 'fonte', 'proposta'])
    print('Gravado em', DIR.relative_to(ROOT))


if __name__ == '__main__':
    main()
