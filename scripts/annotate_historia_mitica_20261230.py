#!/usr/bin/env python3
"""História mítica: anotação automática (silver) das frases que ainda não estavam no CorBo.conllu.

Pedido de FFG (30/12/2026): "nada repetido deve entrar; frases sem anotações devem ganhá-las". Textos: as narrativas do
Bororo_Corpus.zip, na forma em que estão no índice público (coleções de COLECOES).

- Uma frase só entra se o texto (sem pontuação nem maiúsculas) não existe no CorBo.conllu nem antes neste lote.
- FORM = texto do site, sem aspas nem travessões; divisões já decididas por FFG (*boe ji*, *boe bo*, *boe ei*, *ji tu*, *iera ji*…).
  O texto do site fica em `# text_source` quando difere. Indicações entre parênteses em português vão para `# note`.
- `# text_por` só quando a tradução tem o mesmo número de frases do trecho; senão a tradução do trecho inteiro fica em
  `# text_por_trecho`, para alinhar na revisão.
- Análise: UDPipe treinado no CorBo (scripts/train_udpipe_corbo.py) e as tabelas de annotate_nonato_2008.py (forma com uma só
  análise no gold; `Morph=` de análise manual única). -reu é consultado como -rewu (`LookupForm=`). Formas novas: `AutoLowConf=Yes`.
- Tudo leva `Auto=` e `# auto_annotation`: vai para o silver até a revisão de FFG.

Uso: python3 scripts/build_corpus_indexes.py
     python3 scripts/annotate_historia_mitica_20261230.py --model corbo.udpipe [--apply]
Depois: validate_conllu.py e split_gold_silver.py.
"""
import argparse
import collections
import csv
import json
import re
import tempfile
import unicodedata
from pathlib import Path

import annotate_nonato_2008 as N
import apply_doge_ligado_20261230 as doge
import build_boe_ekeroia as B
import build_cantos_ochoa as C
import fix_fila_editor_ekeroia_20261228 as F
import fix_fila_editor_nure_20261230 as nure
import import_historia_mitica_20261230 as H

ROOT = B.ROOT
COLECOES = ['História Mítica', 'Pemo–Coqueiro', 'Aijedoge', 'Aroeceba', 'Arua Bororo', 'Arua Bororo II', 'Bakororodoge',
            'Façanha Bakororogode', 'Gêmeos Bakororodoge', 'Barujauwo', 'Ipare Ewororo', 'Jakomea Jiwu', 'Primeiras Andanças',
            'Parijura mata o monstro Butoriku', 'Cirilo Discurso', 'História de Aije e o funeral bororo']
LOG = ROOT / 'CorBo/validation/historia_mitica_anotacao_20261230.tsv'
STATUS = 'anotação automática (UDPipe treinado no CorBo.conllu); pendente de revisão manual'
FIM = re.compile(r"(?<=[.!?…])\s+(?=[\"“‘'’(\-–]*\s*[A-ZÁÉÍÓÚÂÊÔÃÕÇ])")
SEP = [(re.compile(rf'\b({a})\b'), b) for a, b in (('boeji', 'boe ji'), ('Boeji', 'Boe ji'), ('boebo', 'boe bo'), ('Boebo', 'Boe bo'))]


def chave(s):
    """frase sem pontuação, acentos nem variação de grafia (y/u, -reu/-rewu, tch/c)"""
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    s = s.replace('reu', 'rewu').replace('y', 'u').replace('tch', 'c')
    return ''.join(re.findall(r'[^\W\d_]+', s))


def lemas_dominantes(corpo):
    """(forma, UPOS, FEATS) -> lema usado em 90% ou mais das ocorrências manuais (mínimo 5)"""
    seen = collections.defaultdict(collections.Counter)
    for line in corpo.split('\n'):
        c = line.split('\t')
        if len(c) == 10 and c[0].isdigit() and c[3] != 'PUNCT' and 'Auto' not in c[9]:
            seen[c[1].casefold(), c[3], c[5]][c[2]] += 1
    out = {}
    for k, v in seen.items():
        lem, q = v.most_common(1)[0]
        if sum(v.values()) >= 5 and q >= .9 * sum(v.values()):
            out[k] = lem
    return out


