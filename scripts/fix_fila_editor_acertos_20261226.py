#!/usr/bin/env python3
"""Acertos da primeira fila do Editor do CorBo (26/12/2026), com as decisões de FFG.

As substituições "akoino" -> "ako oino" e "oinoduji" -> "oino duji" feitas no editor deixaram tokens novos sem
análise, e *oino* com a análise da palavra inteira. Decisões de FFG (26/12/2026):
- *duji*: lema duji, X, x, dep, ligado ao núcleo de *oino*;
- *oino*: lema oino, ADV, adv, sem traços, advmod;
- *ako*: lema ako, VERB, v, Number=Sing|Person=3 (3ª pessoa também em 559-14); fica com o núcleo, a relação e os
  dependentes que a palavra inteira tinha, e *oino* se liga a ele;
- *oinodu*, *oinowuge* depois de *ako*: ADV, lemas oinodu e oinowu (Nomzr=Rel);
- "egoino duji" (794-10, 934-18) -> "ego oino duji"; *ego*: lema ako, VERB, v, Number=Plur|Person=3;
- boe_ero_01_34 e boe_ero_01_42: retirar as aspas que sobraram (o editor pulou as duas, porque o texto tinha aspas que
  os tokens não tinham).
- boe_ero_02_06: *batarure* é VERB, v, Mood=Ind|Number=Sing|Person=3 (era NOUN com Mood=Ind).
Sem Auto=: são decisões manuais. Os outros tokens das frases não mudam, salvo a numeração.

Uso: python3 scripts/fix_fila_editor_acertos_20261226.py [--apply]
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/fila_editor_acertos_20261226.tsv'
FRASES = ('203-8 263-8 501-18 559-14 732-20 794-10 925-14 934-18 936-1 NT-OCH-Mc-6.22 NT-OCH-Mc-8.17 NT-OCH-Mc-9.21 '
          'NT-OCH-Mc-13.2 NT-OCH-Mc-14.58').split()
ASPAS = ('boe_ero_01_34', 'boe_ero_01_42')
OINO = {'oino': ('oino', '_'), 'oinodu': ('oinodu', '_'), 'oinowuge': ('oinowu', 'Nomzr=Rel')}


def analisar(t, lema, upos, xpos, feats):
    t[2:6] = [lema, upos, xpos, feats]
    t[9] = '|'.join(x for x in t[9].split('|') if not re.match(r'Auto=|AutoLowConf=|PosMorphAnnot=AI|Morph=', x)) or '_'


def renumerar(tok):
    """Os HEAD são referências aos próprios tokens durante o acerto; aqui voltam a números."""
    n = {id(t): str(i) for i, t in enumerate(tok, 1)}
    for i, t in enumerate(tok, 1):
        t[0] = str(i)
        t[6] = n[id(t[6])] if isinstance(t[6], list) else t[6]


def acertar(sid, com, tok):
    for t in tok:
        if t[6].isdigit() and t[6] != '0':
            t[6] = tok[int(t[6]) - 1]
    if sid == 'boe_ero_02_06':
        for t in tok:
            if t[1] == 'batarure':
                analisar(t, 'bataru', 'VERB', 'v', 'Mood=Ind|Number=Sing|Person=3')
    elif sid in ASPAS:
        fora = [t for t in tok if t[1] == '"']
        assert len(fora) <= 1 and not any(t[6] is a for t in tok for a in fora)
        tok = [t for t in tok if t[1] != '"']
        com = [c.replace('"', '') if c.startswith('# text =') else c for c in com]
    else:
        i = 0
        while i < len(tok):
            t = tok[i]
            if t[1] == 'egoino':
                t[1] = 'ego'
                analisar(t, 'ako', 'VERB', 'v', 'Number=Plur|Person=3')
                o = ['', 'oino', '', '', '', '', t, 'advmod', '_', '_']
                analisar(o, 'oino', 'ADV', 'adv', '_')
                tok.insert(i + 1, o)
                com = [re.sub(r'\begoino duji\b', 'ego oino duji', c) if c.startswith('# text =') else c for c in com]
            elif t[1] == 'ako' and t[3] == '_':
                o = tok[i + 1]
                analisar(t, 'ako', 'VERB', 'v', 'Number=Sing|Person=3')
                t[6], t[7] = o[6], o[7]
                for x in tok:
                    if x[6] is o:
                        x[6] = t
                analisar(o, OINO[o[1]][0], 'ADV', 'adv', OINO[o[1]][1])
                o[6], o[7] = t, 'advmod'
            elif t[1] == 'duji' and t[3] == '_':
                o = tok[i - 1]
                if o[2] != 'oino':
                    analisar(o, 'oino', 'ADV', 'adv', '_')
                    o[7] = 'advmod'
                analisar(t, 'duji', 'X', 'x', '_')
                t[6], t[7] = o[6], 'dep'
            i += 1
    renumerar(tok)
    return com, tok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    blocos = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log, feitas = [], []
    for k, b in enumerate(blocos):
        m = re.search(r'^# sent_id = (.*)$', b, re.M)
        if not m or m[1] not in FRASES + list(ASPAS) + ['boe_ero_02_06']:
            continue
        linhas = b.strip('\n').split('\n')
        com, tok = acertar(m[1], [l for l in linhas if l[0] == '#'], [l.split('\t') for l in linhas if l[0] != '#'])
        novo = com + ['\t'.join(t) for t in tok]
        if novo == linhas:
            continue
        feitas.append(m[1])
        blocos[k] = b.replace(b.strip('\n'), '\n'.join(novo))
        for i in range(max(len(linhas), len(novo))):
            x, y = (l[i] if i < len(l) else '' for l in (linhas, novo))
            if x != y:
                log.append((m[1], x, y))
        print('\n'.join(l for l in novo if l.startswith(('# sent_id', '# text ='))), *('   ' + '\t'.join(t) for t in tok if t[1] in ('ako', 'ego', 'duji') or t[1] in OINO), sep='\n')
    print(len(feitas), 'frases acertadas')
    if a.apply and feitas:
        CONLLU.write_text('\n\n'.join(blocos), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('sent_id', 'antes', 'depois'))
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
