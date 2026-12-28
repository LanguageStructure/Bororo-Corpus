#!/usr/bin/env python3
"""Boe Eke Roia (cantos clânicos bororo): importa a coleção do Pe. Gonçalo Ochoa para o CorBo.

Fonte: CorBo_vNext/texts/boe-ekeroia/source/boe_ekeroia_total_interpretacoes.docx (letras ditadas
por Frederico Coqueiro, anos 1980, e cantadas por Antônio Kanajó Brame, 2004–2006). O script não
altera a fonte: gera as tabelas da coleção.

Saídas (em CorBo_vNext/texts/boe-ekeroia/):
  boe_ekeroia_parallel.tsv     uma estrofe por linha (= faixa da gravação): versos unidos por " / ",
                               paráfrase em bororo corrente e interpretação em português
  boe_ekeroia_versos.tsv       um verso por linha: `source` (como na fonte) e `bororo`
  boe_ekeroia_vocabulario.tsv  vocabulários da fonte
  boe_ekeroia_notas.tsv        notas e observações da fonte
  boe_ekeroia_conferir.tsv     casos que o script não resolve com segurança (para FFG)

Regras aplicadas ao texto bororo:
  aspas      as aspas de repetição (“) são trocadas pelas palavras do verso-modelo da mesma estrofe.
             Quando a conta de palavras não fecha, a proposta vai para boe_ekeroia_conferir.tsv.
  refrao     "OK" (oto kirimidu, refrão) é indicação: sai do verso; o texto do refrão vira verso
             próprio (`tipo` = refrao).
  vocalizacao  "O ... O ...", "Wo ... Wo ...!" no fim do verso vão para a coluna `vocalizacao`.
  alongamento  sílabas alongadas no canto são unidas: Aki...rowo → Akirowo (registradas para conferir).
  parentese  glosas e notas entre parênteses saem do verso e ficam em `nota`, na paráfrase ou na
             interpretação.
  serie      quando a fonte só dá a palavra que muda, o verso é completado pelo verso-modelo (FFG, 28/12/2026).
  -rewu      -reu, -reuge, -reure → -rewu, -rewuge, -rewure (FFG, 28/12/2026); em boe_ekeroia_normalizacao.tsv.
Nenhuma outra grafia é corrigida.

Uso:  python scripts/build_boe_ekeroia.py           # simula e mostra o resumo
      python scripts/build_boe_ekeroia.py --apply   # grava as tabelas
"""
from __future__ import annotations

import argparse
import csv
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / 'CorBo_vNext/texts/boe-ekeroia'
SRC = DIR / 'source/boe_ekeroia_total_interpretacoes.docx'
PREFIX = 'BOR-CORBO-EKE'
FIRST, LAST = 'BADOJEBAGE EKE ROIA CD1', 'OBSERVAÇÕES:'      # limites do corpo dos cantos
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
CLANS = [('BAD', 'Baadojebae', 'BADO'), ('KIE', 'Kie', 'KIE'), ('BOK', 'Bokodori Ecerae', 'BOKODORI'),
         ('BAK', 'Bakoro Ecerae', 'BAKORO'), ('PAI', 'Paiwoe', 'PAIW'), ('API', 'Apiborege', 'APIBO'),
         ('IWA', 'Iwagududoge', 'IWAG'), ('ARO', 'Aroroe', 'AROROE')]
LET = r'[^\W\d_]'
WORD = re.compile(rf"{LET}+(?:['’‘]{LET}+)*")
DIT = '“”"„'
TOK = re.compile(rf"[{DIT}]|{LET}+_{LET}+|{LET}+(?:['’‘\-]{LET}+)*[.,;:!?]*")
PTW = set('''a o as os e de do da dos das em no na nos nas um uma para com que por se ao aos é são foi canto cantos cantou
clã nome rei peixe grande pai mãe onde tem meu meus minha teu tua seu seus sua suas eu ele ela eles elas nome cor eu te me
como até quando primeiro segundo mesmo ritmo dizendo diz ditou completou idem recitado animado lento repetir pequeno bonito
enfeite roda metal praia rio morro mata brejo cerrado macaco pedra ponta barro lua dono donos couro pé reino mito
procurava apareceu jaguatirica águia igual urucum também cantado cantam bugio papagaio amarelo vermelho pintada parda gato preto raposa lista bichos elemento assim frente troca trocando neste vontade cantor tem quis cantar
urucum nota outro outra aqui dia noite rede arara gente mata comprido prego quem ouro'''.split())
FOREIGN = re.compile(r'[fhlqsvxzãõçâêôíúà]')
RO_AMBIG = {'a', 'o', 'e', 'no', 'na', 'me', 'te', 'eu', 'pai', 'mata', 'ao', 'nono', 'tua', 'rio', 'dono', 'onde', 'como',
            'aroe', 'em', 'com', 'aredo', 'pare', 'um', 'reino', 'roda'}


