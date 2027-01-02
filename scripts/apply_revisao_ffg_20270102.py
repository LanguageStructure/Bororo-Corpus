#!/usr/bin/env python3
"""Aplica a revisão manual de FFG de 02/01/2027 (arquivo CorBo.conllu enviado por ele, 08:36, feito sobre o commit 96e9f19).

- 40 frases mudadas, como ele as enviou, em CorBo/validation/revisao_ffg_20270102.conllu. Entram inteiras se a do corpus ainda é a do commit
  BASE ou se está em REFEITA (a análise dele vale sobre a mudança feita depois). Em SO_TEXTO, a frase já tinha mudado por regra e só entram o
  texto e a tradução.
- 6 frases apagadas (APAGADAS): 4 sem texto, com a tradução passada para as vizinhas, e 927-1 *Finado Pe .* e 930-5 *Inagore Me .*
- FORMA: acertos que não são de análise (traço sem barra, texto e forma iguais, numeração, erro de digitação) e o lema `joruduiwa`, decidido
  por ele em 02/01.
- Respostas dele das 08:41: lema `bi` em *iwigodunure*, *iwogagodunure*, *iwoganure*; *boe co to* em 08_03 (era *boeco to*); `Voice=ICau` -> `CauInc`;
  a tradução de 930-5 passa para 930-8.
- Ficam os comentários de origem (section, source...) e o Morph= das palavras que já tinham. Onde ele tirou `# auto_annotation`, a frase está
  revista: sai todo `Auto=`.

Uso: python3 scripts/apply_revisao_ffg_20270102.py [--apply]
"""
import argparse
import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
REVISAO = ROOT / 'CorBo/validation/revisao_ffg_20270102.conllu'
LOG = ROOT / 'CorBo/validation/revisao_ffg_20270102.tsv'
BASE = '96e9f19'
APAGADAS = ['925-23', '925-24', '927-1', '929-20', '929-21', '930-5']
SO_TEXTO = {'111-9', '397-7', '710-5', 'hm-PAND.018-10'}
REFEITA = {'boe_ero_02_42', '698-17', 'hm-HM001-u099-7'}
FORMA = {
    'boe_ero_02_42': [('Mood=IndNumber', 'Mood=Ind|Number'), ('\tjoruduwa\t', '\tjoruduiwa\t'), ('akore Iwigodunure', 'akore iwigodunure'), ('15\tOino', '15\toino'),
                      ('\tVERB\t_\t', '\tVERB\tv\t'), ('iwigodunure\t_', 'iwigodunure\tbi'), ('iwogagodunure\t_', 'iwogagodunure\tbi'), ('iwoganure\t_', 'iwoganure\tbi')],
    'boe_ero_08_02': [('6\t.\t.\t', '6\t,\t,\t'), ('7\tAwiapado', '7\tawiapado')],
    'boe_ero_08_03': [('boeco to', 'boe co to'), ('\n8\t.\t', '\n9\t.\t'), ('\n7\tto\tto\tADP\tposp\tNumber=Sing|Person=3\t5\t', '\n8\tto\tto\tADP\tposp\tNumber=Sing|Person=3\t7\t'),
                      ('\n6\tmeri', '\n7\tmeri'), ('\n5\t,', '\n6\t,'), ('\n4\tto\tto\tADP\tposp\tNumber=Sing|Person=3\t3\t', '\n5\tto\tto\tADP\tposp\tNumber=Sing|Person=3\t4\t'),
                      ('\n3\tboeco\tboeco\tNOUN\tn\t_\t1\tobl\t_\t_', '\n3\tboe\tboe\tNOUN\tn\tNumber=Sing\t4\tnmod\t_\t_\n4\tco\tco\tNOUN\tn\t_\t1\tobl\t_\t_')],
    '397-6': [('Esu escutava', 'Eu escutava')],
    '925-21': [('ako=re_', 'ako=re')],
    '926-1': [('\n6\tji', '\n5\tji'), ('\n7\t.', '\n6\t.')],
    '926-8': [('admirirarem', 'admirarem'), ('Voice=ICau', 'Voice=CauInc')],
    '926-13': [('0-kae_', '0-kae')],
    '930-1': [('p ara', 'para')],
    '930-14': [('Aquikes', 'Aquiles')],
    '930-15': [('Aije\tPROPN\tpropn\t_\t5\tnsubj', 'Aije\tPROPN\tpropn\t_\t6\tnsubj'), ('Kuguri\tPROPN\tpropn\t_\t6\tflat', 'Kuguri\tPROPN\tpropn\t_\t4\tflat')],
    '930-17': [('por cime', 'por cima')],
}


