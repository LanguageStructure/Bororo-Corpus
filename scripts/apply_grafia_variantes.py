#!/usr/bin/env python3
"""Grafias corrigidas nos textos (decisão de FFG, 15/12/2026).

  As grafias vêm de CorBo/validation/tokenizer_variantes_graficas.tsv (variante → forma padrão), a mesma planilha que o
  tokenizador usa: nou → nowu, eimijera(ge) → eimejera(ge), pemegareu → pemegarewu, kurireu → kurirewu,
  akoino → ako oino, boeji → boe ji, ewiagai → ewiaga ji, pagimijera → pagimejera. O script pode rodar de novo:
  só troca o que ainda está na grafia antiga.

A primeira letra mantém a caixa (Nou → Nowu). As grafias antigas ficam registradas no tokenizador como variantes
gráficas (CorBo/validation/tokenizer_variantes_graficas.tsv), para textos novos que ainda as usem.

Onde a correção é feita (como em scripts/apply_grafia_oino.py):
  * Pao Kurirewu Bataru Kurirewu: no texto-fonte com ortografia adaptada por FFG
    (CorBo_vNext/texts/pao-kurirewu-bataru/source/NT_SIL.txt); os TSV são gerados de novo com
    `python3 scripts/import_pao_kurirewu_bataru.py --apply`.
  * Coleções em TSV com coluna `reviewed` e coluna de texto-fonte (`source` ou `documentary_content`): o texto corrigido
    vai para `reviewed` (o da fonte fica como está), com nota em `editorial_note`.
  * coqueiro_parallel.tsv (sem coluna `reviewed`): na coluna `bororo`.
  * JSON de textos bíblicos (CorBo_vNext/texts/biblicos/): no campo `text` de cada unidade (`source_text_original`
    fica como está).
  * Nomes e títulos também (*Aroe Pemegarewu*, *Pao Kurirewu*; FFG, 15/12/2026). Na *Enciclopédia Bororo II* a
    correção é feita na normalização (scripts/build_enciclopedia_ii.py, WU_IN_NAMES: *Aroia Kurirewu*).
Não são tocados, e ficam listados no registro: testemunhos e colações da *História Mítica* (fontes de arquivo) e a
etnobotânica (sem coluna de texto revisado).
  * CoNLL-U: FORM, LEMMA e `# text` (o texto anterior vai para `# text_source`).

  python3 scripts/apply_grafia_variantes.py            # simulação
  python3 scripts/apply_grafia_variantes.py --apply    # grava
Registro: CorBo/validation/grafia_variantes_<data>.tsv
"""
import argparse
import collections
import csv
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXTS = ROOT / "CorBo_vNext/texts"
VARIANTS = ROOT / "CorBo/validation/tokenizer_variantes_graficas.tsv"
# As grafias a corrigir vêm da planilha de variantes gráficas (a mesma que o tokenizador usa).
with VARIANTS.open(encoding="utf-8") as _fh:
    _rows = list(csv.DictReader(_fh, delimiter="\t"))
# tipo "palavra": a palavra inteira; tipo "início": o começo de palavras derivadas (pemegareuji → pemegarewuji)
MAP = {r["variante"].strip().lower(): r["forma_padrao"].strip() for r in _rows if (r.get("tipo") or "palavra") == "palavra"}
PREFIX = {r["variante"].strip().lower(): r["forma_padrao"].strip() for r in _rows if r.get("tipo") == "início"}
# formas mais longas primeiro (eimijerage antes de eimijera)
RX = re.compile(r"(?<![^\W\d_])(" + "|".join(sorted(MAP, key=len, reverse=True)) + r")(?![^\W\d_])",
                re.IGNORECASE)
PRX = re.compile(r"(?<![^\W\d_])(" + "|".join(sorted(PREFIX, key=len, reverse=True)) + r")(?=[^\W\d_])",
                 re.IGNORECASE) if PREFIX else None
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
SKIP = ["enciclopedia-bororo-ii/", "historia-mitica/", "etnobotanica/", "coqueiro/coqueiro_parallel.tsv",
        "pao-kurirewu-bataru/"]
COQ = TEXTS / "coqueiro/coqueiro_parallel.tsv"


