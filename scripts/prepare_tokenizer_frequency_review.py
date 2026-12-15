#!/usr/bin/env python3
"""Planilha de revisão do tokenizador por frequência (as formas que mais pesam na cobertura).

Lista as N formas mais frequentes do corpus documental (docs/data/corbo-stats.json) que ainda não têm segmentação
confirmada no inventário (docs/data/tokenizer-v6-site.json), com o que já se sabe de cada uma:
  * leituras no CoNLL-U (lema/UPOS mais frequentes) e um exemplo com tradução;
  * a análise proposta no inventário, se houver;
  * uma sugestão na notação do Morph= (`=` clítico, `-` afixo, `0` expoente zero), só como ponto de partida:
      - "indivisível" para formas iguais ao lema em classes sem flexão pessoal (ADP sem prefixo fica `0-<forma>`);
      - P=S=re quando a forma é índice pessoal + lema atestado + re; S=re quando é lema atestado + re;
      - a proposta do inventário, convertida para a notação, nos outros casos.
As sugestões são heurísticas: a decisão é de FFG na coluna `decisao`:
    ok          aceita a sugestão
    <análise>   ex.: e=ako=re, 0-ji, mako=nure, indivisível
    pular       deixa a forma como está
Formas decididas aqui passam a confirmadas no inventário (scripts/build_tokenizer_v6.py) e deixam de servir para
avaliação cega (entram como formas de desenvolvimento).

Uso: python3 scripts/prepare_tokenizer_frequency_review.py [--n 200] [--apply]
Quando a planilha já existe, as decisões preenchidas são preservadas (com a sugestão a que se referem) e só formas
novas entram no fim. Quando a heurística da planilha não sugere nada, a coluna `sugestao` recebe a sugestão de
scripts/suggest_tokenizer_segmentations.py (`fonte_sugestao = gerador`); `alternativas` lista as outras análises
possíveis do gerador. Fronteira `+` = tipo a decidir.
"""
import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import suggest_tokenizer_segmentations as gen  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "docs/data/tokenizer-v6-site.json"
STATS = ROOT / "docs/data/corbo-stats.json"
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
OUT = ROOT / "CorBo/validation/tokenizer_revisao_frequencia.tsv"
COLS = ["rank", "form", "frequency", "pct_acumulado", "conllu_lema_upos", "inventario", "sugestao", "fonte_sugestao",
        "alternativas", "exemplo", "exemplo_por", "decisao", "nota"]
PERSON = ["pa", "ce", "ta", "i", "a", "e", "u"]
NOINFL = {"ADV", "CCONJ", "SCONJ", "PART", "INTJ", "DET", "NUM", "PROPN", "X"}


