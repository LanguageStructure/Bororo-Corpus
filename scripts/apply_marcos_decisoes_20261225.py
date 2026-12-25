#!/usr/bin/env python3
"""Decisões de FFG de 25/12/2026, depois de merge_marcos_ffg_20261225.py.

  1. Lema *kiari* (VERB) no lugar de *kiarigo*, *kiarigodu* e *ikkiari* (o Bororo não tem kk), no corpus todo.
  2. Mc 14.38-2 e 14.38-3: *Akurodumodukare* e *Tagurodudo* VERB; *tabaru* NOUN.
  3. O Bororo não usa travessão: saem os que restavam em Mc 2.10, 8.5 e 8.19 (`# text` e tokens).
  4. Gold: sai `# auto_annotation` (e `# auto_tokens`) das frases de Marcos que FFG devolveu sem essa linha,
     salvo 14.35 e 14.37, de árvore ainda incompleta.
Regras sem `Auto=`. O registro traz a camada da frase antes da mudança.

  python3 scripts/apply_marcos_decisoes_20261225.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
GOLD = ROOT / "CorBo/Corpus_Files/splits/CorBo.gold.conllu"
OUT = ROOT / "CorBo/validation/marcos_20261225_decisoes.tsv"
P = "NT-OCH-Mc-"
UPOS = {(P + "14.38-2", "Akurodumodukare"): ("VERB", "v"), (P + "14.38-3", "Tagurodudo"): ("VERB", "v"),
        (P + "14.38-3", "tabaru"): ("NOUN", "n")}
DASH = {P + "2.10", P + "8.5", P + "8.19"}
# devolvidas sem auto_annotation (as de 28/11 e as novas), menos 14.35 e 14.37
PROMOVER = {P + s for s in """6.45-tit 14.31 14.31-2 14.32-tit 14.32 14.32-2 14.33 14.34 14.36 14.38-2 14.38-3
15.32 15.32.2 15.33-tit 15.33 15.34 15.35 15.47 16.1 16.12 16.13 16.18 16.18-2 16.19-tit""".split()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gold = set(re.findall(r"^# sent_id = (.+)$", GOLD.read_text(encoding="utf-8"), re.M))
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log, promoted, seen = [], set(), set()
    for n, p in enumerate(parts):
        m = re.search(r"^# sent_id = (.+)$", p, re.M)
        if not m:
            continue
        s = m[1].strip()
        rec = lambda rule, x, y: log.append([s, "gold" if s in gold else "silver/revisão", rule, x, y])
        lines = p.split("\n")
        com = [l for l in lines if not l[:1].isdigit()]
        ts = [l.split("\t") for l in lines if l[:1].isdigit()]
        before = p
        for t in ts:
            if t[3] == "VERB" and t[2] in ("kiarigo", "kiarigodu", "ikkiari"):
                rec("lema kiari", f"{t[1]} {t[2]}", f"{t[1]} kiari")
                t[2] = "kiari"
            if (s, t[1]) in UPOS:
                seen.add((s, t[1]))
                rec("UPOS", f"{t[1]} {t[3]} {t[4]}", "{} {} {}".format(t[1], *UPOS[s, t[1]]))
                t[3], t[4] = UPOS[s, t[1]]
        if s in DASH:
            seen.add(s)
            out = {t[0] for t in ts if t[1] == "-"}
            if any(t[6] in out for t in ts):
                raise SystemExit(f"{s}: travessão com dependentes")
            ts = [t for t in ts if t[0] not in out]
            new = {t[0]: str(i) for i, t in enumerate(ts, 1)} | {"0": "0"}
            for t in ts:
                t[0], t[6] = new[t[0]], new[t[6]]
            i = next(i for i, l in enumerate(com) if l.startswith("# text ="))
            old = com[i][len("# text ="):].strip()
            txt = re.sub(r" -(?= |$)", "", old)
            com[i] = f"# text = {txt}"
            if not any(l.startswith("# text_source") for l in com):
                com.insert(i + 1, f"# text_source = {old}")
            rec("travessão", old, txt)
        if s in PROMOVER:
            promoted.add(s)
            for l in com:
                if l.startswith("# auto_"):
                    rec("gold", l, "")
            com = [l for l in com if not l.startswith("# auto_")]
        # as linhas vazias iniciais ficam onde estavam
        k = next((i for i, l in enumerate(com) if l.startswith("#")), 0)
        tail = [l for l in com[k:] if not l.startswith("#")]
        head = com[:k] + [l for l in com[k:] if l.startswith("#")]
        q = "\n".join(head + ["\t".join(t) for t in ts] + tail)
        if any(r[0] == s for r in log[-60:]):
            parts[n] = q
        elif q != before:
            raise SystemExit(f"{s}: mudança inesperada")
    falta = (PROMOVER - promoted) | ((set(UPOS) | DASH) - seen)
    if falta:
        raise SystemExit(f"não encontradas: {falta}")
    for rule in ("lema kiari", "UPOS", "travessão"):
        print(rule, sum(r[2] == rule for r in log))
    print("promovidas", len(promoted))
    print("gold alteradas:", [r[0] for r in log if r[1] == "gold"])
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with open(OUT, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "camada_antes", "regra", "antes", "depois"])
            w.writerows(log)
        print("gravado")


if __name__ == "__main__":
    main()
