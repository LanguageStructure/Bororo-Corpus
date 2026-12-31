"""Análise por composição: forma nova = forma confirmada (hospedeira) + sufixos/enclíticos conhecidos.

Exemplo: *itaidure* está confirmada como `i=aidu=re`, então *itaidu* é hospedeira de análise `i=aidu`; com *-ka*
(negativo) e *=re*, *itaidukare* recebe a proposta `i=aidu-ka=re`. A alomorfia já registrada na forma confirmada
(aqui, o *t* de *itaidu*) passa para a forma nova sem regra fonológica nenhuma.

Além das formas confirmadas, servem de hospedeiras os lemas anotados à mão no CoNLL-U (iniciados por consoante,
terminados em vogal, com 3 ou mais tokens, que não se decompõem em hospedeira + sufixo conhecido): *kogu* → *kogudo*
`kogu-do`. E uma forma confirmada cuja análise começa por um sufixo vira sufixo com análise própria: *mode* `modu=re`
→ *pegamode* `pega-modu=re`.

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


def build_model(forms: dict, lemmas=None) -> dict:
    """Hospedeiras e sufixos a partir das análises confirmadas do inventário (forma -> entrada).

    lemmas: lemmas do CoNLL-U já filtrados pelo chamador (manuais, frequentes); entram como hospedeiras se passarem
    nos testes abaixo."""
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
    # sufixo com análise: forma confirmada cuja análise começa por sufixo (mode = modu=re -> "-modu=re")
    for f, m in conf.items():
        p, _ = _pieces(m)
        if len(p) > 1 and len(f) >= 3 and f != p[0] and suffixes.get(p[0]) in ("-", "="):
            suffixes[f] = suffixes[p[0]] + m
    model = {"hosts": hosts, "suffixes": suffixes}
    lemma_hosts = []
    for lem in sorted(lemmas or []):
        if lem in hosts or len(lem) < MIN_HOST:
            continue
        if compose(lem, model):            # lema que já se decompõe (aregodu, dukeje): não serve de base
            continue
        if any(lem.endswith(x) and len(lem) - len(x) >= MIN_HOST for x in suffixes if len(x) >= 2):
            continue
        hosts[lem] = lem
        lemma_hosts.append(lem)
    return {"hosts": dict(sorted(hosts.items())), "suffixes": dict(sorted(suffixes.items())),
            "lemma_hosts": lemma_hosts,
            "note": "Proposta por composição: hospedeira (forma confirmada ou lema do CoNLL-U) + sufixos/enclíticos "
                    "das análises confirmadas."}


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
        # valor do sufixo: só a fronteira ("-") ou fronteira + análise ("-modu=re")
        morph = hosts[host] + "".join(suffixes[x] if len(suffixes[x]) > 1 else suffixes[x] + x for x in chain)
        from_lemma = host in set(model.get("lemma_hosts") or [])
        return {"segments": [host] + chain, "surface_segments": [host] + chain,
                "underlying_morphemes": [p for p in re.split(r"[-=+]", morph) if p != "0"],
                "morph": morph, "host": host, "host_source": "conllu_lemma" if from_lemma else "confirmed",
                "source": "composition", "status": "proposed", "kind": "composition", "concatenative": True}
    return None
