#!/usr/bin/env python3
"""Completa a integração do corpus devolvido por FFG em 31/12/2026 (editado sobre a cópia b748ac4f, de 20/12), depois de
`merge_ffg_revision.py CorBo/validation/revisao_ffg/corpus_20261231_base.conllu …_ffg.conllu --tag corpus_20261231 --apply`.

  1. Cinco frases que o main mudou depois de b748ac4f: mescla em três vias campo a campo (apply_ffg_ajustes_20261230.mescla;
     conflito no mesmo campo para o script).
  2. Deslizes de digitação e campos vazios: ver AJUSTE.
  3. AdugoBiri-2.10#10 tinha dois `# text`; FFG apagou o que corresponde aos tokens e ficou o de AdugoBiri-2.10-10.
     Volta o que corresponde aos tokens, no lugar do outro.

  python3 scripts/apply_ffg_ajustes_20261231.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

from apply_ffg_ajustes_20261230 import ler, mescla, sid

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
LOTE = ROOT / "CorBo/validation/revisao_ffg/corpus_20261231"
OUT = ROOT / "CorBo/validation/ffg_ajustes_20261231.tsv"
A = "AdugoBiri-2.10"
MESCLA = {A + x for x in ("-7", "-13", "-15", "-20", "-25")}
AJUSTE = {   # (frase, token, coluna): (antes, depois)
    (A + "-10", "7", 4): ("adv", "sconj"),              # dukeje SCONJ mark
    (A + "-37", "1", 6): ("_", "3"),                    # Ure nsubj sem HEAD: a raiz é o único predicado
    (A + "-37", "2", 5): ("Deixis=Prox", "Deixis=Prox|PronType=Dem"),   # awu PRON, como no resto do corpus
}
LINHA = {   # (frase, linha antes): linha depois
    (A + "-37", "# text_por =  Este é muito comprido."): "# text_por = Este é muito comprido.",
    (A + "#10", "# text = Ca , ure batarudodu akedudo, dukeje icare otowure tugeragu nowu adugo biri ji : no , no , huuu , hu , huuu !"):
        "# text = Ca , ure batarudodu akedudo , dukeje icare otowure tugeragu nowu adugo biri ji : nono huuu , huuu , huuu !",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    base, ffg = ler(Path(f"{LOTE}_base.conllu")), ler(Path(f"{LOTE}_ffg.conllu"))
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log, usados = [], set()
    for n, p in enumerate(parts):
        s = sid(p)
        if s in MESCLA:
            velho = p.strip("\n")
            novo = mescla(s, base[s], ffg[s], velho)
            v, w = velho.split("\n"), novo.split("\n")
            log += [[s, "FFG + main", l, ""] for l in v if l not in w] + [[s, "FFG + main", "", l] for l in w if l not in v]
            p = p.replace(velho, novo)
            usados.add(s)
        if s in {k[0] for k in AJUSTE} | {k[0] for k in LINHA}:
            linhas = p.split("\n")
            for i, l in enumerate(linhas):
                if (s, l) in LINHA:
                    linhas[i] = LINHA[s, l]
                    log.append([s, "comentário", l, linhas[i]])
                    usados.add((s, l))
                if not l[:1].isdigit():
                    continue
                t = l.split("\t")
                for c in range(1, 8):
                    if (s, t[0], c) in AJUSTE:
                        velho, novo = AJUSTE[s, t[0], c]
                        if t[c] != velho:
                            raise SystemExit(f"{s} {t[0]}: esperado {velho}, achado {t[c]}")
                        log.append([s, "ajuste", f"{t[0]} {t[1]}: {velho}", novo])
                        usados.add((s, t[0], c))
                        t[c] = novo
                linhas[i] = "\t".join(t)
            p = "\n".join(linhas)
        parts[n] = p
    if falta := (MESCLA | set(AJUSTE) | set(LINHA)) - usados:
        raise SystemExit(f"não aplicados: {falta}")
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
