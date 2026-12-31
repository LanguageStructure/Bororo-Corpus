#!/usr/bin/env python3
"""Decisões de FFG (31/12/2026) sobre a revisão de AdugoBiri, depois de apply_ffg_ajustes_20261231.py:

  1. Marcas Auto= que restavam em 2.10-10, 2.10-15 e 2.10-25: tokens revistos.
  2. AdugoBiri-2.10#10 apagada: repetia 2.10-10.
  3. *hu* é X em 2.10-10.
  4. Tradução de 2.10-25.
  5. Lema *bureaguru* em todas as ocorrências de *bureagurudo* e lema *ke* em *ukere*.
  6. *Bakororo Ika* com maiúscula, PROPN, em 2.10-16, 2.10-29 e 345-3; em 345-3 *Ika* é `flat` de *Bakororo*,
     como em 2.10-15 e 2.10-16. O mesmo em 2.10-29, onde *Ika* era o núcleo: o que dependia dele passa a *Bakororo*.
     Lema *Ika* e PROPN também em 350-2, 541-12 e hm-IPEW.050-1.
  7. *bureagurudo* tem `Voice=Cau` também em 2.10-8.

  python3 scripts/apply_adugobiri_decisoes_20261231.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
OUT = ROOT / "CorBo/validation/adugobiri_decisoes_20261231.tsv"
A = "AdugoBiri-2.10"
APAGAR = A + "#10"
REVISTOS = {(A + "-10", "15"), (A + "-15", "6"), (A + "-25", "3")}
TRAD = {A + "-25": ("Eles correm para, gritando:", "Eles correm para lá, gritando:")}
IKA = {(A + "-16", "7"): {}, (A + "-29", "14"): {6: "13", 7: "flat"},
       ("345-3", "17"): {5: "_", 6: "16", 7: "flat"},
       ("350-2", "4"): {}, ("541-12", "3"): {}, ("hm-IPEW.050-1", "15"): {6: "14", 7: "flat"}}
CAMPOS = {
    (A + "-10", "22"): {3: "X", 4: "x"},
    (A + "-8", "2"): {5: "Number=Sing|Person=3|Voice=Cau"},
    (A + "-29", "12"): {6: "13"}, (A + "-29", "13"): {6: "9", 7: "obl"}, (A + "-29", "15"): {6: "13"},
    (A + "-29", "16"): {6: "13"}, (A + "-29", "18"): {6: "13"},
}
LEMA = {"bureagurudo": "bureaguru", "ukere": "ke"}
NOMES = {1: "form", 2: "lemma", 3: "upos", 4: "xpos", 5: "feats", 6: "head", 7: "deprel"}


def sem_auto(misc, campos=None):
    """Tira de Auto= os campos dados (None: todas as marcas)."""
    out = []
    for x in misc.split("|"):
        if x.startswith("AutoLowConf") and campos is None:
            continue
        if x.startswith("Auto="):
            r = [c for c in x[5:].split("+") if campos is not None and c not in campos]
            x = "Auto=" + "+".join(r) if r else ""
        if x and x != "_":
            out.append(x)
    return "|".join(out) or "_"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    log, saida, usados = [], [], set()
    for p in CONLLU.read_text(encoding="utf-8").split("\n\n"):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        s = m and m[1].strip()
        if s == APAGAR:
            log += [[s, "apagada por FFG", l, ""] for l in p.strip("\n").split("\n")]
            usados.add(s)
            continue
        linhas = p.split("\n")
        for i, l in enumerate(linhas):
            if s in TRAD and l.startswith("# text_por") and TRAD[s][0] in l:
                linhas[i] = l.replace(*TRAD[s])
                log.append([s, "tradução", l, linhas[i]])
                usados.add(s)
            if any(k[0] == s for k in IKA) and l.startswith("# text = ") and "Bakororo ika" in l:
                linhas[i] = l.replace("Bakororo ika", "Bakororo Ika")
                log.append([s, "texto", l, linhas[i]])
            if not l[:1].isdigit():
                continue
            t, k = l.split("\t"), (s, l.split("\t")[0])
            novo = dict(CAMPOS.get(k, {}))
            if k in IKA:
                if t[1] not in ("ika", "Ika"):
                    raise SystemExit(f"{k}: achado {t[1]}")
                novo = {1: "Ika", 2: "Ika", 3: "PROPN", 4: "propn", **IKA[k]}
            if t[1].casefold() in LEMA:
                novo[2] = LEMA[t[1].casefold()]
            novo = {c: v for c, v in novo.items() if t[c] != v}
            if k in REVISTOS or k in IKA or k in CAMPOS:
                usados.add(k)
            if not novo and k not in REVISTOS:
                continue
            for c, v in novo.items():
                log.append([s, NOMES[c], f"{t[0]} {t[1]}: {t[c]}", v])
            for c, v in novo.items():
                t[c] = v
            misc = sem_auto(t[9], None if k in REVISTOS else {NOMES[c] for c in novo})
            if misc != t[9]:
                log.append([s, "misc", f"{t[0]} {t[1]}: {t[9]}", misc])
                t[9] = misc
            linhas[i] = "\t".join(t)
        saida.append("\n".join(linhas))
    if falta := (REVISTOS | set(IKA) | set(CAMPOS) | set(TRAD) | {APAGAR}) - usados:
        raise SystemExit(f"não aplicados: {falta}")
    for x in log:
        print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n\n".join(saida), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "campo", "antes", "depois"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
