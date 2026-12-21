#!/usr/bin/env python3
"""Nomes próprios, lemas com maiúscula e lemas iguais à etiqueta (21/12/2026).

Correções mecânicas que FFG autorizou Claude a fazer sozinho (lemas e erros de formato).

1. Lema igual a uma etiqueta UPOS (ex.: LEMMA = "NOUN"). O token recebe o lema mais
   frequente da mesma forma no corpus; se a forma não aparece em outro lugar, o lema
   passa a ser a própria forma.

2. Lema com maiúscula herdada do início da frase. Vale para token não-PROPN cujo lema
   começa com maiúscula, quando o token é o primeiro da frase ou a forma está em
   minúscula, e o lema em minúscula existe no corpus com a mesma UPOS. O lema vai para minúscula
   (ex.: *Oecerewu* → *oecerewu*). Nomes no meio da frase (*Cibae Tawadu*, *Mano*,
   *Kadagare*, *Boere*) não são tocados por esta regra.

3. Nomes próprios com UPOS errada. Viram PROPN e XPOS propn os tokens de:
   a) nomes portugueses de pessoa e lugar: Rafael, Dario, João, Elias, André, Filomena,
      Adão, Pedro, Maria, Galiléia, Sangradouro;
   b) lemas com maiúscula que são PROPN em 80% ou mais das ocorrências, quando a forma
      também tem maiúscula (Ave, Cibae, Tawadu). *etawadu* (496-19, forma minúscula, com
      Number=Plur|Person=3) fica para FFG. O par *Boe*/*boe* fica de fora, como na rodada anterior.
   FEATS: se a UPOS antiga era PRON ou VERB, os traços vinham dessa análise errada
   (ex.: *Rafael* PRON com Person=1) e passam a "_", o padrão dos PROPN no corpus; se era
   NOUN, os traços ficam (ex.: *Mariamode* com Status=Irr). HEAD, DEPREL e MISC não mudam. *Deu* (NOUN, 24 vezes) e os nomes bororo que nunca
   aparecem como PROPN ficam para decisão de FFG.

Mudanças por regra, sem Auto=.

Uso:
    python3 scripts/fix_nomes_lemas_maiusc_20261221.py            # simulação
    python3 scripts/fix_nomes_lemas_maiusc_20261221.py --apply    # grava e registra
"""
import argparse
import collections
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/nomes_lemas_maiusc_20261221.tsv'
UPOS = {'ADJ', 'ADP', 'ADV', 'AUX', 'CCONJ', 'DET', 'INTJ', 'NOUN', 'NUM', 'PART',
        'PRON', 'PROPN', 'PUNCT', 'SCONJ', 'SYM', 'VERB', 'X'}
NOMES = {'Rafael', 'Dario', 'João', 'Elias', 'André', 'Filomena', 'Adão', 'Pedro',
         'Maria', 'Galiléia', 'Sangradouro'}
FORA = {'Boe'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lines = CONLLU.read_text(encoding='utf-8').split('\n')

    # estatísticas sobre o arquivo antes de qualquer mudança
    lem_by_form = collections.defaultdict(collections.Counter)
    upos_by_lem = collections.defaultdict(collections.Counter)
    lemmas = set()  # pares (lema, UPOS)
    for l in lines:
        c = l.split('\t')
        if len(c) == 10 and c[0].isdigit():
            if c[2] not in UPOS:
                lem_by_form[c[1].lower()][c[2]] += 1
            upos_by_lem[c[2]][c[3]] += 1
            lemmas.add((c[2], c[3]))
    propn_lem = {lm for lm, cn in upos_by_lem.items()
                 if lm[:1].isupper() and lm not in FORA
                 and cn['PROPN'] / sum(cn.values()) >= 0.8}

    log, sid = [], None
    for i, l in enumerate(lines):
        if l.startswith('# sent_id ='):
            sid = l.split('=', 1)[1].strip()
            continue
        c = l.split('\t')
        if len(c) != 10 or not c[0].isdigit():
            continue
        old = c[:]
        # 1. lema = etiqueta
        if c[2] in UPOS:
            cand = lem_by_form[c[1].lower()]
            c[2] = cand.most_common(1)[0][0] if cand else c[1]
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], regra='lema = etiqueta',
                            antes=old[2], depois=c[2]))
        # 3. nomes próprios
        if c[3] != 'PROPN' and (c[2] in NOMES or (c[2] in propn_lem and c[1][:1].isupper())):
            new = ['PROPN', 'propn', '_' if c[3] in ('PRON', 'VERB') else c[5]]
            log.append(dict(sent_id=sid, token=c[0], forma=c[1], regra='nome próprio = PROPN',
                            antes=' '.join(c[3:6]), depois=' '.join(new)))
            c[3:6] = new
        # 2. maiúscula herdada do início da frase
        elif (c[3] != 'PROPN' and c[2][:1].isupper() and c[2] not in FORA
              and (c[0] == '1' or c[1][:1].islower())):
            lo = c[2][0].lower() + c[2][1:]
            if (lo, c[3]) in lemmas:
                log.append(dict(sent_id=sid, token=c[0], forma=c[1], regra='lema em minúscula',
                                antes=c[2], depois=lo))
                c[2] = lo
        lines[i] = '\t'.join(c)

    print(collections.Counter(x['regra'] for x in log))
    for x in log:
        print('\t'.join(x.values()))
    if a.apply:
        CONLLU.write_text('\n'.join(lines), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'regra', 'antes', 'depois'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
