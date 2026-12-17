#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Treina um modelo UDPipe 1 (tagger + parser) no CoNLL-U do CorBo, para anotar textos novos como silver.

Dados: splits/CorBo.gold.conllu + splits/CorBo.silver.conllu, só sentenças com árvore completa e válida
(ids 1..n, uma raiz, sem ciclos, UPOS e DEPREL preenchidos). 10% do gold (semente 7) ficam como heldout.
MISC é descartado no treino.

Uso:  pip install ufal.udpipe
      python3 scripts/train_udpipe_corbo.py --out /caminho/corbo.udpipe
Leva cerca de 40 minutos em 2 núcleos. O modelo não vai para o git (é derivado e grande).
Usado por scripts/annotate_nonato_2008.py (17/12/2026: heldout UPOS+XPOS+FEATS ~87%, lema ~95%,
UAS 86,0%, LAS 80,7%).
"""
import argparse, random, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ROOT / 'CorBo/Corpus_Files/splits'
TAGGER = ('models=1;templates_1=tagger;guesser_suffix_rules_1=8;guesser_enrich_dictionary_1=6;guesser_prefixes_max_1=0;'
          'use_lemma_1=1;use_xpostag_1=1;use_feats_1=1;provide_lemma_1=1;provide_xpostag_1=1;provide_feats_1=1;iterations_1=15')
PARSER = 'iterations=10;embedding_form=50;embedding_upostag=20;embedding_feats=20;embedding_xpostag=0;embedding_lemma=0'


def blocks(p):
    return [b for b in p.read_text(encoding='utf-8').split('\n\n') if b.strip()]


def valid(b):
    toks = [l.split('\t') for l in b.split('\n') if l and not l.startswith('#')]
    toks = [t for t in toks if len(t) == 10 and t[0].isdigit()]
    if not toks:
        return None
    n, roots = len(toks), 0
    for i, t in enumerate(toks, 1):
        if t[0] != str(i) or not t[6].isdigit() or int(t[6]) > n or t[7] in ('_', '') or t[3] in ('_', ''):
            return None
        roots += t[6] == '0'
    if roots != 1:
        return None
    for i in range(1, n + 1):
        seen, j = set(), i
        while j:
            if j in seen:
                return None
            seen.add(j); j = int(toks[j - 1][6])
    return '\n'.join('\t'.join(t[:9] + ['_']) for t in toks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    from ufal.udpipe import Trainer, InputFormat, Sentence, ProcessingError
    gold = [x for x in map(valid, blocks(SPLITS / 'CorBo.gold.conllu')) if x]
    silver = [x for x in map(valid, blocks(SPLITS / 'CorBo.silver.conllu')) if x]
    random.seed(7); random.shuffle(gold)
    dev, train = gold[:len(gold) // 10], gold[len(gold) // 10:] + silver
    print(f'treino: {len(train)} sentenças; heldout (gold): {len(dev)}', flush=True)

    def load(text):
        fmt = InputFormat.newInputFormat('conllu'); fmt.setText(text)
        out, s, err = [], Sentence(), ProcessingError()
        while fmt.nextSentence(s, err):
            out.append(s); s = Sentence()
        return out
    t = time.time()
    model = Trainer.train('morphodita_parsito', load('\n\n'.join(train) + '\n\n'), load('\n\n'.join(dev) + '\n\n'),
                          'none', TAGGER, PARSER, ProcessingError())
    if not model:
        raise SystemExit('treino falhou')
    Path(args.out).write_bytes(model if isinstance(model, bytes) else model.encode('latin1'))
    print(f'modelo gravado em {args.out} ({time.time() - t:.0f} s)')


if __name__ == '__main__':
    main()
