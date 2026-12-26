#!/usr/bin/env python3
"""*boei* → *boe ei*, *Boei* → *Boe ei* (decisão de FFG, 26/12/2026): duas palavras.

  * *Boe*: PROPN, lema Boe, XPOS propn, `Number=Plur`; *boe*: NOUN, lema boe, XPOS n, `Number=Sing`. Herda HEAD, DEPREL,
    dependentes e MISC do token fundido (`case` vira `nmod`).
  * *ei*: ADP, lema ji, XPOS posp, `Number=Plur|Person=3`, `case` de *boe*, `Morph=e=ji` (como os outros *ei*).
    *boeji* continua *boe ji* (decisão de 15/12).
O `# text` muda; o anterior vai para `# text_source`. 293-2 fica (canto ritual, espera falante nativo).
Sem `Auto=` novo. Registro: CorBo/validation/boei_divisao_20261226.tsv.

  python3 scripts/apply_boei_split_20261226.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/boei_divisao_20261226.tsv"
WORD = re.compile(r"(?<![^\W\d_])([Bb])oei(?![^\W\d_])")
PULAR = {"293-2"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M))
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log = []
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m or m[1].strip() in PULAR:
            continue
        s = m[1].strip()
        lines = p.split("\n")
        ts = {i: l.split("\t") for i, l in enumerate(lines) if l[:1].isdigit()}
        alvo = {t[0] for t in ts.values() if t[1].lower() == "boei"}
        if not alvo:
            continue
        new, k = {"0": "0"}, 0
        for t in ts.values():
            k += 1
            new[t[0]] = str(k)
            k += t[0] in alvo
        out = []
        for i, l in enumerate(lines):
            if i not in ts:
                if l.startswith("# text ="):
                    out.append(WORD.sub(r"\1oe ei", l))
                    if not any(x.startswith("# text_source") for x in lines):
                        out.append("# text_source" + l[len("# text"):])
                else:
                    out.append(l)
                continue
            t = ts[i]
            old = t[0]
            t[0], t[6] = new[old], new.get(t[6], t[6])
            if old not in alvo:
                out.append("\t".join(t))
                continue
            up = t[1][0] == "B"
            rel = "nmod" if t[7] == "case" else t[7]
            log.append([s, "gold" if s in gold else "silver/revisão", old, t[1], f"{t[3]} {t[7]}",
                        f"{'Boe PROPN' if up else 'boe NOUN'} {rel} + ei ADP case",
                        "conferir relação" if rel in ("nsubj", "obj", "flat", "root") else ""])
            misc = "|".join(x for x in t[9].split("|") if x != "_" and not x.startswith("Morph=")) or "_"
            out.append("\t".join([t[0], t[1][0] + "oe", "Boe" if up else "boe", *(("PROPN", "propn", "Number=Plur") if up else ("NOUN", "n", "Number=Sing")),
                                  t[6], rel, t[8], misc]))
            out.append("\t".join([str(int(t[0]) + 1), "ei", "ji", "ADP", "posp", "Number=Plur|Person=3", t[0], "case", "_", "Morph=e=ji"]))
        parts[n] = "\n".join(out)
    for x in log:
        print(*x, sep=" | ")
    print(len(log), "tokens divididos; gold:", [x[0] for x in log if x[1] == "gold"])
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada", "token_antigo", "form", "antes", "depois", "obs"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
