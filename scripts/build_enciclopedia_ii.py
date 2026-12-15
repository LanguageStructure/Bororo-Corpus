#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Enciclopédia Bororo, vol. II (Lendas): da transcrição marcada às tabelas da coleção.

Entrada:  CorBo_vNext/texts/enciclopedia-bororo-ii/transcricao/lendaNN.txt
Saída (na pasta da coleção):
  enciclopedia_ii_parallel.tsv      uma linha por frase: bororo (ortografia do CorBo) + tradução numerada
  enciclopedia_ii_interlinear.tsv   pares palavra/glosa por célula do original (forma impressa e normalizada)
  enciclopedia_ii_notas.tsv         notas de rodapé, com as frases que as chamam
  enciclopedia_ii_editorial.tsv     introdução, narrativa, variantes em prosa, cabeçalhos, legendas de fotos
  enciclopedia_ii_normalizacao.tsv  forma normalizada x impressa, ocorrências e se é atestada no CorBo
  enciclopedia_ii_lendaNN_paralelo.txt  linha bororo / linha portuguesa, como os *_paralelo.txt do corpus

Convenções (decisões de FFG, 25/11/2026):
  * o bororo é transcrito sem acentos e sem diacríticos subscritos (feito na própria transcrição);
  * texto paralelo = frase bororo + tradução numerada da Enciclopédia (não as glosas);
  * sem hífens e sem apóstrofos;
  * -u depois de vogal = sufixo -wu, também antes de sufixo (Kujagureu > Kujagurewu; Kurireu-re > Kurirewure);
  * hífens de formas bororo também saem dos títulos e textos em português (Kaiamo-doge > Kaiamodoge);
  * nure e rogu se ligam à palavra anterior (Boe nure > Boenure; nogedu rogu > nogedurogu).
A forma impressa (com hífens) fica preservada na coluna `source`.

Marcação da transcrição: @lenda N, @titulo, @pagina N, @intro, @narrativa,
@variante RÓTULO | NOTA, @texto TÍTULO BORORO | TÍTULO PT, @secao RÓTULO | NOTA,
@s N (frase), "bororo | glosa" (uma célula por linha; "(n)" = chamada de nota),
@titulo_trad, @secao_trad, @t N tradução, @n N nota, @foto legenda, @ciclo título de ciclo, @lacuna descrição de trecho ausente, @@ (fim de bloco).

Uso: python scripts/build_enciclopedia_ii.py [--check]
  --check  só confere a transcrição e mostra o resumo, sem gravar.
