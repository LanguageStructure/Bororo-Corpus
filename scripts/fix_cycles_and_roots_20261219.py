#!/usr/bin/env python3
"""Ciclos e raízes mal rotuladas no CorBo.conllu (decisões de FFG, 19/12/2026).

1. Ciclos de um token só (HEAD = o próprio ID): o token passa a depender da raiz
   da frase (o token com HEAD=0 e DEPREL root, ou o único com HEAD=0). O DEPREL
   fica como está. Frases sem raiz identificável ou com ciclos mais longos não
   mudam e vão para o registro como "pulado".

2. Raiz com outro rótulo: frases em que há exatamente um token com HEAD=0, ele
   não é root e nenhum token tem DEPREL root. O verbo principal vira root:
   o primeiro VERB (na ordem da frase) que não tem outro VERB entre ele e a
   raiz atual. A raiz atual passa a depender desse verbo, com o rótulo que já
   tinha. Se a raiz atual já é VERB, só o rótulo muda para root. Frases sem
   VERB não mudam e vão para o registro como "pulado".

Mudanças por regra: nenhum Auto= é acrescentado (regra do projeto). Frases que,
depois da correção, ficam sem nenhuma marca automática e sem erro podem entrar
no gold; o resumo lista essas frases para FFG conferir.

Uso:
    python3 scripts/fix_cycles_and_roots_20261219.py            # simulação
    python3 scripts/fix_cycles_and_roots_20261219.py --apply    # grava e registra
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/ciclos_raizes_20261219.tsv'
AUTO = re.compile(r'(^|\|)(Auto=|AutoLowConf=|PosMorphAnnot=AI)')


def blocks(text):
    return text.split('\n\n')


def parse(block):
    lines = block.split('\n')
    toks = [(i, l.split('\t')) for i, l in enumerate(lines) if l and l[0].isdigit() and '\t' in l]
    sid = next((l.split('=', 1)[1].strip() for l in lines if l.startswith('# sent_id =')), None)
    return lines, toks, sid


def plain(toks):
    """Só tokens com ID inteiro (sem multipalavra nem vazios)."""
    return [(i, c) for i, c in toks if c[0].isdigit() and '-' not in c[0] and '.' not in c[0]]


def fix_block(block, log):
    lines, toks, sid = parse(block)
    if not sid or not toks:
        return block
    toks = plain(toks)
    by = {c[0]: c for _, c in toks}
    if any(c[6] in ('_', '') for _, c in toks):
        return block
    changed = False
    gold_before = not any(l.startswith('# auto_annotation') for l in lines) and \
        not any(AUTO.search(c[9]) for _, c in toks)

    # 1. ciclos de um token só
    loops = [c for _, c in toks if c[6] == c[0]]
    if loops:
        roots = [c for _, c in toks if c[6] == '0' and c[7] == 'root'] or \
                [c for _, c in toks if c[6] == '0']
        if len(roots) == 1:
            r = roots[0]
            for c in loops:
                log.append(dict(sent_id=sid, regra='ciclo', token=c[0], forma=c[1],
                                campo='HEAD', antes=c[6], depois=r[0],
                                nota=f'raiz: {r[0]} {r[1]}'))
                c[6] = r[0]
                changed = True
        else:
            log.append(dict(sent_id=sid, regra='ciclo', token=','.join(c[0] for c in loops),
                            forma=','.join(c[1] for c in loops), campo='', antes='', depois='',
                            nota=f'pulado: {len(roots)} raízes'))

    # 2. raiz com outro rótulo
    h0 = [c for _, c in toks if c[6] == '0']
    if len(h0) == 1 and h0[0][7] != 'root' and not any(c[7] == 'root' for _, c in toks):
        r = h0[0]
        if r[3] == 'VERB':
            log.append(dict(sent_id=sid, regra='raiz', token=r[0], forma=r[1], campo='DEPREL',
                            antes=r[7], depois='root', nota='a raiz já é VERB'))
            r[7] = 'root'
            changed = True
        else:
            def top_verb(c):
                """True se nenhum VERB está entre c e a raiz r."""
                seen = set()
                h = c[6]
                while h not in ('0', r[0]) and h in by and h not in seen:
                    seen.add(h)
                    if by[h][3] == 'VERB':
                        return False
                    h = by[h][6]
                return h == r[0]
            verbs = [c for _, c in toks if c[3] == 'VERB' and c is not r and top_verb(c)]
            if verbs:
                v = verbs[0]
                log.append(dict(sent_id=sid, regra='raiz', token=v[0], forma=v[1], campo='HEAD/DEPREL',
                                antes=f'{v[6]}/{v[7]}', depois='0/root', nota='verbo principal'))
                log.append(dict(sent_id=sid, regra='raiz', token=r[0], forma=r[1], campo='HEAD',
                                antes='0', depois=v[0], nota=f'antiga raiz, mantém {r[7]}'))
                v[6], v[7] = '0', 'root'
                r[6] = v[0]
                changed = True
            else:
                log.append(dict(sent_id=sid, regra='raiz', token=r[0], forma=r[1], campo='',
                                antes='', depois='', nota='pulado: frase sem VERB'))
    if not changed:
        return block
    for i, c in toks:
        lines[i] = '\t'.join(c)
    if gold_before:
        log.append(dict(sent_id=sid, regra='gold?', token='', forma='', campo='', antes='', depois='',
                        nota='sem marcas automáticas: pode entrar no gold'))
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    text = CONLLU.read_text(encoding='utf-8')
    log = []
    out = '\n\n'.join(fix_block(b, log) for b in blocks(text))
    done = [x for x in log if x['depois']]
    skipped = [x for x in log if x['nota'].startswith('pulado')]
    gold = [x['sent_id'] for x in log if x['regra'] == 'gold?']
    for regra in ('ciclo', 'raiz'):
        s = {x['sent_id'] for x in done if x['regra'] == regra}
        print(f'{regra}: {len(s)} frases corrigidas, '
              f'{len([x for x in skipped if x["regra"] == regra])} puladas')
    print(f'frases sem marcas automáticas (podem entrar no gold): {len(gold)}')
    for x in skipped:
        print('  pulado:', x['sent_id'], x['regra'], x['nota'])
    if a.apply:
        CONLLU.write_text(out, encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'regra', 'token', 'forma', 'campo', 'antes', 'depois', 'nota'],
                               delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', CONLLU.relative_to(ROOT), 'e', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