def blocos(s):
    return [b.strip('\n') for b in s.split('\n\n') if b.strip()]


def sid(b):
    m = re.search(r'^# sent_id = (.*)$', b, re.M)
    return m[1] if m else None


def toks(b):
    return [l.split('\t') for l in b.split('\n') if l.count('\t') == 9]


def revista(k, b, atual):
    for x, y in FORMA.get(k, []):
        assert x in b, (k, x)
        b = b.replace(x, y)
    com, tok = [l.rstrip() for l in b.split('\n') if l.startswith('#')], toks(b)
    chave = lambda l: l[2:].split('=')[0].strip()   # noqa: E731
    tem = {chave(l) for l in com}
    for l in atual.split('\n'):
        if l.startswith('#') and chave(l) not in tem and not chave(l).startswith('auto') and chave(l) != 'orig_ids':
            com.append(l)
    if k in SO_TEXTO:
        novo = {chave(l): l for l in com}
        com = [novo[chave(l)] if chave(l) in ('text', 'text_por') else l for l in atual.split('\n') if l.startswith('#')]
        forma = {t[0]: t[1] for t in tok}
        tok = toks(atual)
        for t in tok:
            t[1] = forma[t[0]]
    mor = {t[1].lower(): x for t in toks(atual) for x in t[9].split('|') if x.startswith('Morph=')}
    feita = k not in SO_TEXTO and 'auto_annotation' not in tem
    for t in tok:
        m = [x for x in t[9].split('|') if x != '_' and not (feita and x.startswith('Auto'))]
        if t[1].lower() in mor and not any(x.startswith('Morph=') for x in m):
            m.append(mor[t[1].lower()])
        t[9] = '|'.join(m) or '_'
    return '\n'.join(com + ['\t'.join(t) for t in tok])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    git = subprocess.run(['git', 'show', f'{BASE}:CorBo/Corpus_Files/CorBo.conllu'], cwd=ROOT, capture_output=True, check=True)
    base = {sid(b): b for b in blocos(git.stdout.decode('utf-8'))}
    rev = {sid(b): b for b in blocos(REVISAO.read_text(encoding='utf-8'))}
    rev['930-8'] = re.sub(r'^# text_por = .*$', '# text_por = Os homens bons estavam aí ainda.', base['930-8'], flags=re.M)
    partes, log, fora = CONLLU.read_text(encoding='utf-8').split('\n\n'), [], set()
    for i, p in enumerate(partes):
        b = p.strip('\n')
        k = sid(b)
        if k and k not in rev and 'Voice=ICau' in b:
            log.append((k, 'FFG', 'CauInc', b, b.replace('Voice=ICau', 'Voice=CauInc')))
            partes[i] = p.replace('Voice=ICau', 'Voice=CauInc')
        if k in APAGADAS:
            fora.add(i)
            log.append((k, 'FFG', 'apagada', b, ''))
        elif k in rev:
            novo = revista(k, rev[k], b)
            if novo != b:
                assert b == base[k] or k in SO_TEXTO | REFEITA, f'{k}: mudou no corpus depois de {BASE}'
                log.append((k, 'FFG', 'texto' if k in SO_TEXTO else 'frase revista', b, novo))
                partes[i] = p.replace(b, novo)
                if not a.apply:
                    print('\n' + '\n'.join(l for l in novo.split('\n') if l not in b.split('\n')))
                    tx, fo = re.search(r'^# text = (.*)$', novo, re.M)[1], ''.join(t[1] for t in toks(novo))
                    if re.sub(r'\s', '', tx) != fo:
                        print('!!! texto e palavras diferentes', k)
    print(len(log), 'frases;', len(fora), 'apagadas')
    if not a.apply:
        print('Simulação: nada foi gravado.')
    elif log:
        CONLLU.write_text('\n\n'.join(p for i, p in enumerate(partes) if i not in fora), encoding='utf-8')
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((*x[:3], *(y.replace('\n', ' ¶ ').replace('\t', ' ') for y in x[3:])) for x in log)


if __name__ == '__main__':
    main()