"""
from __future__ import annotations
import collections, csv, glob, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ortografia_pt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
COL = ROOT / 'CorBo_vNext/texts/enciclopedia-bororo-ii'
SRC = COL / 'transcricao'
PREFIX = 'BOR-CORBO-ENC2'
COLLECTION = 'Enciclopédia Bororo II'

NOTE = re.compile(r'\s*\((\d+)\)?')          # "(12)"; aceita "(12" sem fechar, como impresso
# -u depois de a, e, o vira -wu; depois de i, não (kakodiu, palavra da língua das lendas, fica como impressa).
VOWEL_U = re.compile(r'([aeo])u$', re.I)
# Ideofones e onomatopeias ficam como impressos (não recebem -wu).
NO_WU = {'peu', 'cou', 'pou', 'kau'}   # ideofones (f. nas notas da Enciclopédia)
# Segmentos que recebem -wu também em nomes próprios (FFG, 15/12/2026: kurireu > kurirewu em todo o corpus).
WU_IN_NAMES = {'kurireu'}
WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*[A-Za-z]|[A-Za-z]")


def norm_word(w: str, proper: bool = False) -> str:
    """-u depois de vogal vira -wu em cada segmento, também antes de sufixo
    (kurireu > kurirewu; kurireu-re > kurirewure); depois saem hífens e apóstrofos.
    Nomes próprios ficam como impressos, sem -wu (decisão de FFG, 26/11/2026), salvo os segmentos de WU_IN_NAMES
    (FFG, 15/12/2026: Aroia Kurireu > Aroia Kurirewu, Kurireu-re > Kurirewure)."""
    segs = [seg.replace("'", '') for seg in w.split('-')]
    if not proper:
        segs = [x if x.lower() in NO_WU else VOWEL_U.sub(r'\1wu', x) for x in segs]
    else:
        segs = [VOWEL_U.sub(r'\1wu', x) if x.lower() in WU_IN_NAMES else x for x in segs]
    return ''.join(segs)


# Hífens de formas bororo dentro de títulos e textos em português (traduções, narrativa, notas, glosas):
# saem também, assim como os apóstrofos (decisão de FFG, 26/11/2026; fica o d' do português: d'água), p. ex. Kaiamo-doge > Kaiamodoge, KAIAMO-DOGE JI-WU > KAIAMODOGE JIWU.
# Os hífens do português ficam: palavras com acento (cipó-imbé, sub-clã, vê-las), verbo + pronome
# (atiraram-se, salva-te, deixando-o) e compostos comuns (cana-de-vassoura, tatu-liso...).
HYPH = re.compile(r"[A-Za-zÀ-ÿ'’]+(?:-[A-Za-zÀ-ÿ'’]+)+")
PT_CLITICS = {'se', 'te', 'me', 'lo', 'la', 'los', 'las', 'lhe', 'lhes', 'nos', 'vos', 'na', 'no', 'o', 'a', 'os', 'as'}
PT_FIRST = {'cana', 'capim', 'chefe', 'formiga', 'formigas', 'oeste', 'semi', 'tatu', 'veado', 'veados',
            'araras', 'cachorros', 'arara', 'sem', 'bem', 'mal', 'guarda', 'beija', 'bem-te'}


# Compostos do português sem acento (gaita-colar, marmelada-de-cachorro, porta-voz): cada parte aparece ao menos
# duas vezes como palavra nas traduções e na prosa da Enciclopédia e nenhuma é forma bororo do CoNLL-U; de/da/do/dos/das
# só no meio. Mais alguns compostos com partes raras. Antes esses hífens saíam como os do bororo (GAITACOLAR).
PT_COMPOUNDS = {'tucum-da-mata', 'cupins-dos-campos', 'macacos-brancos', 'recem-fabricados', 'pacu-caranha',
                'alimento-canto', 'pombas-mulheres'}
PT_LINK = {'de', 'da', 'do', 'dos', 'das'}
_PT_VOCAB: dict = {}


def pt_vocab():
    if not _PT_VOCAB:
        pt, bor = {}, set()
        conllu = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
        if conllu.exists():
            for line in conllu.open(encoding='utf-8'):
                p = line.split('\t')
                if len(p) == 10 and p[0].isdigit():
                    bor.add(p[1].lower())
        for f in sorted(SRC.glob('lenda*.txt')):
            for ln in f.read_text(encoding='utf-8').splitlines():
                if ln.startswith('@t ') or (not ln.startswith('@') and '|' not in ln):
                    for w in re.findall(r'[a-zà-ÿ]+', ln.lower()):
                        pt[w] = pt.get(w, 0) + 1
        _PT_VOCAB.update(pt=pt, bor=bor)
    return _PT_VOCAB


def is_pt_compound(tok: str) -> bool:
    if not (tok.islower() or tok.isupper()):
        return False
    segs = tok.lower().split('-')
    if '-'.join(segs) in PT_COMPOUNDS:
        return True
    v = pt_vocab()
    for i, x in enumerate(segs):
        if x in PT_LINK and 0 < i < len(segs) - 1:
            continue
        if len(x) < 3 or x in v['bor'] or v['pt'].get(x, 0) < 2:
            return False
    return True


def is_portuguese_hyphen(tok: str) -> bool:
    segs = tok.lower().split('-')
    if re.search(r'[À-ÿ]', tok):
        return True
    if segs[0] in PT_FIRST:
        return True
    if is_pt_compound(tok):
        return True
    return len(segs[0]) >= 3 and any(x in PT_CLITICS for x in segs[1:])


APOS = re.compile(r"(?<![A-Za-zÀ-ÿ])([dD])['’](?=[A-Za-zÀ-ÿ])|(?<=[A-Za-zÀ-ÿ])['’](?=[A-Za-zÀ-ÿ])")


def strip_bororo_hyphens(text: str) -> str:
    """Hífens e apóstrofos de formas bororo saem; d'água e os hífens do português ficam."""
    t = HYPH.sub(lambda m: m.group(0) if is_portuguese_hyphen(m.group(0)) else m.group(0).replace('-', ''), split_to(contract(text or '')))
    return APOS.sub(lambda m: m.group(0) if m.group(1) else '', t)


