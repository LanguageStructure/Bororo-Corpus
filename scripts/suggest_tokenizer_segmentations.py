#!/usr/bin/env python3
"""Sugestões de segmentação para as planilhas do tokenizador (heurística; não decide análise).

Modelo: [prefixo] base [sufixo ...], na notação do Morph= do CoNLL-U.
  * prefixos, sufixos e o tipo de cada fronteira ('=' clítico, '-' afixo) vêm só das análises confirmadas do
    inventário v6 (Morph= manual do CoNLL-U e decisões de FFG nas planilhas); fronteira vista com os dois tipos,
    ou nunca vista, sai como '+' (tipo a decidir; o build_tokenizer_v6.py não aplica '+'). Os índices pessoais
    são sempre proclíticos ('='), como no guia de anotação; um índice pessoal também pode ser a base de
    sufixos (*u=re*, *e-do*);
  * bases: as bases das análises confirmadas e os lemas do CoNLL-U (VERB, NOUN, ADJ, ADV, PROPN, ADP, PRON, com 2
    ou mais tokens), menos os lemas que se decompõem em prefixo + base ou base + sufixo conhecidos (lemas
    flexionados como *aregodu*, *cedu*);
  * só sai sugestão quando há uma única melhor análise (menos peças, base mais longa); senão, vão as alternativas.
Não sugere expoente zero (0-), nem alomorfia (*egore* = e=ako=re), nem formas com suspeita de português.

  python3 scripts/suggest_tokenizer_segmentations.py --eval      # avalia deixando cada forma confirmada de fora
  python3 scripts/suggest_tokenizer_segmentations.py ewido etai  # sugestões para formas avulsas
Usado por scripts/prepare_tokenizer_frequency_review.py (coluna `sugestao` quando a heurística da planilha não
sugere nada; coluna `fonte_sugestao`).
"""
import argparse
import collections
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "docs/data/tokenizer-v6-site.json"
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
STEM_UPOS = {"VERB", "NOUN", "ADJ", "ADV", "PROPN", "ADP", "PRON"}
PERSON = {"i", "a", "u", "e", "pa", "ce", "ta", "tu"}   # índices pessoais: proclíticos (=)
MIN_STEM = 2
VOWELS = set("aeiouáéíóú")


def nfc(s):
    return unicodedata.normalize("NFC", s).casefold()


def split_morph(value):
    """'kuri=re-wu' -> (['kuri', 're', 'wu'], ['=', '-']), sem os expoentes zero."""
    pieces = re.split(r"[-=]", value)
    seps = re.findall(r"[-=]", value)
    out_p, out_s = [], []
    for k, p in enumerate(pieces):
        if p == "0":
            continue
        if out_p:
            out_s.append(seps[k - 1])
        out_p.append(p)
    return out_p, out_s


def confirmed_analyses(forms):
    out = {}
    for f, e in forms.items():
        for a in e.get("analyses") or []:
            if a.get("status") == "confirmed" and a.get("morph"):
                out[f] = a["morph"]
                break
    return out


def conllu_lemmas():
    lem = collections.Counter()
    for line in CONLLU.open(encoding="utf-8"):
        if not line.strip() or line[0] == "#":
            continue
        c = line.split("\t")
        if len(c) == 10 and c[0].isdigit() and c[3] in STEM_UPOS and c[2] != "_":
            lem[nfc(c[2])] += 1
    return lem


