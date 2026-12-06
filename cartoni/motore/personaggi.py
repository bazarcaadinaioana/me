"""Personaggi 2D disegnati in vettoriale (stile cartone: contorno morbido, ombre piatte, occhioni).

Ogni personaggio è disegnato in un "foglio" di 1000 x 1300 unità con i piedi in (500, 1250),
alto circa 1000 unità, guardando verso destra (per guardare a sinistra si specchia).
La posa (bocca, occhi, braccia, gambe, emozione) cambia a ogni fotogramma; le pose uguali
vengono riusate dalla cache, così il disegno resta veloce.
"""
import math
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image, ImageDraw

FOGLIO_L, FOGLIO_A = 1000, 1300
PIEDI = (500, 1250)
SS = 2  # supercampionamento per bordi lisci

TIPI = ("panda_rosso", "orso", "coniglio", "gatto", "volpe", "pulcino", "bambino", "bambina")

COLORI_BASE = {
    "panda_rosso": "#EA7633",
    "orso": "#B9783F", "coniglio": "#F2EEF0", "gatto": "#F3A64A", "volpe": "#EE7A2F",
    "pulcino": "#FFD43B", "bambino": "#4C9BE8", "bambina": "#F06FA4",
}


# ------------------------------------------------------------------ colori

def rgb(c):
    if isinstance(c, tuple):
        return c[:3]
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mescola(a, b, f):
    a, b = rgb(a), rgb(b)
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


def scuro(c, f):
    return mescola(c, (0, 0, 0), f)


def chiaro(c, f):
    return mescola(c, (255, 255, 255), f)


# ------------------------------------------------------------------ geometria

def punti_ellisse(cx, cy, rx, ry, ang=0.0, n=56):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


