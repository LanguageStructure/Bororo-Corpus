#!/usr/bin/env python3
"""Desenha as ilustrações do site: docs/img/kuido.svg (arara em voo), kuidoe.svg (cena da página inicial) e marca.svg.

*Kuido* é a arara amarela, de costas azuis (Ara ararauna). Arte original do projeto, só com formas geradas aqui:
para mudar cor ou pose, altere este arquivo e rode de novo.  python3 scripts/build_arte_kuido.py
"""
import math, random
from pathlib import Path

IMG = Path(__file__).resolve().parents[1] / "docs/img"
AZUL = ["#0a3d78", "#0c5299", "#136bbb", "#2f8dd6", "#62b1e8"]
OURO = ["#c97a08", "#e2940f", "#f4ad1c", "#fbc63c", "#ffdf7d"]
NOITE, VERDE, FACE = "#0d1b33", "#3f8f57", "#fbf6ea"


def pt(x, y):
    return f"{x:.1f} {y:.1f}"


def pena(x, y, ang, comp, larg, cor, ponta=None, op=1):
    """Pena: lâmina da base (x, y) na direção ang (graus), com a ponta arredondada."""
    a = math.radians(ang)
    ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    P = lambda t, s: pt(x + ux * comp * t + vx * larg * s, y + uy * comp * t + vy * larg * s)
    o = f' opacity="{op}"' if op != 1 else ""
    d = f"M{P(0, -.22)}C{P(.35, -.55)} {P(.8, -.6)} {P(.95, -.28)}Q{P(1.02, 0)} {P(.95, .22)}C{P(.8, .5)} {P(.35, .5)} {P(0, .22)}Z"
    s = f'<path fill="{cor}"{o} d="{d}"/>'
    if ponta:
        s += f'<path fill="{ponta}" d="M{P(.74, -.56)}C{P(.84, -.55)} {P(.93, -.4)} {P(.95, -.28)}Q{P(1.02, 0)} {P(.95, .22)}C{P(.9, .38)} {P(.8, .46)} {P(.7, .48)}Q{P(.8, 0)} {P(.74, -.56)}Z"/>'
    return s


def asa(sx, sy, braco, mao, cores, pontas, k=1.0, abre=1.0):
    """Asa: ossos ombro→punho→mão; remiges e três fileiras de coberteiras, da mais longa à mais curta."""
    L1, L2 = 135 * k, 78 * k
    wx, wy = sx + L1 * math.cos(math.radians(braco)), sy + L1 * math.sin(math.radians(braco))
    base = []                                       # (x, y, ângulo, comprimento), do corpo à ponta da asa
    n1, n2 = 11, 10
    fim = mao + 6
    meio = braco + 62 * abre
    dentro = braco + 112 * abre
    for i in range(n1):
        t = i / (n1 - 1)
        base.append((sx + (wx - sx) * t, sy + (wy - sy) * t, dentro + (meio - dentro) * t ** .9, (128 + 62 * t) * k))
    for i in range(1, n2 + 1):
        t = i / n2
        base.append((wx + L2 * t * math.cos(math.radians(mao)), wy + L2 * t * math.sin(math.radians(mao)),
                     meio + (fim - meio) * t ** .8, (192 + 34 * math.sin(math.pi * min(t, .8))) * k))
    s = ""
    for j, (x, y, a, c) in enumerate(base):
        s += pena(x, y, a, c, 25 * k, cores[j % 2], pontas if j >= n1 - 1 else None)
    for fr, larg, cs in ((.6, 24, cores[1:3]), (.42, 22, cores[2:4]), (.25, 20, cores[3:5])):
        for j, (x, y, a, c) in enumerate(base[:-1]):
            s += pena(x, y, a, c * fr * (1 - .25 * max(0, j - n1) / n2), larg * k, cs[j % 2])
    tx, ty = base[-1][:2]                           # borda de ataque
    s += f'<path fill="none" stroke="{cores[4]}" stroke-width="{13 * k:.1f}" stroke-linecap="round" stroke-linejoin="round" d="M{pt(sx, sy)}Q{pt(wx - 5 * k, wy + 8 * k)} {pt(tx, ty)}"/>'
    return s