class Model:
    def __init__(self, confirmed, lemmas, exclude=None):
        self.pre = collections.defaultdict(collections.Counter)   # prefixo -> fronteira depois dele
        self.suf = collections.defaultdict(collections.Counter)   # sufixo -> fronteira antes dele
        stems = set()
        for f, m in confirmed.items():
            if f == exclude:
                continue
            p, s = split_morph(m)
            if not p:
                continue
            # índice pessoal + uma peça: o índice é a base (u=re, e-do); com mais peças, é proclítico.
            # outro prefixo (du-) só se aprende quando ainda sobram base e sufixo depois dele
            k = 1 if len(p) > 2 and (p[0] in PERSON or s[0] == "-") else 0
            if k and p[0] not in PERSON:
                self.pre[p[0]][s[0]] += 1
            stems.add(p[k])
            for i in range(k + 1, len(p)):
                self.suf[p[i]][s[i - 1]] += 1
        for x in PERSON:
            self.pre[x] = collections.Counter({"=": 1})   # índice pessoal: sempre proclítico
        cand = {l for l, n in lemmas.items() if n >= 2 and len(l) >= MIN_STEM and l != exclude}
        # sílabas do Bororo são abertas: base de lema terminada em consoante (tuw, tag, paw) é ruído de anotação
        self.stems = {x for x in stems | cand if len(x) >= MIN_STEM and (x in stems or x[-1] in VOWELS)}
        # lemas flexionados: decompõem-se em peças conhecidas com outra base
        for l in sorted(cand - stems):
            if any(l.startswith(p) and l[len(p):] in self.stems for p in self.pre) or \
               any(l.endswith(x) and l[:-len(x)] in self.stems for x in self.suf):
                self.stems.discard(l)

    def boundary(self, counter):
        kinds = [k for k, n in counter.items() if n > 0]
        return kinds[0] if len(kinds) == 1 else "+"

    def parses(self, w):
        out = []
        for pron in PERSON:                 # índice pessoal como base de sufixos: u=re, e-do, pa-do
            if w.startswith(pron) and len(w) > len(pron):
                for chain in self._chains(w[len(pron):]):
                    out.append(([], pron, chain))
        for pre in [""] + sorted(self.pre):
            if pre and (not w.startswith(pre) or len(w) - len(pre) < MIN_STEM):
                continue
            rest = w[len(pre):]
            for i in range(MIN_STEM, len(rest) + 1):
                stem = rest[:i]
                if stem not in self.stems:
                    continue
                for chain in self._chains(rest[i:]):
                    out.append(([pre] if pre else [], stem, chain))
        return out

    def _chains(self, t):
        if not t:
            return [[]]
        res = []
        for j in range(1, len(t) + 1):
            if t[:j] in self.suf:
                res += [[t[:j]] + c for c in self._chains(t[j:])]
        return res

    def fmt(self, parse):
        pre, stem, chain = parse
        s = ""
        if pre:
            s = pre[0] + self.boundary(self.pre[pre[0]])
        s += stem
        for x in chain:
            s += self.boundary(self.suf[x]) + x
        return s

    def suggest(self, w):
        """Devolve (sugestão ou '', alternativas)."""
        ps = self.parses(w)
        if not ps:
            return "", []
        # menos peças; depois, base que não é também um sufixo conhecido; depois, base mais longa
        key = lambda p: (len(p[0]) + 1 + len(p[2]), p[1] in self.suf, -len(p[1]))  # noqa: E731
        ps.sort(key=key)
        best = [p for p in ps if key(p) == key(ps[0])]
        alts = list(dict.fromkeys(self.fmt(p) for p in ps))[:4]
        best = list({self.fmt(p): p for p in best}.values())
        if len(best) == 1 and (best[0][0] or best[0][2]):
            return self.fmt(best[0]), alts[1:]
        return "", alts


def load():
    forms = json.loads(INV.read_text(encoding="utf-8"))["forms"]
    return forms, confirmed_analyses(forms), conllu_lemmas()


def evaluate(confirmed, lemmas):
    """Deixa cada forma confirmada de fora (também como base) e compara a sugestão com a análise confirmada."""
    tot = exact = seg_ok = none = amb = 0
    errors = []
    for f, m in sorted(confirmed.items()):
        p, _ = split_morph(m)
        if len(p) < 2 or "".join(p) != f:
            continue    # só análises concatenativas com mais de uma peça
        tot += 1
        sug, alts = Model(confirmed, lemmas, exclude=f).suggest(f)
        gold = m.replace("0-", "").replace("0=", "")
        if not sug:
            if alts:
                amb += 1
            else:
                none += 1
            errors.append((f, m, sug or ("ambígua: " + " | ".join(alts) if alts else "sem sugestão")))
            continue
        if sug == gold:
            exact += 1
        elif re.split(r"[-=+]", sug) == p:
            seg_ok += 1
            undecided = all(a == b or a == "+" for a, b in zip(re.findall(r"[-=+]", sug), re.findall(r"[-=]", gold)))
            errors.append((f, m, sug + (" (fronteiras certas, tipo a decidir)" if undecided
                                        else " (fronteiras certas, tipo diferente)")))
        else:
            errors.append((f, m, sug))
    return {"formas": tot, "exatas": exact, "fronteiras_certas_tipo_a_decidir_ou_diferente": seg_ok,
            "ambiguas": amb, "sem_sugestao": none, "erradas": tot - exact - seg_ok - amb - none, "casos": errors}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("forms", nargs="*")
    ap.add_argument("--eval", action="store_true")
    a = ap.parse_args()
    forms, confirmed, lemmas = load()
    if a.eval:
        r = evaluate(confirmed, lemmas)
        cases = r.pop("casos")
        print(json.dumps(r, ensure_ascii=False))
        for f, m, s in cases:
            print(f"  {f:16s} confirmada {m:16s} sugestão {s}")
    model = Model(confirmed, lemmas)
    for w in a.forms:
        print(w, *model.suggest(nfc(w)))


if __name__ == "__main__":
    main()
