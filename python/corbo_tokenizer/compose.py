"""Análise por composição: forma nova = forma confirmada (hospedeira) + sufixos/enclíticos conhecidos.

Exemplo: *itaidure* está confirmada como `i=aidu=re`, então *itaidu* é hospedeira de análise `i=aidu`; com *-ka*
(negativo) e *=re*, *itaidukare* recebe a proposta `i=aidu-ka=re`. A alomorfia já registrada na forma confirmada
(aqui, o *t* de *itaidu*) passa para a forma nova sem regra fonológica nenhuma.

O modelo é calculado no build do inventário (scripts/build_tokenizer_v6.py) e gravado em
`tokenizer-v6-site.json` (chave `composition`); o site (docs/tokenizer.html, entre BEGIN_COMPOSE e END_COMPOSE) e o
pacote aplicam o mesmo algoritmo. O resultado é sempre uma proposta (`proposed`), nunca uma análise confirmada.
"""
from __future__ import annotations

import collections
import re

PERSON = {"i", "a", "u", "e", "pa", "ce", "ta", "tu"}
# Sufixos decididos por FFG que ainda não aparecem em análises confirmadas.
DOCUMENTED = {"ka": "-"}        # -ka negativo (FFG, 01/12/2026: "ka-re negativo é sufixo")
# Peças que aparecem depois de outra nas análises, mas não são sufixos (FFG, 15/12/2026: "não existe um sufixo -bo";
# boebo = boe bo 'penas').
NOT_SUFFIX = {"bo"}
MIN_HOST = 3
MAJORITY = 0.8


def _pieces(morph: str):
    p = re.split(r"[-=]", morph)
    s = re.findall(r"[-=]", morph)
    return p, s


def build_model(forms: dict) -> dict:
    """Hospedeiras e sufixos a partir das análises confirmadas do inventário (forma -> entrada)."""
    conf = {}
    for f, e in forms.items():
        if e.get("review_status") != "confirmed" or e.get("variant_of"):
            continue
        a = next((x for x in e.get("analyses") or [] if x.get("status") == "confirmed" and x.get("morph")), None)
        if a:
            conf[f] = a["morph"]
    postpositions = {f for f, m in conf.items() if m.startswith("0-")}   # 0-ji, 0-tabo: palavras, não sufixos
    bd = collections.defaultdict(collections.Counter)
    after_stem = set()      # morfemas vistos depois de uma base que não é índice pessoal
    hosts = {}
    for f, m in conf.items():
        p, s = _pieces(m)
        for i in range(1, len(p)):
            if not p[i] or p[i] == "0" or p[i] in postpositions:
                continue
            prev = p[i - 1]
            if i == 1 and (prev in PERSON or prev == "0"):
                # índice + peça: pode ser base (e=bataru) ou sufixo de pronome (u=re); conta só a fronteira
                bd[p[i]][s[i - 1]] += 1
                continue
            if i == 2 and p[0] == "0":
                bd[p[i]][s[i - 1]] += 1
                after_stem.add(p[i])
                continue
            bd[p[i]][s[i - 1]] += 1
            if not (i == 1 and prev in PERSON):
                after_stem.add(p[i])
        if len(f) >= MIN_HOST:
            hosts[f] = m
        if m.endswith("=re") and f.endswith("re") and len(f) - 2 >= MIN_HOST:
            hosts.setdefault(f[:-2], m[:-3])
    suffixes = {}
    for mor, c in bd.items():
        if mor not in after_stem or mor in NOT_SUFFIX:
            continue
        kind, n = c.most_common(1)[0]
        suffixes[mor] = kind if n / sum(c.values()) >= MAJORITY else "+"
    for mor, kind in DOCUMENTED.items():
        suffixes.setdefault(mor, kind)
    return {"hosts": dict(sorted(hosts.items())), "suffixes": dict(sorted(suffixes.items())),
            "note": "Proposta por composição: hospedeira confirmada + sufixos/enclíticos das análises confirmadas."}


def _chains(t: str, suffixes: dict):
    if not t:
        return [[]]
    out = []
    for j in range(1, len(t) + 1):
        if t[:j] in suffixes:
            out += [[t[:j]] + c for c in _chains(t[j:], suffixes)]
    return out


def compose(word: str, model: dict):
    """Proposta para word (minúsculas) ou None: hospedeira mais longa, depois menos sufixos."""
    hosts, suffixes = model.get("hosts") or {}, model.get("suffixes") or {}
    for i in range(len(word) - 1, MIN_HOST - 1, -1):
        host = word[:i]
        if host not in hosts:
            continue
        chains = _chains(word[i:], suffixes)
        if not chains:
            continue
        chain = min(chains, key=len)
        morph = hosts[host] + "".join(suffixes[x] + x for x in chain)
        return {"segments": [host] + chain, "surface_segments": [host] + chain,
                "underlying_morphemes": [p for p in re.split(r"[-=+]", morph) if p != "0"],
                "morph": morph, "host": host, "source": "composition", "status": "proposed",
                "kind": "composition", "concatenative": True}
    return None