def paragraphs():
    body = ET.fromstring(zipfile.ZipFile(SRC).read('word/document.xml')).find(W + 'body')
    for i, p in enumerate(body):
        if p.tag != W + 'p':
            continue
        s, ital = '', False
        for r in p.iter(W + 'r'):
            t = ''.join((c.text or '') if c.tag == W + 't' else '\t' if c.tag == W + 'tab' else '\n' if c.tag == W + 'br' else '' for c in r)
            pr = r.find(W + 'rPr')
            it = pr is not None and pr.find(W + 'i') is not None and pr.find(W + 'i').get(W + 'val') not in ('0', 'false')
            ital |= bool(it and t.strip())
            s += t
        for part in s.split('\n'):
            if part.strip():
                yield i, part.replace('\t', '    ').rstrip(), ital


def joined():
    """junta a linha seguinte quando um parêntese ficou aberto"""
    buf = None
    for i, s, it in paragraphs():
        if buf and i - buf[0] <= 1 and ')' in s and '(' not in s.split(')')[0] and not HEAD.match(s):
            buf = (i, buf[1] + ' ' + s.strip(), buf[2])
            continue
        if buf:
            yield buf
        buf = (i, s, it)
        if s.count('(') <= s.count(')'):
            yield buf
            buf = None
    if buf:
        yield buf


def words(s):
    return WORD.findall(s)


def is_pt(w):
    w = w.lower()
    if w in ('ho', 'hó', 'há', 'ha', 'hoho', 'iaô'):       # vocalizações
        return False
    if FOREIGN.search(w):
        return True
    return w in PTW and w not in RO_AMBIG


def pt_share(s):
    ws = words(s)
    return sum(map(is_pt, ws)) / len(ws) if ws else 0.0


REU = re.compile(r'\b([^\W\d_]+r)eu(ge|re)?\b')


def rewu(t, log=None, uid=''):
    """-reu, -reuge, -reure → -rewu, -rewuge, -rewure (FFG, 28/12/2026); ureure, pureure, torureure e formas com -reu- interno ficam"""
    def f(m):
        if m.group(0).lower() in ('ureure', 'pureure', 'torureure'):
            return m.group(0)
        n = f"{m.group(1)}ewu{m.group(2) or ''}"
        if log is not None:
            log.append({'id': uid, 'fonte': m.group(0), 'corbo': n, 'regra': '-reu → -rewu'})
        return n
    return REU.sub(f, t)


def outer_parens(s):
    """tira os parênteses de fora (com o que têm dentro); um parêntese sem par vai até o fim ou é ignorado"""
    out, got, depth, buf = '', [], 0, ''
    for c in s:
        if c == '(':
            depth += 1
            if depth == 1:
                buf = ''
                continue
        elif c == ')':
            if depth == 0:
                continue
            depth -= 1
            if depth == 0:
                got.append(buf)
                out += ' '
                continue
        if depth:
            buf += c
        else:
            out += c
    if depth:
        got.append(buf)
    return out, got


def squeeze(s):
    return re.sub(r'\s+', ' ', s).strip()


