#!/usr/bin/env python3
"""Ajustes mecânicos nas frases boe_ero_03_06 a 03_14 revisadas por FFG (26/12/2026), depois de
`merge_ffg_revision.py CorBo/validation/revisao_ffg/boe_ero_03_20261226_base.conllu …_ffg.conllu --tag boe_ero_03_20261226 --apply`.

  1. Volta o que saiu com a edição e não é anotação automática: `Morph=` dos tokens de mesma FORM, LEMMA e UPOS,
     `# section`/`# source_unit` e o texto anterior em `# text_source`.
  2. Deslizes: ver AJUSTE. Aspas finais que restaram no `# text` de 03_09.
  3. `Auto=head` esquecido em duas vírgulas de 03_08 (o resto da frase foi limpo por FFG).

  python3 scripts/apply_boe_ero_03_ajustes_20261226.py [--apply]
"""
import argparse, csv, difflib, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
BASE = ROOT / "CorBo/validation/revisao_ffg/boe_ero_03_20261226_base.conllu"
OUT = ROOT / "CorBo/validation/boe_ero_03_ajustes_20261226.tsv"
P = "boe_ero_"
AJUSTE = {("03_06", "2", 2): ("amago", "mako"), ("03_06", "13", 2): ("epemega", "pemega"),   # lema sem o prefixo
          ("03_08", "10", 4): ("n", "adv"),                       # pemegare ADV
          ("03_11", "12", 2): ("emmearudu", "mearutoru"),         # como em 03_07
          ("03_13", "8", 2): ("jorduwa", "joruduwa"),             # FORM corrigida por FFG
          ("03_14", "6", 2): ("paimejera", "imejera"),
          ("03_14", "3", 5): ("Clusivity=In|Mood=Sub|Number=Plur|Person=1|Status=Irr",
                              "Clusivity=In|Mood=Ind|Number=Plur|Person=1|Status=Irr")}   # -mode é Mood=Ind no corpus


def sid(b):
    m = re.search(r"^# sent_id = (.+)$", b, re.M)
    return m and m[1].strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    base = {sid(b): b.strip("\n").split("\n") for b in BASE.read_text(encoding="utf-8").split("\n\n") if sid(b)}
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log, used = [], set()
    for n, p in enumerate(parts):
        s = sid(p)
        if s not in base:
            continue
        B = base[s]
        rec = lambda r, x, y: log.append([s, r, x, y])
        lines = p.split("\n")
        bt = [l.split("\t") for l in B if l[:1].isdigit()]
        idx = [i for i, l in enumerate(lines) if l[:1].isdigit()]
        ts = [lines[i].split("\t") for i in idx]
        for i, j, k in difflib.SequenceMatcher(None, [t[1].casefold() for t in bt], [t[1].casefold() for t in ts], autojunk=False).get_matching_blocks():
            for q in range(k):
                x, y = bt[i + q], ts[j + q]
                m = re.search(r"Morph=[^|]+", x[9])
                if m and "Morph=" not in y[9] and x[2:4] == y[2:4]:
                    rec("Morph", f"{y[0]} {y[1]}", m[0])
                    y[9] = m[0] if y[9] == "_" else f"{m[0]}|{y[9]}"
        for t in ts:
            for c in range(1, 8):
                key = (s[len(P):], t[0], c)
                if key in AJUSTE:
                    old, new = AJUSTE[key]
                    if t[c] != old:
                        raise SystemExit(f"{key}: esperado {old}, achado {t[c]}")
                    used.add(key)
                    t[c] = new
                    rec("ajuste", f"{t[0]} {t[1]}: {old}", new)
            if s == P + "03_08" and t[1] == "," and t[9] == "Auto=head":
                rec("Auto", f"{t[0]} , Auto=head", "_")
                t[9] = "_"
        for i, t in zip(idx, ts):
            lines[i] = "\t".join(t)
        ti = next(i for i, l in enumerate(lines) if l.startswith("# text ="))
        if s == P + "03_09" and lines[ti].endswith('".'):
            rec("texto", lines[ti], lines[ti][:-2] + ".")
            lines[ti] = lines[ti][:-2] + "."
        old = next(l for l in B if l.startswith("# text ="))
        add = []
        if old != lines[ti] and not any(l.startswith("# text_source") for l in lines):
            add.append("# text_source" + old[len("# text"):])
        add += [l for l in B if re.match(r"# (section|source_unit) =", l) and l not in lines]
        for l in add:
            rec("comentário", "", l)
        last = max(i for i, l in enumerate(lines) if l.startswith("#"))
        lines[last + 1:last + 1] = add
        parts[n] = "\n".join(lines)
    if used != set(AJUSTE):
        raise SystemExit(f"não aplicados: {set(AJUSTE) - used}")
    for x in log:
        print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "tipo", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
