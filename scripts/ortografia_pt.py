"""Ortografia do português da Enciclopédia Bororo (1969) atualizada às reformas de 1971 e 1990
(pedido de FFG, 01/12/2026). Usado por build_enciclopedia_ii.py nos títulos, traduções, notas, glosas e
textos editoriais; a transcrição guarda a grafia impressa.

- 1971: sai o circunflexo diferencial (êle > ele, sôbre > sobre, fêz > fez, estrêla > estrela) e o acento
  grave da sílaba subtônica (sòmente > somente, ràpidamente > rapidamente); derivados em -mente e -zinho
  perdem o acento da base (errôneamente > erroneamente). Ficam pôde e pôr.
- 1990: sai o trema (tranqüilo > tranquilo; fica em nomes estrangeiros: Müller); idéia > ideia, jibóia >
  jiboia; vôo > voo; vêem > veem; pára > para, pêlo > pelo.
- Ficam os acentos que a regra atual exige: proparoxítonas (gêmeos, estômago), paroxítonas terminadas em
  ditongo crescente (gênio, Antônio, cerimônia), em l, n, r, x, i(s), us, um, ão; oxítonas em e(s), o(s),
  em (você, avô, três); têm, vêm; crase (à, às, àquele).
"""
import re, unicodedata

V = "aeiouáéíóúâêôãõàèìòùü"
KEEP = {"pôde", "pôr", "têm", "vêm", "müller"}   # pôde/pôr/têm/vêm: diferenciais mantidos; trema fica em nomes estrangeiros                       # acentos diferenciais que continuam
CRASE = re.compile(r"^(à|às|àquele|àquela|àqueles|àquelas|àquilo)$")
DIFF = {"pára": "para", "páras": "paras", "péla": "pela", "pélas": "pelas", "pólo": "polo", "pólos": "polos",
        "pêra": "pera", "pêlo": "pelo", "pêlos": "pelos"}
GRAVE_FIX = {"somàticas": "somáticas", "somàtico": "somático", "somàticos": "somáticos", "somàtica": "somática"}
KEEP_END = re.compile(r"(l|n|r|x|ps|ã|ãs|ão|ãos|i|is|us|um|uns|on|ons|ei|eis)$")


def _case(src, dst):
    if src.isupper() and len(src) > 1:
        return dst.upper()
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst


def _nuclei(s):
    return re.findall(f"[{V}]+", s)


def word(w):
    lw = w.lower()
    if lw in KEEP or CRASE.match(lw):
        return w
    if lw in DIFF:
        return _case(w, DIFF[lw])
    out = lw
    if lw.startswith("àqu") and lw != "àqu":                     # àquêle > àquele: a crase fica
        return w[0] + word(w[1:]) if len(w) > 1 else w
    if lw in GRAVE_FIX:
        return _case(w, GRAVE_FIX[lw])
    # acento grave de sílaba subtônica (1971): sòmente > somente, tàbuazinhas > tabuazinhas
    out = out.translate(str.maketrans("àèìòù", "aeiou"))
    # derivados em -mente e -zinho perdem o acento da base (1971): errôneamente > erroneamente, rêdezinhas > redezinhas
    if re.search(r"(mente|zinh[oa]s?|zit[oa]s?|zeir[oa]s?)$", out):
        out = out.translate(str.maketrans("áéíóúâêô", "aeiouaeo"))
    out = out.replace("ü", "u")                                     # tranqüilo > tranquilo
    out = re.sub(r"êem$", "eem", out)                                # lêem > leem
    out = re.sub(r"ôo(s?)$", r"oo\1", out)                           # vôo > voo
    out = re.sub(r"([éó])i([aeo]s?|am)$", lambda m: {"é": "e", "ó": "o"}[m.group(1)] + "i" + m.group(2), out)  # idéia > ideia
    m = re.search(r"[êô]", out)
    if m:
        rest = out[m.end():]
        n = _nuclei(rest)
        drop = False
        if not n:                                    # oxítona ou monossílabo: fêz, côr (mas você, avô, três ficam)
            drop = not re.fullmatch(r"(s|m|ns)?", rest)
        elif len(n) == 1:                            # paroxítona
            last = n[0]
            if len(last) >= 2 and re.fullmatch(r"[iu][aeo]|[ei][ao]|ua|uo|ue|eo|ea|oa", last[:2]) and rest.endswith((last, last + "s")):
                drop = False                         # termina em ditongo crescente: gênio, Antônio, tênue
            else:
                drop = not KEEP_END.search(rest)
        if drop:
            out = out[:m.start()] + {"ê": "e", "ô": "o"}[m.group(0)] + out[m.end():]
    return w if out == lw else _case(w, out)


WORD = re.compile(r"[A-Za-zÀ-ÿ]+")


def texto(t):
    return WORD.sub(lambda m: word(m.group(0)), t or "")