def conllu_info():
    readings = collections.defaultdict(collections.Counter)
    example = {}
    lemmas = set()
    sid = text = por = ""
    for line in CONLLU.open(encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("# sent_id"):
            sid, por = line.split("=", 1)[1].strip(), ""
        elif line.startswith("# text ="):
            text = line.split("=", 1)[1].strip()
        elif line.startswith("# text_por"):
            por = line.split("=", 1)[1].strip()
        c = line.split("\t")
        if len(c) != 10 or not c[0].isdigit():
            continue
        f = c[1].casefold()
        readings[f][(c[2].casefold(), c[3])] += 1
        if c[3] in ("VERB", "NOUN", "ADV", "ADP", "PRON") and len(c[2]) >= 3:
            lemmas.add(c[2].casefold())
        if f not in example or (por and not example[f][2]):
            example[f] = (sid, text, por)
    return readings, example, lemmas


def suggest(form, readings, lemmas, entry):
    top = readings.get(form, collections.Counter()).most_common(1)
    lem, upos = top[0][0] if top else ("", "")
    if upos == "ADP" and lem == form:
        return f"0-{form}"
    if form.endswith("re") and len(form) >= 5:
        stem = form[:-2]
        for p in PERSON:
            s = stem[len(p):]
            if stem.startswith(p) and s in lemmas and len(s) >= 3:
                return f"{p}={s}=re"
        if stem in lemmas:
            return f"{stem}=re"
    if lem == form and (upos in NOINFL or upos in ("NOUN", "PRON")):
        return "indivisível"
    a = ((entry or {}).get("analyses") or [None])[0]
    if a and (entry or {}).get("review_status") in ("proposed", "proposed_low_support"):
        seg = a.get("surface_segments") or a.get("segments") or []
        if len(seg) > 1:
            # índice pessoal inicial e =re final são clíticos (decisões registradas); as outras fronteiras
            # ficam com "+" (tipo a decidir)
            out = seg[0]
            for i, s in enumerate(seg[1:], 1):
                sep = "=" if (i == 1 and seg[0] in PERSON) or (s == "re" and i == len(seg) - 1) else "+"
                out += sep + s
            return out
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    forms = json.loads(INV.read_text(encoding="utf-8"))["forms"]
    top = sorted(json.loads(STATS.read_text(encoding="utf-8"))["top_forms"], key=lambda x: -x["frequency"])
    total = sum(x["frequency"] for x in top)
    acc = sum(x["frequency"] for x in top if (forms.get(x["form"]) or {}).get("review_status") == "confirmed")
    base = acc
    readings, example, lemmas = conllu_info()
    model = gen.Model(gen.confirmed_analyses(forms), gen.conllu_lemmas())
    prev = {}
    if OUT.exists():
        with OUT.open(encoding="utf-8") as fh:
            prev = {r["form"]: r for r in csv.DictReader(fh, delimiter="\t")}
    rows = []
    for x in top:
        f = x["form"]
        e = forms.get(f)
        if (e or {}).get("review_status") == "confirmed" and f not in prev:
            continue
        if len(rows) >= a.n and f not in prev:
            continue
        if (e or {}).get("review_status") != "confirmed":   # as confirmadas já estão na cobertura de base
            acc += x["frequency"]
        a0 = ((e or {}).get("analyses") or [{}])[0] if e else {}
        ex = example.get(f, ("", "", ""))
        p = prev.get(f, {})
        if (p.get("decisao") or "").strip():
            # decisão já tomada: a sugestão fica como estava ("ok" se refere a ela)
            sug, fonte, alts = (p.get("sugestao") or "").strip(), (p.get("fonte_sugestao") or "planilha").strip(), \
                (p.get("alternativas") or "").strip()
        else:
            sug, fonte, alts = suggest(f, readings, lemmas, e), "planilha", ""
            g, galts = ("", []) if (e or {}).get("lang_suspect") else model.suggest(f)
            if not sug and g:
                sug, fonte = g, "gerador"
            elif not sug and galts:
                fonte = "gerador (ambígua)"
            alts = " | ".join(x for x in ([g] if g and g != sug else []) + galts if x != sug)
        rows.append({"rank": len(rows) + 1, "form": f, "frequency": x["frequency"],
                     "pct_acumulado": f"{100 * acc / total:.1f}",
                     "conllu_lema_upos": " ".join(f"{l}/{u}:{n}" for (l, u), n in readings.get(f, collections.Counter()).most_common(3)),
                     "inventario": ((e or {}).get("review_status") or "fora do inventário") + (
                         " " + "+".join(a0.get("surface_segments") or a0.get("segments") or []) if a0 else ""),
                     "sugestao": sug, "fonte_sugestao": fonte if sug or alts else "", "alternativas": alts,
                     "exemplo": f"{ex[0]}: {ex[1]}"[:220] if ex[0] else "", "exemplo_por": ex[2][:220],
                     "decisao": (prev.get(f, {}).get("decisao") or "").strip(),
                     "nota": (prev.get(f, {}).get("nota") or "").strip()})
    # linhas decididas cuja forma saiu do corpus (ex.: *aino*, hoje *oino*) ficam no fim, para não perder a decisão
    seen = {r["form"] for r in rows}
    for f, p in prev.items():
        if f not in seen and (p.get("decisao") or "").strip():
            r = {c: (p.get(c) or "") for c in COLS}
            r.update({"rank": len(rows) + 1, "frequency": 0, "pct_acumulado": "",
                      "inventario": "fora do corpus documental"})
            rows.append(r)
    print(f"Cobertura confirmada hoje: {100 * base / total:.1f}% dos tokens; com as {len(rows)} formas da planilha: "
          f"{rows[-1]['pct_acumulado'] if rows else '-'}%")
    print("Sugestões:", dict(collections.Counter(
        "indivisível" if r["sugestao"] == "indivisível" else "0-posp" if r["sugestao"].startswith("0-")
        else "gerador" if r["fonte_sugestao"] == "gerador" else "P=S=re/S=re" if r["sugestao"].endswith("=re")
        else "proposta do inventário" if r["sugestao"] else "sem sugestão"
        for r in rows)))
    if not a.apply:
        print("Simulação: nada foi gravado (use --apply).")
        return
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("Gravado:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
