#!/usr/bin/env python3
"""Verso do Marenaruie e fragmentos repetidos (decisões de FFG, 01/01/2027).

1. *ei...goia...mai...dodo jetuia...rega* (sílabas cantadas) -> *eigoia maidodo jetuiarega*, como nos Cantos fúnebres, em 4 textos e em
   291-1, 291-4 e 293-5. Decisão PROVISÓRIA: FFG acha que sim, mas ainda vai pensar. *eigoia* NOUN, como em AdugoBiri-2.10-24 (gold);
   *maidodo* VERB e *jetuiarega* AUX são a análise automática de hm-AIJF.071-3 e levam Auto= e AutoLowConf=Yes.
   Em COQ-S19-p005 a sílaba *wo*, entre *maidodo* e *jetuiarega*, fica.
2. Apaga as frases "#n" com text_note "fragmento separado da sentença anterior" cujas palavras já estão, na mesma ordem, na frase de
   origem (dados repetidos no arquivo antigo). As 4 com outras palavras ficam. Roda a comparação sobre o texto antes de 1.
3. 445-6 *marenarure*: lema marena -> marenaru, VERB -> NOUN.

Uso: python3 scripts/build_corpus_indexes.py && python3 scripts/apply_verso_marenaruie_20270101.py [--apply]
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import integrar_fila_editor as fila  # noqa: E402

LOG = ROOT / 'CorBo/validation/verso_marenaruie_20270101.tsv'
VERSO = re.compile(r"\be[. ]*i[. ]*go[. ]*ia[. ]*mai[. ]*do[. ]*(?:do|'?o)[. ]*(wo[. ]*)?je[. ]*tu[. ]*ia[. ]*rega\b")
JUNTADOS = {'291-1#2', '291-1#3', '291-1#4'}   # pedaços de *marenaruie*, já junto na frase de origem
NOTA = 'fragmento separado da sentença anterior'
MODELO = {'eigoia': ['eigoia', 'NOUN', 'n', '_', '_'], 'maidodo': ['maido', 'VERB', 'v', 'Number=Sing|Person=3', 'Auto=lemma+upos+xpos+feats|AutoLowConf=Yes'],
          'jetuiarega': ['jetuiarega', 'AUX', 'aux', '_', 'Auto=lemma+upos+xpos|AutoLowConf=Yes']}


def junta(s):
    return VERSO.sub(lambda m: 'eigoia maidodo ' + ('wo ' if m[1] else '') + 'jetuiarega', s)


def toks(p):
    return [l.split('\t') for l in p.split('\n') if l.count('\t') == 9]


def palavras(p):
    return [t[1].lower() for t in toks(p) if t[3] != 'PUNCT']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    mud, log = {}, []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        s = junta(u['b'])
        if s != u['b']:
            mud['u:' + u['id']] = dict(base={'b': u['b'], 'p': u['p']}, novo={'b': s, 'p': u['p']}, quebra=False, descs=['verso do Marenaruie'])
            print('  ', u['id'], '|', [s[max(0, m.start() - 25):m.end() + 12] for m in re.finditer('eigoia maidodo', s)])
    saidas, c = fila.integrar_textos(mud, log)
    print(len(mud), 'textos', dict(c))
    partes = fila.CONLLU.read_text(encoding='utf-8').split('\n\n')
    ident = [(re.search(r'^# sent_id = (.*)$', p, re.M) or ['', ''])[1] for p in partes]
    origem = dict(zip(ident, partes))
    fica, apagadas, palavras_apagadas, n = [], [], 0, 0
    for sid, p in zip(ident, partes):
        if NOTA in p and '#' in sid and sid.split('#')[0] in origem:
            f, P = palavras(p), palavras(origem[sid.split('#')[0]])
            if (sid in JUNTADOS and ''.join(f) in ''.join(P)) or any(P[i:i + len(f)] == f for i in range(len(P) - len(f) + 1)):
                apagadas.append(sid)
                palavras_apagadas += len(toks(p))
                log.append(dict(id=sid, decisao='FFG', correcao='fragmento repetido apagado', antes=' '.join(t[1] for t in toks(p)), depois=''))
                continue
        if sid in ('291-1', '291-4', '293-5') and junta(p.split('# text = ')[1].split('\n')[0]) != p.split('# text = ')[1].split('\n')[0]:
            linhas = p.strip('\n').split('\n')
            com = [junta(l) if l.startswith('# text = ') else l for l in linhas if l[0] == '#']
            tok = [l.split('\t') for l in linhas if l[0] != '#']
            i = next(k for k, t in enumerate(tok) if t[1] in ('ei', 'eigoia'))
            f = next(k for k, t in enumerate(tok) if t[1] == 'rega')
            velhos, antigo = {t[1]: t for t in tok[i:f + 1]}, {t[0]: t for t in tok}
            novos = []
            for w, (lema, upos, xpos, tr, misc) in MODELO.items():
                novos.append(velhos[w] if w in velhos else ['', w, lema, upos, xpos, tr, '_', '_', '_', misc])
            if sid == '293-5':   # tem árvore: *jetuiarega* `aux` de *maidodo*, como em hm-AIJF.071-3
                novos[2][6:8], novos[2][9] = [velhos['maidodo'][0], 'aux'], 'Auto=lemma+upos+xpos+head+deprel|AutoLowConf=Yes'
            tok[i:f + 1] = novos
            nucleos = [antigo.get(t[6]) for t in tok]
            assert all(h is None or any(h is x for x in tok) for h in nucleos)
            for k, t in enumerate(tok, 1):
                t[0] = str(k)
            for t, h in zip(tok, nucleos):
                t[6] = h[0] if h else t[6]
            N = com + ['\t'.join(t) for t in tok]
            log.append(dict(id=sid, decisao='FFG (provisória)', correcao='verso do Marenaruie', antes=next(l for l in linhas if l.startswith('# text = ')),
                            depois=next(l for l in N if l.startswith('# text = '))))
            p = p.replace('\n'.join(linhas), '\n'.join(N))
            n += 1
            print('  ', sid, ' '.join(f'{t[0]}:{t[1]}/{t[3]}/{t[7]}>{t[6]}' for t in tok)[-420:])
        q = re.sub(r'\tmarenarure\tmarena(ru)?\tVERB\tv\t', '\tmarenarure\tmarenaru\tNOUN\tn\t', p) if sid == '445-6' else p
        if q != p:
            p = q
            n += 1
            log.append(dict(id=sid, decisao='FFG', correcao='classe e lema', antes='marenarure VERB', depois='marenarure NOUN marenaru'))
        fica.append(p)
    print(n, 'frases mudadas;', len(apagadas), 'fragmentos apagados,', palavras_apagadas, 'tokens:', ' '.join(apagadas))
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    for p, s in saidas.items():
        p.write_bytes(s.encode('utf-8'))
    if n or apagadas:
        fila.CONLLU.write_text('\n\n'.join(fica), encoding='utf-8')
    if log:
        with open(LOG, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(('id', 'decisao', 'correcao', 'antes', 'depois'))
            w.writerows((x['id'], x['decisao'], x['correcao'], x['antes'], x['depois']) for x in log)


if __name__ == '__main__':
    main()
