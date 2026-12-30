#!/usr/bin/env python3
"""Cantos fúnebres e cantos festivos bororo: importa as letras recolhidas pelo Pe. Gonçalo Ochoa Camargo.

Fontes: CorBo_vNext/texts/cantos-funebres/source/ e CorBo_vNext/texts/cantos-festivos/source/ (um .docx por documento;
lista em OBRAS). O script não altera as fontes.

Saídas, em cada coleção (<nome> = funebres ou festivos):
  <nome>_parallel.tsv      uma estrofe (versos unidos por " / ") ou parágrafo por linha, na ordem da fonte
  <nome>_obras.tsv         um documento por linha: título, informante, lugar e data, arquivo
  <nome>_normalizacao.tsv  cada mudança de grafia
  <nome>_conferir.tsv      casos a conferir por FFG

`tipo`: texto · interpretacao (paráfrase em bororo com tradução) · titulo · vocabulario · nota (português).
`repetido_em`: a mesma estrofe já está noutra unidade do corpus; aparece no leitor, mas não entra no índice.
Regras no texto bororo: as do Boe Eke Roia (scripts/build_boe_ekeroia.py) e as das filas do Editor do CorBo
(REGRAS em scripts/fix_fila_editor_ekeroia_20261228.py), aplicadas já aqui.

Uso:  python scripts/build_cantos_ochoa.py [--apply]     (depois de build_corpus_indexes.py, para achar as repetições)
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict

import build_aroe_etawujedu as A
import build_boe_ekeroia as B
import fix_fila_editor_ekeroia_20261228 as F

ROOT = B.ROOT
COQ, KAN, HEL, FIL = 'Frederico Coqueiro', 'Antônio Kanajó Brame', 'Helinho Kuruguga Eiga', 'Filipe Kuruguga'
CK = f'{COQ} (letra), {KAN} (canto)'
# arquivo, título, informante, lugar, data, primeiro parágrafo do texto, opções
OBRAS = {
    'cantos-funebres': ('funebres', 'BOR-CORBO-FUN', [
        ('ordem_dos_cantos', 'Ordem dos Cantos do Funeral', f'{COQ}, {KAN}, {HEL}', 'Meruri', '1978–2005', 63, {'secoes'}),
        ('roia_kurireu', 'Roia Kurirewu', f'{COQ}, {KAN}', 'Meruri', '1978–2006', 1, {}),
        ('roia_kurireu_breve', 'Roia Kurirewu (fragmentos)', COQ, 'Meruri', '1978', 0, {}),
        ('cibae_etawado', 'Cibae Etawado', CK, 'Meruri', '', 3, {}),
        ('ekureuge', 'Ekurewuge', f'Frederico Okogere, {KAN}', 'Tadarimana e Meruri', '1978–2006', 46, {}),
        ('roia_mugureu_boeco_jiwu', 'Roia Mugurewu Boeco Jiwu', CK, 'Meruri', '1980–2006', 19, {}),
        ('roia_mugureu_meri_jiwu', 'Roia Mugurewu Meri Jiwu', f'{COQ}, {KAN}', 'Meruri', '', 0, {}),
        ('tuguo', 'Tuguo', CK, 'Meruri', '1986–2006', 33, {}),
        ('paruia', 'Paruia', FIL, 'Meruri', '1994', 26, {'dicionario'}),
        ('juredoge', 'Juredoge', COQ, 'Meruri', '1982', 41, {'par'}),
        ('jure_kia', 'Jure Kia', COQ, 'Meruri', '1982', 32, {'par'}),
        ('kiege_barege', 'Kiege Barege', COQ, 'Meruri', '1978', 38, {}),
        ('kiege_barege_kanajo', 'Kiege Barege (Baio togire)', KAN, 'Meruri', '', 0, {}),
        ('todugodu_kamace_ice', 'Todugodu Kamace Ice', '', 'Meruri', '', 0, {}),
        ('aroe_enogwari', 'Aroe Enogwari', COQ, 'Meruri', '', 35, {}),
        ('bakure_enogwari', 'Bakure Enogwari, Ireai e outros cantos', COQ, 'Meruri', '1986', 0, {'par'}),
        ('aije_akirireu', 'Aije Akirirewu', COQ, 'Meruri', '1978', 34, {}),
        ('aije_paru', 'Aije Paru', '', '', '', 0, {'kleber'}),
        ('bure_towodo', 'Bure Towodo', '', 'Meruri', '', 0, {}),
        ('marenaruie_garcas_1987', 'Marenaruie (Garças, 1987)', '', 'Garças', '1987', 0, {}),
        ('marenaruie_paiwoe_1986', 'Marenaruie de Bokodori para Paiwoe', COQ, 'Garças', '1986', 0, {}),
        ('marenaruie_crianca_1997', 'Marenaruie de criança baadojeba', '', 'Garças', '1997', 0, {'caixa'}),
        ('marenaruie_2000', 'Marenaruie (2000)', '', 'Meruri', '2000', 0, {}),
        ('marenaruie_2002', 'Marenaruie (2002)', '', 'Garças', '2002', 0, {}),
        ('roia_kurireu_enciclopedia_iii', 'Roia Kurirewu (Enciclopédia Bororo III, 1)', '', '', '', 0, {'tabela'}),
    ]),
    'cantos-festivos': ('festivos', 'BOR-CORBO-FES', [
        ('reruia_kanajo_2006', 'Reruia', KAN, 'Meruri', '2006', 0, {}),
        ('reruia_kanajo_2004', 'Reruia (com interpretação)', KAN, 'Meruri', '2004', 0, {}),
        ('reruia_coqueiro', 'Reruia (Aroe Ereru)', COQ, 'Meruri', '1982', 29, {'glotal'}),
        ('jure_paru', 'Paru (Ipare Ereru, Reruia)', FIL, 'Meruri', '1997', 0, {}),
        ('ipare_ereru', 'Ipare Ereru', f'{KAN}, Antônio Caio Aijepa', 'Meruri', '1995', 37, {'par'}),
        ('awararege', 'Awararege', KAN, 'Meruri', '2005', 0, {}),
        ('nominacao', 'Cantos da nominação', KAN, 'Meruri', '', 3, {}),
        ('boe_emoriae', 'Boe Emoriae', f'{KAN} e outros', 'Meruri', '', 0, {'par', 'semserie'}),
        ('boe_ewuredurae', 'Boe Ewuredurae', KAN, 'Meruri', '', 44, {}),
        ('mano_paru', 'Mano Paru', CK, 'Meruri', '1984–2005', 3, {}),
        ('barege_eparu', 'Barege Eparu', COQ, 'Meruri', '1985–1986', 42, {'par', 'nomes'}),
        ('kare_eparu', 'Kare Eparu', COQ, 'Meruri', '1985', 27, {'par'}),
        ('kare_eparu_roiao_filipe', 'Roiao de Kare Eparu', FIL, 'Meruri', '1997', 0, {}),
        ('kare_eparu_roiao_kuiaru', 'Roiao de Kare Eparu (1999)', 'José Carlos', 'Garças', '1999', 0, {}),
        ('kare_eparu_kleber', 'Roiao de Kare Eparu (Kleber)', '', '', '', 0, {'kleber'}),
        ('aroe_enogwage_paru', 'Aroe Enogwage Paru', COQ, 'Meruri', '1985–1986', 32, {'par'}),
        ('aroe_enogwage_paru_helinho', 'Aroe Enogwage Paru (Helinho)', HEL, 'Garças', '1999', 0, {}),
        ('kuiada_paru', 'Kuiada Paru', f'{COQ}, Kuiaru', 'Meruri', '1986–2005', 1, {}),
        ('canto_do_gaviao', 'Canto do gavião (Kuruguga)', COQ, 'Meruri', '1982', 0, {}),
        ('akiridoge_1999', 'Akiridoge Ewure Kowudu Paru (Jora)', '', 'Garças', '1999', 0, {}),
        ('akiridoge', 'Akiridoge', '', 'Garças', '1999', 0, {}),
        ('roia_inoro', 'Roia Inoro', COQ, 'Meruri', '1985', 0, {'glotal', 'literal'}),
        ('canto_de_kaiwo', 'Canto de Kaiwo', HEL, 'Garças', '', 0, {}),
        ('iwodo_paru', 'Dança do Iwodo Paru', f'{KAN}, {HEL}', '', '', 0, {'kleber'}),
        ('cantos_ditados_kanajo', 'Cantos ditados por Kanajó', KAN, 'Meruri', '2004', 0, {}),
        ('oieigo_ritual', 'Ritual de Oieigo', COQ, 'Meruri', '1986', 3, {'semserie'}),
    ]),
}
B.PTW |= set('''sua seu seus suas do da dos das mulher filho filha lugar casa nome rapaz onça tambor chocalho colar arara tucano terra alma almas
finado funeral letra coqueiro kanajó helinho meruri informante informantes documentado documentação gravado sr obs cd disco faixa faixas interpretado
observações preliminares vezes tudo cantar dança dançar homens homem mulheres chefe chefes todos ou é ser está estão vai vão vem fica quer dizer lua sol
estrela bico penas pena belo bonita lindo linda morro aldeia pátio água fogo grupo clã clãs cada dado entra aparece junto brigando copiado computador este esta esse essa isso sobre entre depois antes diz
dizem canta música pertence cantado mesma versão variante ao aos sem mais muito muitos brinco milho agora ainda assim mundo meio corpo cabeça olho mão
gavião garça lontra mutum tatu porco capivara veado anta socó anhuma pacu dourado pintado cf ex rituais ritual clique agonia primeira segunda cantando falando gritado entendido animado pedaço trata espírito rio nossa nosso'''.split())
B.PTW -= {'marido', 'rio', 'ou'}
_pt = B.is_pt
# sílabas do bororo são abertas: encontros consonantais e consoante final são sinal de português
NAO_BOR = re.compile(r'(?!([bcdgjkmnprtw])\1|[kgjt]w)[bcdgjkmnprtw]{2}|..[bcdgjkmnprt]$', re.I)
B.is_pt = lambda w: w.lower() not in ('icá', 'içá') and _pt(w) or bool(len(w) > 3 and not A.VOZ.match(w) and NAO_BOR.search(re.sub(r'(.)\1+', r'\1', w)))
B.RO_AMBIG |= {'marido'}
CASO = re.compile(r'FAIXA|\bCDs?\s*\d|Disco\b', re.I)
SO_NUM = re.compile(r"^\s*\(?(?:\d{1,3}(?:\s*[.,]\s*\d{1,2})*\s*[a-h]?|[A-H]|[a-d]|[IVX]+|\d[a-h])\s*[.)\-+]*[\s.+]*$")
CAB = re.compile(r"^\s*(?:\(?\d{1,3}(?:\s?\.\s?\d{1,2})*\s*[a-h]?\s*[.)]+[\s.)+]*|[a-hlA-D]\s*[.)]+\s*(?=\S)|[-–•]\s*)+")
PONTOS = re.compile(r'^[\s.…_\-]+$')
VEZES = re.compile(r'\(\s*(\d+|n)\s*(?:[xX]|v?ezes)?\s*\)')
NOTA = re.compile(r'^\s*\(?(?:Obs|Nota|Cf\b|Refere|Cantad|Canta\b|Recitad|Informante|Letra|Documenta|Explica|Observa|Vers[aã]o|Semelhante|Repet|O mesmo|A mesma|Pertence|Kanaj[oó]\b|Coqueiro\b|Helinho\b)', re.I)
PRE = re.compile(r'^\s*(?:Com|Canto|Cantos|Documentad\w*|Informantes?)\b')
LUGAR = re.compile(r'\b(?:Meruri|Tadarimana|Garças|Fragmentos)\b.*\d')
CLA = re.compile(r'^\s*\(?\s*(?:de\s+)?(?:bad|kie|ki\b|bok|bak(?!ororo)|paiw|apib|iwag|aroroe|tugareg|ecerae)', re.I)
NOMES = set('torowari aturuwa aijoio bakororo bokuwojeba bakorororodo aroia bureikabeio'.split())


# grafias já decididas por FFG nas filas do Editor do CorBo (12/2026)
MAIS = [(re.compile(rf'\b({a})\b', re.I), b) for a, b in (
    ('jitu', 'ji tu'), ('oinoduji', 'oino duji'), ('akoino', 'ako oino'), ('boei', 'boe ei'))]
JI = re.compile(r'\b(iera|bapera|pegarewu)ji\b', re.I)


def tidy(t):
    return re.sub(r'^[\s.,;:]+(?=[^\s.,;:])', '', B.squeeze(re.sub(r'\s+([.,;:!?])', r'\1', t)))


def cauda(bare, modelos):
    """“kaia are, kaia are, “ “” sob “jure are, jure are, Bakororo, Bakororo”: o resto do verso-modelo"""
    toks = B.TOK.findall(bare)
    m = next((i for i, t in enumerate(toks) if t in B.DIT), len(toks))
    if not m or m == len(toks) or any(t not in B.DIT for t in toks[m:]):
        return ''
    for base in reversed(modelos):
        if len(base) > m >= 2 and B.bare_word(base[m - 1]) == B.bare_word(toks[m - 1]):
            return ' '.join(toks[:m] + list(base[m:]))
    return ''


RAIZES = 'atugo enawu urugu akiri oiaga ukiga ukuie uworo kaworu kireru'.split()
B.CLASSES += [{r + f for r in RAIZES} | ({'akiria', 'ukuieia'} if f == 'ia' else set())
              for f in ('', 'ia', 'iace', 'io', 'reu', 'rewu', 're', 'iareu', 'iarewu', 'iare', 'dudo', 'durega')]


def completar(txt, modelos):
    """verso abreviado: põe a palavra nova no lugar que muda na série; devolve '' se o lugar não for claro"""
    novo = [t for t in B.TOK.findall(txt) if t not in B.DIT]
    chave = [B.bare_word(x) for x in novo]
    for base in reversed(modelos):
        if len(base) <= len(novo):
            continue
        b = [B.bare_word(x) for x in base]
        d = {b.index(x) - i for i, x in enumerate(chave) if b.count(x) == 1}
        if len(d) == 1:                                   # "Pogodo Bororo" sob "… Aruwa Bororo kae ba kaie"
            k = d.pop()
            if 0 <= k <= len(base) - len(novo):
                return ' '.join(base[:k] + novo + base[k + len(novo):])
    return B.ellipsis(txt, modelos) or variavel(novo, modelos)


def variavel(novo, modelos):
    m = [x for x in modelos if len(x) == len(modelos[-1])] if modelos else []
    if len(m) < 2 or len(novo) != 1:
        return ''
    a, b = m[-2], m[-1]
    muda = [k for k in range(len(a)) if B.bare_word(a[k]) != B.bare_word(b[k])]
    return ' '.join(b[:muda[0]] + novo + b[muda[0] + 1:]) if len(muda) == 1 else ''


def literal(bare, modelos, folga=99):
    """aspas só nas pontas, contadas ao pé da letra: uma palavra do modelo por aspa; o meio (o nome que muda) pode ter outro tamanho.
    Só vale em Barege Eparu (pana bakororo / jureruko) e Roia Inoro; nos outros documentos as aspas não são contadas com rigor"""
    toks = B.TOK.findall(bare)
    pre = [t in B.DIT for t in toks]
    if all(pre) or not any(pre):
        return ''
    p, q = pre.index(False), pre[::-1].index(False)
    meio = toks[p:len(toks) - q]
    if any(t in B.DIT for t in meio):
        return ''
    for base in reversed(modelos):
        if p + q < len(base) and (folga == 99 or len(base) - p - q == folga and len(meio) == 1) and not (q == 1 and len(B.bare_word(base[-1])) == 1):
            return ' '.join(list(base[:p]) + meio + list(base[len(base) - q:] if q else []))
    return ''


class Obra:
    def __init__(self, uid, op):
        self.uid, self.op, self.rows, self.norm, self.check = uid, op, [], [], []
        self.modelos, self.versos, self.numero, self.voc, self.interp, self.vaga = [], None, '', False, False, None

    def id(self, extra=1):
        return f'{self.uid}-{len(self.rows) + extra:03d}'

    def grafia(self, t, uid):
        x = re.sub(rf"(?<={B.LET}{{2}})['’‘´`](?={B.LET}{{2}})", '', t)
        if x != t:
            for m in re.finditer(rf"{B.LET}+(?:['’‘´`]{B.LET}+)+", t):
                n = re.sub(rf"(?<={B.LET}{{2}})['’‘´`](?={B.LET}{{2}})", '', m[0])
                if n != m[0]:
                    self.norm.append({'id': uid, 'fonte': m[0], 'corbo': n, 'regra': 'apóstrofo'})
        x = B.rewu(x, self.norm, uid)
        y, quais = F.regras(x)
        z = JI.sub(r'\1 ji', y)
        for a, b in MAIS:
            z = a.sub(lambda m: b[0].upper() + b[1:] if m[0][0].isupper() else b, z)
        if z != y:
            y, quais = z, quais + ['separação decidida nas filas do editor']
        if y != x:
            self.norm.append({'id': uid, 'fonte': x, 'corbo': y, 'regra': '; '.join(quais)})
        return y

    def add(self, tipo, fonte, bororo='', por='', glosa=''):
        uid = self.id()
        self.rows.append({'id': uid, 'n': len(self.rows) + 1, 'tipo': tipo, 'numero': self.numero if tipo == 'texto' else '', 'source': fonte,
                          'bororo': self.grafia(bororo, uid) if bororo else '', 'portuguese': por, 'glosa': glosa, 'repetido_em': ''})

    def fecha(self):
        if self.versos:
            v, self.versos = self.versos, None
            if len(v) > 1 and re.fullmatch(r'[a-d]', v[0][1]):          # "13. a." numa linha só
                self.numero = f'{self.numero}{v[0][1]}'
                v[1] = (v[0][0] + ' ' + v[1][0],) + v[1][1:]
                v = v[1:]
            self.add('texto', ' / '.join(x[0] for x in v), ' / '.join(x[1] for x in v if x[1]), '', '; '.join(dict.fromkeys(g for x in v for g in x[2])))
            self.numero = ''

    def nota(self, t, tipo='nota'):
        self.fecha()
        self.add(tipo, t, '', t.strip())

    def linha(self, raw, gap):
        t = B.squeeze(raw)
        if gap:
            self.fecha()
        if PONTOS.match(t) or not t:
            return
        if SO_NUM.match(raw):
            self.fecha(); self.modelos = []; self.voc = self.interp = False
            self.numero = t.strip(' .)+-('); return
        m = B.INTERP.match(t) or re.match(r'^\s*\(?\s*[Ii]\w*nterp\w*[^:]{0,25}:\s*', t)
        if m:
            self.fecha(); self.voc = False
            bo, pt = B.split_gloss(t[m.end():].strip(' )'))
            if B.pt_share(bo) > .15 and not pt:
                bo, pt = '', bo
            alvo = next((r for r in reversed(self.rows) if r['tipo'] == 'texto'), None)
            if bo:
                self.add('interpretacao', t, bo, pt)
            elif alvo is self.rows[-1] if self.rows else False:
                alvo['portuguese'] = B.squeeze(alvo['portuguese'] + ' ' + pt)
                alvo['source'] += ' ‖ ' + t
            else:
                self.add('nota', t, '', pt)
            self.interp = True
            return
        if '[nome omitido]' in t:                              # nomes de finados e parentes, retirados também dos .docx (FFG, 30/12/2026)
            self.nota(t); return
        if B.VOCAB.match(t):
            self.fecha(); self.voc, self.interp = True, False
            r = B.squeeze(B.VOCAB.sub('', t))
            if B.words(r):
                self.add('vocabulario', t, '', r)
            return
        ws0 = B.words(t)
        letras = [c for c in re.sub(r'\([^)]*\)', '', t) if c.isalpha()]
        titulo = CASO.search(t) or (len(letras) > 3 and all(c.isupper() for c in letras) and not any(c in B.DIT for c in t) and 'caixa' not in self.op)
        if titulo and len(ws0) <= 40:
            self.fecha(); self.modelos = []; self.voc = self.interp = False; self.numero = ''
            self.add('titulo', t, '', t); return
        igual = re.match(r'^([^=]{2,70}?)\s*=\s*(.+)$', t if self.voc else B.squeeze(B.outer_parens(t)[0]))
        if igual and not (t.startswith('(')) and (self.voc or len(B.words(igual[1])) <= 5):
            self.fecha(); self.add('vocabulario', t, '', t); return
        if self.voc and not gap and len(ws0) <= 12 and re.search(r'[:;,]\s|^\s*[(“]', t) and B.pt_share(t) > .2:
            self.add('vocabulario', t, '', t); return
        corpo = CAB.sub('', raw) if not re.match(r'^\s*[-–]\s*\d', raw) else raw
        num = B.squeeze(raw[:len(raw) - len(corpo)]).strip(' .)+-–(')
        quando = re.match(r'^\s*((?:Até a|Depois da)[^:]{3,20}):\s*', corpo)
        corpo = corpo[quando.end():] if quando else corpo
        repete = VEZES.findall(corpo)
        refrao = re.search(r'(?<!\w)O\.?\s?[Kk](?!\w)[.:]*', corpo)          # "OK" (oto kirimidu) é indicação de refrão
        if refrao:
            corpo = re.sub(r'(?<!\w)O\.?\s?[Kk](?!\w)[.:]*', ' ', corpo)
        corpo = VEZES.sub(' ', corpo)
        corpo = re.sub(r'(?<![^\W_])\d\s*[xX]\b(?:\s*tudo)?|(?<=[a-z])\d[xX]\b', lambda m: repete.append(m[0][0]) or ' ', corpo)
        colunas = [B.squeeze(x) for x in re.split(r'\s{4,}|\t', corpo.strip()) if x.strip()]
        if len(colunas) == 2 and colunas[0].strip('. ').lower() == colunas[1].strip('. ').lower() and not any(c in B.DIT for c in corpo):
            corpo = corpo[:len(corpo) - len(corpo.lstrip())] + colunas[0]
        vaga = None
        # (Meremere) odotuia oweceraie: a palavra entre parênteses é a que varia na série, faz parte do verso
        while True:
            m = re.match(rf'^(\s*)((?:{B.LET}+\s+)*)\(([^()=]+)\)(?=\s*\(?{B.LET})', corpo)
            if not (m and not m[2] and len(B.words(m[3])) <= 3 and not B.pt_share(m[3]) and not CLA.match(m[3])):
                break
            vaga = vaga or len(B.words(m[3]))
            corpo = m[1] + m[3] + corpo[m.end():]
        bare, parens = B.outer_parens(corpo)
        parens = [x for x in map(B.squeeze, parens) if x and not re.fullmatch(r'(?i)o\.?\s?k\.?', x)] + (['OK (refrão)'] if refrao else []) + ([quando[1]] if quando else [])
        if not B.words(bare) and parens and not refrao and B.words(parens[0]) and B.pt_share(parens[0]) < .15 and not CLA.match(parens[0]) and not NOTA.match(parens[0]):
            bare, parens = ' '.join(parens), []
        ws = B.words(bare)
        share = B.pt_share(bare)
        if share < .5 and not any(map(_pt, ws)):           # só palavras com cara de erro de digitação: é bororo
            share = 0
        if ws and (PRE.match(bare) and len(ws) <= 6 or LUGAR.search(t) and len(ws0) <= 12 or re.search(r'\bé\b(?!\s*\.)', bare) and len(ws) <= 5):
            self.fecha(); self.add('nota', t, '', t); return
        if ws and len(ws) <= 8 and (re.search(r'\b(?:de|grita)\b', bare) or re.match(r'^[IVX]+\. ', t) and B.pt_share(t) > .05):
            self.fecha(); self.modelos = []; self.add('titulo', t, '', t); return
        if 'secoes' in self.op and re.match(r'^\d\.\d', num) and 0 < len(ws) <= 6 and '..' not in bare:
            self.fecha(); self.modelos = []; self.add('titulo', t, '', t); return
        if not ws and not any(c in B.DIT for c in bare):
            if not parens:
                return
            g = '; '.join(parens)
            if self.versos:
                if 'par' in self.op and B.pt_share(g) > .15 and not NOTA.match(g):
                    self.fecha(); self.traducao(t, g)
                else:
                    self.versos[-1][2].extend(parens)
            elif 'par' in self.op and B.pt_share(g) > .15 and not NOTA.match(g):
                self.traducao(t, g)
            else:
                self.add('nota', t, '', g)
            return
        if '=' in bare and len(ws) > 6:                    # frase bororo = tradução
            bo, pt = map(str.strip, bare.split('=', 1))
            if B.pt_share(bo) < .1 and B.pt_share(pt) > .25 and len(B.words(bo)) >= 4:
                self.fecha(); self.add('texto', t, tidy(re.sub(rf'[{B.DIT}]', '', bo)), pt, '; '.join(parens)); return
        if share > (.26 if len(ws) >= 4 else .49):
            if self.interp and not gap and self.rows and self.rows[-1]['tipo'] in ('texto', 'interpretacao', 'nota') and self.versos is None:
                self.rows[-1]['portuguese'] = B.squeeze(self.rows[-1]['portuguese'] + ' ' + t)
                self.rows[-1]['source'] += ' ' + t
                return
            self.fecha()
            bo, pt = B.split_gloss(bare) if len(ws) > 8 else ('', '')
            if bo and pt and len(B.words(bo)) >= 4 and B.pt_share(bo) < .05 and B.pt_share(pt) > .35 and '=' in bare:
                self.add('texto', t, tidy(bo), pt, '; '.join(parens)); return
            if 'par' in self.op and not NOTA.match(t) and self.rows and self.rows[-1]['tipo'] == 'texto':
                self.traducao(t, t); return
            self.add('nota', t, '', t); return
        self.voc = self.interp = False
        if self.versos is None:
            self.vaga = None
        self.verso(raw, corpo, bare, parens, repete, num, t, ws)
        if vaga and self.versos and len(ws) > vaga and self.modelos:
            self.vaga = (vaga, self.modelos[-1])

    def traducao(self, fonte, g):
        if self.rows and self.rows[-1]['tipo'] == 'texto':
            r = self.rows[-1]
            r['portuguese'] = B.squeeze(r['portuguese'] + ' ' + CAB.sub('', g).strip(' ()'))
            r['source'] += ' ‖ ' + fonte
        else:
            self.add('nota', fonte, '', g)

    def verso(self, raw, corpo, bare, parens, repete, num, t, ws):
        dit = any(c in B.DIT for c in bare)
        indent = len(raw) - len(raw.lstrip())
        citacao = re.search(rf'“[^“”]*{B.LET}[^“”]*”', bare) and not re.search(r'“\s+“|“\s*$|”\s+”|^\s*[“”]', bare)
        uid = self.id()
        prosa = len(ws) >= 22
        if prosa:
            self.fecha(); uid = self.id()
        if dit and citacao:
            txt, st = re.sub(rf'[{B.DIT}]', '', bare), 'ok'
        elif dit and cauda(bare, self.modelos[-6:]):
            txt, st = cauda(bare, self.modelos[-6:]), 'ok'
        elif dit and self.modelos:
            txt, st = B.expand(re.sub(r'\s+$', '', bare), self.modelos[-6:], indent)
            if not B.words(bare) and len(self.modelos) >= 1:
                txt, st = ' '.join(self.modelos[-1]), 'ok'
            m = re.search(rf"\s+((?:U(?:\s*[uU])*|[Ww]o)\s*[!.….\s]+(?:[Ww]o[\s!.…]*)*)$", bare)
            if st != 'ok' and m:                           # "“ “ jureiao “ U u u u!": a vocalização fica fora da conta
                semvoz = [B.Model(B.TOK.findall(re.sub(r"\s+(?:U(?:\s*[uU])*|[Ww]o)\s*[!.….\s]*(?:[Ww]o[\s!.…]*)*$", '', ' '.join(x)))) for x in self.modelos[-6:]]
                t2, s2 = cauda(bare[:m.start()], semvoz), 'ok'
                if not t2:
                    t2, s2 = B.expand(bare[:m.start()], semvoz, indent)
                if s2 != 'aberto':
                    txt, st = t2 + ' ' + m[1], s2
            folga = 99 if 'literal' in self.op else 2 if 'nomes' in self.op else 0
            if st == 'proposta' and folga and indent < 8:
                txt = literal(bare, self.modelos[-6:] if folga == 99 else self.modelos[-1:], folga) or txt
            txt = re.sub(rf'[{B.DIT}]', ' ', txt)
        elif dit:
            txt = re.sub(rf'[{B.DIT}]', ' ', bare)
            st = 'aberto' if re.search(rf'[{B.DIT}]\s*[{B.DIT}]|^\s*[{B.DIT}]\s', bare) else 'ok'
        else:
            txt, st = bare, 'ok'
        vao = len(re.match(r'\s*', corpo)[0]) if num else 0
        espaco = max(indent if not num else 0, len(raw) - len(raw.lstrip()) if not num else 0, vao, len(num and raw[:len(raw) - len(corpo)]) - len(num) - 2 if num else 0)
        txt = tidy(txt)
        if self.vaga and self.versos and not dit and len(ws) <= self.vaga[0] + 1 and len(self.vaga[1]) > len(ws):
            n, base = self.vaga
            cheio = tidy(completar(txt, self.modelos[-6:])) or tidy(' '.join(B.TOK.findall(txt) + list(base[n:])))
            self.check.append({'id': uid, 'motivo': 'verso completado pelo script', 'fonte': t, 'proposta': cheio})
            txt = cheio; ws = B.words(txt)
        serie = 'semserie' not in self.op and self.modelos and self.versos and not dit and not self.vaga and not re.search(r'[!…]|\.\.', txt) and max(map(len, self.modelos[-4:])) > max(len(ws), 2 if espaco < 6 else 0)
        if serie and len(ws) <= 3 and (espaco >= 6 or len(ws) <= 2 and num and '!' not in txt and completar(txt, self.modelos[-6:])):
            cheio = completar(txt, self.modelos[-6:])
            self.check.append({'id': uid, 'motivo': 'verso completado pelo script' if cheio else 'só a palavra que muda, sem completar', 'fonte': t, 'proposta': tidy(cheio) or txt})
            txt = tidy(cheio) or txt
        if st != 'ok':
            self.check.append({'id': uid, 'motivo': 'aspas: proposta do script' if st == 'proposta' else 'aspas: sem expandir', 'fonte': t, 'proposta': txt})
        if not re.search(B.LET, txt):
            return
        if 'caixa' in self.op:
            txt = ' '.join(w.capitalize() if w.lower().strip('.') in NOMES else w.lower() for w in txt.split())
            txt = re.sub(r'(\w+ coio)(?= Bakorororodo)', lambda m: m[0].title(), txt)
            txt = txt if self.versos else txt[0].upper() + txt[1:]
        if B.pt_share(txt) > .12:
            self.check.append({'id': uid, 'motivo': 'português no texto', 'fonte': t, 'proposta': txt})
        for g in parens:
            if len(B.words(g)) >= 5 and B.pt_share(g) < .1:
                self.check.append({'id': uid, 'motivo': 'frase em bororo na glosa?', 'fonte': t, 'proposta': g})
        gl = parens + [f'repete {n}×' for n in repete]
        if prosa:
            if num:
                self.numero = num
            self.add('texto', t, txt, '', '; '.join(gl)); self.numero = ''
        else:
            if self.versos is None:
                self.versos = []
                if num and not self.numero:
                    self.numero = num
            self.versos.append((t, txt, gl))
        if len(B.words(txt)) <= 16:
            self.modelos.append(B.Model(x for x in B.TOK.findall(txt) if x not in B.DIT))


def grams(ws, n=5):
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def limpa(s):
    return [B.bare_word(w) for w in B.words(s.replace('/', ' '))]


def repetidas(todas):
    """marca as estrofes (≥ 8 palavras) cujo texto já está noutra coleção do índice ou num documento anterior desta importação"""
    p = ROOT / 'docs/data/corbo-units.json'
    assert p.exists(), 'rode antes: python3 scripts/build_corpus_indexes.py'
    onde = defaultdict(set)
    for u in json.loads(p.read_text(encoding='utf-8')):
        if not u['id'].startswith(('BOR-CORBO-FUN', 'BOR-CORBO-FES')):
            for g in grams(limpa(u['b'])):
                onde[g].add(u['id'])
    n = Counter()
    for obra in todas:
        proprias = []
        for r in obra.rows:
            if r['tipo'] != 'texto':
                continue
            g = grams(limpa(r['bororo']))
            if len(g) >= 4:
                c = Counter(i for x in g for i in onde.get(x, ()))
                if c:
                    i, k = min(c.items(), key=lambda x: (-x[1], x[0]))
                    if k / len(g) >= .9:
                        r['repetido_em'] = i
                        n[i.rsplit('-', 1)[0] if i.count('-') > 3 else i] += 1
                        continue
            proprias.append((r['id'], g))
        for i, g in proprias:
            for x in g:
                onde[x].add(i)
    return n


NUM = re.compile(r'^\s*(\d{1,3})\s*\.?\s*(?=\S)')


def tabela(o):
    """Roia Kurirewu da Enciclopédia Bororo III, 1 (César Albisetti): cada linha da tabela é uma estrofe; versos numerados
    na 1ª coluna e tradução na 2ª. A 3ª coluna (notas da Enciclopédia) não entra."""
    def itens(cel, trad):
        out, k = {}, None
        for x in (B.squeeze(re.sub(r'\s{4,}|\t+', ' | ', y.strip())) for y in cel):
            m = NUM.match(x)
            if m:
                k = int(m[1]); out[k] = x[m.end():]
            elif k and B.words(x) and not re.match(r'^[-–*]|^Chefes|^Homens$', x) and (trad or B.pt_share(x) < .3):
                out[k] += ' ' + x
        return out
    body = B.ET.fromstring(B.zipfile.ZipFile(B.SRC).read('word/document.xml'))
    for tr in body.iter(B.W + 'tr'):
        cels = []
        for tc in tr.findall(B.W + 'tc'):
            linhas = []
            for p in tc.findall(B.W + 'p'):
                s = ''.join((c.text or '') if c.tag == B.W + 't' else '\t' if c.tag == B.W + 'tab' else '\n' if c.tag == B.W + 'br' else '' for c in p.iter())
                linhas += s.split('\n')
            cels.append(linhas)
        bo, pt = itens(cels[0], False), itens(cels[1] if len(cels) > 1 else [], True)
        tit = next((B.squeeze(x) for x in cels[0] if re.match(r'^\s*[-–]?\s*[IVXL]+\s*[-–]?\s*$', x)), '')
        if not bo:
            for x in map(B.squeeze, cels[0]):
                if len(B.words(x)) > 1:
                    o.add('nota', x, '', x)
            continue
        if tit:
            o.add('titulo', tit, '', 'Estrofe ' + tit.strip(' -–'))
        for k in sorted(set(bo) | set(pt)):
            if k not in bo:
                o.check.append({'id': o.id(), 'motivo': f'falta o verso {k} na fonte', 'fonte': pt[k], 'proposta': ''})
                o.add('nota', pt[k], '', f'{k}. [verso ausente na fonte] {pt[k]}'); continue
            t = re.sub(r'\(?\s*\d+\s*\)', ' ', bo[k])
            col = [x.strip() for x in t.split('|') if x.strip()] if 84 <= k <= 117 else [t.replace('|', ' ')]     # chefes e mulheres | homens
            if any(c in B.DIT for c in t):
                a = re.sub(rf'[{B.DIT}].*', '', t).strip(' |')
                col = [a, a, col[-1]]
            txt = tidy(re.sub(r'\s*\|\s*', ' ', t)) if len(col) < 2 else ' / '.join(tidy(x) for x in col)
            if any(c in B.DIT for c in txt):
                o.check.append({'id': o.id(), 'motivo': 'aspas: sem expandir', 'fonte': bo[k], 'proposta': txt})
            por = re.sub(r'\s*\|\s*', ' / ', re.sub(r'\s*Cf\. EB III.*$', '', pt.get(k, ''))).strip(' /')
            if not por:
                o.check.append({'id': o.id(), 'motivo': 'sem tradução na fonte', 'fonte': bo[k], 'proposta': ''})
            o.numero = str(k)
            o.add('texto', bo[k].replace(' | ', ' '), txt, B.squeeze(por))


def write(d, name, rows, cols):
    with open(d / name, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def importar():
    saida, todas = {}, []
    for col, (nome, prefixo, obras) in OBRAS.items():
        lista = []
        for k, (arq, titulo, quem, lugar, data, inicio, op) in enumerate(obras, 1):
            B.SRC = ROOT / 'CorBo_vNext/texts' / col / 'source' / f'{arq}.docx'
            o = Obra(f'{prefixo}-{k:02d}', op)
            ult = None
            if 'tabela' in op:
                tabela(o)
            lista_final = False
            for i, s, _ in () if 'tabela' in op else B.joined():
                if i < inicio:
                    continue
                if 'glotal' in op:
                    s = re.sub(r'(?<!\w)[?/](?=[om]\b)|(?<=[oO])\?\s*(?=o\b)', '’', s)
                if 'dicionario' in op and re.match(r'^\s*Dicionário deste canto', s):
                    lista_final = True; o.fecha(); lexico = []
                if lista_final and not re.search(r'[:(]', s) and len(B.words(s)) <= 2:      # lista alfabética das palavras do canto: não é canto
                    lexico.append(B.squeeze(s)); ult = i; continue
                if lista_final and lexico:
                    o.add('vocabulario', ', '.join(lexico), '', ', '.join(lexico)); lexico = []; lista_final = 'Dicionário' in s
                o.linha(s, ult is not None and i - ult > 1)
                ult = i
            if lista_final and lexico:
                o.add('vocabulario', ', '.join(lexico), '', ', '.join(lexico))
            o.fecha()
            o.meta = dict(obra=k, titulo=titulo, informante=quem, lugar=lugar, data=data, arquivo=f'{arq}.docx')
            for r in o.rows:
                r.update(obra=k, titulo_obra=titulo)
            lista.append(o); todas.append(o)
        saida[col] = (nome, lista)
    return saida, repetidas(todas)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true', help='grava as tabelas (sem isto, só simula)')
    a = ap.parse_args()
    saida, rep = importar()
    for col, (nome, lista) in saida.items():
        rows = [r for o in lista for r in o.rows]
        norm, check = [x for o in lista for x in o.norm], [x for o in lista for x in o.check]
        tk = lambda rs: sum(len(B.words(r['bororo'])) for r in rs)
        print(f"\n{col}: {len(lista)} documentos, {len(rows)} linhas {dict(Counter(r['tipo'] for r in rows))}, {tk(rows)} palavras em bororo "
              f"({tk(r for r in rows if r['repetido_em'])} repetidas), {len(norm)} mudanças de grafia, {len(check)} a conferir")
        for o in lista:
            x = o.rows
            o.meta['linhas'] = len(x)
            print(f"  {o.uid[-2:]} {o.meta['titulo'][:42]:42} {len(x):4} linhas {tk(x):5} palavras, {sum(bool(r['repetido_em']) for r in x):3} repetidas, {len(o.check):3} a conferir")
        if a.apply:
            d = ROOT / 'CorBo_vNext/texts' / col
            write(d, f'{nome}_parallel.tsv', rows, ['id', 'obra', 'titulo_obra', 'n', 'tipo', 'numero', 'source', 'bororo', 'portuguese', 'glosa', 'repetido_em'])
            write(d, f'{nome}_obras.tsv', [o.meta for o in lista], ['obra', 'titulo', 'informante', 'lugar', 'data', 'arquivo', 'linhas'])
            write(d, f'{nome}_normalizacao.tsv', norm, ['id', 'fonte', 'corbo', 'regra'])
            write(d, f'{nome}_conferir.tsv', check, ['id', 'motivo', 'fonte', 'proposta'])
            print('  gravado em', d.relative_to(ROOT))
    print('\nRepetições por origem:', dict(rep.most_common(12)))
    if not a.apply:
        print('Simulação: nada gravado (use --apply).')


if __name__ == '__main__':
    main()
