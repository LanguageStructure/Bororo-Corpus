#!/usr/bin/env python3
"""*boebo* → *boe bo* 'penas' (decisão de FFG, 15/12/2026: "não existe um sufixo -bo"): duas palavras.

No CoNLL-U, cada token *boebo* é dividido em dois, como a sequência *boe bo* já anotada no corpus (*boe* `nmod` de *bo*):
  * *boe*: NOUN, lema boe, XPOS n, `Number=Sing`, HEAD = *bo*, DEPREL `nmod`;
  * *bo*: NOUN, lema bo, XPOS n; herda HEAD, DEPREL, dependentes e MISC do token fundido (e `SpaceAfter=No`).
O `# text` recebe o espaço (o texto anterior vai para `# text_source`, se ainda não houver). Mudança por regra: não
recebe `Auto=`. Os tokens que estavam como PROPN (*Boebo*) são marcados no registro para conferência.

  python3 scripts/apply_boebo_split.py            # simulação
  python3 scripts/apply_boebo_split.py --apply    # grava no CorBo.conllu
Depois: validate_conllu.py e split_gold_silver.py.
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo" / "Corpus_Files" / "CorBo.conllu"
LOG = ROOT / "CorBo" / "validation" / "boebo_divisao_20261215.tsv"
GOLD = ROOT / "CorBo" / "Corpus_Files" / "splits" / "CorBo.gold.conllu"
WORD = re.compile(r"(?<![^\W\d_])([Bb])oebo(?![^\W\d_])")


def gold_ids(path):
    if not path.exists():
        return set()
    return {l.split("=", 1)[1].strip() for l in path.read_text(encoding="utf-8").split("\n")
            if l.startswith("# sent_id")}


def split_sentence(lines, sid, gold, log):
    toks = [(i, l.split("\t")) for i, l in enumerate(lines) if l and l[0].isdigit() and "\t" in l]
    targets = {c[0] for _, c in toks if c[1].lower() == "boebo" and c[0].isdigit()}
    if not targets:
        return lines, False
    # novos ids
    new_id, k = {}, 0
    for _, c in toks:
        k += 1
        new_id[c[0]] = k
        if c[0] in targets:
            k += 1
    # dependentes do token fundido passam para *bo* (o segundo token)
    remap = lambda h: str(new_id[h] + (1 if h in targets else 0)) if h in new_id else h  # noqa: E731
    out, done_text = [], False
    has_src = any(re.match(r"#\s*text_source\s*=", l) for l in lines)
    for l in lines:
        m = re.match(r"(#\s*text\s*=\s*)(.*)$", l)
        if m and not done_text:
            done_text = True
            t2, n = WORD.subn(lambda x: x.group(1) + "oe bo", m.group(2))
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
        boe = [c[0], c[1][0] + "oe", "boe", "NOUN", "n", "Number=Sing", str(new_id[old] + 1), "nmod", "_", "_"]
        bo = [str(new_id[old] + 1), "bo", "bo", "NOUN", "n", "_", c[6], c[7], "_", "|".join(misc) or "_"]
        out.append("\t".join(boe))
        out.append("\t".join(bo))
        log.append([sid, old, c[1], f"{c[2]}/{c[3]}/{c[7]}", f"boe/NOUN/nmod + bo/NOUN/{c[7]}",
                    "conferir (era PROPN)" if c[3] == "PROPN" else "", "gold" if sid in gold else ""])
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