# Contrações impressas com apóstrofo que se desfazem (decisões de FFG, 26/11/2026):
# Adugo-dog'ei > Adugodoge ei; Adugo-dog'ebo > Adugodoge ebo; Korog'ebo > Koroge ebo; arem'ei > areme ei;
# Bo'ei > Boe ji. Generalizado para consoante + 'ei / 'ebo (kugur'ei > kugure ei, batarareu-g'ei > batarareuge ei).
# Vogal + 'ei: ki'ei > kie ei; aro'ei > aroe ei (FFG, 01/12/2026, como na nota 18 da lenda 15); Aroro'e'bo > Aroroe ebo.
# e'bo depois de letra > e ebo (et-ore'bo > etore ebo; FFG, 01/12/2026).
CONTR = [
    (re.compile(r"\b(B)o'ei-boe\b", re.I), r"\1oe ji boe"),
    (re.compile(r"\b(B)o'ei\b", re.I), r"\1oe ji"),
    (re.compile(r"\b(A)roro'e'bo\b", re.I), r"\1roroe ebo"),              # Aroro'e'bo > Aroroe ebo, como ime'bo
    (re.compile(r"([b-df-hj-np-tv-z])'e'bo\b", re.I), r"\1e ebo"),          # awug'e'bo > awuge ebo, como im'e'bo
    (re.compile(r"([b-df-hj-np-tv-z])'(ei|ebo)\b", re.I), r"\1e \2"),
    (re.compile(r"([aiou])'ei\b", re.I), r"\1e ei"),                        # ki'ei > kie ei
    (re.compile(r"([a-z])e'bo\b", re.I), r"\1e ebo"),                        # et-ore'bo > etore ebo, como ime'bo
]
# 1.ª pessoa de aidu 'querer': i-aidu-re > itaidure, i-aidu-ka-re > itaidukare (FFG, 26/11/2026).
IT_PREFIX = re.compile(r"\b([Ii])-(aidu)", re.I)


def contract(t: str) -> str:
    t = IT_PREFIX.sub(r"\1t-\2", t or '')
    for rx, rep in CONTR:
        t = rx.sub(rep, t)
    return t


# Formas impressas que se separam na ortografia do CorBo (decisões de FFG, 26/11/2026).
# Chave: forma impressa em minúsculas, sem pontuação; valor: forma a usar antes da normalização.
SPLIT = {
    "ime'bo": "ime e'bo", "im'e'bo": "ime e'bo",          # (os) homens êles com
    "ipare'bo": "ipare e'bo", "ipar'e'bo": "ipare e'bo",   # (os) moços êles com
    "mano-to": "mano to",                                  # caeté em
    "boe-ji": "boe ji",                                    # FFG, 15/12/2026: boeji > boe ji
}
SPLIT_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*[A-Za-z]")
# Posposição -to escrita separada (FFG, 01/12/2026): pobo-to > pobo to; rogu-to > rogu to (rogu ligado à
# palavra anterior: nogedu rogu-to > nogedurogu to). Exceções: e-to "sua ida" (e- prefixo pessoal),
# a-wajiku-to (a conferir). -to seguido de -re fica ligado (du-to-re > dutore, FFG 01/12/2026); seguido de -wu
# separa-se como towu (baru-to-wu > baru towu: "re é diferente de wu", FFG 01/12/2026). Du-to-wo: a conferir.
TOWU_RE = re.compile(r"\b([A-Za-z][A-Za-z'\-]*[A-Za-z])-to-wu\b(?![\-'A-Za-z])")
# rogu-ce e rogu-ji: rogu ligado à palavra anterior, ce/ji separados (FFG, 01/12/2026: "-rogu ce, -rogu ji, -rogure").
ROGU_SEP = re.compile(r"\b(rogu)-(ce|ji)\b", re.I)
TO_RE = re.compile(r"\b([A-Za-z][A-Za-z'\-]*[A-Za-z])-to\b(?![\-'A-Za-z])")
NO_TO_SPLIT = {"e", "a-wajiku"}


