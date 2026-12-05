#!/usr/bin/env python3
"""Enciclopédia Bororo, vol. III, parte I (Cantos): importa o corpus paralelo para o CorBo.

Fonte: CorBo_vNext/texts/enciclopedia-bororo-iii/source/cantos_bororo.html (corpus paralelo
Bororo–Português preparado por FFG a partir da Enciclopédia; uma linha por verso, com estrofe e
verso da edição). O script não altera a fonte: gera as tabelas da coleção.

Saídas (em CorBo_vNext/texts/enciclopedia-bororo-iii/):
  enciclopedia_iii_parallel.tsv      um verso por linha: `source` (como na fonte), `bororo`
                                     (ortografia do CorBo), `repeticao`, `portuguese`
  enciclopedia_iii_cantos.tsv        um canto por linha: título, cobertura, páginas, metadados e notas
  enciclopedia_iii_normalizacao.tsv  cada mudança feita no texto bororo, com a regra aplicada
  enciclopedia_iii_cantoNN_paralelo.txt  texto paralelo simples, verso bororo / verso português

Regras aplicadas ao texto bororo (FFG, 05/12/2026):
  apostrofo   o apóstrofo entre letras sai: j'akomema → jakomema, t'abo → tabo, c'edo → cedo
              (as formas resultantes são as do CorBo: tabo, jeture, jore…). Nos metadados, só
              sai o apóstrofo de formas bororo; d'água fica.
  repeticao   "(bis)", "[bis]" e "(seis vezes)" são indicações da edição, não texto bororo: saem
              da coluna `bororo` e vão para `repeticao` (ficam em `source`).

Uso:  python scripts/build_enciclopedia_iii.py           # simula e mostra o resumo
      python scripts/build_enciclopedia_iii.py --apply   # grava as tabelas
"""
from __future__ import annotations

import argparse
import csv
import html
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / 'CorBo_vNext/texts/enciclopedia-bororo-iii'
SRC = DIR / 'source/cantos_bororo.html'
PREFIX = 'BOR-CORBO-ENC3'
SOURCE_CITATION = ('Albisetti, César; Venturelli, Ângelo Jayme. Enciclopédia Bororo, vol. III, parte I. '
                   'Campo Grande: Museu Regional Dom Bosco, 1976')

LETTER = r'[^\W\d_]'
APOS = re.compile(rf'(?<={LETTER})[\'’](?={LETTER})')
# Nos metadados (português com formas bororo citadas): d'água fica.
APOS_META = re.compile(rf'(?<![^\W\d_])([dD])[\'’](?={LETTER})|(?<={LETTER})[\'’](?={LETTER})')
REPEAT = re.compile(r'\s*[\(\[](bis|seis vezes)[\)\]]')
ROW = re.compile(r'<tr(?: id="([^"]+)")?><td>(.*?)</td><td( colspan="2")?>(.*?)</td>(?:<td>(.*?)</td>)?</tr>', re.S)
TAG = re.compile(r'<[^>]+>')