def cabeca():
    """Cabeça de perfil, para a esquerda; centro (0, 0), raio perto de 36."""
    return (f'<path fill="{AZUL[2]}" d="M-26 -22C-14 -42 22 -44 40 -22C52 -6 48 24 30 34C12 38 -8 34 -20 24Z"/>'
            f'<path fill="{VERDE}" d="M-33 -14C-28 -34 -8 -42 8 -37C-2 -30 -10 -22 -14 -12Z"/>'
            f'<path fill="{FACE}" d="M-32 -12C-20 -22 2 -22 11 -10C18 4 10 22 -6 24C-18 25 -28 18 -32 8Z"/>'
            f'<path fill="{NOITE}" d="M-30 14C-18 26 0 27 12 15C15 22 8 36 -8 37C-22 37 -30 26 -30 14Z"/>'
            f'<g fill="none" stroke="{NOITE}" stroke-width="1.7" stroke-linecap="round" stroke-dasharray="3.4 2.8"><path d="M-22 6Q-6 12 8 4"/><path d="M-25 -1Q-14 3 -7 2"/><path d="M-21 13Q-8 18 5 12"/></g>'
            f'<circle cx="-3" cy="-8" r="6.4" fill="#ffe9a6"/><circle cx="-3" cy="-8" r="3.6" fill="{NOITE}"/>'
            f'<path fill="{NOITE}" d="M-29 -20C-52 -24 -72 -4 -66 30C-58 18 -50 12 -40 12L-29 12Z"/>'
            f'<path fill="#25314d" d="M-30 13C-40 12 -48 17 -50 26C-42 33 -32 30 -26 22Z"/>')


def voo(abre=1.0, perto=-84, longe=-122):
    """Arara em voo para a esquerda; ombro perto da origem."""
    s = asa(-22, -22, longe, longe + 34, AZUL, NOITE, .96, abre)
    cauda = ""
    for i, (a, c, cor) in enumerate(((14, 300, OURO[1]), (3, 250, AZUL[0]), (11, 335, OURO[2]), (5, 345, AZUL[1]), (8, 372, AZUL[2]))):
        cauda += pena(96, 8, a, c, 22, cor)
    s += cauda
    s += f'<path fill="{AZUL[2]}" d="M-128 -46C-70 -58 40 -44 150 14L128 34C40 20 -60 10 -120 6Z"/>'
    s += f'<path fill="{OURO[2]}" d="M-140 6C-120 -18 -70 -16 0 -6C60 2 116 10 146 20C110 52 30 62 -40 54C-92 48 -128 34 -140 6Z"/>'
    s += f'<path fill="{OURO[3]}" d="M-136 12C-112 0 -60 6 0 16C50 24 92 28 124 28C80 50 20 54 -40 47C-88 41 -122 30 -136 12Z"/>'
    s += f'<g transform="translate(-140 -10) rotate(-6)">{cabeca()}</g>'
    s += asa(-14, -8, perto, perto + 32, OURO, NOITE, 1.06, abre)
    return s


def pousada():
    """Arara pousada, de perfil para a esquerda; pés na origem."""
    s = "".join(pena(28, -34, a, c, 22, cor) for a, c, cor in ((92, 232, OURO[1]), (86, 240, AZUL[0]), (89, 262, AZUL[1])))
    s += f'<path fill="{OURO[2]}" d="M-34 -178C-62 -140 -62 -60 -22 -8C0 8 34 0 42 -30C52 -90 40 -150 14 -186Z"/>'
    s += f'<path fill="{OURO[3]}" d="M-36 -168C-56 -130 -54 -62 -20 -14C-10 -60 -10 -120 -16 -172Z"/>'
    s += f'<path fill="{AZUL[1]}" d="M-2 -186C40 -176 66 -120 58 -52C54 -20 44 14 34 34C8 0 -14 -60 -16 -110C-16 -142 -12 -170 -2 -186Z"/>'
    for i in range(6):
        s += pena(4 + i * 7, -118 + i * 10, 74 + i * 3, 128 - i * 5, 22, AZUL[i % 2])
    for i in range(6):
        s += pena(-6 + i * 9, -150 + i * 9, 68 + i * 3, 74, 22, AZUL[2 + i % 2])
    for i in range(5):
        s += pena(-4 + i * 9, -174 + i * 8, 64 + i * 4, 46, 20, AZUL[3 + i % 2])
    s += f'<g transform="translate(-14 -206) rotate(4)">{cabeca()}</g>'
    s += f'<path fill="none" stroke="#3a3f4f" stroke-width="7" stroke-linecap="round" d="M-16 -8q-6 8 -4 15M0 -4q-3 7 0 13"/>'
    return s


