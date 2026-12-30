#!/usr/bin/env python3
"""Inventário dos textos do CorBo: uma linha por texto, com os metadados.

Gera CorBo_vNext/metadata/texts.tsv a partir do índice público
(docs/data/corbo-units.json) e da camada anotada (CorBo.conllu).

O que o script sabe (contagens, títulos, falantes e datas já presentes nas
fontes) entra pré-preenchido, com status "rascunho". Os campos que só o autor
conhece ficam vazios. Se o arquivo já existe, os valores preenchidos à mão são
mantidos: o script só atualiza as colunas de contagem e acrescenta textos novos.

Uso:
    python3 scripts/build_text_inventory.py            # simulação: resumo
    python3 scripts/build_text_inventory.py --apply    # grava o TSV
"""
import argparse
import collections
import csv
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNITS = ROOT / 'docs/data/corbo-units.json'
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
OUT = ROOT / 'CorBo_vNext/metadata/texts.tsv'

COLUMNS = [
    'text_id', 'camada', 'grupo', 'colecao', 'titulo',
    'unidades', 'tokens', 'primeira_unidade', 'ultima_unidade', 'sentencas_conllu',
    'narrador_autor', 'outros_participantes', 'comunidade', 'data',
    'coletor', 'transcritor', 'tradutor', 'modalidade', 'genero',
    'referencia', 'licenca', 'consentimento', 'restricoes', 'notas', 'status',
]
# Colunas recalculadas a cada execução; as demais são do autor depois da 1.ª.
COMPUTED = {'camada', 'grupo', 'colecao', 'unidades', 'tokens',
            'primeira_unidade', 'ultima_unidade', 'sentencas_conllu'}

WORD = re.compile(r'\w', re.UNICODE)


def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-').upper()


def collection_code(u):
    """Sigla da coleção tirada do ID da primeira unidade (BOR-CORBO-ENC2-… → ENC2)."""
    i = u['id']
    if i.startswith('BOR-CORBO-'):
        parts = i.split('-')
        code = parts[2]
        if not SPLIT_BY.get(u['collection']) and parts[3].isalpha():
            code += '-' + parts[3]
        return code
    if i.startswith('AT_'):
        return 'AT-' + slug(i.split('_')[1])
    return re.match(r'[A-Za-z]+', i).group(0).upper()


# Como dividir cada coleção em textos: campo do índice que separa os textos.
SPLIT_BY = {
    'Enciclopédia Bororo II': 'lenda',
    'Enciclopédia Bororo III': 'canto',
    'Boe Eke Roia': 'clan',
    'Aroe Etawujedu': 'ritual',
    'Cantos fúnebres': 'work',
    'Cantos festivos': 'work',
    'Oieigo': 'text',
    'Boe Ero': 'section',
    'Nonato 2008': 'text',
    'Saberes Indígenas na Escola': 'text',
    'Bakaru Maiwu': 'book',
    'Pao Kurirewu Bataru Kurirewu': 'book',
}

