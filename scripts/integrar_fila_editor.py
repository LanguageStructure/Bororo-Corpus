#!/usr/bin/env python3
"""Integra ao corpus a fila de correções do Editor do CorBo (página privada de FFG no Claude).

A fila é a coleção `lotes` do banco da página. Cada lote guarda, por unidade, o estado anterior e o novo:
frases do CorBo.conllu (bloco CoNLL-U inteiro) e unidades documentais (texto bororo e tradução).

Para cada unidade, as correções são encadeadas na ordem em que FFG salvou:
- corpus == estado anterior da primeira correção: entra o último estado;
- corpus == último estado: já integrada, nada a fazer;
- outro caso: o corpus mudou por fora; a unidade não é tocada e vai para o registro como conflito.

Uso:
    python3 scripts/integrar_fila_editor.py FILA.json --tag NOME            # simulação
    python3 scripts/integrar_fila_editor.py FILA.json --tag NOME --apply    # grava e registra

Registro: CorBo/validation/NOME_editor.tsv. Depois: validate_conllu.py e split_gold_silver.py
(e build_corpus_indexes.py, se houver textos documentais).
"""
import argparse
import base64
import collections
import csv
import difflib
import gzip
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
T = ROOT / 'CorBo_vNext/texts'
AUTO = re.compile(r'(^|\|)(Auto=|AutoLowConf=|PosMorphAnnot=AI)')
BIBLIA = {'JON': 'jonas', 'AGE': 'ageu', 'CAN': 'cantico'}
# arquivos derivados de outros: ao gerar de novo pelo importador, a correção no TSV precisa ser levada à fonte
DERIVADOS = {p: s for p, s in (('enciclopedia-bororo-ii', 'build_enciclopedia_ii.py'), ('enciclopedia-bororo-iii', 'build_enciclopedia_iii.py'), ('boe-ekeroia', 'build_boe_ekeroia.py'), ('aroe-etawujedu', 'build_aroe_etawujedu.py'),
             ('cantos-funebres', 'build_cantos_ochoa.py'), ('cantos-festivos', 'build_cantos_ochoa.py'),
             *((f'oieigo/{x}', 'build_oieigo_ochoa.py') for x in ('finado-coqueiro-g87', 'garcas-1988', 'texto-interpretado', 'esquema-de-nomes')),
             ('nonato-2008', 'build_nonato_2008.py'), ('saberes-indigenas-2019', 'build_saberes_indigenas.py'),
             ('catecismo-1919', 'build_catecismo_1919.py'), ('paje-maria-pedrosa', 'build_paje_maria_pedrosa.py'))}


def ler_fila(path):
    txt = Path(path).read_text(encoding='utf-8')
    if txt.lstrip().startswith('['):
        docs = json.loads(txt)
    else:  # exportação do banco: um documento por linha
        docs = [json.loads(l) for l in txt.splitlines() if l.startswith('{') and '"data"' in l]
    grupos = collections.defaultdict(list)
    for d in docs:
        x = d.get('data', d)
        if x.get('estado') == 'pendente':
            grupos[x['grupo']].append(x)
    lotes = []
    for g, ps in grupos.items():
        if len(ps) != ps[0]['partes']:
            print(f'AVISO: lote {g} incompleto ({len(ps)} de {ps[0]["partes"]} partes); ignorado')
            continue
        itens = []
        for p in sorted(ps, key=lambda p: p['parte']):
            itens += json.loads(gzip.decompress(base64.b64decode(p['z'])) if p.get('z') else p['itens'])
        lotes.append(dict(grupo=g, ts=ps[0]['ts'], desc=ps[0]['desc'], nota=ps[0].get('nota', ''), itens=itens))
    return sorted(lotes, key=lambda l: l['ts'])