def folha(x, y, ang, comp, raio, cores, rnd):
    """Folha de buriti: pecíolo curvo e leque de segmentos pendentes."""
    a = math.radians(ang)
    fx, fy = x + comp * math.cos(a), y + comp * math.sin(a) + comp * .12
    s = f'<path fill="none" stroke="{cores[0]}" stroke-width="5" stroke-linecap="round" d="M{pt(x, y)}Q{pt(x + comp * .55 * math.cos(a), y + comp * .6 * math.sin(a))} {pt(fx, fy)}"/>'
    n = 19
    for i in sorted(range(n), key=lambda k: -abs(k - n // 2)):
        d = ang + (i - (n - 1) / 2) * 13.5
        s += pena(fx, fy, d, raio * (1 - .3 * abs(i - (n - 1) / 2) / n) * rnd.uniform(.9, 1.06), 13 * raio / 120, cores[i % len(cores)])
    return s


def buriti(x, y, alt, k, tons, rnd, n=11):
    """Buriti com o pé em (x, y)."""
    topo = y - alt
    s = f'<path fill="{tons[3]}" d="M{pt(x - 13 * k, y)}C{pt(x - 10 * k, y - alt * .5)} {pt(x - 12 * k, y - alt * .8)} {pt(x - 9 * k, topo)}L{pt(x + 9 * k, topo)}C{pt(x + 12 * k, y - alt * .8)} {pt(x + 10 * k, y - alt * .5)} {pt(x + 13 * k, y)}Z"/>'
    angs = [-90 + (i - (n - 1) / 2) * 236 / (n - 1) for i in range(n)]
    for a in sorted(angs, key=lambda v: -abs(v + 90)):
        s += folha(x, topo, a + rnd.uniform(-5, 5), 84 * k * rnd.uniform(.9, 1.1), 104 * k, tons[:3], rnd)
    for a in (-158, -22, -128, -52, -90):                       # folhas novas, no miolo da copa
        s += folha(x, topo, a + rnd.uniform(-6, 6), 34 * k, 82 * k, tons[:3], rnd)
    return s


def cena():
    rnd = random.Random(7)
    s = ('<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8cc8ee"/><stop offset=".5" stop-color="#cfe8f6"/>'
         '<stop offset=".78" stop-color="#fdf0cf"/></linearGradient><linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe0ee"/>'
         '<stop offset="1" stop-color="#6fb2d3"/></linearGradient></defs><path fill="url(#c)" d="M0 0H1920V1000H0Z"/>'
         '<circle cx="1052" cy="590" r="92" fill="#fff6d8"/>')
    # chapada ao longe
    s += '<path fill="#e9c79b" d="M0 742V668H150L182 640H470L498 662H640L668 690H820V742Z"/><path fill="#dba873" d="M0 742V692H128L160 664H452L486 690H640L668 712H860V742Z"/>'
    s += '<path fill="#e9c79b" d="M1180 742V680L1216 648H1500L1540 622H1920V742Z"/><path fill="#dba873" d="M1140 742V712L1200 684H1480L1530 654H1920V742Z"/>'

    def mata(y, x0, x1, r, cor, base):
        d, x = f"M{x0} {base}L{x0} {y}", x0
        while x < x1:
            w = rnd.uniform(.7, 1.5) * r
            d += f"q{w / 2:.0f} {-rnd.uniform(.6, 1.15) * r:.0f} {w:.0f} {rnd.uniform(-3, 3):.0f}"
            x += w
        return f'<path fill="{cor}" d="{d}L{x:.0f} {base}Z"/>'
    s += mata(748, -20, 1940, 46, "#a9cfa8", 800)
    for x, h, k in ((905, 112, .4), (968, 142, .47), (1128, 130, .44)):
        s += buriti(x, 790, h, k, ["#7db48a", "#8fc199", "#6ca57c", "#8a8f7a"], rnd, 9)
    s += mata(782, -20, 1940, 34, "#5fa36f", 830)
    s += '<path fill="url(#r)" d="M0 812Q500 796 960 808T1920 804V1000H0Z"/>'
    for x, y, w in ((90, 858, 200), (430, 890, 270), (180, 940, 330), (760, 868, 150), (880, 930, 300), (1290, 884, 170), (640, 968, 160)):
        s += f'<path fill="none" stroke="#dff1f8" stroke-width="4" stroke-linecap="round" d="M{x} {y}h{w}"/>'
    # primeiro plano: buritis e margem
    t = ["#1f7a4d", "#2f9460", "#176340", "#6b5a45"]
    s += buriti(1800, 900, 470, 1.55, t, rnd, 12)
    s += '<path fill="#5b4c3a" d="M1498 910C1503 850 1500 780 1503 730L1511 712L1520 724L1530 706L1538 722L1548 730C1552 790 1548 850 1557 910Z"/>'
    s += '<path fill="#7a6750" d="M1503 730L1511 712L1520 724L1522 910H1498C1503 850 1500 780 1503 730Z"/>'
    s += '<path fill="#1d6b45" d="M1330 1000C1370 906 1480 884 1600 884S1860 872 1920 860V1000Z"/>'
    for _ in range(95):
        x = rnd.uniform(1345, 1925)
        y = 900 - 26 * min(1, (x - 1330) / 260) + rnd.uniform(6, 60)
        s += pena(x, y, rnd.uniform(-118, -62), rnd.uniform(38, 92), 7, rnd.choice(["#2f9460", "#1f7a4d", "#58ad72", "#154f35"]))
    s += f'<g transform="translate(1524 712) scale(.78)">{pousada()}</g>'
    for _ in range(12):
        x = rnd.uniform(1480, 1580)
        s += pena(x, 912, rnd.uniform(-112, -68), rnd.uniform(40, 84), 7, rnd.choice(["#2f9460", "#58ad72"]))
    # bando
    s += f'<g transform="translate(815 300) rotate(-7) scale(.27)">{voo(1.0, -70, -112)}</g>'
    s += f'<g transform="translate(925 185) rotate(-4) scale(.33)">{voo(.95, -96, -128)}</g>'
    s += f'<g transform="translate(1190 420) rotate(-5) scale(.8)">{voo()}</g>'
    return s


def svg(vb, titulo, corpo, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{extra}><title>{titulo}</title>{corpo}</svg>\n'


def main():
    IMG.mkdir(exist_ok=True)
    marca = (f'<defs><clipPath id="m"><circle cx="32" cy="32" r="32"/></clipPath></defs><g clip-path="url(#m)"><path fill="{OURO[2]}" d="M0 0H64V64H0Z"/>'
             f'<path fill="{AZUL[2]}" d="M36 64C40 54 46 48 54 42L66 36V66Z"/><g transform="translate(38 33) scale(.5) rotate(4)">{cabeca()}</g></g>')
    for nome, vb, tit, corpo in (("kuido", "-222 -452 712 556", "Kuido, a arara amarela, em voo", voo()),
                                 ("kuidoe", "0 0 1920 1000", "Araras amarelas (kuidoe) sobre uma vereda de buritis", cena()),
                                 ("marca", "0 0 64 64", "CorBo", marca)):
        extra = ' preserveAspectRatio="xMaxYMax slice"' if nome == "kuidoe" else ""
        (IMG / f"{nome}.svg").write_text(svg(vb, tit, corpo, extra), encoding="utf-8")


if __name__ == "__main__":
    main()
