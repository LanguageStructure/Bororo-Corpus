#!/usr/bin/env python3
"""Completa a integração do corpus devolvido por FFG em 30/12/2026 (editado sobre a cópia b748ac4f, de 20/12), depois de
`merge_ffg_revision.py CorBo/validation/revisao_ffg/corpus_20261230_base.conllu …_ffg.conllu --tag corpus_20261230 --apply`.

  1. Quatro frases que o main mudou depois de b748ac4f: mescla em três vias campo a campo (a mudança de FFG e a do main
     ficam; se as duas mexeram no mesmo campo com valores diferentes, o script para).
  2. AdugoBiri-2.10#47, apagada por FFG: repetia AdugoBiri-2.10-47.
  3. Deslizes de digitação, colunas vazias e duas decisões de FFG (3-2, 3-3): ver AJUSTE.
  4. Marcas Auto= que restavam em cinco frases: tokens revistos por FFG (confirmado em 30/12/2026): ver REVISTOS.

  python3 scripts/apply_ffg_ajustes_20261230.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
LOTE = ROOT / "CorBo/validation/revisao_ffg/corpus_20261230"
OUT = ROOT / "CorBo/validation/ffg_ajustes_20261230.tsv"
MESCLA = ["ritual-onca-1-02", "AdugoBiri-2.3", "AdugoBiri-2.7-3", "AdugoBiri-2.10-43"]
APAGAR = "AdugoBiri-2.10#47"
AJUSTE = {   # (frase, token, coluna): (antes, depois)
    ("Jussila-1#17", "2", 4): ("_", "v"),
    ("Jussila-1#18", "6", 4): ("v", "vt"),              # towuje é vt no resto do corpus
    ("Jussila-1#19", "4", 5): ("Mood=Ind|Number=Sing|Person=3|Status=Irr", "Mood=Ind|Number=Sing|Person=1|Status=Irr"),  # i- 1SG, "eu irei"
    ("AdugoBiri-2.7-1", "3", 6): ("_", "0"), ("AdugoBiri-2.7-1", "3", 7): ("_", "root"),
    ("AdugoBiri-2.7-1", "5", 4): ("_", "intj"),
    ("3-2", "2", 6): ("_", "0"), ("3-2", "2", 7): ("nsubj", "root"),   # os outros tokens dependem dele
    ("3-2", "7", 7): ("parataxis", "nsubj"),   # FFG: como iere Kodoridurewu
    ("3-2", "8", 7): ("nsubj", "parataxis"),
    ("3-3", "7", 2): ("eegare", "Ecerae"),              # FFG
    ("ritual-onca-1-02", "31", 2): ("Kurirrewu", "kurirewu"),          # como no token 16
}

REVISTOS = {   # frase: tokens
    "ritual-onca-1-02": {"32"}, "AdugoBiri-2.3": {"6", "7", "8", "18"}, "AdugoBiri-2.10-41": {"12"},
    "AdugoBiri-2.10-43": {"1", "8"}, "4-2": {"2"},
}


def sid(b):
    m = re.search(r"^# sent_id = (.+)$", b, re.M)
    return m and m[1].strip()


def ler(p):
    return {sid(b): b.strip("\n") for b in p.read_text(encoding="utf-8").split("\n\n") if sid(b)}


def tres(b, f, h, onde):
    if f == b or f == h:
        return h
    if h == b:
        return f
    raise SystemExit(f"conflito em {onde}: base {b!r}, FFG {f!r}, main {h!r}")


def mescla(s, b, f, h):
    com = lambda x: [l for l in x.split("\n") if l.startswith("#")]
    tok = lambda x: [l.split("\t") for l in x.split("\n") if l[:1].isdigit()]
    cb, cf, ch = com(b), com(f), com(h)
    chave = lambda l: l.split("=", 1)[0]
    B, F, H = ({chave(l): l for l in c} for c in (cb, cf, ch))
    linhas = [r for k in H if (r := tres(B.get(k), F.get(k), H[k], f"{s} {k}")) is not None]
    tb, tf, th = tok(b), tok(f), tok(h)
    if not len(tb) == len(tf) == len(th):
        raise SystemExit(f"{s}: número de tokens diferente")
    for x, y, z in zip(tb, tf, th):
        linhas.append("\t".join(tres(p, q, r, f"{s} {x[0]}") for p, q, r in zip(x, y, z)))
    return "\n".join(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    base, ffg = ler(Path(f"{LOTE}_base.conllu")), ler(Path(f"{LOTE}_ffg.conllu"))
    parts = CONLLU.read_text(encoding="utf-8").split("\n\n")
    log, usados, saida, feitas = [], set(), [], set()
    alvo = {k[0] for k in AJUSTE} | set(REVISTOS)
    marcas = set()
    for p in parts:
        s = sid(p)
        if s == APAGAR:
            log += [[s, "apagada por FFG", l, ""] for l in p.strip("\n").split("\n")]
            feitas.add(s)
            continue
        if s in MESCLA:
            novo = mescla(s, base[s], ffg[s], p.strip("\n"))
            velhas, novas = p.strip("\n").split("\n"), novo.split("\n")
            log += [[s, "FFG + main", l, ""] for l in velhas if l not in novas] + [[s, "FFG + main", "", l] for l in novas if l not in velhas]
            p = p.replace(p.strip("\n"), novo)
            feitas.add(s)
        if s in alvo:
            linhas = p.split("\n")
            for i, l in enumerate(linhas):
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
                if t[0] in REVISTOS.get(s, ()):
                    misc = "|".join(x for x in t[9].split("|") if not x.startswith("Auto")) or "_"
                    if misc == t[9]:
                        raise SystemExit(f"{s} {t[0]}: sem marca Auto=")
                    log.append([s, "revisto por FFG", f"{t[0]} {t[1]}: {t[9]}", misc])
                    marcas.add((s, t[0]))
                    t[9] = misc
                linhas[i] = "\t".join(t)
            p = "\n".join(linhas)
        saida.append(p)
    if marcas != {(s, n) for s, ns in REVISTOS.items() for n in ns} or usados != set(AJUSTE) or feitas != set(MESCLA) | {APAGAR}:
        raise SystemExit(f"não aplicados: {set(AJUSTE) - usados} {(set(MESCLA) | {APAGAR}) - feitas}")
    for x in log:
        print(*x, sep=" | ")
    if a.apply:
        CONLLU.write_text("\n\n".join(saida), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "regra", "antes", "depois"])
            w.writerows(log)
        print("gravado:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