def split_gloss(t):
    """'paráfrase bororo = português' → (bororo, português); também sem o sinal, pela fronteira de língua."""
    t = squeeze(t).strip()
    ws = [(m.start(), is_pt(m.group())) for m in WORD.finditer(t)]
    if not ws:
        return '', ''
    n = len(ws)
    best = min(range(n + 1), key=lambda k: (sum(1 for x in ws[:k] if x[1]) * 1.0 + sum(1 for x in ws[k:] if not x[1] ) * 0.6, k))
    cand = []
    for m in re.finditer(r'=|[–-]\s|\s[–-]|\.\s', t):
        k = sum(1 for x in ws if x[0] < m.start())
        cost = sum(1 for x in ws[:k] if x[1]) + sum(0.6 for x in ws[k:] if not x[1]) - (1.5 if m.group() == '=' else 0)
        cand.append((cost, m.start(), m.end()))
    full_pt = sum(0.6 for x in ws if not x[1])
    full_bo = sum(1 for x in ws if x[1])
    options = [(full_pt, 'pt', 0, 0), (full_bo, 'bo', 0, 0)] + [(c, 'sp', a, b) for c, a, b in cand]
    c, kind, a, b = min(options)
    if kind == 'pt':
        return '', t.strip(' =')
    if kind == 'bo':
        return t.strip(' ='), ''
    return t[:a if t[a] != '.' else a + 1].strip(' ='), t[b:].strip(' =')


TAIL = re.compile(r"[\s.]*(?<![^\W\d_])((?:-?\s*(?:w?o+h?|ho+|m)\s*(?:[.…,!]+\s*)+)+)$", re.I)


def tail(s):
    """separa a vocalização final (O ... O ..., Wo ... Wo ...!)"""
    m = re.search(r"(?:^|(?<=[\s.,“”\"]))((?:[Ww]?[Oo]\s*[.…!]{2,}[\s.…!]*|[Ww][Oo]\s*[.…!]+[\s.…!]*|[Ww]?[Oo]\s*…[\s.…!]*|[Oo]!\.*\s*)+(?:h?o[\s.…!]*)?)$", s)
    if m and m.start() >= 0:
        return s[:m.start()].rstrip(), squeeze(m.group(1))
    return s, ''


def expand(line, model, indent=0):
    """troca as aspas pelas palavras do modelo; devolve (texto, situação): 'ok', 'proposta' ou 'aberto'"""
    toks = TOK.findall(line)
    pre = [t in DIT for t in toks]
    if not any(pre):
        return line, 'ok'
    if all(pre) and model:
        return ' '.join(model[-1]), 'ok'
    # "Baie “ “ “ “ “ etc" e linhas seguintes: o resto do verso-modelo
    etc = any(bare_word(t) == 'etc' for t in toks) or re.search(r'[.…]{4,}\s*”?\s*$', line)
    if etc or (model and getattr(model[-1], 'etc', False)):
        w = [t for t in toks if t not in DIT and bare_word(t) != 'etc']
        if len(w) == 1 and not pre[0] and model:
            m = Model([w[0]] + list(model[-1][1:])); m.etc = True
            model.append(m)
            return ' '.join(m), 'ok'
    p = next(i for i, d in enumerate(pre) if not d)
    q = next(i for i, d in enumerate(reversed(pre)) if not d)
    mid = toks[p:len(toks) - q]
    for relax in ('eq', 'lt'):
        for base in reversed(model):
            n = len(base)
            if len(toks) == n and not (indent >= 8 and p == 0):
                return ' '.join(b if d else t for t, d, b in zip(toks, pre, base)), 'ok'
            if any(t in DIT for t in mid):
                continue
            if indent >= 8 and p == 0 and q:               # começo em branco: vale a contagem a partir do fim
                k = n - q - len(mid)
                if k >= 1:
                    return ' '.join(base[:k] + mid + base[n - q:]), 'ok'
                continue
            sp, k = n - p - q, len(mid)
            if sp >= 1 and (sp == k or (relax == 'lt' and sp < k)):
                return ' '.join(base[:p] + mid + (base[n - q:] if q else [])), 'ok'
    t = propose(toks, pre, model[-1]) if model else None
    return (t, 'proposta') if t else (' '.join(t for t in toks if t not in DIT), 'aberto')


def ellipsis(txt, model):
    """proposta de verso completo quando a fonte só dá a palavra que muda; vazia se não houver lugar claro"""
    toks = TOK.findall(re.sub(r'\b(M[ea]ri) (rutu|butu)', r'\1_\2', txt))
    for base in reversed(model):
        if len(base) <= len(toks) or not base:
            continue
        out, start = list(base), 0
        for t in toks:
            k = slot(t, base, start)
            if k is None:
                out = None
                break
            out[k] = t
            start = k + 1
        if out and len(out) > len(toks):
            return ' '.join(out).replace('_', ' ')
    return ''


class Model(list):
    etc = False