# O que já se sabe por coleção (vem do collections.tsv, das fontes e do
# arquivo de contexto do projeto). Tudo fica com status "rascunho".
KNOWN = {
    'Aroe Etawujedu': dict(comunidade='Meruri', data='1980–1986', modalidade='oral', genero='descrição de ritual',
                           referencia='Ochoa Camargo, Gonçalo. Aroe Etawujedu: descrição de alguns rituais Bororo. Meruri, 1980–1986 (inédito; cópia de 2015)'),
    'Cantos fúnebres': dict(coletor='Pe. Gonçalo Ochoa Camargo', modalidade='canto', genero='canto fúnebre',
                            referencia='Ochoa Camargo, Gonçalo. Cantos Bororo II: cantos fúnebres. Meruri, 1978–2007 (inédito)'),
    'Cantos festivos': dict(coletor='Pe. Gonçalo Ochoa Camargo', modalidade='canto', genero='canto festivo',
                            referencia='Ochoa Camargo, Gonçalo. Cantos Bororo III: cantos festivos. Meruri, 1982–2006 (inédito)'),
    'Oieigo': dict(coletor='Pe. Gonçalo Ochoa Camargo', genero='canto festivo (Oieigo)',
                   referencia='Ochoa Camargo, Gonçalo. Cantos Bororo: Oieigo. Meruri (inédito)'),
    'Boe Eke Roia': dict(narrador_autor='Frederico Coqueiro (letra) e Antônio Kanajó Brame (canto)',
                        modalidade='canto', genero='canto clânico',
                        referencia='Ochoa Camargo, Gonçalo. Boe Ekeroia: letras dos cantos clânicos Bororo. Meruri, 2007 (inédito)'),
    'Bakaru Maiwu': dict(tradutor='Pe. Ochoa Camargo e membros da comunidade de Meruri',
                         modalidade='escrito (tradução)', genero='texto bíblico',
                         referencia='Ochoa Camargo (1992), Bakaru Maiwu'),
    'Pao Kurirewu Bataru Kurirewu': dict(modalidade='escrito (tradução)', genero='texto bíblico',
                                         referencia='Wycliffe Bible Translators (2019)',
                                         licenca='CC BY-NC-ND 4.0'),
    'Noções de Catecismo': dict(modalidade='escrito', genero='catecismo (perguntas e respostas)',
                                referencia='Missão Salesiana, Noções de Catecismo em lingua Boróro, Cuyabá: Calhão & Filho, 1919',
                                data='1919'),
    'Saberes Indígenas na Escola': dict(modalidade='escrito', referencia='Adugoenau, Félix Rondon (org.), Saberes Indígenas na Escola, vol. 1 (Bororo), EdUFMT, 2019'),
    'Nonato 2008': dict(coletor='Rafael Bezerra Nonato', modalidade='oral',
                        referencia='Nonato (2008), dissertação de mestrado, UNICAMP, Apêndice 3'),
    'Boe Ero': dict(referencia='Boe Ero – Vida Bororo'),
    'Pemo–Coqueiro': dict(comunidade='Meruri', data='1974'),
}
for book in ['1 Reis', '1 Samuel', '1–2 Crônicas', '2 Reis', '2 Samuel', 'Esdras', 'Ester',
             'Josué', 'Judite', 'Juízes', 'Rute']:
    KNOWN[book] = dict(tradutor='Pe. Ochoa Camargo e membros da comunidade de Meruri',
                       modalidade='escrito (tradução)', genero='texto bíblico')


# Textos preparados em CorBo_vNext/texts que ainda não entram no índice do site.
UNPUBLISHED = [
    dict(path='CorBo_vNext/texts/paulinho/paulinho_interlinear.tsv', text_id='BOR-TXT-PAU',
         colecao='Texto do Paulinho', titulo='História da Corujinha (texto do Paulinho)'),
]


def unpublished_texts():
    out = collections.OrderedDict()
    for e in UNPUBLISHED:
        with open(ROOT / e['path'], encoding='utf-8') as f:
            units = list(csv.DictReader(f, delimiter='\t'))
        out[e['text_id']] = dict(
            text_id=e['text_id'], camada='preparado, fora do site', grupo='',
            colecao=e['colecao'], titulo=e['titulo'], unidades=len(units),
            tokens=sum(1 for u in units for w in (u.get('reviewed') or u['source']).split() if WORD.search(w)),
            primeira_unidade=units[0]['id'], ultima_unidade=units[-1]['id'], sentencas_conllu=0,
            notas=f"arquivo: {e['path']}")
    return out


def text_key(u):
    by = SPLIT_BY.get(u['collection'])
    return (u['collection'], str(u.get(by)) if by else '')


