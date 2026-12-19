#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mescla no CorBo.conllu uma nova rodada de revisão manual de FFG das frases de Nonato (2008).

FFG revisa as frases de Nonato num editor, sobre nonato2008_anotado.conllu (só sent_id, text, text_por e as dez
colunas; MISC sem Auto=). O CorBo.conllu tem mais do que isso (Auto=, Morph=, LookupForm, metadados de Nonato) e
recebeu regras depois da integração (17/12/2026). Por isso a mescla é em três vias, por sentença:

  base  B = CorBo_vNext/annotations/nonato-2008/nonato2008_anotado.conllu (a versão anterior de FFG, no repositório)
  FFG   F = a versão nova de FFG (argumento)
  atual H = CorBo/Corpus_Files/CorBo.conllu

B e F passam antes pelas regras da integração (integrate_nonato_2008.py): traços com "|" faltando separados e
ordenados; XPOS vt > vc com Number=Sing|Person=1|Voice=Cau; ü > u, ö > o, û > u em FORM, LEMMA e # text.

Sentença em que F = B: nada muda. Nas outras:
  * # text e # text_por: os de F quando FFG os mudou; os demais comentários ficam os de H. # auto_fields e
    # auto_tokens são recalculados; # auto_annotation fica (a sentença continua silver até FFG decidir).
  * Tokens: B e H se alinham pela posição (as formas são conferidas; se divergirem, a sentença é recusada e vai
    para o registro); B e F se alinham pela forma (difflib, minúsculas).
  * Token de F alinhado a B, célula a célula (LEMMA, UPOS, XPOS, FEATS, DEPREL; HEAD comparado pelo token apontado):
      F = B  -> vale H (inclui regras posteriores à integração)
      F != B -> vale F, e o campo sai do Auto= desse token (conta como manual)
    MISC: o de H, sem os campos mudados por FFG no Auto=.
  * Token de F sem par em B (retokenização de FFG): as colunas de F, MISC "_" (manual).
  * HEAD que em H aponta para um token que FFG apagou: o de F.

Uso:
  python3 scripts/merge_nonato_2008_ffg.py /caminho/nonato2008_anotado.conllu            # simulação
  python3 scripts/merge_nonato_2008_ffg.py /caminho/nonato2008_anotado.conllu --apply    # grava