SIGLA = re.compile(r'\b(?:Bok|Bak|Bad|Paiw|Iw|Ar|Ap|Ec|Cer|Ceb|Cob|Boiad|Coreug|O Cer|Cerae|Ecerae|Iwagudu|Cebegiwu|Cobugiwu|Boiadowu|Paiwoedu)\b', re.I)
ESTRANHO = {'j™': 'ji', '™': '', '\\\\': '', '|': '', '¨': '', 'Oi1': 'Oi!'}


def indicacao(x):
    """parêntese que não faz parte da frase: sigla de clã, repetição, tradução ou explicação"""
    x = x.strip()
    return '=' in x or not x or bool(re.fullmatch(r'[\dn]+\s*[xXvV]?\s*[0.]?', x)) or bool(SIGLA.search(x)) or H.pt(x) > .3 or \
        bool(re.fullmatch(r'(?i)(?:kiedu|paiwedu|iwagudu|aroroedu|apiboregedu|badojeba|bokodori eceraedu|baadojeba)( \w+)?', x))


def marca(l):
    """troca as indicações por ⟦k⟧, para a sigla não partir a frase; devolve (linha, indicações)"""
    ind = []

    def f(m):
        if not indicacao(m[1]):
            return m[0]
        ind.append(m[0])
        return f' ⟦{len(ind) - 1}⟧ '
    return re.sub(r'\(([^()]*?)[)}]', f, l), ind


def limpa(s):
    """grafia da camada anotada: sem aspas nem travessões, com as divisões já decididas"""
    s = re.sub(r'⟦\d+⟧', ' ', s)
    s = re.sub(r'\(\s*\d+\s*[xXvV]?\.?\s*$', '', s)
    for a, b in ESTRANHO.items():
        s = s.replace(a, b)
    s = re.sub(r'[“”"«»{}]', '', s).replace('…', '...').replace('’', "'").replace('‘', "'").replace('`', "'").replace('´', "'")
    s = re.sub(r'\bl(?=[aeioubcdgjkmnprtw])', 'I', s)          # digitalização: "lcare" = Icare (o bororo não tem l)
    s = re.sub(r'(?<=[^\W\d_])-\s+(?=[a-z])', '', s)           # palavra partida no fim da linha
    s = re.sub(r'^\s*\d+\s*[.\-)]*\s*|(?<=[.!?])\s*\d+(?=\s|$)|\s\d+\s*[xXv](?=\W|$)', ' ', s)
    s = re.sub(r'(^|[\s:.!?,])[-–—]+(?=\s|[^\W\d_]|$)', r'\1 ', s)
    s = re.sub(r"(?<=[^\W\d_])-(?=\s|$)", '', s)
    s = re.sub(r"(?<=[.!?,;:])(?=[^\W\d_'])", ' ', s)
    s = B.squeeze(re.sub(r'\s+([.,;:!?])', r'\1', s))
    s = re.sub(r'\.{4,}', '...', re.sub(r'(?<!\.)\.\.(?!\.)', '.', s))
    s, _ = F.regras(s)
    s = C.JI.sub(r'\1 ji', s)
    for a, b in C.MAIS:
        s = a.sub(lambda m: b[0].upper() + b[1:] if m[0][0].isupper() else b, s)
    for a, b in SEP:
        s = a.sub(b, s)
    s = re.sub(r'(?<=[^\W\d_])rewuji\b', 'rewu ji', re.sub(r'\b([Mm])otoji\b', r'\1oto ji', s))
    return B.squeeze(nure.texto(doge.trocar(s)))


def corta(s):
    return [x.strip() for x in FIM.split(s) if x.strip()]


def junta(fs):
    """"Ca!" e outras frases de uma palavra ficam com a seguinte (a última, com a anterior)"""
    out, i = [], 0
    while i < len(fs):
        j = i + 1
        while j < len(fs) and len(B.words(' '.join(fs[i:j]))) < 2:
            j += 1
        x = ' '.join(fs[i:j])
        if out and len(B.words(x)) < 2:
            out[-1] += ' ' + x
        else:
            out.append(x)
        i = j
    return out


