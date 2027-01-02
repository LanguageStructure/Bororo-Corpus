#!/usr/bin/env python3
"""Lemas de boe_ero_02_43 (FFG, 02/01/2027) e as quatro frases novas do arquivo que ele enviou às 16:32, feito sobre 96e9f19f.

  1. CorBo/validation/revisao_ffg/lemas_20270102_ffg.conllu: boe_ero_02_04-3, 02_05, 02_37 e 02_43, como ele as enviou, com os comentários de
     origem e o espaçamento do `# text` do corpus; em 02_04-3, o primeiro *aredurogu* tem lema `are`, como o segundo e como no guia.
  2. *tubegagodu* é *tu-* + *pega* + *-godu*: lema `pega` em todas as formas de *pegagodu* (antes `pegagodu`, `ipega`, `begagodu`...).
  3. *tuwigodu* é *tu-* + *bi* + *-godu*: lema `bi` também em *iwigodure*.

  4. *taguru* é *t-* + *aguru*: lema `aguru`, `Person=3|Reflex=Yes` (o arquivo trazia `kuru` e `Person=2`; decisão dele, 16:36).

  python3 scripts/apply_lemas_pega_bi_20270102.py [--apply]
"""
import argparse, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
LOTE = ROOT / "CorBo/validation/revisao_ffg/lemas_20270102_ffg.conllu"
OUT = ROOT / "CorBo/validation/lemas_pega_bi_20270102.tsv"
REGRA = [(re.compile(r"^(i|a|e|ce|pa|ta|tu)?[pb]egagodu"), "pega"), (re.compile(r"^(tu|i)wigodu"), "bi")]


def sid(b):
    m = re.search(r"^# sent_id = (.+)$", b, re.M)
    return m and m[1].strip()


def frase(velha, nova):
    """Tokens de FFG; comentários do corpus, com a tradução dele e sem as linhas auto_* que ele tirou."""
    com = [l for l in velha.split("\n") if l.startswith("#")]
    tr = next(l for l in nova.split("\n") if l.startswith("# text_por")).rstrip()
    com = [tr if l.startswith("# text_por") else l for l in com if not l.startswith("# auto_") or "# auto_annotation" in nova]
    return "\n".join(com + [l for l in nova.split("\n") if l[:1].isdigit()])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    novas = {sid(b): b.strip("\n") for b in LOTE.read_text(encoding="utf-8").split("\n\n") if sid(b)}
    parts, log, usadas = CONLLU.read_text(encoding="utf-8").split("\n\n"), [], set()
    for n, p in enumerate(parts):
        s, corpo = sid(p), p.strip("\n")
        if not s:
            continue
        novo = corpo
        if s in novas:
            novo = frase(corpo, novas[s])
            if s == "boe_ero_02_04-3":
                novo = novo.replace("aredurogu\taredu\t", "aredurogu\tare\t")
            if s == "boe_ero_02_43":
                novo = novo.replace("taguru\tkuru\tNOUN\tn\tPerson=2\t", "taguru\taguru\tNOUN\tn\tPerson=3|Reflex=Yes\t")
                assert "\taguru\t" in novo
            usadas.add(s)
        linhas = novo.split("\n")
        for i, l in enumerate(linhas):
            if not l[:1].isdigit():
                continue
            t = l.split("\t")
            for rx, lema in REGRA:
                if rx.match(t[1].casefold()) and t[2] != lema:
                    t[2] = lema
                    t[9] = "|".join(x for x in re.sub(r"(Auto=)(lemma\+?)|\+lemma(?=[+|]|$)", r"\1", t[9]).split("|") if x and x != "Auto=") or "_"
            linhas[i] = "\t".join(t)
        v, w = corpo.split("\n"), linhas
        if v != w:
            log += [[s, "antes", l] for l in v if l not in w] + [[s, "depois", l] for l in w if l not in v]
            parts[n] = p.replace(corpo, "\n".join(w))
    if usadas != set(novas):
        raise SystemExit(f"frases não achadas: {set(novas) - usadas}")
    for x in log:
        print(" | ".join(x))
    if a.apply:
        CONLLU.write_text("\n\n".join(parts), encoding="utf-8")
        with OUT.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["sent_id", "estado", "linha"])
            w.writerows([s, e, l.replace("\t", " ¦ ")] for s, e, l in log)
        print("gravado:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
