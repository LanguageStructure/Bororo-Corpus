#!/usr/bin/env python3
"""Sinais repetidos colados no `# text` (!!, ??, .., ***) como um só token, como no resto do CoNLL-U e no tokenizador.

Correção mecânica de formato (autorizada por FFG): quando o `# text` tem o mesmo sinal repetido sem espaço (ex.: `!!`)
e o CoNLL-U o tem em tokens separados (`!` `!`), os tokens são juntados no primeiro; dependentes do segundo passam ao
primeiro e os IDs são renumerados. Mudança por regra: não recebe `Auto=`.

  python3 scripts/apply_merge_punct_runs.py            # simulação
  python3 scripts/apply_merge_punct_runs.py --apply    # grava
Registro: CorBo/validation/pontuacao_juntada_<data>.tsv. Depois: validate_conllu.py e split_gold_silver.py.
"""
import argparse
import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo" / "Corpus_Files" / "CorBo.conllu"
GOLD = ROOT / "CorBo" / "Corpus_Files" / "splits" / "CorBo.gold.conllu"


def positions(text, forms):
    """Posição de cada token no # text (busca em ordem); None se algum não for achado."""
    at, pos = 0, []
    for f in forms:
        k = text.find(f, at)
        if k < 0:
            return None
        pos.append(k)
        at = k + len(f)
    return pos


def fix_block(lines, log, sid, gold):
    text = next((l.split("=", 1)[1].strip() for l in lines if re.match(r"#\s*text\s*=", l)), "")
    toks = [l.split("\t") for l in lines if l and l[0].isdigit() and "\t" in l]
    pos = positions(text, [t[1] for t in toks])
    if pos is None:
        return lines, False
    drop = set()
    i = 0
    while i < len(toks) - 1:
        a = toks[i]
        j = i
        # só sinais idênticos colados no próprio # text (posição k seguida de k+1 ...)
        while (j + 1 < len(toks) and toks[j + 1][1] == a[1] and a[1] in (".", "!", "?", "*")
               and pos[j + 1] == pos[j] + 1):
            j += 1
        run = a[1] * (j - i + 1)
        if j > i:
            a[1] = a[2] = run
            for k in range(i + 1, j + 1):
                drop.add(toks[k][0])
            log.append([sid, a[0], run, j - i + 1, "gold" if sid in gold else ""])
            i = j + 1
        else:
            i += 1
    if not drop:
        return lines, False
    keep = [t for t in toks if t[0] not in drop]
    first_of = {}
    for t in toks:   # cada token apagado aponta para o primeiro da sequência
        if t[0] in drop:
            first_of[t[0]] = prev
        else:
            prev = t[0]
    new_id = {t[0]: str(n) for n, t in enumerate(keep, 1)}
    out, ti = [], 0
    for l in lines:
        if l and l[0].isdigit() and "\t" in l:
            continue
        out.append(l)
    body = []
    for t in keep:
        h = first_of.get(t[6], t[6])
        t[6] = new_id.get(h, h)
        t[0] = new_id[t[0]]
        body.append("\t".join(t))
    return [l for l in out if l.startswith("#")] + body, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = {l.split("=", 1)[1].strip() for l in GOLD.read_text(encoding="utf-8").split("\n")
            if l.startswith("# sent_id")} if GOLD.exists() else set()
    blocks = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log = []
    for bi, b in enumerate(blocks):
        lines = b.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), "")
        new, ok = fix_block(lines, log, sid, gold)
        if ok:
            blocks[bi] = "\n".join(new)
    print(f"sequências juntadas: {len(log)} | gold: {sum(1 for r in log if r[4])}")
    for r in log:
        print("  ", r[0], r[2])
    if not a.apply:
        print("simulação: nada foi gravado (use --apply)")
        return
    CONLLU.write_text("\n\n".join(blocks), encoding="utf-8")
    p = ROOT / f"CorBo/validation/pontuacao_juntada_{date.today():%Y%m%d}.tsv"
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["sent_id", "token_id", "forma", "tokens_juntados", "gold"])
        w.writerows(log)
    print("gravado:", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
