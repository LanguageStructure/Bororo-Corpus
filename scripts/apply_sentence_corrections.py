#!/usr/bin/env python3
"""Substitui sentenças inteiras do CorBo.conllu por versões corrigidas por FFG.

Cada arquivo em CorBo_vNext/annotations/correcoes/*.conllu traz uma ou mais sentenças no formato CoNLL-U, com
`# sent_id`, `# text` e as linhas de token. Para cada uma:
  * as linhas de token do CorBo.conllu são trocadas pelas da correção (colunas 1–10 como na correção), mas o
    Morph= do token antigo é mantido quando a correção não traz Morph e o FORM é o mesmo;
  * se o `# text` muda, o anterior vai para `# text_source` (quando ainda não existe);
  * `# auto_tokens` (contagem da anotação automática) é retirado, porque deixa de valer;
  * os outros comentários (`# text_por`, `# source`, `# auto_annotation`…) ficam como estão.
Cada token alterado é registrado em CorBo/validation/sentence_corrections_<data>.tsv.

  python3 scripts/apply_sentence_corrections.py              # simulação
  python3 scripts/apply_sentence_corrections.py --apply      # grava
"""
import argparse
import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONLLU = ROOT / "CorBo/Corpus_Files/CorBo.conllu"
CORR = ROOT / "CorBo_vNext/annotations/correcoes"


def parse(text):
    out = {}
    for b in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in b.split("\n") if l.strip()]
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), None)
        if not sid:
            continue
        txt = next((l.split("=", 1)[1].strip() for l in lines if re.match(r"#\s*text\s*=", l)), None)
        toks = [l.split("\t") for l in lines if not l.startswith("#")]
        bad = [t for t in toks if len(t) != 10]
        if bad:
            raise SystemExit(f"{sid}: linha de token sem 10 colunas: {bad[0]}")
        out[sid] = (txt, toks)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    corr = {}
    for p in sorted(CORR.glob("*.conllu")):
        corr.update({k: v + (p.name,) for k, v in parse(p.read_text(encoding="utf-8")).items()})
    blocks = CONLLU.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
    log, done = [], set()
    for bi, b in enumerate(blocks):
        lines = b.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), None)
        if sid not in corr:
            continue
        new_text, new_toks, src = corr[sid]
        com = [l for l in lines if l.startswith("#")]
        old_toks = [l.split("\t") for l in lines if l and not l.startswith("#")]
        old_text = next((l.split("=", 1)[1].strip() for l in com if re.match(r"#\s*text\s*=", l)), "")
        out = []
        for l in com:
            if re.match(r"#\s*auto_tokens\s*=", l):
                continue
            if re.match(r"#\s*text\s*=", l) and new_text and new_text != old_text:
                out.append(f"# text = {new_text}")
                if not any(re.match(r"#\s*text_source\s*=", x) for x in com):
                    out.append(f"# text_source = {old_text}")
                log.append([sid, "", "# text", old_text, new_text, src])
                continue
            out.append(l)
        oldmap = {t[0]: t for t in old_toks}
        # Morph= do token antigo é mantido quando a correção não traz Morph e o FORM é o mesmo (mesmo ID ou,
        # se a numeração mudou, a mesma ocorrência da forma na sentença).
        occ = {}
        old_by_form = {}
        for t in old_toks:
            old_by_form.setdefault(t[1], []).append(t)
        for t in new_toks:
            k = occ[t[1]] = occ.get(t[1], -1) + 1
            if "Morph=" in t[9]:
                continue
            o = oldmap.get(t[0]) if oldmap.get(t[0], [None, None])[1] == t[1] else None
            o = o or (old_by_form.get(t[1], [])[k] if k < len(old_by_form.get(t[1], [])) else None)
            m = re.search(r"(?:^|\|)(Morph=[^|]+)", o[9]) if o else None
            if m:
                t[9] = m.group(1) if t[9] in ("_", "") else t[9] + "|" + m.group(1)
        for t in new_toks:
            o = oldmap.get(t[0])
            if o != t:
                log.append([sid, t[0], t[1], "\t".join(o) if o else "(novo)", "\t".join(t), src])
        for i in set(oldmap) - {t[0] for t in new_toks}:
            log.append([sid, i, oldmap[i][1], "\t".join(oldmap[i]), "(retirado)", src])
        blocks[bi] = "\n".join(out + ["\t".join(t) for t in new_toks])
        done.add(sid)
    missing = sorted(set(corr) - done)
    print(f"{len(done)} sentença(s) corrigida(s); {len(log)} alterações" + (f"; não encontradas: {missing}" if missing else ""))
    for r in log:
        print("  ", r[0], r[1], r[2], "|", r[3].replace("\t", " ")[:90], "→", r[4].replace("\t", " ")[:90])
    if a.apply and done:
        CONLLU.write_text("\n\n".join(blocks) + "\n\n", encoding="utf-8")
        p = ROOT / f"CorBo/validation/sentence_corrections_{date.today():%Y%m%d}.tsv"
        new = not p.exists()
        with p.open("a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            if new:
                w.writerow(["sent_id", "token", "form", "antes", "depois", "arquivo"])
            w.writerows(log)
        print("registro:", p)


if __name__ == "__main__":
    main()
