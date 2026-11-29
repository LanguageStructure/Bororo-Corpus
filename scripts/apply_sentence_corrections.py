#!/usr/bin/env python3
"""Substitui sentenças inteiras do CorBo.conllu por versões corrigidas por FFG.

Cada arquivo em CorBo_vNext/annotations/correcoes/*.conllu traz uma ou mais sentenças no formato CoNLL-U, com
`# sent_id`, `# text` e as linhas de token. Para cada uma:
  * as linhas de token do CorBo.conllu são trocadas pelas da correção (colunas 1–10 como na correção), mas o
    Morph= do token antigo é mantido quando a correção não traz Morph e FORM, lema e UPOS são os mesmos;
  * se o `# text` muda, o anterior vai para `# text_source` (quando ainda não existe);
  * `# auto_tokens` (contagem da anotação automática) é retirado, porque deixa de valer;
  * `# text_por`/`# text_eng` da correção, quando não vazios, substituem os existentes; os outros comentários
    (`# source`, `# auto_annotation`…) ficam como estão;
  * sentença nova (frase dividida em duas): o bloco traz `# after = <sent_id>` e entra logo depois dessa sentença,
    herdando `# source` e `# auto_annotation`.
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
        meta = {}
        for l in lines:
            m = re.match(r"#\s*(text_por|text_eng|after)\s*=\s*(.*)$", l)
            if m and m.group(2).strip():
                meta[m.group(1)] = m.group(2).strip()
        out[sid] = (txt, toks, meta)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    corr = {}
    for p in sorted(CORR.glob("*.conllu")):
        corr.update({k: v + (p.name,) for k, v in parse(p.read_text(encoding="utf-8")).items()})
    blocks = CONLLU.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
    original = {re.search(r"^# sent_id = (.+)$", b, re.M).group(1): b for b in blocks
                if re.search(r"^# sent_id = (.+)$", b, re.M)}
    log, done = [], set()
    for bi, b in enumerate(blocks):
        lines = b.split("\n")
        sid = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("# sent_id")), None)
        if sid not in corr:
            continue
        new_text, new_toks, meta, src = corr[sid]
        com = [l for l in lines if l.startswith("#")]
        old_toks = [l.split("\t") for l in lines if l and not l.startswith("#")]
        old_text = next((l.split("=", 1)[1].strip() for l in com if re.match(r"#\s*text\s*=", l)), "")
        out = []
        for l in com:
            if re.match(r"#\s*auto_tokens\s*=", l):
                continue
            mk = re.match(r"#\s*(text_por|text_eng)\s*=\s*(.*)$", l)
            if mk and mk.group(1) in meta:
                if mk.group(2).strip() != meta[mk.group(1)]:
                    log.append([sid, "", "# " + mk.group(1), mk.group(2).strip(), meta[mk.group(1)], src])
                out.append(f"# {mk.group(1)} = {meta[mk.group(1)]}")
                continue
            if re.match(r"#\s*text\s*=", l) and new_text and new_text != old_text:
                out.append(f"# text = {new_text}")
                if not any(re.match(r"#\s*text_source\s*=", x) for x in com):
                    out.append(f"# text_source = {old_text}")
                log.append([sid, "", "# text", old_text, new_text, src])
                continue
            out.append(l)
        for k in ("text_por", "text_eng"):
            if k in meta and not any(re.match(rf"#\s*{k}\s*=", l) for l in com):
                at = next((n for n, l in enumerate(out) if re.match(r"#\s*text\s*=", l)), len(out) - 1) + 1
                out.insert(at, f"# {k} = {meta[k]}")
                log.append([sid, "", "# " + k, "", meta[k], src])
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
            # só quando a leitura é a mesma (lema e UPOS), para homógrafos não herdarem a análise um do outro
            m = re.search(r"(?:^|\|)(Morph=[^|]+)", o[9]) if o and o[2] == t[2] and o[3] == t[3] else None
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
    # Sentenças novas (ex.: uma frase dividida em duas): entram logo depois da sentença indicada em "# after",
    # herdam dela "# source" e "# auto_annotation" e, como nas substituições, o Morph= dos tokens de mesma forma.
    for sid in [k for k in corr if k not in done and "after" in corr[k][2]]:
        new_text, new_toks, meta, src = corr[sid]
        anchor = meta["after"]
        pos = next((i for i, b in enumerate(blocks) if re.search(rf"^# sent_id = {re.escape(anchor)}$", b, re.M)), None)
        if pos is None:
            continue
        if any(re.search(rf"^# sent_id = {re.escape(sid)}$", b, re.M) for b in blocks):
            continue
        anc = blocks[pos].split("\n")
        # tokens da sentença-âncora como estava antes da substituição (é dela que saiu a frase nova)
        old = [t for t in (l.split("\t") for l in original.get(anchor, blocks[pos]).split("\n")
                           if l and not l.startswith("#")) if len(t) == 10]
        by_form = {}
        for t in old:
            by_form.setdefault(t[1], []).append(t)
        occ = {}
        for t in new_toks:
            k = occ[t[1]] = occ.get(t[1], -1) + 1
            cands = [o for o in by_form.get(t[1], []) if re.search(r"(?:^|\|)Morph=", o[9]) and o[2] == t[2] and o[3] == t[3]]
            if "Morph=" not in t[9] and cands:
                m = re.search(r"(?:^|\|)(Morph=[^|]+)", cands[min(k, len(cands) - 1)][9])
                t[9] = m.group(1) if t[9] in ("_", "") else t[9] + "|" + m.group(1)
        com = [f"# sent_id = {sid}", f"# text = {new_text}"]
        com += [f"# {k} = {meta[k]}" for k in ("text_por", "text_eng") if k in meta]
        com += [l for l in anc if re.match(r"#\s*(source|auto_annotation)\s*=", l)]
        blocks.insert(pos + 1, "\n".join(com + ["\t".join(t) for t in new_toks]))
        log.append([sid, "", "(nova sentença)", "", f"depois de {anchor}; {len(new_toks)} tokens", src])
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
