#!/usr/bin/env python3
"""Decisões de FFG (27/12/2026), sem Auto= nos campos decididos:

  1. boe_ero_03_04: *okwarigudukaba* e *akiwogukaba* são VERB; *okwarigudukaba* é `parataxis` da raiz. *awadaru*, que era
     `nmod` do nome, passa a `nsubj` do verbo, como em *Awadaru keadukaba* e *awadaru pemegamode*.
  2. *uradure* = *u* + *radu* + *-re*: pronome *u* (PRON bi) com `Intens=Yes`. *radu* é a única partícula que entra entre o
     pronome (bi) e o `Mood=Ind`. Em 621-3 o pronome passa a `nsubj` de *butudo*, que recebe a relação que ele tinha.
  4. *jugorewu(re)*: lema *jugo*, `Mood=Ind|Nomzr=Rel` (como já em Marcos).

  python3 scripts/apply_uradu_jugo_kaba_20261227.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
OUT = ROOT / "CorBo/validation/uradu_jugo_kaba_20261227.tsv"
K, B = "boe_ero_03_04", "621-3"
# (frase, token): (forma, {coluna: valor})
CASOS = {
    (K, "3"): ("awadaru", {7: "nsubj"}),
    (K, "4"): ("okwarigudukaba", {3: "VERB", 4: "v", 6: "1", 7: "parataxis"}),
    (K, "6"): ("akiwogukaba", {3: "VERB", 4: "v"}),
    (B, "4"): ("uradure", {6: "7", 7: "nsubj"}),
    (B, "7"): ("butudo", {6: "1", 7: "parataxis"}),
}
NOMES = {1: "form", 2: "lemma", 3: "upos", 4: "xpos", 5: "feats", 6: "head", 7: "deprel"}


def sem_auto(misc, campos):
    out = []
    for x in misc.split("|"):
        if x == "AutoLowConf=Yes":
            continue
        if x.startswith("Auto="):
            r = [c for c in x[5:].split("+") if c not in campos]
            x = "Auto=" + "+".join(r) if r else ""
        if x and x != "_":
            out.append(x)
    return "|".join(out) or "_"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log, usados = [], set()
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m:
            continue
        s, lines = m[1].strip(), p.split("\n")
        gold = "sim" if not re.search(r"^# auto_annotation|Auto=|AutoLowConf=|PosMorphAnnot=AI", p, re.M) else ""
        for i, l in enumerate(lines):
            if not l[:1].isdigit():
                continue
            t = l.split("\t")
            novo, f = {}, t[1].casefold()
            if f == "uradure":
                novo = {2: "u", 3: "PRON", 4: "bi", 5: "Intens=Yes|Mood=Ind|Number=Sing|Person=3"}
            elif f in ("jugorewu", "jugorewure"):
                novo = {2: "jugo", 5: "Mood=Ind|Nomzr=Rel"}
            if (s, t[0]) in CASOS:
                forma, x = CASOS[s, t[0]]
                if t[1] != forma:
                    raise SystemExit(f"{s} {t[0]}: esperado {forma}, achado {t[1]}")
                novo.update(x)
                usados.add((s, t[0]))
            if not novo:
                continue
            for c, v in novo.items():
                if t[c] != v:
                    log.append([s, t[0], t[1], NOMES[c], t[c], v, gold])
                    t[c] = v
            t[9] = sem_auto(t[9], {NOMES[c] for c in novo})
            lines[i] = "\t".join(t)
        parts[n] = "\n".join(lines)
    if usados != set(CASOS):
        raise SystemExit(f"não achados: {set(CASOS) - usados}")
    for x in log:
        print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "token", "forma", "coluna", "antes", "depois", "gold"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
