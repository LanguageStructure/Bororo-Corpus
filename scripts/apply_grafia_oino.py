#!/usr/bin/env python3
"""Grafia de "oino" (decisão de FFG, 04/12/2026): "aino" → "oino"; "inagoino" → "inago oino" (inago = i=ako).

Onde a correção é feita:
  * Pao Kurirewu Bataru Kurirewu: no texto-fonte com ortografia adaptada por FFG
    (CorBo_vNext/texts/pao-kurirewu-bataru/source/NT_SIL.txt); os TSV são gerados de novo pelo importador.
  * Coleções em TSV com coluna `reviewed` (Bakaru Maiwu, Boe Ero, Archive additions, Textos escritos): o texto
    corrigido vai para `reviewed` (o da fonte fica em `source`), com nota em `editorial_note`.
  * CorBo.conllu: `# text` corrigido (o anterior vai para `# text_source`, se ainda não houver); tokens "aino" passam a
    "oino" (lema oino). Os tokens "inagoino" são divididos depois por scripts/apply_text_token_decisions.py (regra de
    22/11/2026 para formas fundidas com oino).
Não são tocados aqui (há alterações locais de FFG sem commit nesses arquivos): coqueiro_parallel.tsv e os JSON de
textos bíblicos; as ocorrências ficam listadas no registro.

  python3 scripts/apply_grafia_oino.py            # simulação
  python3 scripts/apply_grafia_oino.py --apply    # grava
Registro: CorBo/validation/grafia_oino_<data>.tsv
"""
import argparse
import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXTS = ROOT / "CorBo_vNext/texts"
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
NOTE = "Grafia: aino → oino, inagoino → inago oino (FFG, 04/12/2026)."
RULES = [(re.compile(r"(?<!\w)([Aa])ino(?!\w)"), lambda m: ("O" if m.group(1) == "A" else "o") + "ino"),
         (re.compile(r"(?<!\w)([Ii])nagoino(?!\w)"), lambda m: m.group(1) + "nago oino")]
SKIP = ["coqueiro/coqueiro_parallel.tsv", "biblicos/"]


def fix(s):
    n = 0
    for rx, rep in RULES:
        s, k = rx.subn(rep, s)
        n += k
    return s, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    log = []

    # 1. Pao Kurirewu Bataru Kurirewu: texto-fonte adaptado
    src = TEXTS / "pao-kurirewu-bataru/source/NT_SIL.txt"
    t, n = fix(src.read_text(encoding="utf-8"))
    log.append(["pao-kurirewu-bataru/source/NT_SIL.txt", "", "texto-fonte", str(n), ""])
    if a.apply and n:
        src.write_text(t, encoding="utf-8")

    # 2. TSV com coluna reviewed
    for path in sorted(TEXTS.rglob("*.tsv")):
        rel = str(path.relative_to(TEXTS))
        if rel.startswith("pao-kurirewu-bataru/") or any(rel.startswith(s) for s in SKIP):
            continue
        with path.open(encoding="utf-8") as fh:
            rd = csv.DictReader(fh, delimiter="\t")
            cols, rows = rd.fieldnames, list(rd)
        if not cols or "reviewed" not in cols or "source" not in cols:
            continue
        changed = 0
        for r in rows:
            cur = (r.get("reviewed") or "").strip() or (r.get("source") or "")
            new, n = fix(cur)
            if n:
                r["reviewed"] = new
                if "editorial_note" in cols and NOTE not in (r.get("editorial_note") or ""):
                    r["editorial_note"] = ((r.get("editorial_note") or "") + " " + NOTE).strip()
                log.append([rel, r.get("id", ""), "reviewed", str(n), new[:120]])
                changed += 1
        if a.apply and changed:
            with path.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(rows)

    # 3. CoNLL-U: # text e tokens aino
    lines = CONLLU.read_text(encoding="utf-8").split("\n")
    out, i, sid = [], 0, ""
    blocks = "\n".join(lines).split("\n\n")
    for bi, b in enumerate(blocks):
        bl = b.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in bl if l.startswith("# sent_id")), sid)
        has_src = any(re.match(r"#\s*text_source\s*=", l) for l in bl)
        new = []
        for l in bl:
            m = re.match(r"(#\s*text\s*=\s*)(.*)$", l)
            if m:
                t2, n = fix(m.group(2))
                if n:
                    new.append(m.group(1) + t2)
                    if not has_src:
                        new.append("# text_source = " + m.group(2))
                    log.append(["CorBo.conllu", sid, "# text", str(n), t2[:120]])
                    continue
            c = l.split("\t")
            if len(c) == 10 and c[0].isdigit() and c[1].casefold() == "aino":
                old = "\t".join(c)
                c[1] = ("O" if c[1][0] == "A" else "o") + "ino"
                if c[2].casefold() == "aino":
                    c[2] = "oino"
                log.append(["CorBo.conllu", sid, f"token {c[0]}", "1", f"{old.split(chr(9))[1]} → {c[1]} (lema {c[2]})"])
                l = "\t".join(c)
            new.append(l)
        blocks[bi] = "\n".join(new)
    if a.apply:
        CONLLU.write_text("\n\n".join(blocks), encoding="utf-8")

    # ocorrências não tratadas
    for s in SKIP:
        for path in sorted((TEXTS / s).rglob("*") if s.endswith("/") else [TEXTS / s]):
            if path.is_file():
                n = sum(len(rx.findall(path.read_text(encoding="utf-8"))) for rx, _ in RULES)
                if n:
                    log.append([str(path.relative_to(TEXTS)), "", "não tratado (alterações locais de FFG)", str(n), ""])

    from collections import Counter
    tot = Counter()
    for r in log:
        key = r[0].split("/")[0] if r[2] != "não tratado (alterações locais de FFG)" else "não tratado: " + r[0]
        tot[key] += int(r[3] or 0)
    for k, v in sorted(tot.items(), key=lambda x: -x[1]):
        print(f"  {v:5d}  {k}")
    if not a.apply:
        print("Simulação: nada foi gravado (use --apply).")
        return
    p = ROOT / f"CorBo/validation/grafia_oino_{date.today():%Y%m%d}.tsv"
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["arquivo", "id", "onde", "ocorrencias", "texto_novo"])
        w.writerows(log)
    print("registro:", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