def fix(s, names):
    """Corrige s e devolve (texto, número de trocas); conta em names cada troca feita (para a nota editorial)."""
    n = 0

    def rep(m):
        nonlocal n
        w = m.group(1)
        new = MAP[w.lower()]
        n += 1
        names[f"{w.lower()} → {new}"] += 1
        return new[0].upper() + new[1:] if w[0].isupper() else new
    s = RX.sub(rep, s)
    if PRX:
        def prep(m):
            nonlocal n
            w = m.group(1)
            new = PREFIX[w.lower()]
            n += 1
            names[f"{w.lower()}- → {new}-"] += 1
            return new[0].upper() + new[1:] if w[0].isupper() else new
        s = PRX.sub(prep, s)
    return s, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    log, names = [], collections.Counter()

    # 1. Pao Kurirewu Bataru Kurirewu: texto-fonte adaptado
    src = TEXTS / "pao-kurirewu-bataru/source/NT_SIL.txt"
    t, n = fix(src.read_text(encoding="utf-8"), names)
    log.append(["pao-kurirewu-bataru/source/NT_SIL.txt", "", "texto-fonte", str(n), ""])
    if a.apply and n:
        src.write_text(t, encoding="utf-8")

    # 2. TSV com coluna reviewed
    for path in sorted(TEXTS.rglob("*.tsv")):
        rel = str(path.relative_to(TEXTS))
        if any(rel.startswith(s) for s in SKIP):
            continue
        with path.open(encoding="utf-8") as fh:
            rd = csv.DictReader(fh, delimiter="\t")
            cols, rows = rd.fieldnames, list(rd)
        base = next((c for c in ("source", "documentary_content") if c in (cols or [])), None)
        if not cols or "reviewed" not in cols or not base:
            continue
        changed = 0
        for r in rows:
            cur = (r.get("reviewed") or "").strip() or (r.get(base) or "")
            row_changes = collections.Counter()
            new, n = fix(cur, row_changes)
            names.update(row_changes)
            if n:
                r["reviewed"] = new
                note = "Grafia: " + ", ".join(row_changes) + " (FFG, 15/12/2026)."
                if "editorial_note" in cols and note not in (r.get("editorial_note") or ""):
                    r["editorial_note"] = ((r.get("editorial_note") or "") + " " + note).strip()
                log.append([rel, r.get("id", ""), "reviewed", str(n), new[:120]])
                changed += 1
        if a.apply and changed:
            with path.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(rows)

    # 3. Coqueiro (coluna bororo) e JSON bíblicos (campo text)
    with COQ.open(encoding="utf-8") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        cols, rows = rd.fieldnames, list(rd)
    changed = 0
    for r in rows:
        new, n = fix(r.get("bororo") or "", names)
        if n:
            r["bororo"] = new
            log.append(["coqueiro/coqueiro_parallel.tsv", r.get("id", ""), "bororo", str(n), new[:120]])
            changed += 1
    if a.apply and changed:
        with COQ.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    for path in sorted((TEXTS / "biblicos").rglob("*.json")):
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        changed = 0
        for u in data.get("units", []):
            new, n = fix(u.get("text") or "", names)
            if n:
                u["text"] = new
                log.append([str(path.relative_to(TEXTS)), u.get("id", ""), "text", str(n), new[:120]])
                changed += 1
        if a.apply and changed:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""),
                            encoding="utf-8")

    # 4. CoNLL-U: FORM, LEMMA e # text (o texto anterior vai para # text_source)
    out, changed_tokens = [], 0
    for block in CONLLU.read_text(encoding="utf-8").split("\n\n"):
        lines = block.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), "")
        has_src = any(re.match(r"#\s*text_source\s*=", l) for l in lines)
        new_lines = []
        for l in lines:
            m = re.match(r"(#\s*text\s*=\s*)(.*)$", l)
            if m:
                t2, n = fix(m.group(2), names)
                new_lines.append(m.group(1) + t2)
                if n and not has_src:
                    new_lines.append("# text_source = " + m.group(2))
                continue
            c = l.split("\t")
            if len(c) == 10 and c[0].isdigit():
                f2, n1 = fix(c[1], names)
                l2, n2 = fix(c[2], collections.Counter())
                if n1 or n2:
                    log.append(["CorBo/Corpus_Files/CorBo.conllu", f"{sid}#{c[0]}", "FORM/LEMMA", str(n1 + n2),
                                f"{c[1]}/{c[2]} → {f2}/{l2}"])
                    c[1], c[2] = f2, l2
                    changed_tokens += 1
                    l = "\t".join(c)
            new_lines.append(l)
        out.append("\n".join(new_lines))
    if a.apply and changed_tokens:
        CONLLU.write_text("\n\n".join(out), encoding="utf-8")

    # 5. ocorrências não tratadas
    for s in SKIP[1:3]:
        for path in sorted((TEXTS / s).rglob("*") if s.endswith("/") else [TEXTS / s]):
            if path.is_file() and path.suffix in (".tsv", ".txt", ".json"):
                k = len(RX.findall(path.read_text(encoding="utf-8")))
                if k:
                    log.append([str(path.relative_to(TEXTS)), "", "não tratado", str(k), ""])

    tot = collections.Counter()
    for r in log:
        key = r[0].split("/")[0] if r[2] in ("texto-fonte", "reviewed", "bororo", "text", "FORM/LEMMA") else r[2]
        tot[key] += int(r[3] or 0)
    for k, v in sorted(tot.items(), key=lambda x: -x[1]):
        print(f"  {v:5d}  {k}")
    print("  trocas:", dict(names.most_common()))
    if not a.apply:
        print("Simulação: nada foi gravado (use --apply).")
        return
    p = ROOT / f"CorBo/validation/grafia_variantes_{date.today():%Y%m%d}.tsv"
    old = []
    if p.exists():   # segunda passada no mesmo dia: acrescenta ao registro
        with p.open(encoding="utf-8") as fh:
            old = [r for r in csv.reader(fh, delimiter="\t")][1:]
            old = [r for r in old if not r[2].startswith("não tratado")]
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["arquivo", "id", "onde", "ocorrencias", "texto_novo"])
        w.writerows(old + [r for r in log if r[3] != "0"])
    print("registro:", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
