#!/usr/bin/env python3
"""Decisões de FFG de 25/12/2026 (noite), por regra, sem `Auto=`.

  1. *jitu* → *ji tu*, duas palavras, no padrão das frases que FFG dividiu à mão (Mc 14.57, 14.59, 14.66-tit):
     *ji* ADP, lema ji, `Number=Sing|Person=3`, `Morph=0-ji`, herda HEAD, DEPREL, dependentes e MISC;
     *tu* X, lema tu, XPOS x, no mesmo núcleo: `case` se *ji* é `case`, senão `dep` (sem HEAD conhecido, pende de *ji*).
     O `# text` recebe o espaço; o anterior vai para `# text_source`. Só a forma *jitu*: *jituji*, *jitudu* etc. ficam.
  2. *Pagimejera* é sempre NOUN (XPOS n, `Person=1`).
  3. Mc 15.2-2: *uu* INTJ; a frase vai ao gold.

  python3 scripts/apply_jitu_pagimejera_20261225.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/jitu_pagimejera_20261225.tsv"
WORD = re.compile(r"\b([Jj])itu\b")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M))
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log = []
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m:
            continue
        s = m[1].strip()
        g = "gold" if s in gold else "silver/revisão"
        lines = p.split("\n")
        ts = {i: l.split("\t") for i, l in enumerate(lines) if l[:1].isdigit()}
        alvo = {t[0] for t in ts.values() if t[1].lower() == "jitu"}
        new, k = {"0": "0"}, 0
        for t in ts.values():
            k += 1
            new[t[0]] = str(k)
            k += t[0] in alvo
        out, ch = [], False
        for i, l in enumerate(lines):
            if i not in ts:
                if l.startswith("# text =") and alvo:
                    out.append(WORD.sub(r"\1i tu", l))
                    if not any(x.startswith("# text_source") for x in lines):
                        out.append("# text_source" + l[len("# text"):])
                elif s == "NT-OCH-Mc-15.2-2" and l.startswith("# auto_"):
                    ch = True
                else:
                    out.append(l)
                continue
            t = ts[i]
            old = t[0]
            t[0], t[6] = new[old], new.get(t[6], t[6])
            if old in alvo:
                ch = True
                log.append([s, g, "jitu", f"{old} {t[1]} {t[2]} {t[3]} {t[7]}", f"ji {t[7]} + tu X"])
                misc = [x for x in t[9].split("|") if x != "_" and not x.startswith("Morph=")]
                out.append("\t".join([t[0], t[1][0] + "i", "ji", "ADP", "posp", "Number=Sing|Person=3", t[6], t[7], t[8],
                                      "|".join(["Morph=0-ji"] + misc)]))
                out.append("\t".join([str(int(t[0]) + 1), "tu", "tu", "X", "x", "_",
                                      t[6] if t[6] not in ("_", "0") else t[0], "case" if t[7] == "case" else "dep", "_", "_"]))
                continue
            if t[1].lower() == "pagimejera" and t[3] == "PROPN":
                ch = True
                log.append([s, g, "Pagimejera", f"{old} PROPN {t[5]}", "NOUN, Person=1"])
                t[3], t[4] = "NOUN", "n"
                t[5] = "|".join(sorted(set(t[5].split("|")) | {"Person=1"}))
            if s == "NT-OCH-Mc-15.2-2" and t[1] == "uu":
                ch = True
                log.append([s, g, "uu", "PROPN", "INTJ; gold"])
                t[3], t[4] = "INTJ", "intj"
            out.append("\t".join(t))
        if ch:
            parts[n] = "\n".join(out)
    for r in ("jitu", "Pagimejera", "uu"):
        print(r, sum(x[2] == r for x in log))
    print("gold alteradas:", [(x[0], x[2]) for x in log if x[1] == "gold"])
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada_antes", "regra", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