def encadear(lotes):
    """chave -> {base, novo, apos, descs}, conferindo que cada correção parte da anterior."""
    out = {}
    for l in lotes:
        for it in l['itens']:
            k, d = it['k'], l['desc'] + (f" | {l['nota']}" if l['nota'] else '')
            if k not in out:
                out[k] = dict(base=it['base'], novo=it['novo'], apos=it.get('apos'), descs=[d], quebra=False)
            else:
                out[k]['quebra'] |= out[k]['novo'] != it['base']
                out[k]['novo'] = it['novo']
                out[k]['descs'].append(d)
    return {k: v for k, v in out.items() if v['base'] != v['novo'] or v['quebra']}


def eh_gold(bloco):
    ls = bloco.split('\n')
    return bool(bloco) and not any(re.match(r'#\s*auto_annotation\s*=', l) for l in ls) and \
        not any(len(c := l.split('\t')) == 10 and AUTO.search(c[9]) for l in ls)


def difs(a, b):
    a, b = a.split('\n') if a else [], b.split('\n') if b else []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal':
            for n in range(max(i2 - i1, j2 - j1)):
                yield (a[i1 + n] if i1 + n < i2 else ''), (b[j1 + n] if j1 + n < j2 else '')


def integrar_frases(mud, log):
    texto = CONLLU.read_text(encoding='utf-8')
    blocos = texto.split('\n\n')
    sid = lambda b: next((l.split('=', 1)[1].strip() for l in b.split('\n') if l.startswith('# sent_id =')), None)
    pos = {sid(b): i for i, b in enumerate(blocos) if sid(b)}
    novos = collections.defaultdict(list)
    onde = {}  # frase inserida -> bloco a que se prende
    n = collections.Counter()
    for k, m in mud.items():
        s = k[2:]
        i = pos.get(s)
        cru = blocos[i] if i is not None else ''
        atual = cru.strip('\n')
        reg = lambda dec, a='', d='': log.append(dict(camada='frase', id=s, decisao=dec, gold_antes='sim' if eh_gold(m['base']) else '',
                                                      correcao=' ; '.join(m['descs']), antes=a, depois=d))
        if atual == m['novo'] and not m['quebra']:
            n['já integradas'] += 1
            continue
        if m['quebra'] or atual != m['base']:
            n['conflitos'] += 1
            reg('conflito: o corpus mudou por fora do editor')
            continue
        if m['base'] == '':
            a = m['apos'][2:]
            alvo = onde.get(a, pos.get(a))
            if alvo is None:
                n['conflitos'] += 1
                reg('conflito: a frase anterior não existe')
                continue
            onde[s] = alvo
            seq = novos[alvo]
            seq.insert(next((j + 1 for j, x in enumerate(seq) if sid(x) == a), 0), m['novo'])
        elif m['novo'] == '':
            blocos[i] = None
        else:
            blocos[i] = cru[:len(cru) - len(cru.lstrip('\n'))] + m['novo'] + cru[len(cru.rstrip('\n')):]
        n['integradas'] += 1
        for a, d in difs(m['base'], m['novo']):
            reg('FFG', a, d)
    saida = []
    for i, b in enumerate(blocos):
        if b is not None:
            saida.append(b)
        saida += novos.get(i, [])
    return '\n\n'.join(saida), n


class Tabela:
    """TSV lido e regravado sem mudar nada além das células corrigidas."""
    def __init__(self, path):
        self.path = path
        self.cru = path.read_bytes().decode('utf-8') if path.exists() else 'id\treviewed\tportuguese\n'
        r = csv.DictReader(io.StringIO(self.cru, newline=''), delimiter='\t')
        self.linhas, self.campos, self.mudou = list(r), r.fieldnames, False
        for x in self.linhas:  # linhas com colunas a menos (None) ou a mais (chave None)
            if None not in x:
                x.update({c: '' for c, v in x.items() if v is None})
        for self.fim, self.aspas in (('\n', csv.QUOTE_MINIMAL), ('\r\n', csv.QUOTE_MINIMAL), ('\n', csv.QUOTE_NONE), ('\r\n', csv.QUOTE_NONE), ('\n', csv.QUOTE_ALL)):
            try:
                if self.texto() == self.cru:
                    break
            except (csv.Error, ValueError):
                pass
        else:  # aspas irregulares: aceita se só o jeito de escrever as aspas muda, não o conteúdo
            self.fim, self.aspas = '\n', csv.QUOTE_MINIMAL
            try:
                if list(csv.DictReader(io.StringIO(self.texto(), newline=''), delimiter='\t')) != self.linhas:
                    self.fim = None
            except (csv.Error, ValueError):
                self.fim = None

    def texto(self):
        f = io.StringIO(newline='')
        w = csv.DictWriter(f, self.campos, delimiter='\t', lineterminator=self.fim, quoting=self.aspas)
        w.writeheader()
        w.writerows(self.linhas)
        return f.getvalue()


