#!/usr/bin/env python3
"""Avalia as propostas automáticas do tokenizador contra as análises confirmadas (deixando cada forma de fora).

1. Composição (python/corbo_tokenizer/compose.py): para cada forma confirmada com fronteira (`=` ou `-`), tira a forma
   do modelo (como hospedeira, como hospedeira sem *-re* e como sufixo com análise) e compara a proposta com a análise
   confirmada. Roda duas vezes: só com formas confirmadas e também com os lemas do CoNLL-U como hospedeiras.
2. Indivisível pelo lema: entre as formas confirmadas que passam no teste de `indivisible_evidence`, quantas estão
   confirmadas sem fronteira.

Não é uma medida de acurácia do tokenizador sobre texto corrido: mede só as propostas, sobre formas que FFG já decidiu.

  python3 scripts/evaluate_tokenizer_proposals.py [--json CorBo/validation/tokenizer_avaliacao_propostas.json]
"""
import argparse
import copy
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
C = importlib.import_module("corbo_tokenizer.compose")
B = importlib.import_module("build_tokenizer_v6")


def confirmed(forms):
    out = {}
    for f, e in forms.items():
        if e.get("review_status") != "confirmed" or e.get("variant_of"):
            continue
        a = next((x for x in e.get("analyses") or [] if x.get("status") == "confirmed" and x.get("morph")), None)
        if a:
            out[f] = a["morph"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    forms = json.loads((ROOT / "docs/data/tokenizer-v6-site.json").read_text(encoding="utf-8"))["forms"]
    conf = confirmed(forms)
    ev, upos, lemma_counts = B.read_lemma_evidence()
    lemma_hosts = {l for l, n in lemma_counts.items()
                   if n >= 3 and len(l) >= 3 and l[-1] in "aeiou" and l[0] not in "aeiou"}
    report = {}
    for name, lems in (("composicao_so_confirmadas", None), ("composicao_com_lemas", lemma_hosts)):
        base = C.build_model(forms, lems)
        ok = wrong = none = 0
        errors = []
        for f, m in sorted(conf.items()):
            if not re.search(r"[=-]", m):
                continue
            mm = copy.deepcopy(base)
            mm["hosts"].pop(f, None)
            if f.endswith("re"):
                mm["hosts"].pop(f[:-2], None)
            mm["suffixes"].pop(f, None)
            r = C.compose(f, mm)
            if not r:
                none += 1
            elif r["morph"] == m:
                ok += 1
            else:
                wrong += 1
                errors.append([f, m, r["morph"]])
        report[name] = {"formas": ok + wrong + none, "certas": ok, "erradas": wrong, "sem_proposta": none,
                        "precisao": round(ok / max(1, ok + wrong), 3), "erros": errors}
        print(f"{name}: {ok} certas, {wrong} erradas, {none} sem proposta; precisão {ok / max(1, ok + wrong):.0%}")
    model = C.build_model(forms, lemma_hosts)
    ok = wrong = 0
    errors = []
    for f, m in sorted(conf.items()):
        if B.indivisible_evidence(f, ev, upos, model["suffixes"]):
            if re.search(r"[=-]", m):
                wrong += 1
                errors.append([f, m])
            else:
                ok += 1
    report["indivisivel_pelo_lema"] = {"certas": ok, "erradas": wrong, "precisao": round(ok / max(1, ok + wrong), 3),
                                       "erros": errors}
    print(f"indivisível pelo lema: {ok} certas, {wrong} erradas; precisão {ok / max(1, ok + wrong):.0%}")
    if a.json:
        a.json.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("gravado:", a.json)


if __name__ == "__main__":
    main()
