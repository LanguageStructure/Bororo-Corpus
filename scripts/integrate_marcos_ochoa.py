#!/usr/bin/env python3
"""Integra ao CorBo.conllu o Evangelho de Marcos do *Bakaru Maiwu* anotado (MarcosEv_anotado.conllu).

Decisão de FFG (28/11/2026): o arquivo teve revisão geral e entra como **silver** até a revisão fina,
sentença a sentença. Todas as sentenças levam `# auto_annotation`, que o split_gold_silver.py usa para
mantê-las fora do gold.

Passos (sobre uma cópia só com o Marcos; nada do CoNLL-U existente é alterado):
  1. Metadados: `# source`, `# auto_annotation` uniforme, linhas vazias de `# text_por`/`# text_eng` retiradas.
  2. Regras já decididas, com os scripts do repositório (registros em CorBo/validation/marcos_ochoa_*):
       fix_conllu_safe.py (correções sem ambiguidade: Mood=ind → Mood=Ind etc.);
       apply_annotation_decisions.py (21/11: Voice=CauInc, XPOS cconj);
       apply_orthography_decisions.py (22/11: Boe/boe pela forma, reticências);
       apply_causative_subjects.py (23/11: um só nsubj; causado iobj:agent/obl:agent; Morph <pessoa>-do, 25/11);
       apply_bito_lemma.py (23/11: paradigma de bito).
  3. Morph=: o token sem Morph recebe a análise que o CoNLL-U existente dá, de forma única e manual, ao
     mesmo (forma, lema, UPOS) — ex.: posposição *ji* → Morph=0-ji, *egore* → Morph=e=ako=re.
  4. As sentenças são acrescentadas ao fim do CorBo.conllu.

Uso:
  python3 scripts/integrate_marcos_ochoa.py            # simulação: relata o que mudaria
  python3 scripts/integrate_marcos_ochoa.py --apply    # grava no CorBo.conllu e os registros
Depois: validate_conllu.py (--summary e linha de base), split_gold_silver.py, build_annotation_inventory.py.
"""
import argparse
import collections
import contextlib
import csv
import importlib.util
import io
import re
import shutil
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
SRC = ROOT / "CorBo_vNext/annotations/marcos-ochoa/MarcosEv_anotado.conllu"
VAL = ROOT / "CorBo/validation"
STAMP = "20261128"
SOURCE = "Bakaru Maiwu (Ochoa Camargo 1992), Evangelho de Marcos"
STATUS = "revisão geral de FFG (nov. 2026); pendente de revisão fina"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(name, argv, **overrides):
    """Roda main() de um script do repositório com caminhos trocados; devolve a saída."""
    mod = load(name)
    for k, v in overrides.items():
        setattr(mod, k, v)
    old = sys.argv
    sys.argv = [name] + argv
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            mod.main()
    finally:
        sys.argv = old
    return buf.getvalue()


def blocks(text):
    return [b for b in re.split(r"\n\s*\n", text.strip("\n")) if b.strip()]


def prepare(text, log):
    out = []
    for b in blocks(text):
        lines = b.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), "")
        new = []
        for l in lines:
            if re.match(r"#\s*(text_por|text_eng)\s*=\s*$", l):
                log.append({"sent_id": sid, "passo": "metadados", "antes": l, "depois": "", "regra": "comentário vazio retirado"})
                continue
            if re.match(r"#\s*auto_annotation\s*=", l) or re.match(r"#\s*source\s*=", l):
                continue
            new.append(l)
        i = max(j for j, l in enumerate(new) if l.startswith("#")) + 1
        new[i:i] = [f"# source = {SOURCE}", f"# auto_annotation = {STATUS}"]
        out.append("\n".join(new))
    return "\n\n".join(out) + "\n\n"


def morph_table(path):
    """(forma, lema, UPOS) -> análise Morph única e manual no CoNLL-U existente."""
    seen = collections.defaultdict(collections.Counter)
    for line in path.open(encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) != 10 or not c[0].isdigit():
            continue
        m = re.search(r"(?:^|\|)Morph=([^|]+)", c[9])
        if not m or re.search(r"(?:^|\|)Auto[^=|]*=[^|]*morph", c[9], re.I):
            continue
        seen[(c[1].casefold(), c[2].casefold(), c[3])][m.group(1)] += 1
    return {k: v.most_common(1)[0][0] for k, v in seen.items() if len(v) == 1}


