#!/usr/bin/env python3
"""Acertos pontuais depois da revisão de FFG das 48 frases de ciclos e raízes (19/12/2026).

- 53-2, token 4 'to': DEPREL 'cases' → 'case' (digitação; FFG confirmou).
- 873-13, token 4 'ta': DEPREL 'disocurse' → 'discourse' (digitação; FFG confirmou).
- 464-15: # text 'Uuu' → 'uu', como o token (FFG).
- dic_0491, token 4 'kare': HEAD 3 → 5 (obj de erego), o que desfaz o ciclo (FFG).
- 701-6: # text 'taerudiwado' → 'taeruduiwado', como o token que FFG corrigiu
  (suposição: FFG mudou o token e o lema e não o # text; a conferir).

Uso:
    python3 scripts/fix_revisao_ciclos_raizes_20261219.py            # simulação
    python3 scripts/fix_revisao_ciclos_raizes_20261219.py --apply    # grava
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
LOG = ROOT / 'CorBo/validation/ciclos_raizes_20261219_acertos.tsv'

# (sent_id, alvo, antes, depois, origem); alvo = 'text' ou (token, coluna)
FIXES = [
    ('53-2', ('4', 7), 'cases', 'case', 'FFG'),
    ('873-13', ('4', 7), 'disocurse', 'discourse', 'FFG'),
    ('464-15', 'text', 'Uuu', 'uu', 'FFG'),
    ('701-6', 'text', 'taerudiwado', 'taeruduiwado', 'suposição, a conferir'),
    ('dic_0491', ('4', 6), '3', '5', 'FFG'),   # kare: obj de erego (desfaz o ciclo)
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    blocks = CONLLU.read_text(encoding='utf-8').split('\n\n')
    log = []
    for sid, alvo, antes, depois, origem in FIXES:
        for bi, b in enumerate(blocks):
            lines = b.split('\n')
            if f'# sent_id = {sid}' not in lines:
                continue
            for li, l in enumerate(lines):
                if alvo == 'text' and l.startswith('# text =') and antes in l:
                    lines[li] = l.replace(antes, depois, 1)
                    log.append(dict(sent_id=sid, campo='# text', antes=antes, depois=depois, origem=origem))
                elif alvo != 'text' and l.split('\t')[0] == alvo[0]:
                    c = l.split('\t')
                    if c[alvo[1]] == antes:
                        c[alvo[1]] = depois
                        lines[li] = '\t'.join(c)
                        log.append(dict(sent_id=sid, campo=f"token {alvo[0]} {'HEAD' if alvo[1] == 6 else 'DEPREL'}", antes=antes,
                                        depois=depois, origem=origem))
            blocks[bi] = '\n'.join(lines)
    for x in log:
        print(x)
    print(f'{len(log)} acertos aplicados agora (os já aplicados antes não contam)')
    if a.apply:
        CONLLU.write_text('\n\n'.join(blocks), encoding='utf-8')
        if LOG.exists():   # acertos já aplicados numa execução anterior continuam no registro
            with open(LOG, encoding='utf-8') as f:
                old = list(csv.DictReader(f, delimiter='\t'))
            log = old + [x for x in log if x not in old]
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['sent_id', 'campo', 'antes', 'depois', 'origem'], delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(log)
        print('gravado:', LOG.relative_to(ROOT))


if __name__ == '__main__':
    main()
