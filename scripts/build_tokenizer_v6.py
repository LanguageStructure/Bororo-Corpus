#!/usr/bin/env python3
"""Constrói o inventário v6 do tokenizador (docs/data/tokenizer-v6-site.json) a partir do v5.

Mudanças em relação ao v5 (nenhuma decide análise nova; só aplica análises já feitas por FFG ou decisões
registradas em planilha):

1. **Morph= do CoNLL-U como fonte de verdade.** Toda forma que tem `Morph=` em tokens anotados à mão
   (sem `morph` em `Auto=`) e uma única análise passa a `confirmed`, com:
     - `morph`: a análise como no CoNLL-U (`e=ako=re`, `0-ji`), com `=` (clítico), `-` (afixo) e `0` (zero);
     - `underlying_morphemes`: os morfemas da análise, sem os expoentes zero;
     - `surface_segments`: as fatias da grafia, quando a análise é concatenativa; senão, a segmentação de
       superfície confirmada no v5, se houver (ex.: *egore* `e+go+re` ↔ `e=ako=re`).
   A análise anterior do v5 fica registrada em `CorBo/validation/tokenizer_v6_morph_<data>.tsv`.
1b. **Planilha de revisão por frequência** (CorBo/validation/tokenizer_revisao_frequencia.tsv, gerada por
   scripts/prepare_tokenizer_frequency_review.py): decisões de FFG na coluna `decisao` ("ok" aceita a sugestão;
   ou a análise na notação do Morph=, ou "indivisível") passam a `confirmed`, com source ffg_revisao_frequencia.
   Fronteiras sem tipo ("+") não são aplicadas. Se a forma tem Morph= no CoNLL-U, vale o CoNLL-U.
2. **Hipóteses em palavras de classe fechada.** Formas cuja classe majoritária no CoNLL-U é ADP, ADV, PRON,
   DET, SCONJ, CCONJ, PART, INTJ, AUX ou NUM e que têm segmentação não confirmada no v5 vão para
   `CorBo/validation/tokenizer_v6_classe_fechada.tsv` (colunas `sugestao` e `decisao`). Só as linhas com
   `decisao=remover` são aplicadas: a forma fica sem segmentação (`unanalysed`). Decisões já preenchidas
   são preservadas quando a planilha é gerada de novo.
3. **Todas as formas do corpus documental** (docs/data/corbo-stats.json, gerado por build_corpus_indexes.py).
   Formas que não estão no v5 entram como `unanalysed` (`category: documentary_corpus`), para que o
   tokenizador reconheça o vocabulário das coleções novas; toda forma recebe `doc_frequency` (ocorrências no
   corpus documental). Nenhuma segmentação é criada aqui: sugestões vão para as planilhas
   (scripts/suggest_tokenizer_segmentations.py).
4. **Variantes gráficas** (CorBo/validation/tokenizer_variantes_graficas.tsv, decididas por FFG): a grafia antiga
   (ex.: *nou*) recebe `variant_of` com a forma padrão (*nowu*) e a mesma análise e o mesmo estado dela; se a forma
   padrão tem duas palavras (*ako oino*), a variante fica `unanalysed`, com a nota.
5. **Propostas por composição** (python/corbo_tokenizer/compose.py): hospedeira confirmada + sufixos das análises
   confirmadas (*itaidure* `i=aidu=re` → *itaidukare* `i=aidu-ka=re`). O modelo vai em `composition`, para o site e o
   pacote analisarem também palavras fora do inventário; formas `unanalysed` do inventário recebem a proposta
   (`proposed`, `source: composition`). Nunca vira `confirmed`. Os lemas anotados à mão no CoNLL-U também servem de
   hospedeiras (ver compose.py).
6. **Propostas de indivisível pelo lema**: forma igual ao lema anotado à mão em 90% ou mais de 2 ou mais tokens
   (fora ADP, X e PUNCT, sem *-re* final e sem terminar em sufixo conhecido) recebe a proposta de forma indivisível
   (`proposed`, `source: conllu_lemma`).

Uso: python3 scripts/build_tokenizer_v6.py            (simula)
     python3 scripts/build_tokenizer_v6.py --apply    (grava o v6, o registro e a planilha)
"""
import argparse
import collections
import sys
import csv
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from corbo_tokenizer.compose import build_model, compose  # noqa: E402
V5 = ROOT / "docs/data/tokenizer-v5-site.json"
OUT = ROOT / "docs/data/tokenizer-v6-site.json"
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
STATS = ROOT / "docs/data/corbo-stats.json"
VAL = ROOT / "CorBo/validation"
CLOSED_TSV = VAL / "tokenizer_v6_classe_fechada.tsv"
FREQ_TSV = VAL / "tokenizer_revisao_frequencia.tsv"
VARIANTS_TSV = VAL / "tokenizer_variantes_graficas.tsv"
REPORT = VAL / "tokenizer_v6_report.json"
CLOSED = {"ADP", "ADV", "PRON", "DET", "SCONJ", "CCONJ", "PART", "INTJ", "AUX", "NUM"}
CLOSED_SHARE = 0.8
# Índices pessoais (clíticos): uma hipótese que começa por um deles pode ser uma análise legítima
# (ex.: e=tae), então não é sugerida para remoção.
PERSON = {"i", "a", "u", "e", "pa", "ce", "ta", "tu"}
PT_CHARS = set("ãõáéíóúâêôàçü")
PT_PATTERNS = [(re.compile(r"(lh|nh|qu|ss|rr)"), "dígrafo"), (re.compile(r"(ção|ções|mente)$"), "sufixo")]