def add_morph(path, table, log):
    lines = path.read_text(encoding="utf-8").split("\n")
    sid = ""
    for i, line in enumerate(lines):
        if line.startswith("# sent_id"):
            sid = line.split("=", 1)[1].strip()
        c = line.split("\t")
        if len(c) != 10 or not c[0].isdigit() or "Morph=" in c[9]:
            continue
        val = table.get((c[1].casefold(), c[2].casefold(), c[3]))
        if not val:
            continue
        before = c[9]
        c[9] = f"Morph={val}" if c[9] in ("_", "") else c[9] + f"|Morph={val}"
        lines[i] = "\t".join(c)
        log.append({"sent_id": sid, "passo": "morph", "antes": f"{c[1]} {before}", "depois": c[9],
                    "regra": "Morph do mesmo (forma, lema, UPOS) no CoNLL-U existente"})
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--src", type=Path, default=SRC)
    a = ap.parse_args()

    main_text = CONLLU.read_text(encoding="utf-8")
    main_ids = set(re.findall(r"^# sent_id = (.+)$", main_text, re.M))
    log = []
    marcos = prepare(a.src.read_text(encoding="utf-8"), log)
    ids = re.findall(r"^# sent_id = (.+)$", marcos, re.M)
    clash = sorted(set(ids) & main_ids)
    if clash or len(ids) != len(set(ids)):
        raise SystemExit(f"sent_id repetidos: {clash[:10]}")

    tmpdir = Path(tempfile.mkdtemp(prefix="marcos_"))
    work = tmpdir / "marcos.conllu"
    work.write_text(marcos, encoding="utf-8")
    logs = tmpdir / "logs"
    logs.mkdir()
    flag = ["--apply"]          # as regras sempre gravam na cópia temporária
    reports = {}
    reports["fix_conllu_safe"] = run("fix_conllu_safe", [str(work), "--log", str(logs / f"marcos_ochoa_safe_fixes_{STAMP}.tsv")] + flag)
    reports["apply_annotation_decisions"] = run("apply_annotation_decisions", [], CONLLU=work,
                                                LOG=logs / f"marcos_ochoa_decisions_20261121_{STAMP}.tsv")
    (tmpdir / "CorBo/validation").mkdir(parents=True)   # o script de ortografia grava o registro em <ROOT>/CorBo/validation/
    reports["apply_orthography_decisions"] = run("apply_orthography_decisions", flag, CONLLU=work, ROOT=tmpdir)
    reports["apply_causative_subjects"] = run("apply_causative_subjects", ["--conllu", str(work)] + flag,
                                              LOG=logs / f"marcos_ochoa_causative_subjects_{STAMP}.tsv",
                                              REVIEW=logs / f"marcos_ochoa_causative_subjects_review_{STAMP}.tsv")
    reports["apply_bito_lemma"] = run("apply_bito_lemma", ["--conllu", str(work)] + flag,
                                      LOG=logs / f"marcos_ochoa_bito_lemma_{STAMP}.tsv",
                                      REVIEW=logs / f"marcos_ochoa_bito_lemma_review_{STAMP}.tsv")
    add_morph(work, morph_table(CONLLU), log)

    # registro dos metadados e do Morph
    with (logs / f"marcos_ochoa_integracao_{STAMP}.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["sent_id", "passo", "antes", "depois", "regra"], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(log)
    # o script de ortografia grava em <ROOT>/CorBo/validation/; traz o registro para logs/
    for p in (tmpdir / "CorBo/validation").glob("*.tsv"):
        shutil.move(str(p), logs / f"marcos_ochoa_{p.stem}_{STAMP}.tsv".replace(f"_{STAMP}_{STAMP}", f"_{STAMP}"))

    result = work.read_text(encoding="utf-8")
    nsent = len(blocks(result))
    ntok = sum(1 for l in result.split("\n") if l[:1].isdigit())
    print(f"Marcos: {nsent} sentenças, {ntok} tokens; sent_id novos: {len(ids)}")
    for name, out in reports.items():
        tail = [l for l in out.strip().split("\n") if l.strip()][-3:]
        print(f"--- {name}:", *tail, sep="\n  ")
    print("--- registros:")
    for p in sorted(logs.glob("*.tsv")):
        n = sum(1 for _ in p.open(encoding="utf-8")) - 1
        print(f"  {p.name}: {n} linhas")
    print(f"--- Morph acrescentado: {sum(1 for r in log if r['passo'] == 'morph')} tokens")
    if not a.apply:
        print("Simulação: o CorBo.conllu não foi alterado (use --apply).")
        shutil.rmtree(tmpdir)
        return
    sep = "" if main_text.endswith("\n\n") else ("\n" if main_text.endswith("\n") else "\n\n")
    CONLLU.write_text(main_text + sep + result.strip("\n") + "\n\n", encoding="utf-8")
    for p in logs.glob("*.tsv"):
        shutil.copy(p, VAL / p.name)
    shutil.rmtree(tmpdir)
    print(f"Gravado: {len(ids)} sentenças acrescentadas ao {CONLLU.relative_to(ROOT)}; registros em {VAL.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
