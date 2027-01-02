#!/usr/bin/env python3
"""Regra de FFG (02/01/2027): *-godu* = `Aspect=Inc`; *t(u)-* = `Person=3|Reflex=Yes`. Campos postos por regra, sem Auto=.

  1. *-godu* sufixo, isto é, depois de um lema de INC (os que já tinham `Inc` ou `IncProg` em análise revista), com ou sem índice de pessoa:
     `Aspect=Inc`; com *-nure*, `Aspect=IncProg` (guia: incoativo-progressivo). Onde *-godu*/*-kodu* é da raiz (*aregodu*, *kodu*, *rekodu*,
     *rakodu*, *maragodu*...), nada muda. Um `Inc` que já esteja numa forma com *-nure* fica.
  2. NOUN, VERB, ADP e ADV com *tu-*/*to-* e `Reflex=Yes` sem pessoa recebem `Person=3`. Quem já tem `Person[psor]=3` (*tonaregedu*) fica como está.
  3. *tore*, *toredu*, *toreduje*, *tao*, *tonaregedu*, *tuiegare*, *tuguo* e *tubegagodui* recebem `Person=3|Reflex=Yes`.

  python3 scripts/apply_godu_inc_tu_reflex_20270102.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
OUT = ROOT / "CorBo/validation/godu_inc_tu_reflex_20270102.tsv"
INC = "akedu awadu bataru bi biri boi bururu kiari kidu kori kudu kugudu mako meru pagudu pega pemega puredu reru ricodu".split()
VOZ = {"k": "g", "p": "b", "t": "d"}
T_NOUN = {"tore": "ore", "toredu": "oredu", "toreduje": "oreduje", "tao": "ao", "tonaregedu": "onarege", "tuiegare": "iega", "tuguo": "kuo",
          "tubegagodui": "pega"}


def radicais(l):
    yield l
    for p in ("i", "a", "e", "u", "ce", "pa", "ta", "tu"):
        if l[0] == "b":
            yield p + "w" + l[1:]
        elif l[0] in VOZ and p in ("ce", "pa", "ta", "tu"):
            yield p + VOZ[l[0]] + l[1:]
        else:
            yield p + l


RAD = {r: l for l in INC for r in radicais(l)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    parts, log = CONLLU.read_text(encoding="utf-8").split("\n\n"), []
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m:
            continue
        gold = "" if re.search(r"Auto=|AutoLowConf|^# auto_annotation|PosMorphAnnot=AI", p, re.M) else "sim"
        linhas = p.split("\n")
        for i, l in enumerate(linhas):
            if not l[:1].isdigit():
                continue
            t = l.split("\t")
            w, f = t[1].casefold(), {} if t[5] == "_" else dict(x.split("=", 1) for x in t[5].split("|"))
            novo = dict(f)
            g = re.match(r"(.+?)godu", w)
            if g and t[3] in ("NOUN", "VERB") and RAD.get(g[1]) == t[2]:
                if "godunure" in w:
                    if f.get("Aspect") in (None, "Prog"):
                        novo["Aspect"] = "IncProg"
                elif "Aspect" not in f and f.get("Voice") != "CauInc":
                    novo["Aspect"] = "Inc"
            if f.get("Reflex") == "Yes" and "Person" not in f and "Person[psor]" not in f and w.startswith(("tu", "to")) and t[3] in ("NOUN", "VERB", "ADP", "ADV"):
                novo["Person"] = "3"
            if T_NOUN.get(w) == t[2] and (t[3] == "NOUN" or w in ("tuguo", "tubegagodui")) and f.get("Person", "3") == "3" and "Person[psor]" not in f:
                novo.update(Person="3", Reflex="Yes")
            if novo != f:
                v = "|".join(f"{k}={novo[k]}" for k in sorted(novo, key=str.lower))
                log.append([m[1].strip(), t[0], t[1], t[2], t[5], v, gold])
                t[5] = v
                linhas[i] = "\t".join(t)
        parts[n] = "\n".join(linhas)
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "token", "forma", "lema", "antes", "depois", "gold"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT), len(log))
    else:
        for x in log:
            print("\t".join(x))


if __name__ == "__main__":
    main()