--apply: grava o CorBo.conllu, troca nonato2008_anotado.conllu pela versão nova de FFG (a base da próxima rodada) e
grava o registro CorBo/validation/nonato2008_revisao_ffg_<data>.tsv (uma linha por mudança) e a lista de sentenças
em que # text e tokens divergem (…_texto_tokens.tsv, coluna `decisao` para FFG).
Depois: validate_conllu.py e split_gold_silver.py.
"""
import argparse, collections, csv, datetime, difflib, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
BASE = ROOT / 'CorBo_vNext/annotations/nonato-2008/nonato2008_anotado.conllu'
TREMA = str.maketrans({'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'û': 'u'})
COLS = {2: 'lemma', 3: 'upos', 4: 'xpos', 5: 'feats', 7: 'deprel'}   # 6 = head, tratado à parte
NAMES = ['id', 'form', 'lemma', 'upos', 'xpos', 'feats', 'head', 'deprel', 'deps', 'misc']


def blocks(text):
    out = collections.OrderedDict()
    for b in text.split('\n\n'):
        if not b.strip():
            continue
        lines = [l for l in b.split('\n') if l]
        meta = [l for l in lines if l.startswith('#')]
        toks = [l.split('\t') for l in lines if not l.startswith('#')]
        sid = next(l.split('=', 1)[1].strip() for l in meta if re.match(r'#\s*sent_id\s*=', l))
        out[sid] = (meta, toks)
    return out


def fix_feats(f):
    if f == '_':
        return f
    f = re.sub(r'([a-z0-9])([A-Z][A-Za-z]*=)', r'\1|\2', f)
    return '|'.join(sorted(f.split('|'), key=str.lower))


def norm(meta, toks):
    m = [l.translate(TREMA) if re.match(r'#\s*text\s*=', l) else l for l in meta]
    t = []
    for x in toks:
        x = list(x) + ['_'] * (10 - len(x))
        x[1], x[2] = x[1].translate(TREMA), x[2].translate(TREMA)
        x[5] = fix_feats(x[5])
        if x[4] == 'vt' and x[5] == 'Number=Sing|Person=1|Voice=Cau':
            x[4] = 'vc'
        t.append(x)
    return m, t


def mget(meta, key):
    for l in meta:
        m = re.match(r'#\s*' + key + r'\s*=\s?(.*)$', l)
        if m:
            return m.group(1)
    return None


def mset(meta, key, val):
    out, done = [], False
    for l in meta:
        if re.match(r'#\s*' + key + r'\s*=', l):
            if val is not None and not done:
                out.append(f'# {key} = {val}')
            done = True
        else:
            out.append(l)
    if not done and val is not None:
        out.append(f'# {key} = {val}')
    return out


def word_rows(toks):
    return [t for t in toks if re.fullmatch(r'\d+', t[0])]


def align(a, b):
    """{índice em a: índice em b} para tokens de mesma forma (minúsculas)."""
    sm = difflib.SequenceMatcher(None, [t[1].lower() for t in a], [t[1].lower() for t in b], autojunk=False)
    return {i1 + k: j1 + k for op, i1, i2, j1, j2 in sm.get_opcodes() if op == 'equal' for k in range(i2 - i1)}


def misc_without(misc, fields):
    if misc == '_' or not fields:
        return misc
    out = []
    for kv in misc.split('|'):
        if kv.startswith('Auto='):
            keep = [f for f in kv[5:].split('+') if f not in fields]
            if keep:
                out.append('Auto=' + '+'.join(keep))
        elif kv.startswith('AutoLowConf=') and fields:
            continue   # a baixa confiança era do modelo; o campo agora é de FFG
        else:
            out.append(kv)
    return '|'.join(out) or '_'


def merge_sentence(sid, B, F, H, log):
    mb, tb = B
    mf, tf = F
    mh, th = H
    tb, tf, th = word_rows(tb), word_rows(tf), word_rows(th)
    if [t[1].lower() for t in tb] != [t[1].lower() for t in th]:
        log.append((sid, '', 'recusada', ' '.join(t[1] for t in tb), ' '.join(t[1] for t in th),
                    'formas de H diferentes da base: conferir à mão'))
        return None
    bf = align(tb, tf)                      # B -> F
    fb = {j: i for i, j in bf.items()}      # F -> B
    out = []
    for j, f in enumerate(tf):
        i = fb.get(j)
        if i is None:
            row = f[:9] + ['_']
            log.append((sid, f[1], 'token novo', '', ' '.join(f[1:8]), 'retokenização de FFG; manual'))
            out.append(row)
            continue
        b, h = tb[i], th[i]
        row = list(h)
        row[1] = f[1]
        changed = set()
        for c, name in COLS.items():
            if f[c] != b[c]:
                row[c] = f[c]
                changed.add(name)
                log.append((sid, f[1], name, h[c], f[c], 'FFG'))
        # HEAD pelo alvo: índice 1-based de B/H -> F
        def tgt(head, m):
            return 0 if head == '0' else (m.get(int(head) - 1, -1) + 1 if m.get(int(head) - 1) is not None else None)
        fb_head = tgt(b[6], bf)              # alvo de B, em numeração de F
        if str(fb_head) != f[6]:
            row[6] = f[6]
            changed.add('head')
            log.append((sid, f[1], 'head', h[6], f[6], 'FFG'))
        else:
            hh = tgt(h[6], bf)
            if hh is None:
                row[6] = f[6]
                log.append((sid, f[1], 'head', h[6], f[6], 'alvo de H apagado por FFG; vale F'))
            else:
                row[6] = str(hh)
        row[9] = misc_without(h[9], changed)
        out.append(row)
    for i, b in enumerate(tb):
        if i not in bf:
            log.append((sid, b[1], 'token apagado', ' '.join(th[i][1:8]), '', 'retokenização de FFG'))
    for k, row in enumerate(out, 1):
        row[0] = str(k)
    meta = list(mh)
    for key in ('text', 'text_por'):
        vb, vf = mget(mb, key), mget(mf, key)
        if vf is not None and vf != vb and vf != mget(mh, key):
            log.append((sid, '', '# ' + key, mget(mh, key) or '', vf, 'FFG'))
            meta = mset(meta, key, vf)
    # # auto_fields / # auto_tokens recalculados
    auto = [set(kv[5:].split('+')) for r in out for kv in r[9].split('|') if kv.startswith('Auto=')]
    n_auto = sum(1 for r in out if re.search(r'(^|\|)(Auto=|AutoLowConf=)', r[9]))
    order = ['lemma', 'upos', 'xpos', 'feats', 'head', 'deprel']
    fields = [x for x in order if any(x in a for a in auto)]
    if mget(meta, 'auto_fields') is not None or fields:
        meta = mset(meta, 'auto_fields', ','.join(fields) if fields else None)
    if mget(meta, 'auto_tokens') is not None:
        meta = mset(meta, 'auto_tokens', f'{n_auto}/{len(out)}' if n_auto else None)
    return meta, out


def text_mismatch(meta, toks):
    text = mget(meta, 'text') or ''
    words = re.sub(r'\s*([.,;:!?])', r' \1', text).split()     # espaço antes da pontuação não conta
    return words != [t[1] for t in toks]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ffg', type=Path)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    raw = CONLLU.read_text(encoding='utf-8')
    H = blocks(raw)
    B = {s: norm(*v) for s, v in blocks(BASE.read_text(encoding='utf-8')).items()}
    F = {s: norm(*v) for s, v in blocks(a.ffg.read_text(encoding='utf-8')).items()}
    if set(F) != set(B):
        raise SystemExit(f'sent_id diferentes entre a base e a versão nova: {sorted(set(F) ^ set(B))[:10]}')
    missing = [s for s in F if s not in H]
    if missing:
        raise SystemExit(f'sentenças de Nonato fora do CorBo.conllu: {missing[:10]}')
    log, new, changed = [], {}, []
    for s in F:
        if F[s] == B[s]:
            continue
        r = merge_sentence(s, B[s], F[s], H[s], log)
        if r is not None and (r[0] != H[s][0] or r[1] != word_rows(H[s][1])):
            new[s] = r
            changed.append(s)
    mism = [(s, mget(new[s][0], 'text'), ' '.join(t[1] for t in new[s][1])) for s in changed
            if text_mismatch(*new[s])]
    c = collections.Counter(x[2] for x in log)
    print(f'sentenças alteradas: {len(changed)}; mudanças: {dict(c)}')
    print(f'# text diferente dos tokens: {len(mism)}')
    for s, t, k in mism:
        print(f'  {s}\n    text:   {t}\n    tokens: {k}')
    if not a.apply:
        print('(simulação; use --apply para gravar)')
        return
    # reescreve só os blocos alterados, preservando o resto do arquivo byte a byte
    parts = raw.split('\n\n')
    for n, b in enumerate(parts):
        m = re.search(r'^#\s*sent_id\s*=\s*(\S+)', b, re.M)
        if m and m.group(1) in new:
            meta, toks = new[m.group(1)]
            parts[n] = '\n'.join(meta + ['\t'.join(t) for t in toks]).lstrip('\n') if not b.startswith('\n') \
                else '\n' + '\n'.join(meta + ['\t'.join(t) for t in toks])
    CONLLU.write_text('\n\n'.join(parts), encoding='utf-8')
    shutil.copyfile(a.ffg, BASE)
    d = datetime.date.today().strftime('%Y%m%d')
    with (ROOT / f'CorBo/validation/nonato2008_revisao_ffg_{d}.tsv').open('w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['sent_id', 'token', 'campo', 'antes', 'depois', 'origem'])
        w.writerows(log)
    with (ROOT / f'CorBo/validation/nonato2008_revisao_ffg_{d}_texto_tokens.tsv').open('w', encoding='utf-8',
                                                                                         newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['sent_id', 'text', 'tokens', 'decisao'])
        w.writerows([(s, t, k, '') for s, t, k in mism])
    print(f'gravado: {len(changed)} sentenças; base substituída pela versão nova de FFG')


if __name__ == '__main__':
    main()
