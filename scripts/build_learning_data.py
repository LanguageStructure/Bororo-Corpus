#!/usr/bin/env python3
"""Gera os dados do módulo de aprendizagem do site.

Entradas (somente leitura):
  - CorBo/Corpus_Files/splits/CorBo.gold.conllu   frases com anotação inteiramente manual
  - docs/data/dicionario-bororo-publico.json      dicionário público já publicado no site
  - CorBo_vNext/learning/licoes.json              textos e filtros das lições guiadas

Saídas:
  - docs/data/aprendizagem-frases.json      frases gold compactas (exercícios)
  - docs/data/aprendizagem-vocabulario.json entradas do dicionário para cartões
  - docs/data/aprendizagem-licoes.json      lições com exemplos gold resolvidos
  - docs/data/aprendizagem-degraus.json     degraus de complexidade do percurso

Nada é inferido: as respostas dos exercícios são as anotações gold e as
definições do dicionário. Uso: python3 scripts/build_learning_data.py
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / 'CorBo/Corpus_Files/splits/CorBo.gold.conllu'
DICT = ROOT / 'docs/data/dicionario-bororo-publico.json'
LESSONS = ROOT / 'CorBo_vNext/learning/licoes.json'
STEPS = ROOT / 'CorBo_vNext/learning/degraus.json'
REVIEW = ROOT / 'CorBo_vNext/learning/traducoes_em_revisao.txt'
OUT = ROOT / 'docs/data'

PERSON_ORDER = ['1sg', '2sg', '3sg', '1pl.in', '1pl.ex', '1pl', '2pl', '3pl']


def level(n_words: int) -> int:
    """1 = até 5 palavras; 2 = 6 a 10; 3 = mais de 10 (sem pontuação)."""
    return 1 if n_words <= 5 else 2 if n_words <= 10 else 3


def feats_dict(s: str) -> dict:
    return dict(kv.split('=', 1) for kv in s.split('|') if '=' in kv)


def misc_morph(s: str) -> str:
    m = re.search(r'(?:^|\|)Morph=([^|]+)', s)
    return m.group(1) if m else ''


def person_key(f: dict) -> str | None:
    p, n = f.get('Person'), f.get('Number')
    if p not in ('1', '2', '3') or n not in ('Sing', 'Plur'):
        return None
    if n == 'Sing':
        return p + 'sg'
    if p == '1':
        return {'In': '1pl.in', 'Ex': '1pl.ex'}.get(f.get('Clusivity'), '1pl')
    return p + 'pl'


def read_gold() -> list[dict]:
    sents, cur, meta = [], [], {}
    for line in GOLD.read_text(encoding='utf-8').splitlines() + ['']:
        if not line.strip():
            if cur:
                sents.append({**meta, 'tokens': cur})
            cur, meta = [], {}
        elif line.startswith('#'):
            k, _, v = line[1:].partition('=')
            meta[k.strip()] = v.strip()
        else:
            c = line.split('\t')
            if not c[0].isdigit():
                continue  # multipalavras e nós vazios
            cur.append({'form': c[1], 'lemma': c[2], 'upos': c[3], 'feats': c[5],
                        'head': int(c[6]) if c[6].isdigit() else 0, 'deprel': c[7],
                        'morph': misc_morph(c[9])})
    return sents


def docs_in_review() -> set[str]:
    if not REVIEW.exists():
        return set()
    return {l.strip() for l in REVIEW.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')}


IN_REVIEW = docs_in_review()


def in_review(sent_id: str) -> bool:
    m = re.fullmatch(r'(\d+)-\d+', sent_id)
    return bool(m and m.group(1) in IN_REVIEW)


def compact(s: dict) -> dict:
    pt = s.get('text_por', '')
    pt = '' if pt in ('_', '') else pt
    rev = bool(pt) and in_review(s['sent_id'])
    if rev:
        pt = ''  # tradução possivelmente deslocada: fora das atividades com tradução
    words = [t for t in s['tokens'] if t['upos'] != 'PUNCT']
    return {
        'id': s['sent_id'],
        'bo': s.get('text', ' '.join(t['form'] for t in s['tokens'])),
        'pt': pt,
        'nivel': level(len(words)),
        'degrau': degrau(s['tokens']),
        # forma, lema, UPOS, traços, Morph, núcleo, relação
        **({'rev': 1} if rev else {}),
        't': [[t['form'], t['lemma'], t['upos'], t['feats'], t['morph'], t['head'], t['deprel']]
              for t in s['tokens']],
    }


# Degraus de complexidade (regras de FFG, 09/12/2026). Textos em CorBo_vNext/learning/degraus.json.
DEPENDENT = {'ccomp', 'advcl', 'acl', 'xcomp', 'csubj'}
QUOTATIVE = {'ako', 'mako'}          # verbos de dizer: ccomp deles = discurso citado
CORE = {'nsubj', 'obj', 'iobj'}      # obl não conta como argumento
STEP_ORDER = ['1a', '1b', '2', '3', '4', '5', '6', '7', '8']


def degrau(tokens: list[dict]) -> str:
    base = lambda t: t['deprel'].split(':')[0]
    roots = [i for i, t in enumerate(tokens) if t['deprel'] == 'root']
    root = tokens[roots[0]] if roots else tokens[0]
    rid = (roots[0] + 1) if roots else 1
    dep = [t for t in tokens if base(t) in DEPENDENT]
    coord = [t for t in tokens if base(t) in ('conj', 'parataxis') and t['upos'] in ('VERB', 'AUX')]
    if not dep and not coord:
        if root['upos'] in ('VERB', 'AUX'):
            n = sum(1 for t in tokens if t['head'] == rid and base(t) in CORE)
            return '2' if n == 0 else '3' if n == 1 else '4'
        return '1b' if root['form'].lower().endswith('re') else '1a'
    if len(dep) == 1 and not coord:
        d = dep[0]
        head = tokens[d['head'] - 1] if d['head'] else root
        return '5' if base(d) == 'ccomp' and head['lemma'] in QUOTATIVE else '7'
    if not dep:
        return '6'
    return '8'


def homonym_split(entry: str) -> tuple[str, str]:
    """'aia 1' -> ('aia', '1'); 'ae2' -> ('ae', '2'). O número só identifica homônimos."""
    m = re.fullmatch(r'(.*?\D)\s*(\d+)', entry.strip())
    return (m.group(1).strip(), m.group(2)) if m else (entry.strip(), '')


def build_vocab(entries: list[dict]) -> list[dict]:
    out = []
    for e in entries:
        if not e.get('definition', '').strip() or not e.get('entry', '').strip():
            continue
        head, hom = homonym_split(e['entry'])
        pic = e.get('pic_link', '').strip()
        rec = {'id': e['id'], 'bo': head, 'pt': e['definition'].strip(), 'pos': e.get('pos', '').strip()}
        if hom:
            rec['h'] = hom
        for k, src in (('ipa', 'ipa'), ('ex', 'example_sent'), ('sci', 'scientific_name')):
            if e.get(src, '').strip():
                rec[k] = e[src].strip()
        if pic.startswith('https://upload.wikimedia.org/'):
            rec['img'] = pic
        if e.get('register'):
            rec['reg'] = e['register']
        out.append(rec)
    return out


def matches(t: dict, flt: dict) -> bool:
    f = feats_dict(t['feats'])
    if 'upos' in flt and t['upos'] not in flt['upos']:
        return False
    if 'lemma' in flt and t['lemma'] not in flt['lemma']:
        return False
    if any(k not in f for k in flt.get('feats_tem', [])):
        return False
    if any(kv.split('=')[0] not in f or f[kv.split('=')[0]] != kv.split('=')[1] for kv in flt.get('feats', [])):
        return False
    if 'morph' in flt and not re.search(flt['morph'], t['morph']):
        return False
    return True


def build_lessons(gold: list[dict], dict_entries: list[dict]) -> list[dict]:
    by_id = {e['id']: e for e in dict_entries}
    src = json.loads(LESSONS.read_text(encoding='utf-8'))['licoes']
    out = []
    for les in src:
        groups: dict[str, list] = defaultdict(list)
        for s in gold:
            pt = s.get('text_por', '')
            if pt in ('', '_') or in_review(s['sent_id']):
                continue
            for i, t in enumerate(s['tokens']):
                if not matches(t, les['filtro']):
                    continue
                g = les.get('agrupar')
                key = (person_key(feats_dict(t['feats'])) if g == 'pessoa' else
                       t['lemma'] if g == 'lemma' else t['upos'] if g == 'upos' else '')
                if key is None:
                    continue
                groups[key].append((s, i))
                break  # uma ocorrência destacada por frase
        n = les.get('exemplos_por_grupo', 5)
        order = (PERSON_ORDER if les.get('agrupar') == 'pessoa' else
                 les['filtro'].get('lemma') or sorted(groups, key=lambda k: -len(groups[k])))
        res_groups = []
        for key in order:
            occ = groups.get(key)
            if not occ:
                continue
            # primeiro as ocorrências com Morph, em frases de tamanho próximo de 5 tokens;
            # desempate pelo id para ser reprodutível; sem repetir o mesmo texto
            occ = sorted(occ, key=lambda x: (0 if x[0]['tokens'][x[1]]['morph'] else 1,
                                             abs(len(x[0]['tokens']) - 5), x[0]['sent_id']))
            seen, uniq = set(), []
            for s, i in occ:
                txt = s.get('text', '').strip().lower()
                if txt not in seen:
                    seen.add(txt)
                    uniq.append((s, i))
            occ = uniq
            res_groups.append({'chave': key, 'total': len(occ),
                               'exemplos': [{'id': s['sent_id'], 'alvo': i} for s, i in occ[:n]],
                               'todos': [{'id': s['sent_id'], 'alvo': i} for s, i in occ]})
        cited = [by_id[i] for i in les.get('dicionario', []) if i in by_id]
        want = set(les.get('dicionario_entradas', []))
        cls = les.get('dicionario_classe')
        cited += [e for e in dict_entries if e['entry'] in want and (not cls or e.get('pos') == cls)
                  and e not in cited]
        out.append({
            'id': les['id'], 'titulo': les['titulo'], 'nivel': les.get('nivel', 1),
            'rascunho': bool(les.get('rascunho')), 'texto': les['texto'],
            'dicionario': [{'id': e['id'], 'bo': e['entry'], 'pos': e.get('pos', ''), 'pt': e['definition'],
                            'ex': e.get('example_sent', '')} for e in cited],
            'agrupar': les.get('agrupar'), 'exercicio': les.get('exercicio', 'traducao'),
            'grupos': res_groups,
        })
    return out


def main() -> None:
    gold = read_gold()
    frases = [compact(s) for s in gold]
    d = json.loads(DICT.read_text(encoding='utf-8'))
    vocab = build_vocab(d['entries'])
    lessons = build_lessons(gold, d['entries'])
    by_step = Counter(f['degrau'] for f in frases)
    steps_src = json.loads(STEPS.read_text(encoding='utf-8'))['degraus']
    assert [d['id'] for d in steps_src] == STEP_ORDER, 'degraus.json fora da ordem das regras'
    steps = [{**d, 'frases': by_step[d['id']],
              'com_traducao': sum(1 for f in frases if f['degrau'] == d['id'] and f['pt'])} for d in steps_src]
    used = {x['id'] for les in lessons for g in les['grupos'] for x in g['todos']}
    dump = lambda obj: json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    (OUT / 'aprendizagem-frases.json').write_text(dump({
        'fonte': str(GOLD.relative_to(ROOT)), 'descricao': 'Somente frases gold (anotação manual).',
        'frases': frases}), encoding='utf-8')
    (OUT / 'aprendizagem-vocabulario.json').write_text(dump({
        'fonte': str(DICT.relative_to(ROOT)), 'entradas': vocab}), encoding='utf-8')
    (OUT / 'aprendizagem-licoes.json').write_text(dump({
        'fonte': str(LESSONS.relative_to(ROOT)), 'licoes': lessons}), encoding='utf-8')
    (OUT / 'aprendizagem-degraus.json').write_text(dump({
        'fonte': str(STEPS.relative_to(ROOT)), 'degraus': steps}), encoding='utf-8')
    lv = Counter(f['nivel'] for f in frases)
    print(f'Aprendizagem: {len(frases)} frases gold ({sum(1 for f in frases if f["pt"])} com tradução; '
          f'níveis {dict(sorted(lv.items()))}), {len(vocab)} entradas de vocabulário, '
          f'{len(lessons)} lições com {len(used)} frases de exemplo.')
    print(f'Traduções em revisão (fora das atividades): {sum(1 for f in frases if f.get("rev"))} frases gold '
          f'de {len(IN_REVIEW)} documentos.')
    print('Degraus: ' + ', '.join(f'{k} = {by_step[k]}' for k in STEP_ORDER))


if __name__ == '__main__':
    main()