def split_to(t: str) -> str:
    t = ROGU_SEP.sub(r'\1 \2', t)
    t = TOWU_RE.sub(lambda m: m.group(0) if m.group(1).lower() in NO_TO_SPLIT else m.group(1) + ' to-wu', t)
    return TO_RE.sub(lambda m: m.group(0) if m.group(1).lower() in NO_TO_SPLIT else m.group(1) + ' to', t)


def apply_split(t: str) -> str:
    def f(m):
        w = m.group(0); r = SPLIT.get(w.lower())
        if r is None:
            return w
        return r[0].upper() + r[1:] if w[0].isupper() else r
    return split_to(SPLIT_RE.sub(f, t))


# Formas que se escrevem ligadas à palavra anterior (decisão de FFG, 25/11/2026).
BOUND = {'nure', 'rogu'}
# rogu com sufixo também se liga (FFG, 01/12/2026): nogedu rogu-re > nogedurogure; rogu-to > ...rogu to;
# rogu-ce > ...rogu ce; rogu-ji > ...rogu ji. rogu-do e rogu-boe ficam ligados (a conferir).
BOUND_FORM = re.compile(r"^(nure|rogu(re|do|boe)?)$", re.I)
BOUND_IN = re.compile(r"([A-Za-z])\s+(nure|rogu(?:re|do|boe)?)\b")


def norm_text(t: str, at_start: bool = False, proper_seen: set | None = None, pt_names: set | None = None) -> str:
    """Normaliza uma célula. Palavra com maiúscula inicial é nome próprio (fica sem -wu), menos a primeira
    palavra quando a célula abre frase, citação ou período (at_start), que segue a regra do -wu mesmo que a
    forma apareça com maiúscula em português (FFG, 01/12/2026: "prefiro com -wu"; pt_names não é usado)."""
    t = apply_split(contract(t))
    first = [True]

    def f(m):
        w = m.group(0)
        is_first = first[0]; first[0] = False
        proper = w[0].isupper() and not (is_first and at_start)
        if proper and proper_seen is not None:
            proper_seen.add(w)
        return norm_word(w, proper)
    return BOUND_IN.sub(r'\1\2', WORD.sub(f, t))


# ka-re negativo (ka 'não' + re indicativo) é sufixo e se liga à palavra anterior (FFG, 01/12/2026:
# etaregodu ka-re > etaregodukare; Boe ka-re > Boekare). Só quando a glosa traz "não": kare 'peixes'
# (plural de karo) e ka-re 'sua moqueação' (lenda 30) ficam separados.
NEG_KARE = re.compile(r"^ka-?re$", re.I)
NEG_KARE_IN = re.compile(r"([A-Za-z])\s+(kare)\b")


def is_neg_kare(c) -> bool:
    w = re.sub(r'\(\d+\)', '', c['bororo']).strip(' "(.,;:!?—…').split()
    return bool(w) and bool(NEG_KARE.match(w[0].strip('.,;:!?"…'))) and 'não' in c['glosa'].lower()


def is_bound(cell_norm: str) -> bool:
    first = cell_norm.strip('.,;:!?"…— ').split(' ')[0].strip('.,;:!?"…')
    return bool(BOUND_FORM.match(first))


def join_cells(cs) -> str:
    """Texto da frase a partir das células normalizadas: nure/rogu colados à célula anterior,
    desde que ela não termine em pontuação (casos assim vão para o relatório)."""
    out = ''
    for c in cs:
        out = out + c['bororo_norm'] if c.get('ligada') else (out + ' ' + c['bororo_norm']).strip()
    return out


PROPER_SEEN: set = set()   # formas impressas tratadas como nome próprio


