#!/usr/bin/env python3
"""Correções mecânicas de erros de validação (19/12/2026).

São erros de formato, sem decisão de análise. Os valores novos seguem o que a
mesma forma tem no resto do corpus, ou regras já decididas por FFG (FORM segue
o # text, 22/11/2026; posposição sem prefixo = Number=Sing|Person=3 e Morph=0-<pos>).

FEATS malformados:
- criação-016 boekare: Polarity → Polarity=Neg (46 ocorrências de boekare com Polarity=Neg).
- 6-3 pijire: '=Sing|Mood=Ind|Person=3' → Mood=Ind|Number=Sing|Person=3.
- 335-4 remawunure: espaço solto antes de Aspect=Prog.
- 767-2 tawo: Number=≈ → Number=Plur|Person=2 (22 ocorrências de tawo com esses traços).
- dic_0393 cibi, dic_0394 cie: Reflex → Reflex=Yes.
- dic_0895 '.': FEATS '1' → '_'.

FORM diferente do # text (a FORM segue o texto):
- 199-1 token 8: ba → Ba.  211-2 token 4: icare → Icare.  267-1 token 8: Hu → hu.

Token que falta (o # text tem *to* no fim e os tokens não):
- 434-6 e 486-8: entra 'to' (ADP, posp, Number=Sing|Person=3, case de *moto*, Morph=0-to)
  antes da pontuação final. IDs e HEADs seguintes são renumerados.

Mudanças por regra, sem Auto=.

Uso:
    python3 scripts/fix_mecanicos_20261219.py            # simulação
    python3 scripts/fix_mecanicos_20261219.py --apply    # grava e registra
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/mecanicos_20261219.tsv'
NAMES = ['ID', 'FORM', 'LEMMA', 'UPOS', 'XPOS', 'FEATS', 'HEAD', 'DEPREL', 'DEPS', 'MISC']

# sent_id, ID do token, forma, coluna, antes, depois
CELLS = [
    ('criação-016', None, 'boekare', 5, 'Mood=Ind|Polarity', 'Mood=Ind|Polarity=Neg'),
    ('6-3', None, 'pijire', 5, '=Sing|Mood=Ind|Person=3', 'Mood=Ind|Number=Sing|Person=3'),
    ('335-4', None, 'remawunure', 5, ' |Aspect=Prog|Mood=Ind', 'Aspect=Prog|Mood=Ind'),
    ('767-2', None, 'tawo', 5, 'Mood=Sub|Number=≈', 'Mood=Sub|Number=Plur|Person=2'),
    ('dic_0393', None, 'cibi', 5, 'Person=3|Reflex', 'Person=3|Reflex=Yes'),
    ('dic_0394', None, 'cie', 5, 'Person=3|Reflex', 'Person=3|Reflex=Yes'),
    ('dic_0895', None, '.', 5, '1', '_'),
    ('199-1', '8', 'ba', 1, 'ba', 'Ba'),
    ('211-2', '4', 'icare', 1, 'icare', 'Icare'),
    ('267-1', '8', 'Hu', 1, 'Hu', 'hu'),
]
# sent_id, forma do token que recebe o novo como dependente, linha nova (sem ID e HEAD)
INSERT_BEFORE_FINAL_PUNCT = [
    ('434-6', 'moto', ['to', 'to', 'ADP', 'posp', 'Number=Sing|Person=3', None, 'case', '_', 'Morph=0-to']),
    ('486-8', 'moto', ['to', 'to', 'ADP', 'posp', 'Number=Sing|Person=3', None, 'case', '_', 'Morph=0-to']),
]


def sid_of(lines):
    return next((l.split('=', 1)[1].strip() for l in lines if l.startswith('# sent_id =')), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    blocks = CONLLU.read_text(encoding='utf-8').split('\n\n')
    cells = {}
    for s, tid, f, k, antes, depois in CELLS:
        cells.setdefault(s, []).append((tid, f, k, antes, depois))
    ins = {s: (h, row) for s, h, row in INSERT_BEFORE_FINAL_PUNCT}
    log = []
    for bi, b in enumerate(blocks):
        lines = b.split('\n')
        s = sid_of(lines)
        if s in cells:
            for li, l in enumerate(lines):
                c = l.split('\t')
                if len(c) != 10 or not c[0].isdigit():
                    continue
                for tid, f, k, antes, depois in cells[s]:
                    if (tid is None or c[0] == tid) and c[1] == f and c[k] == antes:
                        c[k] = depois
                        log.append(dict(sent_id=s, token=c[0], forma=f, coluna=NAMES[k], antes=antes, depois=depois))
                lines[li] = '\t'.join(c)
        if s in ins:
            head_form, row = ins[s]
            tok = [(li, l.split('\t')) for li, l in enumerate(lines) if l and l[0].isdigit()]
            last_li, last = tok[-1]
            if last[3] != 'PUNCT':
                raise SystemExit(f'{s}: o último token não é pontuação')
            pos = int(last[0])          # o novo token fica com este ID
            head = next(c[0] for _, c in tok if c[1] == head_form)
            for li, c in tok:
                if int(c[0]) >= pos:
                    c[0] = str(int(c[0]) + 1)
                if c[6].isdigit() and int(c[6]) >= pos:
                    c[6] = str(int(c[6]) + 1)
                lines[li] = '\t'.join(c)
            new = [str(pos)] + row[:5] + [head] + row[6:]
            lines.insert(last_li, '\t'.join(new))
            log.append(dict(sent_id=s, token=str(pos), forma=row[0], coluna='token novo', antes='',
                            depois='\t'.join(new)))
        blocks[bi] = '\n'.join(lines)
    for x in log:
        print(x)
    print(f'{len(log)} mudanças')
    if a.apply:
        CONLLU.write_text('\n\n'.join(blocks), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'token', 'forma', 'coluna', 'antes', 'depois'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
