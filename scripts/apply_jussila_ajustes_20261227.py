#!/usr/bin/env python3
"""Ajustes mecânicos em boe_ero_03_04 e Jussila-1#6 a #12, revisadas por FFG (27/12/2026), depois de
`merge_ffg_revision.py CorBo/validation/revisao_ffg/jussila_20261227_base.conllu …_ffg.conllu --tag jussila_20261227 --apply`.

  1. boe_ero_03_04: FFG juntou -kaba ao verbo (16 → 11 tokens), mas os HEAD ficaram com os números antigos;
     HEAD_NOVO os leva aos novos, sem mudar a análise. Formas iguais ao `# text`.
  2. Deslizes de digitação e colunas vazias: ver AJUSTE.
  3. `# text_source` em Jussila-1#7, cujo texto mudou.

  python3 scripts/apply_jussila_ajustes_20261227.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
OUT = ROOT / "CorBo/validation/jussila_ajustes_20261227.tsv"
E, J = "boe_ero_03_04", "Jussila-1#"
# número do token na frase antiga → na nova
HEAD_NOVO = {"0": "0", "1": "1", "5": "4", "8": "6", "11": "8", "14": "10"}
AJUSTE = {   # (frase, token, coluna): (antes, depois)
    (E, "1", 1): ("Awadararodukana", "Awadararodukaba"),
    (E, "6", 1): ("akiwogu", "akiwogukaba"),            # os traços já são os de -kaba
    (J + "6", "6", 2): ("_", ","), (J + "6", "6", 4): ("_", "punct"),
    (J + "7", "3", 5): ("Number=Pur", "Number=Plur"),
    (J + "7", "4", 4): ("v", "n"),                      # NOUN
    (J + "8", "4", 2): ("bowu", "nowu"),
    (J + "9", "11", 4): ("_", "n"),
    (J + "10", "2", 5): ("Mood=Ind|Number=Sing|Person=3", "Mood=Ind|Number=Plur|Person=3"),  # e- 3PL, como no resto do corpus
    (J + "10", "3", 4): ("_", "n"),
    (J + "10", "9", 2): ("_", "."),
    (J + "11", "6", 2): ("_", "."),
    (J + "12", "7", 4): ("_", "posp"),
}
FONTE = {J + "7": "# text_source = Boekimorabodo u(radu)re barae corewuge towuje ."}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    alvo = {k[0] for k in AJUSTE}
    log, used = [], set()
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m or m[1].strip() not in alvo:
            continue
        s, lines = m[1].strip(), p.split("\n")
        for i, l in enumerate(lines):
            if not l[:1].isdigit():
                continue
            t = l.split("\t")
            if s == E and HEAD_NOVO[t[6]] != t[6]:
                log.append([s, "head", f"{t[0]} {t[1]}: {t[6]}", HEAD_NOVO[t[6]]])
                t[6] = HEAD_NOVO[t[6]]
            for c in range(1, 8):
                if (s, t[0], c) in AJUSTE:
                    old, new = AJUSTE[s, t[0], c]
                    if t[c] != old:
                        raise SystemExit(f"{s} {t[0]}: esperado {old}, achado {t[c]}")
                    log.append([s, "ajuste", f"{t[0]} {t[1]}: {old}", new])
                    used.add((s, t[0], c))
                    t[c] = new
            lines[i] = "\t".join(t)
        if s in FONTE and FONTE[s] not in lines:
            lines.insert(max(i for i, l in enumerate(lines) if l.startswith("#")) + 1, FONTE[s])
            log.append([s, "comentário", "", FONTE[s]])
        parts[n] = "\n".join(lines)
    if used != set(AJUSTE):
        raise SystemExit(f"não aplicados: {set(AJUSTE) - used}")
    for x in log:
        print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "regra", "antes", "depois"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
