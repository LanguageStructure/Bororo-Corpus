#!/usr/bin/env python3
"""Lemas da planilha "CorBo: lemas a conferir", preenchida por FFG (02/01/2027, 16:48), em
CorBo/validation/planilha_lemas_20270102.tsv (uma linha por forma, lema antigo e lema proposto; `resposta` é a dele).

  1. Vale para as palavras listadas em `ocorrencias` (automáticas, NOUN ou VERB) e para as mesmas formas com maiúscula, se a forma tem uma só
     resposta. As revistas à mão não mudam.
  2. Ficam de fora as linhas em ABERTO.
  3. Pela regra dele do mesmo dia, quando o lema é o da planilha: *-godu* depois do lema = `Aspect=Inc` (com *-nure*, `IncProg`);
     *t(u)-* = `Person=3|Reflex=Yes`, se não há outra pessoa anotada.

Rodar depois de apply_lemas_pega_bi_20270102.py e apply_godu_inc_tu_reflex_20270102.py.

  python3 scripts/apply_planilha_lemas_20270102.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
PLANILHA = ROOT / "CorBo/validation/planilha_lemas_20270102.tsv"
OUT = ROOT / "CorBo/validation/lemas_planilha_aplicados_20270102.tsv"
ABERTO = {"tugu", "tao", "eragu"}   # sem resposta, "?", e resposta que parece ser a da linha seguinte
FORA = {"marenaruie"}               # FFG, 01/01/2027: fica inteira
VOZ = {"k": "g", "p": "b", "t": "d"}


def radicais(l):
    """(prefixo, radical) do lema com cada índice."""
    yield "", l
    for p in ("i", "a", "e", "u", "ce", "pa", "ta", "tu"):
        voz = p in ("ce", "pa", "ta", "tu")
        if l[0] == "b":
            yield p, p + "w" + l[1:]
        elif l[0] in VOZ:
            yield p, p + (VOZ[l[0]] if voz else l[0]) + l[1:]
        elif l[0] == "j":
            yield p, p + "i" + l[1:]
        elif l[0] in "aeiou":
            yield p, p + {"i": "t", "a": "k", "e": "t", "u": "k", "ce": "d"}.get(p, "g") + l
            if p == "tu":
                yield p, "t" + l
        else:
            yield p, p + l


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    token, lema = {}, {}
    for r in csv.DictReader(PLANILHA.open(encoding="utf-8"), delimiter="\t"):
        if r["lema_proposto"] not in ABERTO and r["forma"] not in FORA:
            for o in r["ocorrencias"].split(" "):
                token[tuple(o.rsplit(":", 1))] = (r["forma"], r["resposta"])
            lema.setdefault((r["forma"], r["lema_antes"].casefold()), set()).add(r["resposta"])
    parts, log = CONLLU.read_text(encoding="utf-8").split("\n\n"), []
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m:
            continue
        linhas = p.split("\n")
        for i, l in enumerate(linhas):
            if not l[:1].isdigit():
                continue
            t = l.split("\t")
            w = t[1].casefold()
            forma, novo = token.get((m[1].strip(), t[0]), (None, None))
            if novo and forma != w:
                raise SystemExit(f"{m[1]} {t[0]}: esperado {forma}, achado {w}")
            if not novo and len(r := lema.get((w, t[2].casefold()), ())) == 1 and not t[1].islower():
                novo = next(iter(r))
            if not novo or t[3] not in ("NOUN", "VERB") or "Auto" not in t[9]:
                continue
            f = {} if t[5] == "_" else dict(x.split("=", 1) for x in t[5].split("|"))
            antes = (t[2], t[5])
            casa = [(p_, r_) for p_, r_ in radicais(novo) if w.startswith(r_)]
            if any(w[len(r_):].startswith("godu") for _, r_ in casa):
                if "godunure" in w:
                    f["Aspect"] = "IncProg"
                elif "Aspect" not in f and f.get("Voice") != "CauInc":
                    f["Aspect"] = "Inc"
            if casa and {p_ for p_, _ in casa} == {"tu"} and "Person[psor]" not in f and f.get("Person", "3") == "3":
                f.update(Person="3", Reflex="Yes")
            t[2] = novo
            t[5] = "|".join(f"{k}={f[k]}" for k in sorted(f, key=str.lower)) or "_"
            misc = []
            for x in t[9].split("|"):
                if x.startswith("Auto="):
                    c = [y for y in x[5:].split("+") if y != "lemma"]
                    x = "Auto=" + "+".join(c) if c else ""
                if x:
                    misc.append(x)
            t[9] = "|".join(misc) or "_"
            log.append([m[1].strip(), t[0], t[1], antes[0], t[2], antes[1], t[5]])
            linhas[i] = "\t".join(t)
        parts[n] = "\n".join(linhas)
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "token", "forma", "lema_antes", "lema", "feats_antes", "feats"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT), len(log))
    else:
        for x in log:
            print("\t".join(x))


if __name__ == "__main__":
    main()
