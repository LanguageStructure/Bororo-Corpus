"""Tokenizador e segmentador do Bororo baseado no inventário v6 do CorBo (o mesmo do site)."""
from __future__ import annotations

import json
import os
import re
import unicodedata
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from .compose import compose

__all__ = ["Tokenizer", "Token", "pretokenize", "TOKEN_RE"]
INVENTORY = "docs/data/tokenizer-v6-site.json"
SITE = "https://languagestructure.github.io/Bororo-Corpus/data/tokenizer-v6-site.json"

# Pré-tokenização igual à do CoNLL-U e à de docs/tokenizer.html (teste: tests/test_pretokenization.py).
# Caractere de palavra: letras, dígitos e marcas combinantes. Os caracteres de uso privado do *Boe Ero*
# (U+F063, U+F086, U+F087) ficam como tokens à parte, como na maior parte do CoNLL-U.
_MARKS = "".join(f"{chr(a)}-{chr(b)}" for a, b in ((0x300, 0x36F), (0x1AB0, 0x1AFF), (0x20D0, 0x20FF)))
_W = rf"(?:[^\W_]|[{_MARKS}])"
TOKEN_RE = re.compile(
    r"\d+(?:[.,]\d{3})+(?![^\W_])"            # número com separador de milhar: 2.000
    rf"|{_W}+(?:['’\-]{_W}+)*"                 # palavra, com hífen ou apóstrofo internos: ko-go-ri-ga
    r"|([.!?*])\1+"                            # sequência do mesmo sinal: ..., .., !!, ***
    r"|…"                                      # reticências em um caractere
    r"|\S",                                    # qualquer outro sinal
    re.UNICODE,
)


@dataclass
class Token:
    form: str
    start: int
    end: int
    kind: str = "word"                 # word | punct | number
    segments: list = field(default_factory=list)    # fatias da grafia (só quando a análise é concatenativa)
    underlying: list = field(default_factory=list)  # morfemas da análise
    morph: str | None = None           # análise na notação do Morph= do CoNLL-U ('=' clítico, '-' afixo, '0' zero)
    status: str = "unanalysed"         # confirmed | proposed | proposed_low_support | unanalysed
    known: bool = False                # a forma está no inventário
    lang_suspect: str | None = None
    variant_of: str | None = None      # forma padrão, quando a grafia é uma variante registrada (nou → nowu)


def pretokenize(text: str) -> list[tuple[str, int, int]]:
    """Separa palavras, números e pontuação; devolve (forma, início, fim) sobre o texto em NFC."""
    text = unicodedata.normalize("NFC", text)
    return [(m.group(0), m.start(), m.end()) for m in TOKEN_RE.finditer(text)]


def _kind(form: str) -> str:
    if any(ch.isalpha() for ch in form):
        return "word"
    if form[0].isdigit():
        return "number"
    return "punct"


def _find_inventory(path=None):
    for p in (path, os.environ.get("CORBO_INVENTORY")):
        if p:
            return Path(p)
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / INVENTORY
        if cand.exists():
            return cand
    return None


class Tokenizer:
    def __init__(self, inventory: str | os.PathLike | None = None):
        p = _find_inventory(inventory)
        if p:
            data = json.loads(Path(p).read_text(encoding="utf-8"))
        else:
            with urllib.request.urlopen(SITE, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
        self.forms = data["forms"]
        self.schema = data.get("schema")
        self.composition = data.get("composition") or {}

    def tokenize(self, text: str) -> list[Token]:
        """Separa palavras, números e pontuação, preservando as posições no texto (em NFC)."""
        return [Token(f, s, e, _kind(f)) for f, s, e in pretokenize(text)]

    def _analyse(self, t: Token) -> None:
        """Escolhe a análise como a página do tokenizador (corboV4Tokens em docs/tokenizer.html)."""
        word = t.form.casefold()
        e = self.forms.get(word)
        if not e:
            self._compose(t, word)
            return
        t.known = True
        t.lang_suspect = e.get("lang_suspect")
        t.variant_of = e.get("variant_of")
        alts = e.get("analyses") or []
        from_morph = next((x for x in alts if x.get("morph") and x.get("status") == "confirmed"), None)
        cand = from_morph or next((x for x in alts if len(x.get("segments") or []) > 1
                                   and all(isinstance(s, str) and s for s in x["segments"])), None)
        lemma_ev = next((x for x in alts if x.get("kind") == "lemma_evidence"), None)
        if not cand and lemma_ev:
            # proposta de forma indivisível: igual ao lema anotado à mão no CoNLL-U
            t.status, t.morph, t.underlying = "proposed", lemma_ev.get("morph"), [lemma_ev.get("morph")]
            return
        if not cand or (e.get("review_status") == "unanalysed" and cand.get("kind") == "hypothesis"):
            # sem análise (hipóteses fracas não são mostradas): tenta a composição, como o site
            if not e.get("variant_of") and not e.get("lang_suspect"):
                self._compose(t, word)
            return
        if cand.get("status") == "confirmed":
            t.status = "confirmed"
        else:
            t.status = "proposed_low_support" if cand.get("low_support") else "proposed"
        t.morph = cand.get("morph")
        t.underlying = list(cand.get("underlying_morphemes") or cand.get("segments") or [])
        parts = cand.get("surface_segments") or (None if from_morph else cand.get("segments"))
        if parts and len(parts) > 1 and "".join(parts).casefold() == word:
            at, segs = 0, []
            for s in parts:  # recupera a capitalização da forma
                segs.append(t.form[at:at + len(s)])
                at += len(s)
            t.segments = segs

    def _compose(self, t: Token, word: str) -> None:
        """Proposta por composição (hospedeira confirmada + sufixos); ver compose.py."""
        r = compose(word, self.composition) if self.composition else None
        if not r:
            return
        t.status, t.morph = "proposed", r["morph"]
        t.underlying = list(r["underlying_morphemes"])
        at, segs = 0, []
        for x in r["surface_segments"]:
            segs.append(t.form[at:at + len(x)])
            at += len(x)
        t.segments = segs

    def analyze(self, text: str) -> list[Token]:
        """Como tokenize(), acrescentando segmentação e estado de revisão a cada palavra."""
        tokens = self.tokenize(text)
        for t in tokens:
            if t.kind == "word":
                self._analyse(t)
        return tokens

    def to_conllu(self, text: str) -> str:
        lines = ["# text = " + " ".join(text.split())]
        for i, t in enumerate(self.analyze(text), 1):
            misc = []
            if t.segments:
                misc.append("Seg=" + "+".join(t.segments))
            if t.morph:
                misc.append("SegMorph=" + t.morph)
            elif t.underlying and not t.segments:
                misc.append("Underlying=" + "+".join(t.underlying))
            if misc:
                misc.append("SegStatus=" + t.status)
            upos = "PUNCT" if t.kind == "punct" else "NUM" if t.kind == "number" else "_"
            lines.append("\t".join([str(i), t.form, "_", upos, "_", "_", "_", "_", "_", "|".join(misc) or "_"]))
        return "\n".join(lines) + "\n\n"