def documentary_texts():
    units = json.load(open(UNITS, encoding='utf-8'))
    texts = collections.OrderedDict()
    for u in units:
        k = text_key(u)
        t = texts.get(k)
        if t is None:
            coll, part = k
            title = u.get('title') if SPLIT_BY.get(coll) in ('lenda', 'canto', 'text', 'section') else None
            if SPLIT_BY.get(coll) == 'book':
                title = u.get('book')
            t = texts[k] = dict(
                text_id='', camada='documental', grupo=u['group'], colecao=coll,
                titulo=title or (coll if not part else f'{coll} {part}'),
                unidades=0, tokens=0, primeira_unidade=u['id'], ultima_unidade=u['id'],
                sentencas_conllu=0, narrador_autor=u.get('speaker') or '',
                comunidade=u.get('section') if coll == 'Saberes Indígenas na Escola' else '',
            )
            t.update({c: v for c, v in KNOWN.get(coll, {}).items() if not t.get(c)})
            t['_code'] = collection_code(u)
            if SPLIT_BY.get(coll) == 'book':
                part = u['id'].split('-')[3]
            t['_part'] = part
        t['unidades'] += 1
        t['tokens'] += sum(1 for w in (u.get('b') or '').split() if WORD.search(w))
        t['ultima_unidade'] = u['id']
    for t in texts.values():
        part = t.pop('_part')
        t['text_id'] = f"BOR-TXT-{t.pop('_code')}" + (f'-{slug(part)}' if part else '')
    return texts


def conllu_groups():
    """Agrupa as sentenças anotadas por texto de origem."""
    groups = collections.OrderedDict()
    sid = None
    for line in open(CONLLU, encoding='utf-8'):
        if line.startswith('# sent_id ='):
            sid = line.split('=', 1)[1].strip()
            src = None
            key = None
            if sid.startswith('nonato2008-a3-'):
                key = ('Nonato 2008', {'pesc': '1', 'agri': '2', 'anta': '3', 'pesq': '4'}[sid.split('-')[2]])
            elif sid.startswith('nonato2008-a2'):
                key = ('nonato-a2', None)  # resolvido pelo # source
            elif sid.startswith('hm-'):
                key = ('historia-mitica', None)  # resolvido pelo # source
            elif sid.startswith('boe_ero_'):
                key = ('Boe Ero', str(int(sid.split('_')[2])))
            elif sid.startswith('NT-OCH-Mc'):
                key = ('Bakaru Maiwu', 'MARCOS')
            elif sid.startswith('AdugoBiri') or sid.startswith('ritual-onca'):
                key = ('Adugo Biri', '')
            elif sid.startswith('Jussila'):
                key = ('anotada', 'Jussila')
            elif sid.startswith('dic_'):
                key = ('anotada', 'dic')
            elif sid.startswith('criação'):
                key = ('anotada', 'criação')
            elif 'FFG' in sid:
                key = ('anotada', 'FFG-FW')
            else:
                key = ('anotada', 'numérico')
            cur = key
        elif line.startswith('# source =') and sid and sid.startswith('nonato2008-a2'):
            s = line.split('Apêndice 2,', 1)[-1].strip()
            s = re.sub(r',\s*ref\..*', '', s)
            cur = ('nonato-a2', s)
        elif line.startswith('# source =') and sid and sid.startswith('hm-'):
            cur = (line.split('=', 1)[1].strip(), '')
        elif line.strip() == '' and sid:
            groups[cur] = groups.get(cur, 0) + 1
            sid = None
    return groups