# palavras que ocupam o mesmo lugar nos versos de uma série (usadas só para as propostas a conferir)
CLASSES = [set(x.split()) for x in (
    'arowe okoge cibae cibaie bataroe btaroe ikuie merire buturoe kurugugoe bakugumoe botorowe barugumoe',
    'orowaribo tuiawo', 'iao iawo', 'bakororo bakoro',
    'aroka jureka kaiaka manoka maridoka akuieka aworoka akimoka akigaka',
    'akadugo akenawu arugu akagiri akoiaga akiga', 'itadugo ikenawu irugu itagiri itoiaga ikuie iworo ikimo ikiga',
    'cedadugo cegenawu ceerugu cedagiri cedoiaga cegiga', 'meririre okogere okogrere cibaiure kuokore jurucire',
    'ekuruguga ewaguguma eparigogo eiagomemema enowagoro ewudowure',
    'uiamarororo ukuie uwogodori ukuruguga uwaguguma uparigogo uiagomema unowagoro uwudowure',
    'bakoro aije owoio marido jakomesa aruio meriri kuogoreu akirio okoge',
    'arigao arua ecera ecerabo kudoru baieiari baeiari jure meru okogebo cibaibo ararebo poremodu porekuri araruga irojibo pirojibo uibo bacebo riwudu urugudu meribo meriribo kudagabo',
    'atugo enawu urugu akiri oiaga ukiga tadugo cenawu turugu tagiri toiaga tugiga etadugo ekenawu erugu etagiri etoiaga ekiga atugoio enawuio uruguio akirio oiagaio ukigaio',
    'jure kaia mano marido reruio raruio reruioe ika bapo toro toworo jewara iewara bai akuie aworo akimo akiga',
    'kurugugoe bakugumoe botorowe barugumoe parigogo jakomema nowagoro butowure bacioje',
    'bakororo orowaribo kugarubo padarobo taboguru keoguru mariguru marigurubo umuguio cibaiari cibaieiari aturuwa aturua kurugugari kuruguwari atugoio enawuio onawuio okogebo ararebo marugori ipareri torowari kudagabo poremodu iturabo padaeobo kuguarubo meri_rutu meri_butu mari_rutu iturawore jakomema',
    'meriri okoge cibaio cibaiu cibaie kuoko juruci', 'akirowo akiro akurarareu arireu aturuwareu aturuareu')]


def bare_word(w):
    return re.sub(r'[^\w]', '', w.lower())


def slot(w, base, start):
    w = bare_word(w)
    b = [bare_word(x) for x in base]
    for test in (lambda x: x == w, lambda x: any(w in c and x in c for c in CLASSES),
                 lambda x: len(w) > 5 and len(x) > 5 and x[-4:] == w[-4:]):
        for k in range(start, len(b)):
            if test(b[k]):
                return k
    return None


def propose(toks, pre, base):
    """proposta para linhas em que a conta não fecha: cada palavra nova entra no lugar da sua equivalente"""
    if all(pre):
        return ' '.join(base)
    out, start = list(base), 0
    for j, (t, d) in enumerate(zip(toks, pre)):
        if d:
            continue
        k = slot(t, base, start)
        if k is None and j == 0:
            k = 0
        if k is None:
            out = None
            break
        out[k] = t
        start = k + 1
    if out:
        return ' '.join(out)
    p = next(i for i, d in enumerate(pre) if not d)
    q = next(i for i, d in enumerate(reversed(pre)) if not d)
    mid = toks[p:len(toks) - q]
    if any(t in DIT for t in mid):
        return None
    return ' '.join(base[:p] + mid + (base[p + 1:] if q else []))