class Penna:
    """Disegna in unità del foglio, con contorno automatico."""

    def __init__(self, img, k, contorno, spessore=13):
        self.d = ImageDraw.Draw(img)
        self.k = k
        self.cc = contorno
        self.ol = spessore

    def _p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def forma(self, pts, fill, bordo=True):
        p = self._p(pts)
        if bordo:
            w = max(1, int(2 * self.ol * self.k))
            self.d.polygon(p, fill=self.cc)
            self.d.line(p + [p[0], p[1]], fill=self.cc, width=w, joint="curve")
        self.d.polygon(p, fill=fill)

    def ellisse(self, cx, cy, rx, ry, fill, ang=0.0, bordo=True):
        self.forma(punti_ellisse(cx, cy, rx, ry, ang), fill, bordo)

    def ellisse_ombra(self, cx, cy, rx, ry, base, ombra=None, ang=0.0, bordo=True):
        ombra = ombra or scuro(base, 0.16)
        self.ellisse(cx, cy, rx, ry, ombra, ang, bordo)
        self.ellisse(cx - rx * 0.07, cy - ry * 0.09, rx * 0.93, ry * 0.91, base, ang, False)

    def capsula(self, x1, y1, x2, y2, w, fill, bordo=True):
        k = self.k
        if bordo:
            wo = w + 2 * self.ol
            self.d.line([(x1 * k, y1 * k), (x2 * k, y2 * k)], fill=self.cc, width=int(wo * k))
            for x, y in ((x1, y1), (x2, y2)):
                r = wo / 2 * k
                self.d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=self.cc)
        self.d.line([(x1 * k, y1 * k), (x2 * k, y2 * k)], fill=fill, width=int(w * k))
        for x, y in ((x1, y1), (x2, y2)):
            r = w / 2 * k
            self.d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=fill)

    def arco(self, cx, cy, rx, ry, a0, a1, fill, w):
        k = self.k
        self.d.arc([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], a0, a1, fill=fill,
                   width=max(1, int(w * k)))

    def linea(self, pts, fill, w):
        p = self._p(pts)
        self.d.line(p, fill=fill, width=max(1, int(w * self.k)), joint="curve")
        r = w / 2 * self.k
        for x, y in (p[0], p[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def corda(self, cx, cy, rx, ry, a0, a1, fill):
        k = self.k
        self.d.chord([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], a0, a1, fill=fill)


# ------------------------------------------------------------------ posa

@dataclass(frozen=True)
class Posa:
    bocca: float = 0.0        # 0 chiusa … 1 spalancata
    occhi_chiusi: bool = False
    emozione: str = "felice"  # felice, neutro, triste, sorpreso, arrabbiato, paura
    braccio_s: float = 22     # gradi dalla verticale (0 = giù, 180 = su)
    braccio_d: float = 22
    passo: float = 0.0        # -1 … 1 oscillazione delle gambe
    sguardo: float = 0.5      # -1 dietro … 1 avanti (verso dove guarda)


# ------------------------------------------------------------------ parti comuni

def _occhi(p, cx, cy, posa, sep=95, rx=52, ry=64, colore_occhio=(40, 30, 35)):
    lk = posa.sguardo * 16
    emo = posa.emozione
    for s in (-1, 1):
        ex = cx + s * sep + lk * 0.6
        if emo in ("ride", "beato"):  # occhi chiusi felici ^ ^
            p.arco(ex, cy + 22, rx * 0.85, ry * 0.62, 200, 340, p.cc, 15)
            continue
        if posa.occhi_chiusi or emo == "assonnato":
            p.arco(ex, cy + 6, rx * 0.8, ry * 0.45, 20, 160, p.cc, 13)
            continue
        ery = ry * (1.12 if emo in ("sorpreso", "paura") else 1.0)
        p.ellisse(ex, cy, rx, ery, (255, 255, 255), bordo=True)
        pr = rx * (0.58 if emo in ("sorpreso", "paura") else 0.7)
        px = ex + lk
        py = cy + (4 if emo == "triste" else 6)
        if emo == "innamorato":  # occhi a cuore
            hr = rx * 0.42
            rosso = (232, 52, 88)
            p.ellisse(px - hr * 0.55, py - hr * 0.3, hr * 0.62, hr * 0.62, rosso, bordo=False)
            p.ellisse(px + hr * 0.55, py - hr * 0.3, hr * 0.62, hr * 0.62, rosso, bordo=False)
            p.forma([(px - hr * 1.12, py - hr * 0.1), (px + hr * 1.12, py - hr * 0.1), (px, py + hr * 1.15)], rosso,
                    bordo=False)
            p.ellisse(px - hr * 0.6, py - hr * 0.5, hr * 0.22, hr * 0.22, (255, 255, 255), bordo=False)
            continue
        p.ellisse(px, py, pr, pr * 1.1, colore_occhio, bordo=False)
        p.ellisse(px - pr * 0.35, py - pr * 0.42, pr * 0.34, pr * 0.34, (255, 255, 255), bordo=False)
        p.ellisse(px + pr * 0.38, py + pr * 0.38, pr * 0.14, pr * 0.14, (255, 255, 255), bordo=False)
        # palpebra arrabbiata / triste: taglia la parte alta dell'occhio
        if emo == "arrabbiato":
            p.forma([(ex - rx - 10, cy - ery - 20), (ex + rx + 10, cy - ery - 20),
                     (ex + rx + 10, cy - ery * 0.1 + s * 20), (ex - rx - 10, cy - ery * 0.1 - s * 20)],
                    p.pelle, bordo=False)
        elif emo == "triste":
            p.forma([(ex - rx - 10, cy - ery - 20), (ex + rx + 10, cy - ery - 20),
                     (ex + rx + 10, cy - ery * 0.35 - s * 18), (ex - rx - 10, cy - ery * 0.35 + s * 18)],
                    p.pelle, bordo=False)
    # sopracciglia
    by = cy - ry - 34
    for s in (-1, 1):
        ex = cx + s * sep + lk * 0.6
        if emo == "arrabbiato":
            pts = [(ex - s * 55, by - 10), (ex + s * 40, by + 22)]
            pts = sorted(pts)
        elif emo in ("triste", "paura"):
            pts = sorted([(ex - s * 50, by + 14), (ex + s * 42, by - 14)])
        elif emo == "sorpreso":
            pts = [(ex - 42, by - 14), (ex, by - 26), (ex + 42, by - 14)]
        else:
            pts = [(ex - 40, by + 4), (ex, by - 8), (ex + 40, by + 4)]
        p.linea(pts, p.cc, 14)


def _bocca(p, cx, cy, posa, larg=1.0, colore=(120, 36, 48)):
    o = posa.bocca
    emo = posa.emozione
    cx = cx + posa.sguardo * 14
    w = 58 * larg
    if o < 0.12:
        if emo in ("triste", "paura"):
            p.arco(cx, cy + 34, w * 0.8, 30, 200, 340, p.cc, 12)
        elif emo == "sorpreso":
            p.ellisse(cx, cy + 12, 20, 24, colore)
        elif emo == "assonnato":
            p.ellisse(cx, cy + 14, 14, 11, colore)
        elif emo == "arrabbiato":
            p.linea([(cx - w * 0.6, cy + 16), (cx, cy + 8), (cx + w * 0.6, cy + 16)], p.cc, 12)
        elif emo == "neutro":
            p.linea([(cx - w * 0.5, cy + 10), (cx + w * 0.5, cy + 10)], p.cc, 12)
        else:
            p.arco(cx, cy - 6, w, 34, 25, 155, p.cc, 12)
        return
    h = 18 + 62 * o
    if emo in ("sorpreso", "paura") or (emo in ("triste", "arrabbiato")):
        p.ellisse(cx, cy + 14, w * (0.55 + 0.15 * o), h * 0.6, colore)
        p.ellisse(cx, cy + 14 + h * 0.32, w * 0.35, h * 0.2, (232, 110, 120), bordo=False)
        return
    # sorriso aperto a "D"
    k = p.k
    bw, bh = w * (0.95 + 0.1 * o), h
    pts = [(cx - bw, cy)] + [(cx + bw * math.cos(t), cy + bh * math.sin(t))
                              for t in [i * math.pi / 24 for i in range(25)]] + [(cx + bw, cy)]
    pts = list(reversed(pts))
    p.forma(pts, colore, bordo=True)
    p.ellisse(cx + bw * 0.15, cy + bh * 0.68, bw * 0.48, bh * 0.28, (232, 110, 120), bordo=False)
    p.forma([(cx - bw * 0.7, cy + 2), (cx + bw * 0.7, cy + 2), (cx + bw * 0.62, cy + min(16, bh * 0.25)),
             (cx - bw * 0.62, cy + min(16, bh * 0.25))], (255, 255, 255), bordo=False)
    del k


def _guance(p, cx, cy, sep=168):
    for s in (-1, 1):
        p.ellisse(cx + s * sep, cy, 44, 26, p.rosa, bordo=False)


def _braccio(p, sx, sy, ang, lato, lung, w, colore, mano):
    a = math.radians(ang)
    ex = sx + lato * math.sin(a) * lung
    ey = sy + math.cos(a) * lung
    p.capsula(sx, sy, ex, ey, w, colore)
    p.ellisse(ex, ey, w * 0.62, w * 0.62, mano)


def _gambe(p, posa, colore, piede, hip_y=1110, sep=72, w=74, foot_y=1222, scarpa=None):
    for s in (-1, 1):
        sw = posa.passo * 34 * s
        lift = max(0.0, posa.passo * s) * 26
        x0 = 500 + s * sep
        p.capsula(x0, hip_y, x0 + sw, foot_y - lift, w, colore)
        p.ellisse(x0 + sw + 14, foot_y + 10 - lift, 58, 32, scarpa or piede)


# ------------------------------------------------------------------ specie

def _corpo_animale(p, posa, base, pancia, coda=None):
    # coda (dietro)
    if coda:
        coda()
    _gambe(p, posa, base, scuro(base, 0.08))
    p.ellisse_ombra(500, 1000, 178, 175, base)
    p.ellisse(512, 1032, 108, 118, pancia, bordo=False)
    # braccia
    _braccio(p, 360, 905, posa.braccio_s, -1, 150, 62, base, base)
    _braccio(p, 640, 905, posa.braccio_d, 1, 150, 62, base, base)


def _testa_animale(p, posa, base, muso_col, orecchie, naso_col=(60, 38, 40), muso=True, cy=640, r=255):
    orecchie("dietro")
    p.ellisse_ombra(500, cy, r, r * 0.94, base)
    orecchie("davanti")
    lk = posa.sguardo * 14
    if muso:
        p.ellisse(510 + lk, cy + 105, 108, 78, muso_col, bordo=False)
    _guance(p, 505 + lk * 0.5, cy + 82)
    _occhi(p, 505, cy - 20, posa)
    if naso_col:
        p.ellisse(512 + lk * 1.2, cy + 62, 34, 24, naso_col, bordo=False)
        p.ellisse(504 + lk * 1.2, cy + 54, 11, 7, (255, 255, 255), bordo=False)
    _bocca(p, 512, cy + 98, posa)


def disegna_orso(p, posa, c):
    base = c["colore"]
    pancia = chiaro(base, 0.45)

    def orecchie(fase):
        if fase == "dietro":
            for s in (-1, 1):
                p.ellisse_ombra(500 + s * 182, 440, 82, 80, base)
                p.ellisse(500 + s * 182, 448, 46, 44, chiaro(base, 0.35), bordo=False)

    _corpo_animale(p, posa, base, pancia)
    _testa_animale(p, posa, base, chiaro(base, 0.5), orecchie)


def disegna_coniglio(p, posa, c):
    base = c["colore"]
    interno = (246, 176, 190)

    def orecchie(fase):
        if fase == "dietro":
            for s in (-1, 1):
                ang = math.radians(s * 10)
                p.ellisse_ombra(500 + s * 100, 290, 62, 200, base, ang=ang)
                p.ellisse(500 + s * 100, 305, 30, 150, interno, ang=ang, bordo=False)

    def coda():
        p.ellisse(310, 1110, 62, 58, chiaro(base, 0.4))

    _corpo_animale(p, posa, base, chiaro(base, 0.5), coda)
    _testa_animale(p, posa, base, chiaro(base, 0.6), orecchie, naso_col=(236, 120, 140))
    # dentini
    if posa.bocca < 0.12 and posa.emozione in ("felice", "neutro"):
        lk = posa.sguardo * 14
        p.forma([(498 + lk, 742), (526 + lk, 742), (526 + lk, 770), (498 + lk, 770)], (255, 255, 255))


def disegna_gatto(p, posa, c):
    base = c["colore"]
    interno = (246, 176, 190)

    def orecchie(fase):
        if fase == "dietro":
            for s in (-1, 1):
                x = 500 + s * 160
                p.forma([(x - 95 * s, 470), (x + 40 * s, 330), (x + 85 * s, 540)], base)
                p.forma([(x - 45 * s, 470), (x + 34 * s, 385), (x + 55 * s, 510)], interno, bordo=False)

    def coda():
        p.linea([(370, 1120), (250, 1090), (205, 990), (240, 900)], p.cc, 70)
        p.linea([(370, 1120), (250, 1090), (205, 990), (240, 900)], base, 46)

    _corpo_animale(p, posa, base, chiaro(base, 0.55), coda)
    _testa_animale(p, posa, base, chiaro(base, 0.6), orecchie, naso_col=(236, 120, 140))
    # strisce e baffi
    for dy in (0, 40):
        p.linea([(480, 400 + dy), (500, 430 + dy), (520, 400 + dy)], scuro(base, 0.2), 14)
    lk = posa.sguardo * 14
    for s in (-1, 1):
        for dy in (-12, 14):
            p.linea([(512 + lk + s * 120, 720 + dy), (512 + lk + s * 205, 710 + dy * 1.6)], p.cc, 6)


def disegna_volpe(p, posa, c):
    base = c["colore"]
    bianco = (255, 246, 236)

    def orecchie(fase):
        if fase == "dietro":
            for s in (-1, 1):
                x = 500 + s * 150
                p.forma([(x - 105 * s, 470), (x + 50 * s, 290), (x + 100 * s, 540)], base)
                p.forma([(x - 50 * s, 470), (x + 42 * s, 360), (x + 66 * s, 505)], (70, 45, 40), bordo=False)

    def coda():
        p.ellisse_ombra(270, 1010, 95, 200, base, ang=math.radians(-35))
        p.ellisse(205, 880, 58, 70, bianco, ang=math.radians(-35))

    _corpo_animale(p, posa, base, bianco, coda)
    # testa con guance bianche
    orecchie("dietro")
    cy = 640
    p.ellisse_ombra(500, cy, 255, 240, base)
    lk = posa.sguardo * 14
    p.forma([(260, cy + 20), (500 + lk, cy + 30), (740, cy + 20), (690, cy + 170), (500 + lk, cy + 235),
             (310, cy + 170)], bianco, bordo=False)
    _guance(p, 505 + lk * 0.5, cy + 82)
    _occhi(p, 505, cy - 20, posa)
    p.ellisse(512 + lk * 1.2, cy + 62, 34, 24, (50, 32, 34), bordo=False)
    _bocca(p, 512, cy + 98, posa)
    for s in (-1, 1):  # zampette scure
        pass


def disegna_panda_rosso(p, posa, c):
    """Panda rossa (Ginger): pelo arancio, ciuffi crema sulle guance, zampe marroni, coda ad anelli."""
    base = rgb(c["colore"])
    crema = rgb(c.get("crema", "#FFF0DA"))
    marrone = rgb(c.get("zampe", "#5E3320"))
    # coda ad anelli (dietro, dal lato della schiena)
    pts = [(390, 1090), (300, 1075), (225, 1020), (180, 945), (170, 860), (190, 780), (230, 715)]
    for i in range(len(pts) - 1, -1, -1):
        x, y = pts[i]
        r = 100 - i * 3
        p.ellisse_ombra(x, y, r, r * 0.92, crema if i % 2 else base, ang=0.3)
    # gambe e corpo (parte bassa marrone come nella scheda)
    _gambe(p, posa, marrone, scuro(marrone, 0.1))
    p.ellisse(500, 1000, 175, 172, marrone)
    p.ellisse(500, 968, 168, 140, base, bordo=False)
    p.ellisse(470, 930, 70, 45, chiaro(base, 0.12), bordo=False)
    _braccio(p, 360, 905, posa.braccio_s, -1, 150, 62, marrone, marrone)
    _braccio(p, 640, 905, posa.braccio_d, 1, 150, 62, marrone, marrone)
    cy = 630
    lk = posa.sguardo * 14
    # orecchie
    for s in (-1, 1):
        x = 500 + s * 175
        p.forma([(x - 95 * s, cy - 150), (x + 5 * s, cy - 285), (x + 95 * s, cy - 120)], base)
        p.forma([(x - 55 * s, cy - 155), (x + 2 * s, cy - 245), (x + 58 * s, cy - 135)], crema, bordo=False)
        p.forma([(x - 25 * s, cy - 150), (x + 2 * s, cy - 200), (x + 28 * s, cy - 140)], scuro(base, 0.35), bordo=False)
    # ciuffi di pelo ai lati del viso (il tratto più riconoscibile)
    for s in (-1, 1):
        ciuffo = [(500 + s * 200, cy - 10), (500 + s * 300, cy + 25), (500 + s * 262, cy + 62), (500 + s * 318, cy + 100),
                  (500 + s * 255, cy + 128), (500 + s * 290, cy + 168), (500 + s * 190, cy + 175)]
        p.forma(ciuffo, crema)
    p.ellisse_ombra(500, cy, 265, 238, base)
    # guance e muso crema
    for s in (-1, 1):
        p.ellisse(505 + s * 140 + lk * 0.4, cy + 92, 118, 92, crema, bordo=False)
    p.ellisse(510 + lk, cy + 100, 102, 84, crema, bordo=False)
    # macchie chiare sopra gli occhi
    for s in (-1, 1):
        p.ellisse(505 + s * 98 + lk * 0.6, cy - 118, 46, 28, crema, bordo=False)
    _guance(p, 505 + lk * 0.5, cy + 72, sep=175)
    _occhi(p, 505, cy - 28, posa, colore_occhio=(45, 26, 20))
    p.ellisse(512 + lk * 1.2, cy + 58, 36, 26, (35, 24, 22), bordo=False)
    p.ellisse(503 + lk * 1.2, cy + 50, 12, 7, (255, 255, 255), bordo=False)
    _bocca(p, 512, cy + 96, posa)


def disegna_pulcino(p, posa, c):
    base = c["colore"]
    arancio = (255, 140, 40)
    # zampe sottili
    for s in (-1, 1):
        sw = posa.passo * 30 * s
        lift = max(0.0, posa.passo * s) * 24
        x0 = 500 + s * 75
        p.capsula(x0, 1120, x0 + sw, 1225 - lift, 22, arancio)
        for d in (-30, 0, 30):
            p.capsula(x0 + sw, 1225 - lift, x0 + sw + d + 18, 1240 - lift, 18, arancio)
    # corpo-testa unico, grande
    p.ellisse_ombra(500, 1010, 200, 180, base)
    # ali come braccia
    for s, ang in ((-1, posa.braccio_s), (1, posa.braccio_d)):
        a = math.radians(-s * (ang - 22) * 0.9)
        p.ellisse_ombra(500 + s * 195, 980, 55, 105, scuro(base, 0.05), ang=a)
    cy = 680
    # ciuffo
    for dx, ang in ((-30, -0.4), (0, 0), (30, 0.4)):
        p.ellisse(500 + dx, cy - 245, 26, 62, base, ang=ang)
    p.ellisse_ombra(500, cy, 245, 235, base)
    lk = posa.sguardo * 14
    _guance(p, 505 + lk * 0.5, cy + 75)
    _occhi(p, 505, cy - 30, posa)
    # becco che si apre
    o = posa.bocca
    bx, by = 512 + lk * 1.3, cy + 60
    p.forma([(bx - 52, by), (bx + 52, by), (bx, by - 40)], arancio)
    p.forma([(bx - 46, by + 6 + o * 30), (bx + 46, by + 6 + o * 30), (bx, by + 44 + o * 46)], scuro(arancio, 0.12))


def disegna_bambino(p, posa, c, femmina=False):
    pelle = rgb(c.get("pelle", "#F7C9A3"))
    maglia = rgb(c["colore"])
    capelli = rgb(c.get("capelli", "#5B3A29" if not femmina else "#8B4A2B"))
    pantaloni = rgb(c.get("pantaloni", "#3E5C9A" if not femmina else "#7A4FB3"))
    scarpe = (240, 240, 245)
    p.pelle = pelle
    # gambe
    _gambe(p, posa, pantaloni, scarpe, hip_y=1090, sep=62, w=70, scarpa=(250, 90, 90))
    if femmina:  # gonna
        p.forma([(370, 1040), (630, 1040), (690, 1150), (310, 1150)], pantaloni)
    # busto (maglietta)
    p.forma([(370, 880), (630, 880), (660, 1070), (340, 1070)], maglia)
    p.forma([(620, 900), (630, 880), (660, 1070), (600, 1070)], scuro(maglia, 0.12), bordo=False)
    p.ellisse(500, 880, 70, 26, chiaro(maglia, 0.25), bordo=False)
    # braccia: manica + mano pelle
    for lato, ang, sx in ((-1, posa.braccio_s, 380), (1, posa.braccio_d, 620)):
        a = math.radians(ang)
        ex = sx + lato * math.sin(a) * 150
        ey = 905 + math.cos(a) * 150
        mx = sx + lato * math.sin(a) * 60
        my = 905 + math.cos(a) * 60
        p.capsula(sx, 905, ex, ey, 50, pelle)
        p.capsula(sx, 905, mx, my, 66, maglia)
        p.ellisse(ex, ey, 34, 34, pelle)
    cy, r = 620, 240
    lk = posa.sguardo * 14
    if femmina:  # codini dietro
        for s in (-1, 1):
            p.ellisse_ombra(500 + s * 255, cy + 40, 80, 110, capelli, ang=math.radians(-s * 20))
            p.ellisse(500 + s * 215, cy - 30, 34, 28, (255, 90, 130))
    else:
        p.ellisse_ombra(500, cy - 20, r + 18, r * 0.95, capelli)
    # orecchie
    for s in (-1, 1):
        p.ellisse(500 + s * 232, cy + 30, 42, 52, pelle)
    p.ellisse_ombra(500, cy, r, r * 0.97, pelle)
    # capelli davanti: calotta + frangetta
    pts = []
    for i in range(29):
        t = math.pi + math.pi * i / 28
        pts.append((500 + (r + 14) * math.cos(t), cy - 10 + (r + 14) * 0.98 * math.sin(t)))
    for i in range(7):
        x = 500 + r - i * (2 * r) / 6
        y = cy - 95 + (24 if i % 2 else -6) + (30 if i in (0, 6) else 0)
        pts.append((x, y))
    p.forma(pts, capelli)
    _guance(p, 505 + lk * 0.5, cy + 78, sep=150)
    _occhi(p, 505, cy + 5, posa, sep=88, rx=44, ry=54)
    p.arco(512 + lk * 1.2, cy + 60, 14, 12, 200, 340, scuro(pelle, 0.3), 9)
    _bocca(p, 512, cy + 98, posa, larg=0.85)


def disegna_bambina(p, posa, c):
    disegna_bambino(p, posa, c, femmina=True)


DISEGNI = {
    "panda_rosso": disegna_panda_rosso,
    "orso": disegna_orso, "coniglio": disegna_coniglio, "gatto": disegna_gatto, "volpe": disegna_volpe,
    "pulcino": disegna_pulcino, "bambino": disegna_bambino, "bambina": disegna_bambina,
}


@lru_cache(maxsize=4000)
def sprite(tipo, colore, extra, altezza_px, posa):
    """Restituisce (immagine RGBA, punto dei piedi) per un personaggio in una posa.

    `extra` è una tupla ordinata di (chiave, valore) con colori aggiuntivi (capelli, pelle...).
    Il personaggio guarda a destra.
    """
    c = dict(extra)
    c["colore"] = colore
    k = altezza_px / 1000 * SS
    img = Image.new("RGBA", (int(FOGLIO_L * k), int(FOGLIO_A * k)), (0, 0, 0, 0))
    base = rgb(colore)
    p = Penna(img, k, scuro(base if tipo not in ("bambino", "bambina") else (150, 110, 90), 0.62))
    p.pelle = base
    p.rosa = mescola(base if tipo not in ("bambino", "bambina") else rgb(c.get("pelle", "#F7C9A3")), (255, 110, 130), 0.5)
    DISEGNI[tipo](p, posa, c)
    out = img.resize((img.width // SS, img.height // SS), Image.LANCZOS)
    return out, (PIEDI[0] * k / SS, PIEDI[1] * k / SS)
