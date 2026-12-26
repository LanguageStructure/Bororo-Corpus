#!/usr/bin/env python3
"""Gera os dados do Editor do CorBo (página privada no Claude) a partir do repositório.

Uso: python3 scripts/build_editor_data.py PASTA_DE_SAIDA
Saídas: frases.json (blocos CoNLL-U), textos.json (unidades documentais), meta.json (commit, inventário de traços).
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEM_P = {'Bakaru Maiwu', 'Pao Kurirewu Bataru Kurirewu', 'Etnobotânica'}


def linhas(path, regs):
    path.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in regs) + '\n]\n',
                    encoding='utf-8')


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    texto = (ROOT / 'CorBo/Corpus_Files/CorBo.conllu').read_text(encoding='utf-8')
    frases = [b.strip('\n') for b in texto.split('\n\n') if b.strip('\n')]
    linhas(out / 'frases.json', frases)
    regs = []
    for u in json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8')):
        ref = ' '.join(str(x) for x in (u.get('book') or u.get('title') or u.get('section') or '',
                                        f"{u['chapter']}.{u['verse']}" if u.get('verse') and u.get('chapter') else u.get('chapter') or '') if x)
        r = {'id': u['id'], 'c': u['collection'], 'r': ref, 'b': u['b'], 'p': u['p']}
        if u.get('source') and u['source'] != u['b']:
            r['s'] = u['source']
        if u.get('name'):
            r['r'] = u['name']
        regs.append(r)
    linhas(out / 'textos.json', regs)
    inv = json.loads((ROOT / 'CorBo/validation/feature_inventory.json').read_text(encoding='utf-8'))
    commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    (out / 'meta.json').write_text(json.dumps({
        'commit': commit, 'data': date.today().isoformat(), 'frases': len(frases), 'textos': len(regs),
        'traducao_nao_gravada': sorted(SEM_P),
        'inventario': {k: sorted(v['values']) for k, v in inv['features'].items()}}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(frases), 'frases;', len(regs), 'unidades; commit', commit)


if __name__ == '__main__':
    main()