def parse(path: Path):
    L = dict(lenda=None, titulo='', texto_titulo='', trad_titulo='')
    ed, cells, trans, notes = [], [], {}, {}
    page = None; mode = None; sec = 'Texto principal'; sent = None; cell_i = 0; ordem = 0; vlabel = ''

    def add_ed(tipo, txt, rotulo=''):
        nonlocal ordem
        ordem += 1
        ed.append(dict(lenda=L['lenda'], ordem=ordem, tipo=tipo, rotulo=rotulo, pagina=page, texto=txt))

    lines = path.read_text(encoding='utf-8').splitlines()
    # Formas com maiúscula nas traduções, introdução, narrativa e variantes (nomes próprios citados em português).
    pt_names = set()
    for raw in lines:
        ln = raw.strip()
        if ln.startswith('@t '):
            ln = ln[3:]
        elif ln.startswith('@') or '|' in ln:
            continue
        pt_names.update(w for w in WORD.findall(ln) if w[0].isupper() and not w.isupper())
    for n_line, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith('@@'):
            mode = None
            continue
        if line.startswith('@'):
            key, _, val = line[1:].partition(' ')
            if key == 'lenda': L['lenda'] = int(val)
            elif key == 'titulo': L['titulo'] = val
            elif key == 'pagina': page = int(val)
            elif key in ('intro', 'narrativa'): mode = key
            elif key == 'variante':
                mode = 'variante'; vlabel = val.split('|')[0].strip().rstrip('.')
                add_ed('variante_cabecalho', val, vlabel)
            elif key == 'texto': L['texto_titulo'] = val; mode = 'inter'
            elif key == 'titulo_trad': L['trad_titulo'] = val
            elif key == 'secao':
                sec = val.split('|')[0].strip().rstrip('.'); add_ed('secao_texto_bororo', val, sec)
            elif key == 'secao_trad': add_ed('secao_traducao', val, val.strip().rstrip('.'))
            elif key == 's':
                sent = int(val); cell_i = 0; mode = 'inter'
                trans.setdefault(sent, {})['sec'] = sec
            elif key == 't':
                n, _, txt = val.partition(' ')
                trans.setdefault(int(n), {}).update(pt=txt, pt_page=page)
            elif key == 'n':
                n, _, txt = val.partition(' ')
                notes[int(n)] = dict(pagina=page, texto=txt)
            elif key == 'foto': add_ed('legenda_foto', val)
            elif key == 'ciclo': add_ed('ciclo', val)
            elif key == 'lacuna': add_ed('lacuna', val)
            else:
                raise SystemExit(f'{path.name}:{n_line}: marcador desconhecido @{key}')
            continue
        if mode in ('intro', 'narrativa', 'variante'):
            add_ed(mode, line, vlabel if mode == 'variante' else '')
        elif '|' in line:
            if sent is None:
                raise SystemExit(f'{path.name}:{n_line}: célula antes da primeira frase')
            bo, _, gl = (p.strip() for p in line.partition('|'))
            m = NOTE.search(bo); nota = ''
            if m:
                nota = m.group(1); bo = (bo[:m.start()] + bo[m.end():]).strip()
            cell_i += 1
            prev = cells[-1]['bororo'] if cells and cells[-1]['sentenca'] == sent and cell_i > 1 else ''
            at_start = cell_i == 1 or bool(re.search(r'[.!?"—]\s*$', prev)) or bool(re.match(r'["“—]', bo))
            cells.append(dict(sentenca=sent, celula=cell_i, pagina=page, bororo=bo,
                              bororo_norm=norm_text(bo, at_start, PROPER_SEEN, pt_names), glosa=gl, nota=nota))
        else:
            raise SystemExit(f'{path.name}:{n_line}: linha fora de bloco: {line[:60]}')
    return L, ed, cells, trans, notes


def corbo_vocab() -> set[str]:
    """Formas já atestadas no CorBo (CoNLL-U + coleções documentais não bíblicas), para conferência."""
    v = set()
    conllu = ROOT / 'CorBo/Corpus_Files/CorBo.conllu'
    if conllu.exists():
        for line in conllu.open(encoding='utf-8'):
            p = line.split('\t')
            if len(p) == 10 and p[0].isdigit():
                v.add(p[1].lower())
    for f in glob.glob(str(ROOT / 'CorBo_vNext/texts/**/*.tsv'), recursive=True):
        if any(x in f for x in ('biblia', 'bakaru-maiwu', 'pao-kurirewu', 'enciclopedia-bororo-ii')):
            continue
        v.update(w.lower() for w in re.findall(r'[A-Za-z]+', Path(f).read_text(encoding='utf-8', errors='ignore')))
    return v


