#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nonato (2008), apêndices 2 e 3: do texto Toolbox extraído do PDF às tabelas da coleção.

Fonte: NONATO, Rafael Bezerra. *Ainore Boe egore: um estudo descritivo da língua bororo e consequências
para a teoria de caso e concordância*. Dissertação (Mestrado), IEL-UNICAMP, Campinas, 27/01/2008.
Orientadora: Maria Filomena Spatti Sandalo. Financiamento: FAPESP.
  Apêndice 2 – Frases Elicitadas (sessões de 2004 a 2007 com Dário, Bruno Tawie, Estevão, Dolor Meri)
  Apêndice 3 – Narrativas Analisadas (Dário Brame: História da Pescaria; Zé Upe: Agricultura, Anta, Pesquisadores)

Entrada:  CorBo_vNext/texts/nonato-2008/fonte/nonato2008_apendices_2_3.txt (texto do PDF, sem edição)
Saída (na pasta da coleção):
  nonato2008_registros.tsv        todos os itens dos dois apêndices (texto da fonte, texto normalizado,
                                  linhas \\mb \\gp \\ps de Nonato, tradução, notas, julgamento, situação)
  nonato2008_parallel.tsv         Apêndice 3: uma linha por frase (source, bororo, portuguese) -> corpus paralelo
  nonato2008_interlinear.tsv      Apêndice 3: linhas \\mb/\\gp/\\ps de cada frase (Nonato), na ordem da fonte
  nonato2008_textoNN_paralelo.txt Apêndice 3: linha bororo / linha portuguesa, um arquivo por narrativa
  nonato2008_normalizacao.tsv     cada mudança feita do texto da fonte para o texto normalizado

Normalização (só mecânica; a forma da fonte fica sempre na coluna `source`):
  * "_" de Nonato (índice zero de 3ª pessoa: _bito, iwai_ka) sai: bito, iwaika;
  * hífens e espaços em volta de hífen saem (i- re > ire; u-wai > uwai; it-agedu > itagedu);
  * Apêndice 2: itens com julgamento (*, ?, ??) no início ficam fora do texto e vão marcados como `agramatical`/`marginal`;
    palavras marcadas com * no meio de uma lista (juko, jukoe, *jukodoge) saem do texto e vão para `excluido`;
  * Apêndice 3: o * marca palavra não analisada por Nonato (glosa ***) e só o asterisco sai (*taratowo > taratowo);
  * parênteses de material opcional ficam como na fonte.
  * ü > u, ö > o (e û > u) nas sessões de 2007 (decisão de FFG, 17/12/2026).
Nada mais é mudado: a ortografia de Nonato (iorudure, ioguduba, aino, bagai) fica como está.

