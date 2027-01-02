#!/usr/bin/env python3
"""Respostas de FFG (02/01/2027, 16:54) às linhas que ficaram em aberto na planilha de lemas: *eragudure* tem lema `eragu`;
*marenaruie*, que continua uma palavra só, tem lema `marenaru` (antes `marenaruie`), como *marenarure*. Classe e árvore não mudam.

  python3 scripts/apply_respostas_lemas_20270102.py [--apply]      (depois de apply_planilha_lemas_20270102.py)
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
OUT = ROOT / "CorBo/validation/respostas_lemas_20270102.tsv"
LEMA = {"eragudure": "eragu", "marenaruie": "marenaru"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    parts, log = CONLLU.read_text(encoding="utf-8").split("\n\n"), []
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        gold = "" if re.search(r"Auto=|AutoLowConf|^# auto_annotation|PosMorphAnnot=AI", p, re.M) else "sim"
        linhas = p.split("\n")
        for i, l in enumerate(linhas):
            t = l.split("\t")
            novo = LEMA.get(t[1].casefold()) if len(t) == 10 else None
            if novo and t[2] != novo:
                log.append([m[1].strip(), t[0], t[1], t[2], novo, gold])
                t[2] = novo
                misc = [("Auto=" + "+".join(y for y in x[5:].split("+") if y != "lemma")) if x.startswith("Auto=") else x for x in t[9].split("|")]
                t[9] = "|".join(x for x in misc if x and x != "Auto=") or "_"
                linhas[i] = "\t".join(t)
        parts[n] = "\n".join(linhas)
    for x in log:
        print("\t".join(x))
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "token", "forma", "lema_antes", "lema", "gold"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT), len(log))


if __name__ == "__main__":
    main()