def limpo(s):
    return (s or '').strip()


def integrar_textos(mud, log):
    csv.field_size_limit(10 ** 9)
    n = collections.Counter()
    tabelas, onde = {}, {}
    ignorar = re.compile(r'collation(?!\.tsv$)|interlinear|normalizacao|notas|ortografia|duvidas|conferir|versos\.tsv$|vocabulario|caixa|editorial\.tsv$|issues|registros|cantos|textos\.tsv$|manifest')
    if mud:
        for p in sorted(T.glob('**/*.tsv')):
            rel = p.relative_to(T)
            aceita = rel.name in ('archive_additions_editorial.tsv', 'pemo_coqueiro_editorial.tsv', 'historia_mitica_collation.tsv',
                                  'biblia_oral_interlinear.tsv') or not (ignorar.search(rel.name) or rel.name.endswith('_collation.tsv'))
            if not aceita or 'source' in rel.parts:
                continue
            t = tabelas[p] = Tabela(p)
            for r in t.linhas:
                uid = limpo(r.get('id') or r.get('witness_id'))
                if rel.parts[0] == 'bakaru-maiwu' and uid and not uid.startswith('BOR-CORBO-BM-'):
                    uid = 'BOR-CORBO-BM-' + uid.removeprefix('BOR-CORBO-')
                if uid:
                    onde.setdefault(uid, (t, r))
                    if limpo(r.get('parafrase_bororo')):  # Boe Eke Roia: a paráfrase é outra unidade, na mesma linha
                        onde.setdefault(uid + '-P', (t, r))
    livros = {}
    if mud:
        for p in sorted((T / 'biblicos').glob('*/*_unidades_documentais.json')):
            cru = p.read_text(encoding='utf-8')
            livros[p] = d = dict(cru=cru, dados=json.loads(cru), mudou=False)
            for u in d['dados'].get('units', []):
                onde.setdefault(u['id'], (d, u))
    for k, m in mud.items():
        uid = k[2:]
        reg = lambda dec, a='', d='': log.append(dict(camada='texto', id=uid, decisao=dec, gold_antes='', correcao=' ; '.join(m['descs']), antes=a, depois=d))
        b = re.match(r'BOR-CORBO-BIB-(JON|AGE|CAN)-(\d+)$', uid)
        if uid not in onde and b:  # parágrafo bíblico ainda sem linha de revisão
            t = tabelas[T / f'biblia/{BIBLIA[b[1]]}_review.tsv']
            r = {c: '' for c in t.campos} | {'id': uid, '_novo': '1'}
            onde[uid] = (t, r)
        if uid not in onde:
            n['conflitos'] += 1
            reg('conflito: unidade não encontrada')
            continue
        dono, r = onde[uid]
        if isinstance(dono, dict):
            cb, cp, vb, vp = 'text', 'portuguese', limpo(r.get('text')), None
        else:
            cb = next((c for c in ('reviewed', 'bororo', 'description') if c in dono.campos), 'source')
            if uid.endswith('-P') and 'parafrase_bororo' in dono.campos:
                cb = 'parafrase_bororo'
            cp = next((c for c in ('portuguese_reviewed', 'portuguese') if c in dono.campos), None)
            vb = limpo(r.get(cb)) or (limpo(r.get('bororo')) or limpo(r.get('source')) or limpo(r.get('witness_a')) if cb == 'reviewed' else '')
            vp = (limpo(r.get(cp)) or limpo(r.get('portuguese'))) if cp else ''
        novo_na_biblia = r.get('_novo') if not isinstance(dono, dict) else None
        igual = lambda e: (vb == limpo(e['b']) or novo_na_biblia) and (vp is None or not cp or vp == limpo(e['p']))
        if m['quebra'] or not igual(m['base']):
            if not m['quebra'] and igual(m['novo']):
                n['já integradas'] += 1
                continue
            n['conflitos'] += 1
            reg('conflito: o corpus mudou por fora do editor')
            continue
        if not isinstance(dono, dict) and dono.fim is None:
            n['conflitos'] += 1
            reg('conflito: o TSV não se regrava igual; corrigir à mão')
            continue
        for c, x in ((cb, 'b'), (cp, 'p')):
            if m['base'][x] != m['novo'][x]:
                if not c:
                    reg('conflito: esta coleção não guarda tradução', m['base'][x], m['novo'][x])
                    continue
                r[c] = m['novo'][x].strip()
                reg('FFG', m['base'][x], m['novo'][x])
        if novo_na_biblia:
            del r['_novo']
            r['reviewed'] = r.get('reviewed') or m['novo']['b'].strip()
            dono.linhas.append(r)
            dono.linhas.sort(key=lambda x: x['id'])
        if isinstance(dono, dict):
            dono['mudou'] = True
        else:
            dono.mudou = True
        n['integradas'] += 1
    saidas = {}
    for p, t in tabelas.items():
        if t.mudou:
            saidas[p] = t.texto()
            s = DERIVADOS.get(p.relative_to(T).parts[0]) or DERIVADOS.get(p.relative_to(T).with_suffix('').as_posix())
            if s:
                print(f'AVISO: {p.name} é gerado por scripts/{s}; levar a correção também à fonte ou não rodar o importador')
    for p, d in livros.items():
        if d['mudou']:
            saidas[p] = json.dumps(d['dados'], ensure_ascii=False, indent=2) + '\n'
    return saidas, n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('fila')
    ap.add_argument('--tag', required=True, help='nome do lote, ex.: editor_20261227')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    lotes = ler_fila(a.fila)
    mud = encadear(lotes)
    log = []
    print(f'{len(lotes)} correções na fila, em {len(mud)} unidades')
    conllu, nf = integrar_frases({k: v for k, v in mud.items() if k[0] == 'f'}, log)
    textos, nt = integrar_textos({k: v for k, v in mud.items() if k[0] == 'u'}, log)
    print('frases:', dict(nf), '| textos:', dict(nt))
    for x in [x for x in log if x['decisao'].startswith('conflito')][:40]:
        print('  ', x['id'], x['decisao'])
    grupo = {d for l in lotes if len(l['itens']) > 1 for i in l['itens'] for d in [i['k'][2:]] if i['k'][0] == 'f'}
    gold = sorted({x['id'] for x in log if x['gold_antes'] and x['decisao'] == 'FFG' and x['id'] in grupo})
    print(f'{len(gold)} frases sem marca automática alteradas por correção em grupo, a conferir:', ', '.join(gold[:200]))
    if not a.apply:
        print('Simulação: nada foi gravado.')
        return
    if nf['integradas']:
        CONLLU.write_text(conllu, encoding='utf-8')
    for p, s in textos.items():
        p.write_bytes(s.encode('utf-8'))
    out = ROOT / f'CorBo/validation/{a.tag}_editor.tsv'
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['camada', 'id', 'decisao', 'gold_antes', 'correcao', 'antes', 'depois'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(log)
    print('gravado:', out.relative_to(ROOT), *(str(p.relative_to(ROOT)) for p in textos))


if __name__ == '__main__':
    main()