HEAD = re.compile(r'^\s*[.\s]*(\d+(?:\s*\.{1,2}\s?\d+)?)\s*([a-h](?![^\W\d_]))?([\s.,:+\-]*)(.*)$', re.S)
LETTER = re.compile(r'^\s*([a-h])\s*\.+\s*$')
FAIXA = re.compile(r'\(?\s*FAIXAS?\s*(\d+)\s*\)?', re.I)
INTERP = re.compile(r'^\s*[\(]?\s*I\w*t\w*pr?\w*t\w*[çc]?\w*\s*(?:\([^)]{1,12}\)\s*)?:\s*', re.I)
VOCAB = re.compile(r'^\s*Vocabul\S*\s*:?\s*(?:\(Kanajó\))?\s*:?\s*', re.I)
NOTE = re.compile(r'^\s*(?:Ritual da|De Aroroe|Apiborege fala|Interpreta\S*\s+(?:do|completa)|Lista d|E assim para|Tem, pois|É também|Do aije muga|Em quanto|Bakoro Paruia é|Aqui +Kanajó|Kanajó diz|Depois disto|Cantado por|Nota|NOTA|OBS\b|Observa|OBSERVA|Explica|Lembr)', re.I)
SECTION = re.compile(r'(KIDOGURU|PARU\b|GIGUDU|MANAREU|\bAO\b)')
SECNAME = {'KIDOGURU': 'Kidoguru Para', 'PARU': 'Roia Paru', 'GIGUDU': 'Roia Gigudu', 'MANAREU': 'Roia Umanareu', 'AO': 'Roia Ao'}


