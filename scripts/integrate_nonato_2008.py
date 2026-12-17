#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integra ao CorBo.conllu as frases de Nonato (2008) revisadas em parte por FFG (nonato2008_anotado.conllu).

Decisão de FFG (17/12/2026): o arquivo entra já, como **silver**, e a revisão manual continua no CorBo.conllu.

Entradas:
  CorBo_vNext/annotations/nonato-2008/nonato2008_anotado.conllu  arquivo de FFG (saído do editor: só sent_id, text,
                                                                  text_por e as dez colunas; MISC sem Auto=)
  CorBo_vNext/annotations/nonato-2008/nonato2008.conllu          saída de annotate_nonato_2008.py (metadados, Auto=)

Passos (nada do CoNLL-U existente é alterado; as sentenças são acrescentadas ao fim):
  1. Colunas 1–9 = as de FFG. Traços com "|" faltando são separados (Person=1PronType=Prs > Person=1|PronType=Prs)
     e ordenados.
     XPOS vt > vc quando FEATS = Number=Sing|Person=1|Voice=Cau (decisão de FFG, 17/12/2026, só nestas frases;
     itudo, itüdö, itamudo, ekinogido). Mudança por regra: o XPOS desses tokens não leva Auto=.
     ü > u, ö > o, û > u em FORM, LEMMA e # text (decisão de FFG, 17/12/2026); o # text anterior vai para
     # text_source quando ainda não há um.
  2. Metadados de volta, do arquivo automático: # text_source, # source, # source_unit, # mb/gp/ps_nonato, # note.
     # text e # text_por = os de FFG.
  3. Auto= de volta só nos campos (lemma, upos, xpos, feats, head, deprel) que FFG não mudou; o campo mudado conta
     como manual. Nas sentenças retokenizadas por FFG, os tokens se alinham pela forma; token novo = manual.
     LookupForm e AutoLowConf voltam só nos tokens que FFG não mudou.
  4. Morph: a análise manual única do mesmo (forma, lema, UPOS) no CorBo.conllu (regra de integrate_marcos_ochoa.py),
     marcada +morph no Auto=.
  5. Toda sentença leva # auto_annotation (vai para o silver no split_gold_silver.py até a revisão de FFG).

Uso:
  python3 scripts/integrate_nonato_2008.py            # simulação
  python3 scripts/integrate_nonato_2008.py --apply    # acrescenta ao CorBo.conllu e grava o registro