def text(s: str) -> str:
    """HTML → texto simples; quebras de linha do OCR viram espaço (hífen suave + <br> some)."""
    s = re.sub(r'­\s*<br\s*/?>', '', s)
    s = re.sub(r'<br\s*/?>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(TAG.sub('', s))).strip()


def normalize_bororo(src: str):
    """Devolve (bororo, repeticao, mudanças [(impresso, corbo, regra)])."""
    changes, reps = [], []
    t = src
    for m in REPEAT.finditer(t):
        reps.append(m.group(1))
        changes.append((m.group(0).strip(), '', 'repeticao'))
    t = REPEAT.sub('', t)
    for m in re.finditer(rf"{LETTER}*[\'’]{LETTER}+", t):
        changes.append((m.group(0), APOS.sub('', m.group(0)), 'apostrofo'))
    t = APOS.sub('', t)
    return re.sub(r'\s+', ' ', t).strip(), '; '.join(reps), changes


def stated_verses(cov: str):
    m = re.search(r'(\d+) versos', cov) or re.search(r'versos 1[–-](\d+)', cov)
    return int(m.group(1)) if m else None


def pages(cov: str) -> str:
    m = re.search(r'p(?:p\.|áginas(?: impressas)?)\s*(\d+[–-]\d+)', cov)
    return m.group(1).replace('-', '–') if m else ''


def parse():
    s = SRC.read_text(encoding='utf-8')
    blocks = re.split(r'<h2>', s)[1:]
    cantos, units, log = [], [], []
    for b in blocks:
        title = text(b.split('</h2>', 1)[0])
        title = re.sub(r'^EB3-\d+\s*[—-]\s*', '', title)
        head = b.split('<table', 1)[0]
        ps = re.findall(r'</h2><p>(.*?)</p>', '<h2>' + b) or ['']
        sub = text(ps[0])
        cov = text((re.search(r'<small>(.*?)</small>', head) or [None, ''])[1])
        det = re.search(r'<details[^>]*><summary>(.*?)</summary>(.*?)</details>', head, re.S)
        meta_label = text(det.group(1)) if det else ''
        meta = [APOS_META.sub(lambda m: m.group(0) if m.group(1) else '', text(p))
                for p in re.findall(r'<p>(.*?)</p>', det.group(2), re.S)] if det else []
        if not det and sub:                      # canto sem bloco de metadados (Kare Eparu 3.º): a descrição vai para os metadados
            meta, sub = [sub], ''
        rows = ROW.findall(b)
        first = next(r[0] for r in rows if r[0])
        n = int(first.split('-')[1])
        repeats = []
        prev = None
        for rid, verso, colspan, bor, por in rows:
            vtxt = text(verso)
            if not rid:                           # linha editorial sem verso (ex.: estrofe II = I)
                repeats.append({'after': prev, 'stanza': vtxt, 'text': text(bor)})
                continue
            stanza, num = [x.strip() for x in vtxt.split('·')]
            src = text(bor)
            bororo, rep, ch = normalize_bororo(src)
            uid = f"{PREFIX}-{n:02d}-{int(rid.split('-')[2]):03d}"
            units.append({'id': uid, 'source_id': rid, 'canto': n, 'titulo': title, 'estrofe': stanza,
                          'verso': int(num), 'source': src, 'bororo': bororo, 'repeticao': rep,
                          'portuguese': text(por), 'editorial_note': ''})
            log += [{'id': uid, 'impresso': a, 'corbo': c, 'regra': r} for a, c, r in ch]
            prev = uid
        for r in repeats:
            u = next(x for x in units if x['id'] == r['after'])
            u['editorial_note'] = f"Segue-se a estrofe {r['stanza']}: {r['text'][:1].lower()}{r['text'][1:]}"
        nv = sum(u['canto'] == n for u in units)
        sv = stated_verses(cov)
        cantos.append({'canto': n, 'titulo': title, 'subtitulo': sub, 'cobertura_fonte': cov,
                       'paginas': pages(cov), 'versos': nv, 'estrofes': len({u['estrofe'] for u in units if u['canto'] == n}),
                       'confere': '' if sv in (None, nv) else f'a fonte indica {sv} versos; há {nv}',
                       'metadados_rotulo': meta_label, 'metadados': ' ¶ '.join(meta)})
    return cantos, units, log


def write(path: Path, rows, cols):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true', help='grava as tabelas (sem isto, só simula)')
    a = ap.parse_args()
    cantos, units, log = parse()
    ids = [u['id'] for u in units]
    if len(ids) != len(set(ids)):
        raise SystemExit('IDs duplicados')
    if any(not u['bororo'] for u in units):
        raise SystemExit('Verso bororo vazio')
    left = [u['id'] for u in units if re.search(r"['’]", u['bororo'])]
    if left:
        raise SystemExit('Apóstrofo restante: ' + ', '.join(left))
    print(f'{len(cantos)} cantos, {len(units)} versos')
    for c in cantos:
        print(f"  {c['canto']}. {c['titulo']}: {c['versos']} versos, {c['estrofes']} estrofes"
              f"{' · pp. ' + c['paginas'] if c['paginas'] else ''}{' · ' + c['confere'] if c['confere'] else ''}")
    rc = Counter(x['regra'] for x in log)
    print('Mudanças no bororo: ' + ', '.join(f'{k} {v}' for k, v in sorted(rc.items())))
    print(f"Versos alterados: {len({x['id'] for x in log})}")
    if not a.apply:
        print('Simulação: nada gravado (use --apply).')
        return
    write(DIR / 'enciclopedia_iii_parallel.tsv', units,
          ['id', 'source_id', 'canto', 'titulo', 'estrofe', 'verso', 'source', 'bororo', 'repeticao', 'portuguese', 'editorial_note'])
    write(DIR / 'enciclopedia_iii_cantos.tsv', cantos,
          ['canto', 'titulo', 'subtitulo', 'cobertura_fonte', 'paginas', 'versos', 'estrofes', 'confere', 'metadados_rotulo', 'metadados'])
    write(DIR / 'enciclopedia_iii_normalizacao.tsv', log, ['id', 'impresso', 'corbo', 'regra'])
    for c in cantos:
        us = [u for u in units if u['canto'] == c['canto']]
        lines = [f"# {c['titulo']}" + (f" — {c['subtitulo']}" if c['subtitulo'] else ''), '']
        for u in us:
            lines += [f"{u['estrofe']} · {u['verso']}  {u['bororo']}" + (f" ({u['repeticao']})" if u['repeticao'] else ''),
                      f"{' ' * (len(u['estrofe']) + len(str(u['verso'])) + 5)}{u['portuguese']}", '']
            if u['editorial_note']:
                lines += [f"[{u['editorial_note']}]", '']
        (DIR / f"enciclopedia_iii_canto{c['canto']:02d}_paralelo.txt").write_text('\n'.join(lines), encoding='utf-8')
    print('Gravado em', DIR.relative_to(ROOT))


if __name__ == '__main__':
    main()