def build(write=True):
    U, I, N, E = [], [], [], []
    problems = 0
    for f in sorted(SRC.glob('lenda*.txt')):
        L, ed, cells, trans, notes = parse(f)
        ln = L['lenda']; pre = f'{PREFIX}-{ln:02d}'
        for e in ed:
            e['id'] = f"{pre}-ED{e['ordem']:03d}"; e['titulo'] = L['titulo']; E.append(e)
        sents = sorted({c['sentenca'] for c in cells})
        for i, c in enumerate(cells):
            prev = cells[i - 1] if i else None
            c['ligada'] = ''
            if 'não' in c['glosa'].lower() and re.search(r"\ska-?re\b", c['bororo'], re.I):
                c['bororo_norm'] = NEG_KARE_IN.sub(r'\1\2', c['bororo_norm'])
            if is_bound(c['bororo_norm']) or is_neg_kare(c):
                if prev and prev['sentenca'] == c['sentenca'] and prev['bororo_norm'][-1:].isalpha():
                    c['ligada'] = '1'
                else:
                    print(f"  ATENÇÃO {c['bororo']} não ligado (início de frase ou depois de pontuação): {pre}-{c['sentenca']:03d}")
                    problems += 1
        for s in sents:
            cs = [c for c in cells if c['sentenca'] == s]
            uid = f'{pre}-{s:03d}'
            for c in cs:
                c['unit_id'] = uid; I.append(c)
            src = ' '.join(c['bororo'] for c in cs)
            t = trans.get(s, {})
            p0, p1 = cs[0]['pagina'], cs[-1]['pagina']
            U.append(dict(id=uid, lenda=ln, titulo=L['titulo'], texto_bororo_titulo=L['texto_titulo'],
                          titulo_traducao=L['trad_titulo'], secao=t.get('sec', 'Texto principal'), numero=s,
                          pagina=p0 if p0 == p1 else f'{p0}-{p1}', source=src, bororo=join_cells(cs),
                          portuguese=t.get('pt', ''), pagina_traducao=t.get('pt_page', ''),
                          notas=','.join(c['nota'] for c in cs if c['nota']), editorial_note=''))
        ref = {}
        for c in cells:
            if c['nota']:
                ref.setdefault(int(c['nota']), []).append(f"{pre}-{c['sentenca']:03d}")
        for n in sorted(notes):
            N.append(dict(id=f'{pre}-N{n:02d}', lenda=ln, nota=n, pagina=notes[n]['pagina'],
                          unidades=','.join(dict.fromkeys(ref.get(n, []))), texto=notes[n]['texto']))
        miss_t = [s for s in sents if not trans.get(s, {}).get('pt')]
        extra_t = [s for s in trans if trans[s].get('pt') and s not in sents]
        miss_n = sorted(set(ref) - set(notes)); unused = sorted(set(notes) - set(ref))
        gaps = [s for s in range(1, max(sents) + 1) if s not in sents]
        print(f'lenda {ln} ({L["titulo"]}): {len(sents)} frases, {len(cells)} células, {len(notes)} notas, {len(ed)} blocos editoriais')
        for label, val in (('frases sem tradução', miss_t), ('traduções sem frase', extra_t),
                           ('notas chamadas sem texto', miss_n), ('notas sem chamada', unused), ('lacunas na numeração', gaps)):
            if val:
                problems += 1; print(f'  ATENÇÃO {label}: {val}')
    vocab = corbo_vocab(); rep = {}
    toks = []                                  # (forma impressa, unidade), com nure/rogu ligados
    for c in I:
        ws = [w.rstrip("-'") for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", c['bororo'])]
        if c['ligada'] and toks and ws:
            toks[-1] = (toks[-1][0] + ' ' + ws[0], toks[-1][1]); ws = ws[1:]
        for w in ws:
            if toks and BOUND_FORM.match(w.replace('-', '')) and toks[-1][1] == c['unit_id'] and len(ws) > 1:
                toks[-1] = (toks[-1][0] + ' ' + w, toks[-1][1])
            else:
                toks.append((w, c['unit_id']))
    for w0, uid in toks:
        proper = w0.split()[0] in PROPER_SEEN
        for n in norm_text(w0, at_start=not proper).lower().split():
            r = rep.setdefault(n, dict(normalizada=n, originais=set(), ocorrencias=0, unidades=[], regra_wu=''))
            r['originais'].add(w0); r['ocorrencias'] += 1; r['unidades'].append(uid)
            if not proper and any(VOWEL_U.search(seg.replace("'", '')) for seg in w0.split('-')):
                r['regra_wu'] = 'sim'
    for r in rep.values():
        r['atestada'] = 'sim' if r['normalizada'] in vocab else 'não'
        r['originais'] = ' '.join(sorted(r['originais'])); r['unidades'] = ','.join(dict.fromkeys(r['unidades']))
    R = sorted(rep.values(), key=lambda r: (r['atestada'], -r['ocorrencias'], r['normalizada']))
    print(f"formas: {len(R)}; não atestadas no CorBo: {sum(r['atestada'] == 'não' for r in R)}; "
          f"regra -wu: {[r['normalizada'] for r in R if r['regra_wu']]}")
    if not write:
        return problems

    PT_FIELDS = {'titulo', 'texto_bororo_titulo', 'titulo_traducao', 'portuguese', 'texto', 'rotulo', 'glosa', 'secao'}

    # Português na ortografia atual (FFG, 01/12/2026; scripts/ortografia_pt.py); relatório das mudanças.
    orto = collections.Counter()

    seen = {}

    def pt(v):
        if v in seen:
            return seen[v]
        raw = v
        v = strip_bororo_hyphens(v)
        for m in ortografia_pt.WORD.finditer(v):
            n = ortografia_pt.word(m.group(0))
            if n != m.group(0):
                orto[(m.group(0), n)] += 1
        seen[raw] = ortografia_pt.texto(v)
        return seen[raw]

    def w(name, rows, cols):
        rows = [{k: (pt(v) if k in PT_FIELDS and isinstance(v, str) else v) for k, v in r.items()} for r in rows]
        with open(COL / name, 'w', newline='', encoding='utf-8') as fh:
            wr = csv.DictWriter(fh, cols, delimiter='\t', extrasaction='ignore', lineterminator='\n')
            wr.writeheader(); wr.writerows(rows)
    w('enciclopedia_ii_parallel.tsv', U, ['id', 'lenda', 'titulo', 'texto_bororo_titulo', 'titulo_traducao', 'secao', 'numero',
                                         'pagina', 'source', 'bororo', 'portuguese', 'pagina_traducao', 'notas', 'editorial_note'])
    w('enciclopedia_ii_interlinear.tsv', I, ['unit_id', 'sentenca', 'celula', 'pagina', 'bororo', 'bororo_norm', 'ligada', 'glosa', 'nota'])
    w('enciclopedia_ii_notas.tsv', N, ['id', 'lenda', 'nota', 'pagina', 'unidades', 'texto'])
    w('enciclopedia_ii_editorial.tsv', E, ['id', 'lenda', 'titulo', 'ordem', 'tipo', 'rotulo', 'pagina', 'texto'])
    w('enciclopedia_ii_normalizacao.tsv', R, ['normalizada', 'originais', 'ocorrencias', 'atestada', 'regra_wu', 'unidades'])
    for ln in sorted({u['lenda'] for u in U}):
        with open(COL / f'enciclopedia_ii_lenda{ln:02d}_paralelo.txt', 'w', encoding='utf-8') as fh:
            sec = None
            for u in (x for x in U if x['lenda'] == ln):
                if u['secao'] != sec:
                    sec = u['secao']; fh.write(f'# {ortografia_pt.texto(strip_bororo_hyphens(sec))}\n\n')
                fh.write(f"{u['bororo']}\n{ortografia_pt.texto(strip_bororo_hyphens(u['portuguese']))}\n\n")
    OR = [dict(impressa=a, atual=b, ocorrencias=n) for (a, b), n in sorted(orto.items(), key=lambda x: (-x[1], x[0]))]
    w('enciclopedia_ii_ortografia.tsv', OR, ['impressa', 'atual', 'ocorrencias'])
    print(f'ortografia: {len(OR)} formas atualizadas, {sum(orto.values())} ocorrências')
    print(f'gravado em {COL.relative_to(ROOT)}')
    return problems


if __name__ == '__main__':
    sys.exit(1 if build(write='--check' not in sys.argv) else 0)