def parse():
    st = {'clan': None, 'cd': 1, 'sec': '', 'title': ''}
    units, vocab, notes, check = [], [], [], []
    seq = Counter()
    cur, mode, last, started, num = None, 'verse', None, False, ''

    def new(numero, faixa, src):
        nonlocal cur
        code = CLANS[st['clan']][0]
        seq[code] += 1
        cur = {'id': f"{PREFIX}-{code}-{seq[code]:03d}", 'cla': CLANS[st['clan']][1], 'cd': st['cd'], 'genero': st['sec'],
               'titulo': st['title'], 'numero': numero, 'faixa': faixa, 'versos': [], 'par': [], 'por': [], 'nota': [], 'model': [], 'par_src': src}
        units.append(cur)

    def split_after_interp(i):
        # versos depois da interpretação, sem número novo: outra estrofe do mesmo canto
        if cur.get('ibuf') and cur['versos']:
            n, f = cur['numero'], cur['faixa']
            m = re.match(r'(.*) \((\d+)\)$', n)
            new(f"{m.group(1)} ({int(m.group(2)) + 1})" if m else f'{n} (2)', f, i)

    def add_paren(t):
        t = squeeze(t)
        bo, pt = split_gloss(t)
        if len(words(t)) <= 3 or not cur['versos'] and not bo:
            cur['nota'].append(t)
            return
        if re.search(r'Kanajó|Coqueiro|ritmo|\bcanta|cantou|recitad', t, re.I):
            cur['nota'].append(t)
            return
        if bo:
            cur['par'].append(bo)
        if pt:
            cur['por'].append(pt)

    def add_verse(s, src, i):
        indent = len(src) - len(src.lstrip())
        """s sem cabeçalho; trata parênteses, refrão, vocalização e aspas"""
        s = re.sub(r'\((\d+)\s*x?\s*\)', lambda m: '', s) if re.search(r'\(\d+\s*x?\s*\)', s) and not cur['nota'].append('repete: ' + re.search(r'\(\d+\s*x?\s*\)', s).group()) else s
        s = re.sub(rf'^\s*[{DIT}](?={LET})', '', s)
        if re.fullmatch(r'\s*(?:[Oo]\s*[.…!]+\s*)+', s) and cur['versos']:      # linha só com "O ... O."
            cur['versos'][-1]['vocalizacao'] = squeeze(s)
            return
        longa = re.search(rf'{LET}(?:\.{{2,}}|…){LET}', s)                       # sílabas alongadas: Aki...rowo → Akirowo
        s = re.sub(rf'(?<={LET})(?:\.{{2,}}|…)(?={LET})', '', s)
        s = re.sub(r'^\s*Refrán\b', '', s)
        s, parens = outer_parens(s)
        pieces = re.split(r'(?:Refrán\s*)?\bO\.?K\b\s*\.?\s*:?', s) if re.search(r'\bO\.?K\b', s) else [s]
        okonly = len(pieces) > 1
        for j, pc in enumerate(pieces):
            pc, voc = tail(pc)
            pc = pc.strip(' .-+:') if j else pc.strip()
            pc = re.sub(r'^\s*-\s*', '', pc).strip()
            if not words(pc) and not any(c in DIT for c in pc):
                if voc and cur['versos']:
                    cur['versos'][-1]['vocalizacao'] = voc
                continue
            tipo = 'refrao' if okonly and j else 'verso'
            txt, ok = expand(pc, cur['model'], indent if j == 0 else 0)
            txt = squeeze(re.sub(rf'[{DIT}]', ' ', txt))
            curto = (tipo == 'verso' and cur['model'] and not any(c in DIT for c in src) and len(words(txt)) <= 2
                     and (indent >= 8 or cur.get('serie')) and len(words(txt)) < max(len(m) for m in cur['model']))
            if curto:                                      # a fonte só dá a palavra que muda
                cheio = '' if cur['id'].endswith('BOK-048') else ellipsis(txt, cur['model'])
                cur['serie'] = True
                check.append({'id': f"{cur['id']}-{len(cur['versos']) + 1:02d}", 'motivo': 'verso completado pelo script' if cheio else 'só a palavra que muda, sem completar',
                              'fonte': squeeze(src), 'proposta': cheio or txt})
                txt = cheio or txt
            v = {'tipo': tipo, 'source': squeeze(src) if j == 0 or not cur['versos'] else squeeze(pc), 'bororo': txt, 'vocalizacao': voc, 'par': i}
            if tipo == 'verso' and ok != 'aberto':
                m = Model(t for t in TOK.findall(txt) if t not in DIT)
                m.etc = bool(cur['model']) and cur['model'][-1].etc
                cur['model'].append(m)
            cur['versos'].append(v)
            if longa and j == 0:
                check.append({'id': f"{cur['id']}-{len(cur['versos']):02d}", 'motivo': 'sílabas alongadas, unidas pelo script', 'fonte': squeeze(src), 'proposta': txt})
            if ok != 'ok':
                check.append({'id': f"{cur['id']}-{len(cur['versos']):02d}", 'motivo': 'aspas: proposta do script' if ok == 'proposta' else 'aspas: sem expandir', 'fonte': squeeze(src), 'proposta': txt})
            elif re.search(r'\betc\b', txt):
                check.append({'id': f"{cur['id']}-{len(cur['versos']):02d}", 'motivo': 'verso abreviado (etc.)', 'fonte': squeeze(src), 'proposta': txt})
            if tipo == 'verso' and pt_share(txt) > .2 and len(words(txt)) > 5:
                check.append({'id': f"{cur['id']}-{len(cur['versos']):02d}", 'motivo': 'português no verso', 'fonte': squeeze(src), 'proposta': txt})
        for t in parens:
            add_paren(t)

    for i, line, ital in joined():
        t = line.strip()
        if not started:
            if FIRST in t:
                started = True; st['clan'] = 0
            continue
        if t.startswith(LAST):
            break
        gap = last is not None and i - last > 1
        last = i
        up = re.sub(r'\([^)]*\)', '', t)
        letters = [c for c in up if c.isalpha()]
        upper = letters and sum(c.isupper() for c in letters) / len(letters) > .75 and len(letters) > 3
        # cabeçalhos
        if re.fullmatch(r'CD\s?\d', t):
            st['cd'] = int(t[-1]); cur = None; mode = 'verse'; continue
        if upper and 'FAIXA' not in t:
            k = next((n for n, c in enumerate(CLANS) if c[2] in up), None)
            roia = re.search(r'EKE\b|EKEROIA|EKE ROIA', up) or (k is not None and re.search(r'CD ?\d', up))
            if roia:
                mcd = re.search(r'CD ?(\d)', up)
                if k is not None and k > st['clan']:
                    st.update(clan=k, cd=1, sec='', title='')
                elif k is not None and k < st['clan']:
                    notes.append({'id': '', 'tipo': 'cabeçalho trocado na fonte', 'texto': t + f" (está nos cantos {CLANS[st['clan']][1]})"})
                if mcd:
                    st['cd'] = int(mcd.group(1))
                found = [x for x in SECTION.findall(re.sub(r'EKEROIA|EKE ROIA|EKE', '', up))]
                if found:
                    st['sec'] = SECNAME['AO' if 'AO' in found else found[0]]; st['title'] = ''
                cur = None; mode = 'verse'; continue
            st['title'] = squeeze(t); cur = None; mode = 'verse'; continue
        # conteúdo
        if INTERP.match(t) and cur:
            bo, pt = split_gloss(INTERP.sub('', t).strip(' )'))
            cur.setdefault('ibuf', []).append(INTERP.sub('', t))
            mode = 'interp'; continue
        if VOCAB.match(t):
            mode = 'vocab'; t = VOCAB.sub('', t)
            if not t:
                continue
        elif NOTE.match(t):
            notes.append({'id': cur['id'] if cur else '', 'tipo': 'nota', 'texto': squeeze(t)}); mode = 'note'; continue
        m = LETTER.match(t)
        if m and st['clan'] is not None:
            base = num
            if cur and not cur['versos'] and not cur.get('ibuf'):
                cur['numero'] = base + m.group(1)
            else:
                new(base + m.group(1), units[-1]['faixa'] if units else '', i)
            mode = 'verse'; continue
        m = HEAD.match(t)
        if m and mode == 'interp' and not (('+' in t[:12]) or 'FAIXA' in t):
            m = None if gap is False else m
        if m:
            f = FAIXA.search(t)
            num = squeeze(m.group(1)).replace('..', '.').replace(' ', '')
            rest = FAIXA.sub(' ', m.group(4)) if f else m.group(4)
            new(num + (m.group(2) or ''), f"{int(f.group(1)):02d}" if f else '', i)
            mode = 'verse'
            rest = rest.strip(' +.:,')
            while True:
                mm = re.match(r'\(([^()]*)\)\s*[.:+]*\s*', rest)
                if not mm:
                    break
                cur['nota'].append(squeeze(mm.group(1))); rest = rest[mm.end():]
            rest = rest.strip()
            if rest and words(rest):
                head = re.split(r'\(|\bOK', rest)[0]
                if pt_share(head) > .35:
                    cur['nota'].append(squeeze(rest))
                else:
                    add_verse(rest, rest, i)
            continue
        if mode == 'note':
            if (not gap and (pt_share(t) > .12 or '=' in t)) or t.startswith('-') and '(' in t or pt_share(t) > .35:
                notes.append({'id': cur['id'] if cur else '', 'tipo': 'nota', 'texto': squeeze(t)}); continue
            mode = 'verse'
        if cur is None:
            notes.append({'id': '', 'tipo': f"nota ({CLANS[st['clan']][1]}, {st['sec']})", 'texto': squeeze(t)})
            continue
        if mode == 'interp':
            if not gap and (ital or t.startswith('=') or line.startswith('        ') or pt_share(t) > .3):
                cur['ibuf'].append(t); continue
            mode = 'verse'
        if mode == 'vocab':
            m = re.match(r'^(.{2,60}?)\s*(?:=|[–-]\s|\s[–-]|:|\.-)\s*(.+)$', t)
            if m and not gap or (m and pt_share(m.group(2)) > 0):
                vocab.append({'id': cur['id'], 'bororo': squeeze(m.group(1)), 'portuguese': squeeze(m.group(2))}); continue
            if pt_share(t) > .3 or t.startswith('('):
                vocab.append({'id': cur['id'], 'bororo': '', 'portuguese': squeeze(t)}); continue
            mode = 'verse'
        bare, prev = t, None
        while prev != bare:
            prev, bare = bare, re.sub(r'\([^()]*\)', ' ', bare)
        bare = re.sub(r'\([^()]*$', ' ', bare)
        if re.search(r'\S\s*=\s*\S', bare) and len(words(bare)) <= 14 and pt_share(bare.split('=', 1)[1]) > 0:
            b_, p_ = bare.split('=', 1)
            vocab.append({'id': cur['id'], 'bororo': squeeze(b_), 'portuguese': squeeze(p_)}); continue
        if t.startswith('(') and not words(bare) or t.startswith('='):
            add_paren(t.strip('()= .')); continue
        if len(words(bare)) >= 3 and pt_share(bare) > .35:
            cur['nota'].append(squeeze(t)); continue
        if t.endswith(')') and '(' not in t and cur['par']:
            cur['por'].append(t.strip(' )')); continue
        split_after_interp(i)
        add_verse(t, line, i)

    out, verses = [], []
    for u in units:
        if u.get('ibuf'):
            bo, pt = split_gloss(' '.join(u['ibuf']).strip())
            if bo: u['par'].append(bo)
            if pt: u['por'].append(pt)
        if not u['versos'] and not (u['nota'] or u['par'] or u['por']):
            continue
        if not u['versos']:
            notes.append({'id': u['id'], 'tipo': 'estrofe sem letra', 'texto': f"{u['numero']} (faixa {u['faixa']}): " + ' | '.join(u['nota'] + u['par'] + u['por'])})
            check.append({'id': u['id'], 'motivo': 'estrofe sem letra', 'fonte': u['numero'], 'proposta': ' | '.join(u['nota'] + u['par'] + u['por'])})
            continue
        for n, v in enumerate(u['versos'], 1):
            verses.append({'id': f"{u['id']}-{n:02d}", 'estrofe': u['id'], 'verso': n, **v})
        q, t = squeeze(' '.join(u['par'])), squeeze(' '.join(u['por'])).lstrip('–- ')
        if pt_share(q) > .12 and not t:                    # a "paráfrase" é português (ou traz as duas línguas)
            m = re.match(r'(.*?)\s*[=+]\s*(.*)$', q)
            q, t = (m.group(1), m.group(2)) if m else ('', q)
        elif pt_share(q) >= .5:
            q, t = '', squeeze(f'{q}. {t}')
        elif len(words(q)) == 1:                           # glosa de uma palavra
            vocab.append({'id': u['id'], 'bororo': q, 'portuguese': t})
            q = ''
        elif pt_share(q) > .12:
            check.append({'id': u['id'], 'motivo': 'português na paráfrase', 'fonte': q, 'proposta': t})
        u['par'], u['por'] = [q], [t]
        out.append({**u, 'versos': len(u['versos']), 'bororo': ' / '.join(v['bororo'] for v in u['versos']),
                    'parafrase_bororo': squeeze(' '.join(u['par'])), 'portuguese': squeeze(' '.join(u['por'])), 'nota': ' | '.join(u['nota'])})
    norm = []
    for v in verses:
        v['bororo'] = rewu(v['bororo'], norm, v['id'])
    by = {}
    for v in verses:
        by.setdefault(v['estrofe'], []).append(v['bororo'])
    for u in out:
        u['bororo'] = ' / '.join(by[u['id']])
        u['parafrase_bororo'] = rewu(u['parafrase_bororo'], norm, u['id'] + '-P')
    for v in vocab:
        v['bororo'] = rewu(v['bororo'], norm, v['id'])
    for c in check:
        c['proposta'] = rewu(c['proposta'])
    parse.norm = norm
    return out, verses, vocab, notes, check