def frases(u):
    """(texto original, tradução alinhada, tradução do trecho, indicações) de cada frase da unidade"""
    b = [x.strip() for x in u['b'].replace('\\n', '\n').split('\n') if x.strip()]
    p = [x.strip() for x in (u.get('p') or '').replace('\\n', '\n').split('\n') if x.strip()]
    marcadas = [marca(x) for x in b]
    seg = [([y for y in corta(x)], ind) for x, ind in marcadas]
    ptl = [corta(marca(x)[0]) for x in p]
    res = []

    def par(fs, ind, tr, trecho):
        if tr is not None and len(fs) != len(tr):
            fs, tr = junta(fs), junta(tr)
        elif tr is not None:
            k, a, c = 0, [], []
            for f in junta(fs):                                # a tradução acompanha as frases juntadas
                n = 0
                while k + n < len(fs) and len(' '.join(fs[k:k + n])) < len(f):
                    n += 1
                a.append(f); c.append(' '.join(tr[k:k + n])); k += n
            fs, tr = a, c
        else:
            fs = junta(fs)
        ok = tr is not None and len(fs) == len(tr)
        volta = lambda s: re.sub(r' ?⟦(\d+)⟧ ?', lambda m: f' {ind[int(m[1])]} ', s)
        for i, f in enumerate(fs):
            res.append((B.squeeze(volta(f)), re.sub(r'\s*⟦\d+⟧\s*', ' ', tr[i]) if ok else '', '' if ok else trecho,
                        [ind[int(k)].strip('(){}') for k in re.findall(r'⟦(\d+)⟧', f)], f))
    if len(b) == len(p):
        for (fs, ind), tr, t in zip(seg, ptl, p):
            par(fs, ind, tr, t)
    else:
        todas, inds = [], []
        for fs, ind in seg:
            todas += [re.sub(r'⟦(\d+)⟧', lambda m: f'⟦{int(m[1]) + len(inds)}⟧', f) for f in fs]
            inds += ind
        par(todas, inds, [y for t in ptl for y in t] if p else None, ' '.join(p))
    return res


