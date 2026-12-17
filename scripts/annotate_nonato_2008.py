#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nonato (2008): CoNLL-U silver das frases elicitadas (Apêndice 2) e das narrativas (Apêndice 3).

Entrada:  CorBo_vNext/texts/nonato-2008/nonato2008_registros.tsv  (scripts/build_nonato_2008.py)
          modelo UDPipe 1 treinado no CorBo.conllu                 (scripts/train_udpipe_corbo.py)
Saída:    CorBo_vNext/annotations/nonato-2008/nonato2008.conllu
          CorBo/validation/nonato2008_annotation_log.tsv           (de onde veio cada campo, por token)
          CorBo/validation/nonato2008_grafia_propostas.tsv         (diferenças de grafia Nonato × CorBo, para FFG)
          CorBo/validation/nonato2008_fora.tsv                     (itens com julgamento * ? ?? e o motivo)

Regras:
  * Entram só os itens com situação `ok` (sem julgamento de agramaticalidade). FORM = texto normalizado do
    build_nonato_2008.py (grafia de Nonato; nada de oino/bogai/X ji imposto sem decisão de FFG).
  * Tokenização: pontuação nas bordas da palavra vira token (como no CorBo.conllu); nada mais se divide.
  * LEMMA, UPOS, XPOS, FEATS, HEAD, DEPREL: UDPipe treinado no CorBo.conllu. Para etiquetar, a forma passa por
    uma camada de consulta (ü > u, ö > o, aino > oino, bagai > bogai), que não muda o FORM.
  * Depois, a forma que tem no gold uma só análise (lema, UPOS, XPOS, FEATS), atestada ao menos 2 vezes,
    recebe essa análise (a árvore continua a do UDPipe).
  * Morph: o (forma, lema, UPOS) que tem no CoNLL-U uma análise Morph única e manual recebe essa análise
    (mesma regra de integrate_marcos_ochoa.py).
  * Tudo é automático: cada token leva Auto=lemma+upos+xpos+feats+head+deprel (e +morph quando houver Morph),
    cada sentença leva # auto_annotation, então tudo vai para o silver no split_gold_silver.py.
  * As linhas \\mb \\gp \\ps de Nonato ficam como comentários (# mb_nonato, # gp_nonato, # ps_nonato).

Uso:
  python3 scripts/annotate_nonato_2008.py --model caminho/corbo.udpipe            # simulação: só o resumo
  python3 scripts/annotate_nonato_2008.py --model caminho/corbo.udpipe --apply    # grava os arquivos
Este script não toca no CorBo.conllu. Para integrar, ver a seção final do README da coleção.
"""
from __future__ import annotations
import argparse, collections, csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'CorBo_vNext/texts/nonato-2008/nonato2008_registros.tsv'
PAR = ROOT / 'CorBo_vNext/texts/nonato-2008/nonato2008_parallel.tsv'
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
GOLD = ROOT / 'CorBo/Corpus_Files/splits/CorBo.gold.conllu'
OUTDIR = ROOT / 'CorBo_vNext/annotations/nonato-2008'
OUT = OUTDIR / 'nonato2008.conllu'
VAL = ROOT / 'CorBo/validation'
STATUS = 'anotação automática (UDPipe treinado no CorBo.conllu); pendente de revisão manual'
FIELDS_ALL = 'lemma,upos,xpos,feats,head,deprel'

PUNCT = '.,?!;:"()[]'
LOOKUP = {'aino': 'oino', 'bagai': 'bogai'}


def tokenize(text: str):
    out = []
    for w in text.split():
        pre, post = [], []
        while w and w[0] in PUNCT + "'":
            pre.append(w[0]); w = w[1:]
        while w and w[-1] in PUNCT + "'":
            post.insert(0, w[-1]); w = w[:-1]
        out += pre + ([w] if w else []) + post
    # reticências e pontuação repetida ficam juntas como no texto
    merged = []
    for t in out:
        if merged and t == '.' and set(merged[-1]) == {'.'}:
            merged[-1] += t
        else:
            merged.append(t)
    return merged


def lookup_form(f: str) -> str:
    g = f.replace('ü', 'u').replace('Ü', 'U').replace('ö', 'o').replace('Ö', 'O').replace('û', 'u')
    low = g.lower()
    if low in LOOKUP:
        r = LOOKUP[low]
        g = r[0].upper() + r[1:] if g[:1].isupper() else r
    return g


def gold_table(path):
    seen = collections.defaultdict(collections.Counter)
    for line in path.open(encoding='utf-8'):
        c = line.rstrip('\n').split('\t')
        if len(c) == 10 and c[0].isdigit() and c[3] != 'PUNCT':
            seen[c[1].casefold()][(c[2], c[3], c[4], c[5])] += 1
    return {f: next(iter(v)) for f, v in seen.items() if len(v) == 1 and sum(v.values()) >= 2}


def morph_table(path):
    """(forma, lema, UPOS) -> análise Morph única e manual no CoNLL-U (como em integrate_marcos_ochoa.py)."""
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


def corpus_forms(path):
    c = collections.Counter()
    for line in path.open(encoding='utf-8'):
        x = line.split('\t')
        if len(x) == 10 and x[0].isdigit():
            c[x[1].casefold()] += 1
    return c


def tsv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_tsv(path, rows, fields):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n', extrasaction='ignore')
        w.writeheader(); w.writerows(rows)


def clean(s: str) -> str:
    return re.sub(r'\s+', ' ', s or '').strip()


def parse_udpipe(model, sents):
    from ufal.udpipe import Pipeline, ProcessingError
    pipe = Pipeline(model, 'horizontal', Pipeline.DEFAULT, Pipeline.DEFAULT, 'conllu')
    err = ProcessingError()
    text = '\n'.join(' '.join(lookup_form(t) for t in toks) for toks in sents) + '\n'
    out = pipe.process(text, err)
    if err.occurred():
        raise SystemExit('UDPipe: ' + err.message)
    blocks = [b for b in out.split('\n\n') if b.strip()]
    res = []
    for b in blocks:
        res.append([l.split('\t') for l in b.split('\n') if l and not l.startswith('#')])
    if len(res) != len(sents):
        raise SystemExit(f'UDPipe devolveu {len(res)} sentenças para {len(sents)}')
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    from ufal.udpipe import Model
    model = Model.load(args.model)
    if not model:
        raise SystemExit(f'Modelo não carregado: {args.model}')

    rows = tsv(REG)
    unit_of = {r['conllu_sent_id']: r['id'] for r in tsv(PAR)}
    ok = [r for r in rows if r['situacao'] == 'ok']
    fora = [r for r in rows if r['situacao'] != 'ok']
    toks = [tokenize(r['texto']) for r in ok]
    parsed = parse_udpipe(model, toks)
    gold = gold_table(GOLD)
    morph = morph_table(CONLLU)
    forms = corpus_forms(CONLLU)

    out_lines, log = [], []
    stats = collections.Counter()
    for r, tk, ud in zip(ok, toks, parsed):
        meta = [f'# sent_id = {r["id"]}', f'# text = {clean(r["texto"])}', f'# text_por = {clean(r["tp"])}']
        if clean(r['source']) != clean(r['texto']):
            meta.append(f'# text_source = {clean(r["source"])}')
        where = f'Apêndice {r["apendice"]}, {clean(r["sessao"])}' + (f', ref. {r["ref"]}' if r['ref'] else '')
        meta.append(f'# source = Nonato (2008), {where}; falante: {clean(r["falante"])}')
        if r['id'] in unit_of:
            meta.append(f'# source_unit = {unit_of[r["id"]]}')
        for k in ('mb', 'gp', 'ps'):
            if clean(r[k]):
                meta.append(f'# {k}_nonato = {clean(r[k])}')
        if clean(r['nt']):
            meta.append(f'# note = Nonato: {clean(r["nt"])}')
        if clean(r['excluido']):
            meta.append(f'# note = formas com * retiradas do texto: {clean(r["excluido"])}')
        meta += [f'# auto_annotation = {STATUS}', f'# auto_fields = {FIELDS_ALL}', f'# auto_tokens = {len(tk)}/{len(tk)}']
        toklines = []
        for i, (form, u) in enumerate(zip(tk, ud), 1):
            lemma, upos, xpos, feats, head, deprel = u[2], u[3], u[4], u[5], u[6], u[7]
            src_tag = 'udpipe'
            g = gold.get(form.casefold()) or gold.get(lookup_form(form).casefold())
            if g and upos != 'PUNCT':
                if (lemma, upos, xpos, feats) != g:
                    stats['gold_override'] += 1
                lemma, upos, xpos, feats = g
                src_tag = 'gold-unico'
            if lemma in ('_', ''):
                lemma = form
            fields = ['lemma', 'upos', 'xpos', 'feats', 'head', 'deprel']
            misc = []
            mv = morph.get((form.casefold(), lemma.casefold(), upos))
            if mv:
                misc.append(f'Morph={mv}'); fields.append('morph'); stats['morph'] += 1
            misc.insert(0, 'Auto=' + '+'.join(fields))
            if lookup_form(form) != form:
                misc.append(f'LookupForm={lookup_form(form)}')
            if form.casefold() not in forms and lookup_form(form).casefold() not in forms and upos != 'PUNCT':
                misc.append('AutoLowConf=Yes'); stats['oov'] += 1
            stats['tokens'] += 1
            stats[src_tag] += 1
            toklines.append('\t'.join([str(i), form, lemma, upos, xpos, feats, head, deprel, '_', '|'.join(misc)]))
            log.append({'sent_id': r['id'], 'token': i, 'form': form, 'lemma': lemma, 'upos': upos, 'feats': feats,
                        'head': head, 'deprel': deprel, 'fonte_analise': src_tag, 'morph': mv or '',
                        'lookup': lookup_form(form) if lookup_form(form) != form else ''})
        out_lines.append('\n'.join(meta + toklines))
        stats['sentences'] += 1
        stats[f'apendice{r["apendice"]}'] += 1

    # propostas de grafia (para FFG decidir; nada é aplicado)
    prop = collections.Counter()
    for tk in toks:
        for t in tk:
            low = t.casefold()
            if low in forms or t in PUNCT:
                continue
            m = re.match(r'^(.+?)(ji|ce|to)$', low)
            if low in LOOKUP:
                prop[(low, LOOKUP[low], 'grafia do CorBo')] += 1
            elif re.search('[üöû]', low):
                prop[(low, lookup_form(low), 'ü/ö de 2007')] += 1
            elif m and m.group(1) in forms and len(m.group(1)) > 2:
                prop[(low, f'{m.group(1)} {m.group(2)}', 'posposição separada (como boeji > boe ji)')] += 1
    prop_rows = [{'forma_nonato': a, 'proposta': b, 'motivo': c, 'ocorrencias': n,
                  'atestada_no_corbo': 'sim' if all(x in forms for x in b.split()) else 'não', 'decisao': ''}
                 for (a, b, c), n in sorted(prop.items(), key=lambda x: (-x[1], x[0]))]

    print(f"{stats['sentences']} sentenças (apêndice 2: {stats['apendice2']}; apêndice 3: {stats['apendice3']}), "
          f"{stats['tokens']} tokens; análise do gold único em {stats['gold-unico']} tokens "
          f"({stats['gold_override']} diferiam do UDPipe); Morph em {stats['morph']}; "
          f"{stats['oov']} tokens fora do vocabulário do CorBo (AutoLowConf=Yes); "
          f"{len(fora)} itens fora (julgamento); {len(prop_rows)} propostas de grafia.")
    if not args.apply:
        print('Simulação: nada gravado. Use --apply.')
        return
    OUTDIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text('\n\n'.join(out_lines) + '\n\n', encoding='utf-8')
    write_tsv(VAL / 'nonato2008_annotation_log.tsv', log,
              ['sent_id', 'token', 'form', 'lemma', 'upos', 'feats', 'head', 'deprel', 'fonte_analise', 'morph', 'lookup'])
    write_tsv(VAL / 'nonato2008_grafia_propostas.tsv', prop_rows,
              ['forma_nonato', 'proposta', 'motivo', 'ocorrencias', 'atestada_no_corbo', 'decisao'])
    write_tsv(VAL / 'nonato2008_fora.tsv', fora, ['id', 'sessao', 'ref', 'source', 'tp', 'julgamento', 'nt'])
    print(f'Gravado {OUT.relative_to(ROOT)} e os registros em CorBo/validation/nonato2008_*.tsv')


if __name__ == '__main__':
    main()