def write(name, rows, cols):
    with (DIR / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true', help='grava as tabelas (sem isto, só simula)')
    a = ap.parse_args()
    units, verses, vocab, notes, check = parse()
    print(f'{len(units)} estrofes, {len(verses)} versos, {len(vocab)} entradas de vocabulário, {len(notes)} notas, {len(check)} a conferir')
    print('Tokens (letras):', sum(len(words(u['bororo'])) for u in units), '· na paráfrase:', sum(len(words(u['parafrase_bororo'])) for u in units))
    print('Com português:', sum(bool(u['portuguese']) for u in units), '· com paráfrase:', sum(bool(u['parafrase_bororo']) for u in units))
    for code, name, _ in CLANS:
        us = [u for u in units if u['cla'] == name]
        print(f"  {name}: {len(us)} estrofes ·", dict(Counter(u['genero'] or '?' for u in us)), '· CDs', sorted({u['cd'] for u in us}))
    if not a.apply:
        print('Simulação: nada gravado (use --apply).')
        return
    write('boe_ekeroia_parallel.tsv', units, ['id', 'cla', 'cd', 'genero', 'titulo', 'numero', 'faixa', 'versos', 'bororo', 'portuguese', 'parafrase_bororo', 'nota'])
    write('boe_ekeroia_versos.tsv', verses, ['id', 'estrofe', 'verso', 'tipo', 'source', 'bororo', 'vocalizacao'])
    write('boe_ekeroia_vocabulario.tsv', vocab, ['id', 'bororo', 'portuguese'])
    write('boe_ekeroia_notas.tsv', notes, ['id', 'tipo', 'texto'])
    write('boe_ekeroia_normalizacao.tsv', parse.norm, ['id', 'fonte', 'corbo', 'regra'])
    write('boe_ekeroia_conferir.tsv', check, ['id', 'motivo', 'fonte', 'proposta'])
    print('Gravado em', DIR.relative_to(ROOT))


if __name__ == '__main__':
    main()
