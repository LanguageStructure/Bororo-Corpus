#!/usr/bin/env python3
"""Grafias corrigidas nos textos (decisão de FFG, 15/12/2026).

  nou → nowu · eimijera → eimejera · eimijerage → eimejerage · pemegareu → pemegarewu · kurireu → kurirewu
  akoino → ako oino

A primeira letra mantém a caixa (Nou → Nowu). As grafias antigas ficam registradas no tokenizador como variantes
gráficas (CorBo/validation/tokenizer_variantes_graficas.tsv), para textos novos que ainda as usem.

Onde a correção é feita (como em scripts/apply_grafia_oino.py):
  * Pao Kurirewu Bataru Kurirewu: no texto-fonte com ortografia adaptada por FFG
    (CorBo_vNext/texts/pao-kurirewu-bataru/source/NT_SIL.txt); os TSV são gerados de novo com
    `python3 scripts/import_pao_kurirewu_bataru.py --apply`.
  * Coleções em TSV com coluna `reviewed` e coluna de texto-fonte (`source` ou `documentary_content`): o texto corrigido
    vai para `reviewed` (o da fonte fica como está), com nota em `editorial_note`.
Não são tocados, e ficam listados no registro:
  * *Pemegareu* e *Kurireu* com maiúscula logo depois de outra palavra com maiúscula (nomes e títulos: *Aroia
    Kurireu*, *Aroe Pemegareu*, *Pao Kurireu*), que pedem decisão à parte;
  * *Enciclopédia Bororo II* (regra editorial de 01/12/2026 para nomes próprios), coqueiro_parallel.tsv e os JSON de
    textos bíblicos (alterações locais de FFG, como na correção de *oino*), testemunhos e colações da *História
    Mítica*, etnobotânica.
O CoNLL-U não tem nenhuma dessas grafias em FORM nem em `# text`.

  python3 scripts/apply_grafia_variantes.py            # simulação
  python3 scripts/apply_grafia_variantes.py --apply    # grava
Registro: CorBo/validation/grafia_variantes_<data>.tsv
"""
import argparse
import collections
import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXTS = ROOT / "CorBo_vNext/texts"
NOTE = ("Grafia: nou → nowu, eimijera(ge) → eimejera(ge), pemegareu → pemegarewu, kurireu → kurirewu, "
        "akoino → ako oino (FFG, 15/12/2026).")
MAP = {"nou": "nowu", "eimijerage": "eimejerage", "eimijera": "eimejera", "pemegareu": "pemegarewu",
       "kurireu": "kurirewu", "akoino": "ako oino"}
RX = re.compile(r"(?<![^\W\d_])(" + "|".join(MAP) + r")(?![^\W\d_])", re.IGNORECASE)
TITLED = {"pemegareu", "kurireu"}   # aparecem em nomes e títulos (Aroe Pemegareu, Pao Kurireu, Aroia Kurireu)
NAME_BEFORE = re.compile(r"(?<![^\W\d_])[A-ZÀ-Ý][^\W\d_]*\s+$")
SKIP = ["enciclopedia-bororo-ii/", "coqueiro/coqueiro_parallel.tsv", "biblicos/", "historia-mitica/",
        "etnobotanica/", "pao-kurirewu-bataru/"]


def fix(s, names):
    """Corrige s; conta em names as formas deixadas por estarem depois de outra palavra com maiúscula."""
    n = 0

    def rep(m):
        nonlocal n
        w = m.group(1)
        if w.lower() in TITLED and w[0].isupper() and NAME_BEFORE.search(m.string[:m.start()]):
            names[m.string[max(0, m.start() - 20):m.end()].split()[-2] + " " + w] += 1
            return w
        new = MAP[w.lower()]
        n += 1
        return new[0].upper() + new[1:] if w[0].isupper() else new
    return RX.sub(rep, s), n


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
            new, n = fix(cur, names)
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

    # 3. ocorrências não tratadas
    for s in SKIP[:-1]:
        for path in sorted((TEXTS / s).rglob("*") if s.endswith("/") else [TEXTS / s]):
            if path.is_file() and path.suffix in (".tsv", ".txt", ".json"):
                k = len(RX.findall(path.read_text(encoding="utf-8")))
                if k:
                    log.append([str(path.relative_to(TEXTS)), "", "não tratado", str(k), ""])
    for name, k in names.most_common():
        log.append(["(nomes e títulos)", "", "não tratado: maiúscula depois de maiúscula", str(k), name])

    tot = collections.Counter()
    for r in log:
        key = r[0].split("/")[0] if r[2] in ("texto-fonte", "reviewed") else r[2]
        tot[key] += int(r[3] or 0)
    for k, v in sorted(tot.items(), key=lambda x: -x[1]):
        print(f"  {v:5d}  {k}")
    print("  nomes e títulos deixados:", dict(names.most_common(12)))
    if not a.apply:
        print("Simulação: nada foi gravado (use --apply).")
        return
    p = ROOT / f"CorBo/validation/grafia_variantes_{date.today():%Y%m%d}.tsv"
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["arquivo", "id", "onde", "ocorrencias", "texto_novo"])
        w.writerows(log)
    print("registro:", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