def pt_evidence(form):
    """Mesma suspeita gráfica de português do v5 (build_tokenizer_v5.pt_evidence)."""
    ev = sorted({c for c in form if c in PT_CHARS})
    if ev:
        return "diacrítico " + "".join(ev)
    for rx, label in PT_PATTERNS:
        m = rx.search(form)
        if m:
            return f"{label} '{m.group(1)}'"
    return None


def nfc(s):
    return unicodedata.normalize("NFC", s)


def read_conllu():
    morph = collections.defaultdict(collections.Counter)      # forma -> análise -> tokens (manuais)
    morph_auto = collections.Counter()
    upos = collections.defaultdict(collections.Counter)
    readings = collections.defaultdict(collections.Counter)     # forma -> (lema, UPOS) -> tokens
    morph_readings = collections.defaultdict(collections.Counter)
    for line in CONLLU.open(encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        c = line.rstrip("\n").split("\t")
        if len(c) != 10 or not c[0].isdigit():
            continue
        form = nfc(c[1]).casefold()
        if c[3] not in ("_", ""):
            upos[form][c[3]] += 1
        readings[form][(nfc(c[2]).casefold(), c[3])] += 1
        misc = c[9]
        m = re.search(r"(?:^|\|)Morph=([^|]+)", misc)
        if not m:
            continue
        auto = " ".join(v for k, v in re.findall(r"(?:^|\|)(Auto[^=|]*)=([^|]*)", misc))
        if "morph" in auto.casefold():
            morph_auto[form] += 1
            continue
        morph[form][nfc(m.group(1))] += 1
        morph_readings[form][(nfc(c[2]).casefold(), c[3])] += 1
    return morph, morph_auto, upos, readings, morph_readings


CONTENT_UPOS = {"NOUN", "VERB", "ADJ", "ADV", "PROPN", "PRON", "NUM"}


def read_lemma_evidence():
    """Lemas anotados à mão no CoNLL-U (tokens sem Auto= no MISC): forma -> lemas, forma -> UPOS, lema -> tokens."""
    ev = collections.defaultdict(collections.Counter)
    upos = collections.defaultdict(collections.Counter)
    lem = collections.Counter()
    for line in CONLLU.open(encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) != 10 or not c[0].isdigit() or "Auto" in c[9] or c[2] in ("_", ""):
            continue
        f, l = nfc(c[1]).casefold(), nfc(c[2]).casefold()
        ev[f][l] += 1
        upos[f][c[3]] += 1
        if c[3] in CONTENT_UPOS:
            lem[l] += 1
    return ev, upos, lem


def indivisible_evidence(f, ev, upos, suffixes):
    """Forma = lema em >= 90% de 2 ou mais tokens manuais, fora ADP/X/PUNCT, sem -re final e sem sufixo conhecido."""
    e = ev.get(f)
    if not e:
        return None
    lemma, n = e.most_common(1)[0]
    tot = sum(e.values())
    if tot < 2 or n / tot < 0.9 or lemma != f:
        return None
    if upos[f].most_common(1)[0][0] in ("ADP", "X", "PUNCT"):
        return None
    if f.endswith("re") and len(f) > 3:
        return None
    if any(f.endswith(x) and len(f) - len(x) >= 3 for x in suffixes if len(x) >= 2):
        return None
    return {"lemma": lemma, "tokens": tot, "upos": upos[f].most_common(1)[0][0]}


def parse_morph(value):
    pieces = [p for p in re.split(r"[-=]", value)]
    seps = re.findall(r"[-=]", value)
    return pieces, seps


def first_analysis(entry):
    for a in (entry or {}).get("analyses", []) or []:
        return a
    return None


def fmt(a):
    if not a:
        return ""
    return "+".join(a.get("surface_segments") or a.get("segments") or [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    v5 = json.loads(V5.read_text(encoding="utf-8"))
    forms = json.loads(json.dumps(v5["forms"]))     # cópia
    morph, morph_auto, upos, readings, morph_readings = read_conllu()
    today = date.today().isoformat()

    # 1. Morph= do CoNLL-U
    log, conflicts, homographs = [], [], []
    for form, counter in sorted(morph.items()):
        if len(counter) > 1:
            conflicts.append({"form": form, "analyses": dict(counter)})
            continue
        value, n = counter.most_common(1)[0]
        # A segmentação vale para a forma inteira: se a maioria dos tokens dessa grafia tem outra leitura
        # (outro lema ou outra classe), a análise de poucos tokens não é generalizada (ex.: homógrafos).
        mr = set(morph_readings[form])
        other = sum(k for r, k in readings[form].items() if r not in mr)
        if other > sum(readings[form][r] for r in mr):
            homographs.append({"form": form, "morph": value, "morph_tokens": n,
                               "readings_with_morph": ["/".join(r) for r in mr],
                               "other_readings": {"/".join(r): k for r, k in readings[form].items() if r not in mr}})
            continue
        pieces, seps = parse_morph(value)
        nonzero = [p for p in pieces if p != "0"]
        old = forms.get(form)
        olda = first_analysis(old)
        surface = None
        if "".join(nonzero) == form:
            surface = nonzero
        else:
            for a in (old or {}).get("analyses", []) or []:
                s = a.get("surface_segments") or a.get("segments") or []
                if s and "".join(s) == form and a.get("status") == "confirmed":
                    surface = s
                    break
        analysis = {
            "segments": surface or nonzero,
            "surface_segments": surface,
            "underlying_morphemes": nonzero,
            "morph": value,
            "boundaries": seps,
            "zero_morphemes": pieces.count("0"),
            "source": "conllu_morph",
            "status": "confirmed",
            "kind": "lexical",
            "concatenative": bool(surface),
            "tokens": n,
        }
        if old is None:
            change = "nova"
            forms[form] = {"category": "conllu_morph", "status": "segmented", "frequency": n}
        elif old.get("review_status") == "confirmed" and olda and (olda.get("surface_segments") or olda.get("segments")) == analysis["segments"]:
            change = "confirmada_igual"
        elif old.get("review_status") == "confirmed":
            change = "confirmada_nova_analise"
        else:
            change = "promovida_de_" + str(old.get("review_status"))
        forms[form]["analyses"] = [analysis]
        forms[form]["review_status"] = "confirmed"
        log.append({"form": form, "morph": value, "surface_segments": "+".join(surface) if surface else "",
                    "tokens": n, "status_v5": (old or {}).get("review_status", "ausente"),
                    "analise_v5": fmt(olda), "fonte_v5": (olda or {}).get("source", ""), "mudanca": change})

    # 1b. decisões de FFG na planilha de revisão por frequência (prepare_tokenizer_frequency_review.py)
    freq_log = []
    if FREQ_TSV.exists():
        with FREQ_TSV.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                d = (r.get("decisao") or "").strip()
                form = r["form"].strip()
                if not d or d.casefold() == "pular":
                    continue
                value = (r.get("sugestao") or "").strip() if d.casefold() == "ok" else d
                if not value:
                    freq_log.append({"form": form, "decisao": d, "resultado": "ok sem sugestão: não aplicado"})
                    continue
                applied = {x["form"]: x["morph"] for x in log}   # só as formas confirmadas pelo CoNLL-U (sem homógrafos)
                if form in applied and value != applied[form]:
                    freq_log.append({"form": form, "decisao": d, "resultado": f"difere do Morph do CoNLL-U ({applied[form]}): mantido o CoNLL-U"})
                    continue
                if value.casefold() in ("indivisível", "indivisivel"):
                    pieces, seps = [form], []
                else:
                    if "+" in value:
                        freq_log.append({"form": form, "decisao": d, "resultado": "fronteira sem tipo (+): não aplicado"})
                        continue
                    pieces, seps = parse_morph(value)
                nonzero = [p for p in pieces if p != "0"]
                surface = nonzero if "".join(nonzero) == form else None
                old = forms.get(form)
                forms.setdefault(form, {"category": "ffg_review", "status": "segmented",
                                        "frequency": int(r.get("frequency") or 0)})
                forms[form]["analyses"] = [{
                    "segments": surface or nonzero, "surface_segments": surface, "underlying_morphemes": nonzero,
                    "morph": form if value.casefold().startswith("indivis") else value, "boundaries": seps,
                    "zero_morphemes": pieces.count("0"), "source": "ffg_revisao_frequencia", "status": "confirmed",
                    "kind": "lexical", "concatenative": bool(surface)}]
                forms[form]["review_status"] = "confirmed"
                freq_log.append({"form": form, "decisao": d, "resultado": "confirmada: " + forms[form]["analyses"][0]["morph"]
                                 + ("" if surface else " (superfície não concatenativa)")
                                 + ("" if old else " (forma nova no inventário)")})

    # 2. classe fechada: planilha de decisão (preserva decisões já tomadas)
    prev = {}
    if CLOSED_TSV.exists():
        with CLOSED_TSV.open(encoding="utf-8") as fh:
            prev = {r["form"]: r for r in csv.DictReader(fh, delimiter="\t")}
    closed_rows, removed = [], []
    for form, entry in sorted(forms.items()):
        if form in morph or entry.get("review_status") == "confirmed":
            continue
        a = first_analysis(entry)
        seg = (a or {}).get("segments") or []
        if len(seg) < 2:
            continue
        u = upos.get(form)
        if not u:
            continue
        top, k = u.most_common(1)[0]
        if top not in CLOSED or k / sum(u.values()) < CLOSED_SHARE:
            continue
        if seg[0] in PERSON:
            sug = "revisar: índice pessoal + base"
        elif seg[-1] == "re":
            sug = "revisar: base + =re"
        elif a.get("kind") == "hypothesis" or a.get("source") == "productive_attested_stem":
            sug = "remover"
        else:
            sug = "revisar"
        decisao = (prev.get(form, {}).get("decisao") or "").strip()
        closed_rows.append({"form": form, "upos": " ".join(f"{p}:{c}" for p, c in u.most_common()),
                            "tokens_conllu": sum(u.values()), "status_v5": entry.get("review_status"),
                            "analise_v5": "+".join(seg), "fonte_v5": a.get("source", ""), "sugestao": sug,
                            "decisao": decisao})
        if decisao.casefold() == "remover":
            entry["analyses"] = []
            entry["review_status"] = "unanalysed"
            entry["note"] = f"segmentação removida em {today}: palavra de classe fechada ({top}); ver {CLOSED_TSV.name}"
            removed.append(form)

    # 3. formas do corpus documental
    added, doc_tokens = 0, collections.Counter()
    if STATS.exists():
        doc = collections.Counter()
        for x in json.loads(STATS.read_text(encoding="utf-8")).get("top_forms", []):
            f = nfc(x["form"]).casefold()
            if any(ch.isalpha() for ch in f):
                doc[f] += int(x.get("frequency") or 0)
        for f, n in doc.items():
            if f not in forms:
                e = {"category": "documentary_corpus", "review_status": "unanalysed"}
                ev = pt_evidence(f)
                if ev:
                    e["lang_suspect"], e["lang_evidence"] = "pt", ev
                forms[f] = e
                added += 1
            forms[f]["doc_frequency"] = n

    # 4. variantes gráficas
    variants = []
    if VARIANTS_TSV.exists():
        with VARIANTS_TSV.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if (r.get("tipo") or "palavra") != "palavra":
                    continue   # "início": regra de correção de textos, não forma do inventário
                v, std = nfc(r["variante"]).casefold().strip(), nfc(r["forma_padrao"]).casefold().strip()
                e = forms.setdefault(v, {"category": "graphic_variant"})
                e["variant_of"] = std
                ref = forms.get(std)
                if " " in std or not ref:
                    e["analyses"], e["review_status"] = [], "unanalysed"
                    e["note"] = f"variante gráfica de {std}"
                else:
                    e["analyses"] = json.loads(json.dumps(ref.get("analyses") or []))
                    e["review_status"] = ref.get("review_status", "unanalysed")
                variants.append({"variante": v, "forma_padrao": std, "estado": e["review_status"]})

    # 5. propostas por composição (hospedeiras: formas confirmadas e lemas manuais do CoNLL-U)
    ev, upos, lemma_counts = read_lemma_evidence()
    lemma_hosts = {l for l, n in lemma_counts.items()
                   if n >= 3 and len(l) >= 3 and l[-1] in "aeiou" and l[0] not in "aeiou"}
    model = build_model(forms, lemma_hosts)
    composed = 0
    for f, e in forms.items():
        if e.get("review_status") != "unanalysed" or e.get("variant_of") or e.get("lang_suspect"):
            continue
        r = compose(f, model)
        if r:
            e["analyses"] = [r]
            e["review_status"] = "proposed"
            composed += 1

    # 6. propostas de indivisível pelo lema do CoNLL-U (forma = lema anotado à mão)
    indivisible = 0
    for f, e in forms.items():
        if e.get("review_status") != "unanalysed" or e.get("variant_of") or e.get("lang_suspect"):
            continue
        evd = indivisible_evidence(f, ev, upos, model["suffixes"])
        if evd:
            e["analyses"] = [{"segments": [f], "surface_segments": [f], "underlying_morphemes": [f], "morph": f,
                              "status": "proposed", "kind": "lemma_evidence", "source": "conllu_lemma",
                              "concatenative": True, "evidence": evd}]
            e["review_status"] = "proposed"
            indivisible += 1

    for e in forms.values():
        if e.get("doc_frequency"):
            doc_tokens[e.get("review_status")] += e["doc_frequency"]

    counts = collections.Counter(e.get("review_status") for e in forms.values())
    out = {k: v for k, v in v5.items() if k != "forms"}
    out.update({
        "schema": "corbo-tokenizer-v6-site/v1",
        "generated": today,
        "derived_from": ["docs/data/tokenizer-v5-site.json", "CorBo/Corpus_Files/CorBo.conllu (MISC Morph=)",
                         "CorBo/validation/tokenizer_revisao_frequencia.tsv (decisões de FFG)",
                         "docs/data/corbo-stats.json (formas do corpus documental)"],
        "policy": v5.get("policy", "") + " Análises com 'morph' vêm do Morph= do CoNLL-U, anotado à mão "
                  "('=' clítico, '-' afixo, '0' expoente zero).",
        "review_status_counts": dict(sorted(counts.items())),
        "conllu_morph_forms": len(log),
        "documentary_forms_added": added,
        "composition": model,
        "lang_suspect_pt": sum(1 for e in forms.values() if e.get("lang_suspect") == "pt"),
        "forms": forms,
    })
    report = {
        "generated": today,
        "frequency_review": {"decisions": len(freq_log),
                             "applied": sum(r["resultado"].startswith("confirmada") for r in freq_log),
                             "not_applied": [r for r in freq_log if not r["resultado"].startswith("confirmada")]},
        "conllu_morph": {"forms_applied": len(log), "changes": dict(collections.Counter(r["mudanca"] for r in log)),
                         "conflicting_forms": conflicts, "homographs_not_generalized": homographs,
                         "tokens_with_auto_morph_ignored": sum(morph_auto.values())},
        "closed_class": {"rows": len(closed_rows), "suggestions": dict(collections.Counter(r["sugestao"] for r in closed_rows)),
                         "decided_remove": len(removed)},
        "review_status_counts_v5": v5.get("review_status_counts"),
        "review_status_counts_v6": dict(sorted(counts.items())),
        "graphic_variants": variants,
        "composition": {"hosts": len(model["hosts"]), "lemma_hosts": len(model["lemma_hosts"]),
                        "suffixes": model["suffixes"], "forms_proposed": composed},
        "indivisible_from_lemma": indivisible,
        "documentary_corpus": {"forms_added_unanalysed": added,
                               "tokens_by_status": dict(doc_tokens.most_common()),
                               "confirmed_token_share": round(doc_tokens["confirmed"] / max(1, sum(doc_tokens.values())), 4)},
    }
    print(json.dumps(report, ensure_ascii=False, indent=1))
    if not args.apply:
        print("Simulação: nada foi gravado (use --apply).")
        return
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    logp = VAL / f"tokenizer_v6_morph_{today.replace('-', '')}.tsv"
    for path, rows in ((logp, log), (CLOSED_TSV, closed_rows)):
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, list(rows[0]) if rows else ["form"], delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print("Gravado:", OUT.relative_to(ROOT), REPORT.relative_to(ROOT), logp.relative_to(ROOT), CLOSED_TSV.relative_to(ROOT))


if __name__ == "__main__":
    main()