def consulta(f, formas):
    g = re.sub(r'reu(?=(?:ge|re|gere|gei)?$)', 'rewu', f)
    return g if g != f and f.casefold() not in formas and g.casefold() in formas else f


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--model')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    corpo = N.CONLLU.read_text(encoding='utf-8')
    blocos = [b for b in corpo.split('\n\n') if b.strip() and '\n# sent_id = hm-' not in '\n' + b]
    vistas = {}
    for b in blocos:
        m, t = re.search(r'^# sent_id = (.*)$', b, re.M), re.search(r'^# text = (.*)$', b, re.M)
        if t:
            vistas.setdefault(chave(t[1]), m[1])
    # as tabelas saem só da parte antiga do corpus, para que reexecutar dê o mesmo resultado
    antigo = Path(tempfile.mkdtemp()) / 'antigo.conllu'
    antigo.write_text('\n\n'.join(blocos) + '\n\n', encoding='utf-8')
    formas, dominante = N.corpus_forms(antigo), lemas_dominantes('\n\n'.join(blocos))
    n, lote, log = collections.Counter(), [], []
    U = json.loads((ROOT / 'docs/data/corbo-units.json').read_text(encoding='utf-8'))
    for u in sorted((u for u in U if u['collection'] in COLECOES), key=lambda u: COLECOES.index(u['collection'])):
        k = 0
        for orig, por, trecho, notas, cru in frases(u):
            txt = limpa(cru)
            ws = [w for w in B.words(txt)]
            k += 1
            base = dict(sent_id=f"hm-{u['id'].removeprefix('BOR-CORBO-')}-{k}", unidade=u['id'], colecao=u['collection'], texto=txt)
            if not ws:
                motivo = 'sem palavras'
            elif H.pt(txt) > .45 and len(ws) > 1 or re.search(r'\b(respondeu|disse|falou|aqui|acariciou)\b', txt, re.I):
                motivo = 'português'
            elif chave(txt) in vistas:
                motivo = 'repetida'
                base['repete'] = vistas[chave(txt)]
            else:
                motivo = 'anotada'
                vistas[chave(txt)] = base['sent_id']
                lote.append(base | dict(orig=B.squeeze(orig), por=B.squeeze(re.sub(r'^\s*[-–]\s*', '', por)), trecho=B.squeeze(trecho), notas=notas, u=u))
            n[motivo] += 1
            n[u['collection'], motivo] += 1
            log.append(base | {'situacao': motivo})
    toks = [N.tokenize(x['texto']) for x in lote]
    print({k: v for k, v in n.items() if isinstance(k, str)}, sum(map(len, toks)), 'tokens;',
          sum(bool(x['por']) for x in lote), 'com tradução alinhada,', sum(bool(x['trecho']) for x in lote), 'com a do trecho')
    for c in COLECOES:
        print(f"  {c:38} anotadas {n[c, 'anotada']:5}  repetidas {n[c, 'repetida']:4}  português {n[c, 'português']:3}")
    if not a.model:
        return lote, toks
    from ufal.udpipe import Model
    model = Model.load(a.model)
    N.lookup_form = lambda f, _o=N.lookup_form: consulta(_o(f), formas)
    parsed = N.parse_udpipe(model, toks)
    gold, morph, st, out = N.gold_table(N.GOLD), N.morph_table(antigo), collections.Counter(), []
    for x, tk, ud in zip(lote, toks, parsed):
        u = x['u']
        meta = [f"# sent_id = {x['sent_id']}", f"# text = {x['texto']}"]
        if x['por']:
            meta.append(f"# text_por = {x['por']}")
        elif x['trecho']:
            meta.append(f"# text_por_trecho = {x['trecho']}")
        if x['orig'] != x['texto']:
            meta.append(f"# text_source = {x['orig']}")
        meta += [f"# source = {u['collection']}", f"# source_unit = {u['id']}"]
        if x['notas']:
            meta.append('# note = indicações da fonte: ' + '; '.join(x['notas']))
        meta += [f'# auto_annotation = {STATUS}', f'# auto_fields = {N.FIELDS_ALL}' + (',text_por' if x['por'] else ''), f'# auto_tokens = {len(tk)}/{len(tk)}']
        assert len(tk) == len(ud), x['texto']
        for i, (form, v) in enumerate(zip(tk, ud), 1):
            lem, upos, xpos, feats, head, dep = v[2:8]
            feats = feats.replace('PronType=Plur', 'PronType=Prs')  # o modelo foi treinado antes de apply_tagi_prontype
            busca = N.lookup_form(form)
            g = gold.get(form.casefold()) or gold.get(busca.casefold())
            if g and upos != 'PUNCT':
                st['gold_override'] += (lem, upos, xpos, feats) != g
                lem, upos, xpos, feats = g
                st['gold-unico'] += 1
            d = dominante.get((form.casefold(), upos, feats))
            if d and d != lem:
                lem = d
                st['lema dominante'] += 1
            if lem in ('_', ''):
                lem = form
            campos, misc = ['lemma', 'upos', 'xpos', 'feats', 'head', 'deprel'], []
            mv = morph.get((form.casefold(), lem.casefold(), upos))
            if mv:
                misc.append(f'Morph={mv}'); campos.append('morph'); st['morph'] += 1
            misc.insert(0, 'Auto=' + '+'.join(campos))
            if busca != form:
                misc.append(f'LookupForm={busca}')
            if upos != 'PUNCT' and form.casefold() not in formas and busca.casefold() not in formas:
                misc.append('AutoLowConf=Yes'); st['formas novas'] += 1
            st['tokens'] += 1
            meta.append('\t'.join([str(i), form, lem, upos, xpos, feats, head, dep, '_', '|'.join(misc)]))
        out.append('\n'.join(meta))
    print(dict(st))
    if not a.apply:
        print('Simulação: nada gravado (use --apply).')
        return
    base = corpo if '# sent_id = hm-' not in corpo else corpo[:corpo.index('# sent_id = hm-')]
    N.CONLLU.write_text(base.rstrip('\n') + '\n\n' + '\n\n'.join(out) + '\n\n', encoding='utf-8')
    N.write_tsv(LOG, log, ['sent_id', 'unidade', 'colecao', 'situacao', 'repete', 'texto'])
    print('gravado')


if __name__ == '__main__':
    main()
