#!/usr/bin/env python3
"""*boeji* → *boe ji* (decisão de FFG, 15/12/2026): duas palavras.

No CoNLL-U, cada token *boeji* é dividido em dois, com a anotação da maioria das sequências *boe ji* do corpus:
  * *boe*: NOUN, lema boe, XPOS n, `Number=Sing`; herda HEAD, DEPREL, dependentes e MISC do token fundido
    (DEPREL `case` vira `nmod`, porque *boe* não é posposição);
  * *ji*: ADP, lema ji, XPOS posp, `Number=Sing|Person=3`, HEAD = *boe*, DEPREL `case`, `Morph=0-ji`
    (e `SpaceAfter=No`, se o token fundido o tinha).
O `# text` recebe o espaço (o texto anterior vai para `# text_source`, se ainda não houver). Mudança por regra: não
recebe `Auto=`. Os tokens que estavam anotados como ADP (lema ji) são marcados no registro para conferência.

  python3 scripts/apply_boeji_split.py            # simulação
  python3 scripts/apply_boeji_split.py --apply    # grava no CorBo.conllu
Depois: validate_conllu.py e split_gold_silver.py.
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo" / "Corpus_Files" / "CorBo.conllu"
LOG = ROOT / "CorBo" / "validation" / "boeji_divisao_20261215.tsv"
GOLD = ROOT / "CorBo" / "Corpus_Files" / "splits" / "CorBo.gold.conllu"
WORD = re.compile(r"(?<![^\W\d_])([Bb])oeji(?![^\W\d_])")


def gold_ids(path):
    if not path.exists():
        return set()
    return {l.split("=", 1)[1].strip() for l in path.read_text(encoding="utf-8").split("\n")
            if l.startswith("# sent_id")}


def split_sentence(lines, sid, gold, log):
    toks = [(i, l.split("\t")) for i, l in enumerate(lines) if l and l[0].isdigit() and "\t" in l]
    targets = {c[0] for _, c in toks if c[1].lower() == "boeji" and c[0].isdigit()}
    if not targets:
        return lines, False
    # novos ids
    new_id, k = {}, 0
    for _, c in toks:
        k += 1
        new_id[c[0]] = k
        if c[0] in targets:
            k += 1
    remap = lambda h: str(new_id[h]) if h in new_id else h  # noqa: E731
    out, done_text = [], False
    has_src = any(re.match(r"#\s*text_source\s*=", l) for l in lines)
    for l in lines:
        m = re.match(r"(#\s*text\s*=\s*)(.*)$", l)
        if m and not done_text:
            done_text = True
            t2, n = WORD.subn(lambda x: x.group(1) + "oe ji", m.group(2))
            out.append(m.group(1) + t2)
            if n and not has_src:
                out.append("# text_source = " + m.group(2))
            continue
        if not (l and l[0].isdigit() and "\t" in l):
            out.append(l)
            continue
        c = l.split("\t")
        old = c[0]
        c[0] = str(new_id[old])
        c[6] = remap(c[6])
        if old not in targets:
            out.append("\t".join(c))
            continue
        misc = [x for x in c[9].split("|") if x and x != "_" and not x.startswith("Morph=")]
        space = "SpaceAfter=No" in misc
        misc = [x for x in misc if x != "SpaceAfter=No"]
        deprel = "nmod" if c[7] == "case" else c[7]
        boe = [c[0], c[1][0] + "oe", "boe", "NOUN", "n", "Number=Sing", c[6], deprel, "_", "|".join(misc) or "_"]
        ji = [str(new_id[old] + 1), "ji", "ji", "ADP", "posp", "Number=Sing|Person=3", c[0], "case", "_",
              "Morph=0-ji" + ("|SpaceAfter=No" if space else "")]
        out.append("\t".join(boe))
        out.append("\t".join(ji))
        log.append([sid, old, c[1], f"{c[2]}/{c[3]}/{c[7]}", f"boe/NOUN/{deprel} + ji/ADP/case",
                    "conferir (era ADP)" if c[3] == "ADP" else "", "gold" if sid in gold else ""])
    return out, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = gold_ids(GOLD)
    blocks = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log, changed = [], 0
    for bi, b in enumerate(blocks):
        lines = b.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), "")
        new, ok = split_sentence(lines, sid, gold, log)
        if ok:
            blocks[bi] = "\n".join(new)
            changed += 1
    print(f"tokens divididos: {len(log)} | sentenças: {changed} | gold: {sum(1 for r in log if r[6])}")
    for r in log:
        if r[5]:
            print("  conferir:", r[0], r[3], "→", r[4])
    if not a.apply:
        print("simulação: nada foi gravado (use --apply)")
        return
    CONLLU.write_text("\n\n".join(blocks), encoding="utf-8")
    with LOG.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["sent_id", "token_id_antigo", "form", "antes", "depois", "obs", "gold"])
        w.writerows(log)
    print(f"gravado: {CONLLU.relative_to(ROOT)} e {LOG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