Depois: validate_conllu.py (--summary e linha de base) e split_gold_silver.py.
"""
import argparse, collections, csv, difflib, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
FFG = ROOT / 'CorBo_vNext/annotations/nonato-2008/nonato2008_anotado.conllu'
AUTO = ROOT / 'CorBo_vNext/annotations/nonato-2008/nonato2008.conllu'
LOG = ROOT / 'CorBo/validation/nonato2008_integracao_20261217.tsv'
STATUS = ('anotação automática (UDPipe treinado no CorBo.conllu) com primeiras correções de FFG (17/12/2026); '
          'pendente de revisão manual')
FIELDS = ['lemma', 'upos', 'xpos', 'feats', 'head', 'deprel']
TREMA = str.maketrans({'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'û': 'u'})
KEEP_META = ('text_source', 'source', 'source_unit', 'mb_nonato', 'gp_nonato', 'ps_nonato', 'note')


def load(path):
    out = collections.OrderedDict()
    for b in path.read_text(encoding='utf-8').split('\n\n'):
        if not b.strip():
            continue
        meta = [l for l in b.split('\n') if l.startswith('#')]
        toks = [l.split('\t') for l in b.split('\n') if l and not l.startswith('#')]
        sid = next(l.split('=', 1)[1].strip() for l in meta if re.match(r'#\s*sent_id\s*=', l))
        out[sid] = (meta, toks)
    return out


def meta_get(meta, key):
    return [l for l in meta if re.match(rf'#\s*{key}\s*=', l)]


def fix_feats(feats):
    """Separa traços colados sem "|" (Person=1PronType=Prs) e ordena; só mexe em item com mais de um "="."""
    if feats in ('_', ''):
        return feats, False
    items = []
    for it in feats.split('|'):
        while it.count('=') > 1:
            m = re.match(r'^([A-Z][A-Za-z0-9]*(?:\[[a-z0-9]+\])?=[A-Za-z0-9,]+?)([A-Z][A-Za-z0-9]*(?:\[[a-z0-9]+\])?=.*)$', it)
            if not m:
                break
            items.append(m.group(1)); it = m.group(2)
        items.append(it)
    items = sorted([x for x in items if x], key=lambda x: x.split('=')[0].lower())
    out = '|'.join(items)
    return out, out != feats


def morph_table(path):
    seen = collections.defaultdict(collections.Counter)
    for line in path.open(encoding='utf-8'):
        c = line.rstrip('\n').split('\t')
        if len(c) != 10 or not c[0].isdigit():
            continue
        m = re.search(r'(?:^|\|)Morph=([^|]+)', c[9])
        if not m or re.search(r'(?:^|\|)Auto[^=|]*=[^|]*morph', c[9], re.I):
            continue
        seen[(c[1].casefold(), c[2].casefold(), c[3])][m.group(1)] += 1
    return {k: v.most_common(1)[0][0] for k, v in seen.items() if len(v) == 1}


def misc_get(misc, key):
    m = re.search(rf'(?:^|\|){key}=([^|]+)', misc)
    return m.group(1) if m else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    ffg, auto = load(FFG), load(AUTO)
    existing = set(re.findall(r'^# sent_id = (\S+)', CONLLU.read_text(encoding='utf-8'), re.M))
    dup = [s for s in ffg if s in existing]
    if dup:
        raise SystemExit(f'{len(dup)} sent_id já estão no CorBo.conllu (ex.: {dup[0]}); nada feito.')
    missing = [s for s in ffg if s not in auto]
    if missing:
        raise SystemExit(f'sent_id sem correspondente no arquivo automático: {missing[:5]}')
    morph = morph_table(CONLLU)
    blocks, log, stats = [], [], collections.Counter()
    for sid, (fmeta, ftoks) in ffg.items():
        ameta, atoks = auto[sid]
        # alinhamento por forma (sentenças retokenizadas por FFG)
        sm = difflib.SequenceMatcher(a=[t[1].translate(TREMA) for t in atoks], b=[t[1].translate(TREMA) for t in ftoks], autojunk=False)
        align = {}
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                for k in range(i2 - i1):
                    align[j1 + k] = i1 + k
        if len(atoks) != len(ftoks):
            stats['retokenizadas'] += 1
            log.append({'sent_id': sid, 'token': '', 'form': '', 'mudanca': 'retokenização de FFG',
                        'antes': ' '.join(t[1] for t in atoks), 'depois': ' '.join(t[1] for t in ftoks)})
        lines, n_auto = [], 0
        for j, t in enumerate(ftoks):
            t = t[:10] + ['_'] * (10 - len(t))
            if t[1].translate(TREMA) != t[1] or t[2].translate(TREMA) != t[2]:
                log.append({'sent_id': sid, 'token': t[0], 'form': t[1], 'mudanca': 'ü/ö > u/o (regra de FFG)',
                            'antes': f'{t[1]} {t[2]}', 'depois': f'{t[1].translate(TREMA)} {t[2].translate(TREMA)}'})
                t[1], t[2] = t[1].translate(TREMA), t[2].translate(TREMA); stats['trema'] += 1
            feats, fixed = fix_feats(t[5])
            if fixed:
                log.append({'sent_id': sid, 'token': t[0], 'form': t[1], 'mudanca': 'FEATS: | faltando / ordem',
                            'antes': t[5], 'depois': feats})
                t[5] = feats; stats['feats_corrigidos'] += 1
            rule_xpos = False
            if t[4] == 'vt' and t[5] == 'Number=Sing|Person=1|Voice=Cau':
                log.append({'sent_id': sid, 'token': t[0], 'form': t[1], 'mudanca': 'XPOS vt > vc (regra de FFG)',
                            'antes': 'vt', 'depois': 'vc'})
                t[4] = 'vc'; rule_xpos = True; stats['xpos_vc'] += 1
            a = atoks[align[j]] if j in align else None
            if a is None:
                auto_fields, extra = [], []
                stats['tokens_novos'] += 1
                log.append({'sent_id': sid, 'token': t[0], 'form': t[1], 'mudanca': 'token novo (manual)',
                            'antes': '', 'depois': '\t'.join(t[2:8])})
            else:
                a = a[:2] + [a[2].translate(TREMA)] + a[3:]
                changed = [f for f, x, y in zip(FIELDS, a[2:8], t[2:8]) if x != y and not (f == 'xpos' and rule_xpos)]
                auto_fields = [f for f in FIELDS if f not in changed and not (f == 'xpos' and rule_xpos)]
                extra = []
                if not changed:
                    for key in ('LookupForm', 'AutoLowConf'):
                        v = misc_get(a[9], key)
                        if key == 'LookupForm' and v == t[1]:
                            continue          # forma de consulta já igual ao FORM depois da regra ü/ö
                        if v:
                            extra.append(f'{key}={v}')
                else:
                    stats['tokens_editados'] += 1
                    log.append({'sent_id': sid, 'token': t[0], 'form': t[1], 'mudanca': 'edição de FFG: ' + ','.join(changed),
                                'antes': '\t'.join(a[2:8]), 'depois': '\t'.join(t[2:8])})
            misc = []
            mv = morph.get((t[1].casefold(), t[2].casefold(), t[3]))
            if mv:
                misc.append(f'Morph={mv}'); auto_fields = auto_fields + ['morph']; stats['morph'] += 1
            if auto_fields:
                misc.insert(0, 'Auto=' + '+'.join(auto_fields)); n_auto += 1
            misc += extra
            t[9] = '|'.join(misc) if misc else '_'
            lines.append('\t'.join(t))
            stats['tokens'] += 1
        text = meta_get(fmeta, 'text')
        extra_meta = []
        if text and text[0].translate(TREMA) != text[0]:
            if not meta_get(ameta, 'text_source'):
                extra_meta.append('# text_source = ' + text[0].split('=', 1)[1].strip())
            text = [text[0].translate(TREMA)]
        meta = [f'# sent_id = {sid}'] + text + meta_get(fmeta, 'text_por')
        for k in KEEP_META:
            meta += meta_get(ameta, k)
            if k == 'text_source':
                meta += extra_meta
        meta += [f'# auto_annotation = {STATUS}', '# auto_fields = ' + ','.join(FIELDS),
                 f'# auto_tokens = {n_auto}/{len(ftoks)}']
        blocks.append('\n'.join(meta + lines))
        stats['sentencas'] += 1
    print(f"{stats['sentencas']} sentenças, {stats['tokens']} tokens; editados por FFG: {stats['tokens_editados']} "
          f"tokens, {stats['retokenizadas']} sentenças retokenizadas ({stats['tokens_novos']} tokens novos); "
          f"ü/ö > u/o: {stats['trema']} tokens; FEATS corrigidos: {stats['feats_corrigidos']}; XPOS vt > vc: {stats['xpos_vc']}; Morph: {stats['morph']}.")
    if not args.apply:
        print('Simulação: nada gravado. Use --apply.')
        return
    text = CONLLU.read_text(encoding='utf-8').rstrip('\n') + '\n\n' + '\n\n'.join(blocks) + '\n\n'
    CONLLU.write_text(text, encoding='utf-8')
    with LOG.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['sent_id', 'token', 'form', 'mudanca', 'antes', 'depois'], delimiter='\t',
                           lineterminator='\n')
        w.writeheader(); w.writerows(log)
    print(f'Acrescentadas ao {CONLLU.relative_to(ROOT)}; registro em {LOG.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