Uso: python scripts/build_nonato_2008.py [--check]
"""
from __future__ import annotations
import csv, re, sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COL = ROOT / 'CorBo_vNext/texts/nonato-2008'
SRC = COL / 'fonte/nonato2008_apendices_2_3.txt'
PREFIX = 'BOR-CORBO-NON08'
COLLECTION = 'Nonato 2008'
SOURCE_REF = ('Nonato, Rafael Bezerra. Ainore Boe egore: um estudo descritivo da língua bororo e consequências '
              'para a teoria de caso e concordância. Dissertação de mestrado, IEL-UNICAMP, 2008')

# Narrativas do Apêndice 3: \id da fonte -> (número, título, código curto)
TEXTS = OrderedDict([
    ('História da Pescaria', (1, 'História da Pescaria', 'PESC')),
    ('Historia da Agricultura', (2, 'História da Agricultura', 'AGRI')),
    ('Historia da Anta', (3, 'História da Anta', 'ANTA')),
    ('Historia dos Pesquisadores', (4, 'História dos Pesquisadores', 'PESQ')),
])

FIELD = re.compile(r'^\\([a-z_]+)\s?(.*)$')
REF_LIKE = re.compile(r'^~?\d{2}-\d{2}-\d{2}[a-z]?\.\d+(?:\.\d+)?$')
SKIP = re.compile(r'^(?:\d{1,3}|Apêndice [23] – .*|View publication stats)$')
TIERS = ('mb', 'gp', 'ps', 'ph')


def read_lines(path: Path):
    """Linhas com marcador Toolbox; linhas sem marcador continuam o campo anterior (quebras do PDF)."""
    out = []
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.rstrip()
        s = line.strip()
        if not s or SKIP.match(s) or s.startswith('\\_'):
            continue
        m = FIELD.match(s)
        if m:
            out.append([m.group(1), m.group(2).strip()])
        elif out:
            out[-1][1] = (out[-1][1] + ' ' + s).strip()
    return out


def judgement(tx: str) -> str:
    t = tx.strip()
    if t.startswith('??'):
        return 'marginal (??)'
    if t.startswith('?'):
        return 'marginal (?)'
    if t.startswith('*'):
        return 'agramatical (*)'
    return ''


def parse(lines):
    """Sessões > refs > itens. Um item = um ou mais \\tx (com \\mb \\gp \\ps) até o \\tp."""
    sessions, sess, ref = [], None, None
    for tag, val in lines:
        if tag == 'tp' and REF_LIKE.match(val):          # "\tp 20-08-05m.114" = \ref mal marcado na fonte
            tag = 'ref'
        if tag == 'id':
            sess = {'id': val, 'cs': '', 'dt': '', 'refs': [], 'notes': []}
            sessions.append(sess); ref = None
        elif tag in ('cs', 'dt') and sess and not sess[tag]:
            sess[tag] = val
        elif tag == 'ref':
            ref = {'ref': val, 'items': [], 'notes': []}
            sess['refs'].append(ref)
        elif tag == 'tx':
            if ref is None:                                # sessões de 2007 sem \ref
                ref = {'ref': '', 'items': [], 'notes': []}
                sess['refs'].append(ref)
            items = ref['items']
            cur = items[-1] if items else None
            jud_ok = sess['id'] not in TEXTS                  # no Apêndice 3, * = palavra não analisada
            new = (cur is None or cur['tp'] or (jud_ok and (judgement(val) or judgement(cur['tx'][0])))
                   or (cur['mb'] and not ref['ref']))      # 2007: cada \tx com análise própria é um item
            if new:
                items.append({'tx': [val], 'mb': [], 'gp': [], 'ps': [], 'ph': [], 'tp': [], 'nt': []})
            else:
                cur['tx'].append(val)
        elif tag in TIERS:
            if ref and ref['items']:
                ref['items'][-1][tag].append(val)
        elif tag == 'tp':
            if ref and ref['items']:
                it = ref['items'][-1]
                it['tp'].append(val)
                if not ref['ref']:
                    ref = None                             # 2007: o \tp fecha o item
        elif tag == 'nt':
            if ref and ref['items']:
                ref['items'][-1]['nt'].append(val)
            elif ref:
                ref['notes'].append(val)
            elif sess:
                sess['notes'].append(val)
    return sessions


TREMA = str.maketrans({'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'û': 'u'})
STAR_WORD = re.compile(r'\(\*[^)]*\)|\*\s?\S+')


def normalize(text: str, appendix: int = 2):
    """Texto normalizado + lista de mudanças + palavras com * retiradas.
    No Apêndice 3 o * marca palavra não analisada por Nonato (glosa ***: *taratowo 'trator', *toce): só sai o *."""
    changes, excluded = [], []
    t = text.strip()
    if appendix == 3:
        t2 = t.replace('*', '')
        if t2 != t:
            changes.append(('asterisco (palavra não analisada)', t, t2)); t = t2
    # palavras marcadas com * no meio do item (o item em si não começa com *)
    def drop(m):
        excluded.append(m.group(0)); return ''
    t2 = STAR_WORD.sub(drop, t)
    if t2 != t:
        t2 = re.sub(r'\s*,\s*(?=,|$)', '', t2)          # vírgula que sobrou
        t2 = re.sub(r'\s{2,}', ' ', t2).strip(' ,')
        changes.append(('asterisco', t, t2)); t = t2
    t2 = t.replace('_', '')
    if t2 != t:
        changes.append(('underscore', t, t2)); t = t2
    t2 = t.translate(TREMA)
    if t2 != t:
        changes.append(('trema (ü > u, ö > o; FFG, 17/12/2026)', t, t2)); t = t2
    t2 = re.sub(r'(\w)\s*-\s*(\w)', r'\1\2', t)
    if t2 != t:
        changes.append(('hifen', t, t2)); t = t2
    return t, changes, excluded


def session_code(sid_: str) -> str:
    """'2007.12.04 (manhã) - Dario e Rafael' -> '04-12-07m', no padrão dos \\ref de Nonato (sessões sem \\ref)."""
    m = re.match(r'(\d{4})\.(\d{2})\.(\d{2})\s*(?:\((manhã|tarde)\))?', sid_)
    if not m:
        return re.sub(r'\W+', '', sid_)[:12]
    return f'{m.group(3)}-{m.group(2)}-{m.group(1)[2:]}' + {'manhã': 'm', 'tarde': 't'}.get(m.group(4) or '', '')


def sid(s: str) -> str:
    return re.sub(r'[^A-Za-z0-9.\-]', '', s.replace('~', 'x'))


def build(sessions):
    rows, used = [], Counter()
    appendix = 2
    for si, sess in enumerate(sessions, 1):
        if sess['id'] in TEXTS:
            appendix = 3
        for ri, ref in enumerate(sess['refs'], 1):
            items = ref['items']
            # mesma frase repetida com outra análise e sem tradução (ex. 02-09-04.57): fica como nota do item anterior
            keep = []
            for it in items:
                if keep and not it['tp'] and ' '.join(it['tx']) == ' '.join(keep[-1]['tx']):
                    keep[-1]['nt'].append('segunda análise na fonte: ' + ' / '.join(it['mb']))
                    continue
                keep.append(it)
            for ii, it in enumerate(keep):
                src = ' '.join(it['tx']).strip()
                jud = judgement(src) if appendix == 2 else ''
                base = ref['ref'] or f'{session_code(sess["id"])}.s{ri}'
                suffix = 'abcdefghij'[ii] if len(keep) > 1 else ''
                key = sid(base) + suffix
                used[key] += 1
                if used[key] > 1:
                    key = f'{key}-{used[key]}'
                text, changes, excl = ('', [], []) if jud else normalize(src, appendix)
                tnum = TEXTS.get(sess['id'], (0, '', ''))
                rows.append({
                    'id': f'nonato2008-a{appendix}-' + (f'{tnum[2].lower()}-' if appendix == 3 else '') + key,
                    'apendice': appendix,
                    'sessao': sess['id'],
                    'sessao_n': si,
                    'falante': sess['cs'],
                    'data_registro': sess['dt'],
                    'ref': ref['ref'],
                    'texto_n': tnum[0] or '',
                    'source': src,
                    'texto': text,
                    'mb': ' | '.join(it['mb']),
                    'gp': ' | '.join(it['gp']),
                    'ps': ' | '.join(it['ps']),
                    'ph': ' | '.join(it['ph']),
                    'tp': ' / '.join(it['tp']),
                    'nt': ' / '.join(ref['notes'] + it['nt']) if ii == 0 else ' / '.join(it['nt']),
                    'julgamento': jud,
                    'excluido': ' '.join(excl),
                    'situacao': ('fora (julgamento)' if jud else ('sem texto' if not text.strip(' .,?!') else 'ok')),
                    '_changes': changes,
                    '_tx': it['tx'], '_mb': it['mb'], '_gp': it['gp'], '_ps': it['ps'],
                })
    return rows


def write_tsv(path, rows, fields):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n', extrasaction='ignore')
        w.writeheader(); w.writerows(rows)


def main():
    check = '--check' in sys.argv
    sessions = parse(read_lines(SRC))
    rows = build(sessions)
    a2 = [r for r in rows if r['apendice'] == 2]
    a3 = [r for r in rows if r['apendice'] == 3]
    c = Counter((r['apendice'], r['situacao']) for r in rows)
    print(f'{len(sessions)} sessões/textos; {len(rows)} itens (apêndice 2: {len(a2)}; apêndice 3: {len(a3)})')
    for k, n in sorted(c.items()):
        print(f'  apêndice {k[0]} · {k[1]}: {n}')
    ids = [r['id'] for r in rows]
    dup = [x for x, n in Counter(ids).items() if n > 1]
    if dup:
        raise SystemExit('IDs duplicados: ' + ', '.join(dup[:20]))
    if check:
        return
    fields = ['id', 'apendice', 'sessao', 'falante', 'data_registro', 'ref', 'texto_n', 'source', 'texto', 'tp',
              'mb', 'gp', 'ps', 'ph', 'nt', 'julgamento', 'excluido', 'situacao']
    write_tsv(COL / 'nonato2008_registros.tsv', rows, fields)

    # corpus paralelo: Apêndice 3
    par, inter = [], []
    counters = Counter()
    for r in a3:
        n, title, code = TEXTS[r['sessao']]
        counters[n] += 1
        uid = f'{PREFIX}-{n:02d}-{counters[n]:03d}'
        r['unit_id'] = uid
        par.append({'id': uid, 'texto': n, 'titulo': title, 'narrador': r['falante'], 'numero': counters[n],
                    'ref': r['ref'], 'source': r['source'], 'bororo': r['texto'], 'portuguese': r['tp'],
                    'conllu_sent_id': r['id'], 'editorial_note': r['nt']})
        for li, tx in enumerate(r['_tx']):
            inter.append({'unit_id': uid, 'linha': li + 1, 'tx': tx,
                          'mb': r['_mb'][li] if li < len(r['_mb']) else '',
                          'gp': r['_gp'][li] if li < len(r['_gp']) else '',
                          'ps': r['_ps'][li] if li < len(r['_ps']) else ''})
    write_tsv(COL / 'nonato2008_parallel.tsv', par,
              ['id', 'texto', 'titulo', 'narrador', 'numero', 'ref', 'source', 'bororo', 'portuguese',
               'conllu_sent_id', 'editorial_note'])
    write_tsv(COL / 'nonato2008_interlinear.tsv', inter, ['unit_id', 'linha', 'tx', 'mb', 'gp', 'ps'])
    for n, title, code in TEXTS.values():
        us = [p for p in par if p['texto'] == n]
        body = [f'# {title}', f'# Narrador: {us[0]["narrador"]}', f'# Fonte: {SOURCE_REF}, Apêndice 3', '']
        for p in us:
            body += [p['bororo'], p['portuguese'], '']
        (COL / f'nonato2008_texto{n:02d}_paralelo.txt').write_text('\n'.join(body), encoding='utf-8')

    norm = [{'id': r['id'], 'regra': k, 'antes': a, 'depois': b} for r in rows for k, a, b in r['_changes']]
    write_tsv(COL / 'nonato2008_normalizacao.tsv', norm, ['id', 'regra', 'antes', 'depois'])
    print(f'Gravados: registros ({len(rows)}), paralelo ({len(par)}), interlinear ({len(inter)} linhas), '
          f'normalização ({len(norm)} mudanças), {len(TEXTS)} textos paralelos.')


if __name__ == '__main__':
    main()