def build():
    texts = documentary_texts()
    rows = collections.OrderedDict((t['text_id'], t) for t in texts.values())
    by_key = {k: t for k, t in texts.items()}
    extra = collections.OrderedDict()
    a2_ids = {}
    for (coll, part), n in conllu_groups().items():
        if coll in ('anotada', 'nonato-a2'):
            if coll == 'nonato-a2':
                date = re.match(r'([\d.~]+u?)', part or '')
                tid = a2_ids.setdefault(part, f'BOR-TXT-NON08-A2-{len(a2_ids) + 1:02d}')
                m = re.search(r'([A-ZÁÉ]\w+(?: Meri)?) e Rafael|Rafael e (\w+)', part)
                who = [(m.group(1) or m.group(2)).replace('Dario', 'Dário')] if m else []
                row = extra.setdefault(tid, dict(
                    narrador_autor=', '.join(who),
                    text_id=tid, camada='anotada', grupo='Documentary texts',
                    colecao='Nonato 2008 (Apêndice 2)', titulo=f'Sessão {part}',
                    unidades='', tokens='', primeira_unidade='', ultima_unidade='', sentencas_conllu=0,
                    data=(date.group(1).rstrip('u').replace('.', '-').replace('-~10', '-10 (aprox.)') if date else ''),
                    coletor='Rafael Bezerra Nonato', modalidade='oral',
                    genero='elicitação' if 'história' not in part else 'narrativa',
                    referencia='Nonato (2008), dissertação de mestrado, UNICAMP, Apêndice 2',
                    notas=f'participantes no original: {part}'))
            else:
                tid = 'BOR-TXT-ANOT-' + slug(part)
                row = extra.setdefault(tid, dict(
                    text_id=tid, camada='anotada', grupo='Camada anotada', colecao='Camada anotada',
                    titulo={'Jussila': 'Narrativas de Jussila', 'dic': 'Grupo dic_ (exemplos)',
                            'criação': 'Grupo criação-', 'FFG-FW': 'Trabalho de campo de FFG (FFG-FW, FWFFG)',
                            'numérico': 'Grupo numérico (NNN-N)'}[part],
                    unidades='', tokens='', primeira_unidade='', ultima_unidade='', sentencas_conllu=0,
                    narrador_autor='Jussila' if part == 'Jussila' else '',
                    coletor='Fabrício Ferraz Gerardi' if part in ('Jussila', 'FFG-FW') else '',
                    notas='origem a confirmar (ver CorBo/validation/sent_id_groups.tsv)'
                          if part in ('dic', 'criação', 'numérico') else ''))
            row['sentencas_conllu'] += n
        else:
            t = by_key.get((coll, part))
            if t is None and coll == 'Bakaru Maiwu':
                t = next((x for (c, p), x in by_key.items() if c == coll and p.upper() == part), None)
            if t is not None:
                t['sentencas_conllu'] += n
                t['camada'] = 'documental e anotada'
    rows.update(extra)
    rows.update(unpublished_texts())
    for r in rows.values():
        r.setdefault('status', 'rascunho')
        if not r.get('status'):
            r['status'] = 'rascunho'
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    rows = build()
    old = {}
    if OUT.exists():
        with open(OUT, encoding='utf-8') as f:
            old = {r['text_id']: r for r in csv.DictReader(f, delimiter='\t')}
    for tid, r in rows.items():
        if tid in old:
            for c in COLUMNS:
                if c not in COMPUTED and old[tid].get(c):
                    r[c] = old[tid][c]
    gone = [t for t in old if t not in rows]
    c = collections.Counter(r['camada'] for r in rows.values())
    print(f'{len(rows)} textos: ' + ', '.join(f'{k} {v}' for k, v in c.items()))
    print(f'novos em relação ao arquivo: {sum(1 for t in rows if t not in old)}; ausentes agora: {len(gone)}')
    for t in gone:
        print('  AUSENTE (mantido no arquivo):', t)
    if a.apply:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with open(OUT, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, COLUMNS, delimiter='\t', extrasaction='ignore', lineterminator='\n')
            w.writeheader()
            for r in rows.values():
                w.writerow({k: r.get(k, '') for k in COLUMNS})
            for t in gone:
                w.writerow(old[t])
        print('gravado:', OUT.relative_to(ROOT))


if __name__ == '__main__':
    main()
