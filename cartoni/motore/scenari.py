"""Scenari 2D: cielo, colline, alberi, case, mare, neve, cameretta... con elementi animati.

Ogni scenario produce:
  - `cielo`  : immagine RGB fissa (gradiente del cielo, o parete per gli interni)
  - `terra`  : immagine RGBA fissa (colline, prato, decorazioni) che va sopra al cielo
  - `anima_cielo(img, t)` e `anima_davanti(img, t)` per nuvole, sole, onde, stelle, neve.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from .personaggi import chiaro, mescola, rgb, scuro, punti_ellisse

SS = 2

CIELI = {
    "giorno": ("#5DB8EE", "#CFEFFF"),
    "tramonto": ("#F7797D", "#FFD8A0"),
    "notte": ("#141E48", "#3A4A8C"),
}
TINTA_ORA = {"giorno": (1, 1, 1), "tramonto": (1.0, 0.86, 0.78), "notte": (0.42, 0.5, 0.78)}

SCENARI = ("prato", "bosco", "spiaggia", "neve", "cameretta", "casa", "spazio")


def gradiente(w, h, alto, basso):
    a, b = rgb(alto), rgb(basso)
    img = Image.new("RGB", (1, h))
    for y in range(h):
        img.putpixel((0, y), mescola(a, b, y / max(1, h - 1)))
    return img.resize((w, h))


class Pennello:
    """Disegno in coordinate normalizzate del mondo (x 0..1 della larghezza, y in pixel finali)."""

    def __init__(self, img, W, scala):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.W = W
        self.s = scala  # pixel del disegno per pixel finale

    def ell(self, cx, cy, rx, ry, fill, ol=None, olw=5):
        s = self.s
        if ol:
            self.d.ellipse([(cx - rx - olw) * s, (cy - ry - olw) * s, (cx + rx + olw) * s, (cy + ry + olw) * s], fill=ol)
        self.d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=fill)

    def poly(self, pts, fill, ol=None, olw=5):
        s = self.s
        p = [(x * s, y * s) for x, y in pts]
        if ol:
            self.d.polygon(p, fill=ol)
            self.d.line(p + [p[0], p[1]], fill=ol, width=int(olw * 2 * s), joint="curve")
        self.d.polygon(p, fill=fill)

    def rett(self, x0, y0, x1, y1, fill, r=0, ol=None, olw=5):
        s = self.s
        if ol:
            self.d.rounded_rectangle([(x0 - olw) * s, (y0 - olw) * s, (x1 + olw) * s, (y1 + olw) * s], r * s + olw * s, fill=ol)
        self.d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], r * s, fill=fill)

    def linea(self, pts, fill, w):
        s = self.s
        self.d.line([(x * s, y * s) for x, y in pts], fill=fill, width=int(w * s), joint="curve")


# ------------------------------------------------------------------ elementi decorativi

CONTORNO = (60, 50, 50)


def collina(pn, W, y_base, amp, colore, seme, n=3, H=1080):
    rnd = random.Random(seme)
    fasi = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(0, W + 21, 20):
        x = i
        y = y_base - amp * (0.6 * math.sin(x / W * math.pi * n + fasi[0]) + 0.3 * math.sin(x / W * math.pi * n * 2.3 + fasi[1]) + 0.1 * math.sin(x / W * 17 + fasi[2]))
        pts.append((x, y))
    pts += [(W + 20, H + 20), (-20, H + 20)]
    pn.poly(pts, colore)


def albero(pn, x, y, sc=1.0, colore="#5DBB4C", tipo="tondo"):
    c = rgb(colore)
    tr = (140, 92, 58)
    pn.rett(x - 22 * sc, y - 190 * sc, x + 22 * sc, y, tr, r=10 * sc, ol=CONTORNO, olw=4)
    if tipo == "pino":
        for i, (w, h) in enumerate(((150, 140), (120, 130), (90, 120))):
            yy = y - 120 * sc - i * 95 * sc
            pn.poly([(x - w * sc, yy), (x + w * sc, yy), (x, yy - h * 1.6 * sc)], c, ol=CONTORNO, olw=4)
            pn.poly([(x + 8 * sc, yy - 6), (x + w * sc - 10, yy - 6), (x + 8 * sc, yy - h * 1.4 * sc)], scuro(c, 0.12))
        return
    for dx, dy, r in ((-70, -230, 95), (70, -230, 95), (0, -300, 115), (-20, -190, 90), (40, -190, 85)):
        pn.ell(x + dx * sc, y + dy * sc, r * sc, r * sc, c, ol=CONTORNO, olw=4)
    for dx, dy, r in ((-70, -230, 95), (70, -230, 95), (0, -300, 115), (-20, -190, 90), (40, -190, 85)):
        pn.ell(x + dx * sc, y + dy * sc, r * sc - 1, r * sc - 1, c)
    for dx, dy, r in ((60, -210, 60), (20, -170, 50)):
        pn.ell(x + dx * sc, y + dy * sc, r * sc, r * sc * 0.8, scuro(c, 0.1))
    for dx, dy, r in ((-40, -320, 40), (-90, -250, 28)):
        pn.ell(x + dx * sc, y + dy * sc, r * sc, r * sc * 0.75, chiaro(c, 0.25))
    for dx, dy in ((-60, -260), (50, -300), (20, -200)):
        pn.ell(x + dx * sc, y + dy * sc, 13 * sc, 13 * sc, (235, 70, 70), ol=CONTORNO, olw=2) if tipo == "mele" else None


def cespuglio(pn, x, y, sc=1.0, colore="#4FA843"):
    c = rgb(colore)
    for dx, r in ((-50, 45), (0, 60), (50, 45)):
        pn.ell(x + dx * sc, y - r * 0.7 * sc, r * sc, r * 0.8 * sc, c, ol=CONTORNO, olw=4)
    for dx, r in ((-50, 45), (0, 60), (50, 45)):
        pn.ell(x + dx * sc, y - r * 0.7 * sc, r * sc - 2, r * 0.8 * sc - 2, c)
    pn.ell(x - 15 * sc, y - 60 * sc, 18 * sc, 12 * sc, chiaro(c, 0.3))


def fiore(pn, x, y, sc=1.0, colore="#FF7AA8"):
    pn.linea([(x, y), (x, y - 40 * sc)], (70, 150, 60), 5 * sc)
    for a in range(5):
        t = a / 5 * 6.283
        pn.ell(x + math.cos(t) * 12 * sc, y - 42 * sc + math.sin(t) * 12 * sc, 10 * sc, 10 * sc, rgb(colore))
    pn.ell(x, y - 42 * sc, 8 * sc, 8 * sc, (255, 220, 70))


def fungo(pn, x, y, sc=1.0):
    pn.rett(x - 16 * sc, y - 50 * sc, x + 16 * sc, y, (250, 240, 225), r=10 * sc, ol=CONTORNO, olw=3)
    pn.d.chord([(x - 55 * sc) * pn.s, (y - 95 * sc) * pn.s, (x + 55 * sc) * pn.s, (y - 15 * sc) * pn.s], 180, 360, fill=CONTORNO)
    pn.d.chord([(x - 50 * sc) * pn.s, (y - 90 * sc) * pn.s, (x + 50 * sc) * pn.s, (y - 20 * sc) * pn.s], 180, 360, fill=(230, 60, 60))
    for dx, dy in ((-25, -65), (10, -78), (28, -60)):
        pn.ell(x + dx * sc, y + dy * sc, 7 * sc, 6 * sc, (255, 255, 255))


def sasso(pn, x, y, sc=1.0):
    pn.ell(x, y - 22 * sc, 55 * sc, 30 * sc, (160, 160, 170), ol=CONTORNO, olw=3)
    pn.ell(x - 12 * sc, y - 30 * sc, 30 * sc, 12 * sc, (190, 190, 200))


def casa(pn, x, y, sc=1.0, colore="#FFE1A8", tetto="#E8584F"):
    c, t = rgb(colore), rgb(tetto)
    pn.rett(x - 150 * sc, y - 230 * sc, x + 150 * sc, y, c, r=8, ol=CONTORNO, olw=4)
    pn.poly([(x - 185 * sc, y - 220 * sc), (x + 185 * sc, y - 220 * sc), (x, y - 380 * sc)], t, ol=CONTORNO, olw=4)
    pn.rett(x + 70 * sc, y - 360 * sc, x + 110 * sc, y - 280 * sc, (170, 100, 80), ol=CONTORNO, olw=3)
    pn.rett(x - 40 * sc, y - 120 * sc, x + 40 * sc, y, (150, 95, 60), r=30 * sc, ol=CONTORNO, olw=3)
    pn.ell(x + 22 * sc, y - 55 * sc, 6 * sc, 6 * sc, (255, 210, 80))
    for dx in (-100, 100):
        pn.rett(x + dx * sc - 35 * sc, y - 190 * sc, x + dx * sc + 35 * sc, y - 120 * sc, (160, 215, 245), r=6, ol=CONTORNO, olw=3)
        pn.linea([(x + dx * sc, y - 190 * sc), (x + dx * sc, y - 120 * sc)], CONTORNO, 3)


def staccionata(pn, x0, x1, y, sc=1.0):
    col = (240, 225, 200)
    pn.rett(x0, y - 70 * sc, x1, y - 55 * sc, col, ol=CONTORNO, olw=3)
    pn.rett(x0, y - 35 * sc, x1, y - 20 * sc, col, ol=CONTORNO, olw=3)
    x = x0 + 10
    while x < x1:
        pn.poly([(x, y), (x + 26 * sc, y), (x + 26 * sc, y - 95 * sc), (x + 13 * sc, y - 110 * sc), (x, y - 95 * sc)], col, ol=CONTORNO, olw=3)
        x += 70 * sc


def palma(pn, x, y, sc=1.0):
    pts = [(x - 15 * sc + math.sin(i / 6) * 40 * sc, y - i * 40 * sc) for i in range(10)]
    pn.linea(pts, CONTORNO, 46 * sc)
    pn.linea(pts, (170, 120, 70), 36 * sc)
    tx, ty = pts[-1]
    for a in (-160, -120, -60, -20, -90):
        t = math.radians(a)
        pn.poly([(tx, ty), (tx + math.cos(t - 0.25) * 110 * sc, ty + math.sin(t - 0.25) * 60 * sc + 40 * sc),
                 (tx + math.cos(t) * 190 * sc, ty + math.sin(t) * 80 * sc + 80 * sc),
                 (tx + math.cos(t + 0.25) * 110 * sc, ty + math.sin(t + 0.25) * 60 * sc + 40 * sc)], (70, 170, 80), ol=CONTORNO, olw=3)
    for dx in (-15, 15):
        pn.ell(tx + dx * sc, ty + 15 * sc, 16 * sc, 16 * sc, (130, 85, 50), ol=CONTORNO, olw=2)


def pupazzo_neve(pn, x, y, sc=1.0):
    for cy, r in ((-70, 75), (-185, 55)):
        pn.ell(x, y + cy * sc, r * sc, r * sc, (250, 252, 255), ol=CONTORNO, olw=4)
    pn.poly([(x, y - 190 * sc), (x + 60 * sc, y - 180 * sc), (x, y - 172 * sc)], (255, 140, 40))
    for dx in (-18, 18):
        pn.ell(x + dx * sc - 8, y - 205 * sc, 6 * sc, 6 * sc, CONTORNO)
    pn.rett(x - 45 * sc, y - 250 * sc, x + 45 * sc, y - 232 * sc, (40, 40, 60))
    pn.rett(x - 30 * sc, y - 320 * sc, x + 30 * sc, y - 240 * sc, (40, 40, 60), r=4)
    pn.rett(x - 55 * sc, y - 142 * sc, x + 55 * sc, y - 122 * sc, (220, 60, 60), r=8)


DECORI = {
    "albero": albero, "pino": lambda pn, x, y, sc=1.0, **k: albero(pn, x, y, sc, tipo="pino", **k),
    "melo": lambda pn, x, y, sc=1.0, **k: albero(pn, x, y, sc, tipo="mele", **k),
    "cespuglio": cespuglio, "fiore": fiore, "fungo": fungo, "sasso": sasso, "casa": casa,
    "palma": palma, "pupazzo_di_neve": pupazzo_neve,
}


# ------------------------------------------------------------------ scenario

class SfondoImmagine:
    """Scenario fatto da un'immagine (es. un ambiente disegnato o generato), adattata a tutto schermo."""

    def __init__(self, percorso, W, H, pavimento=0.9, neve=False, seme=1):
        im = Image.open(percorso).convert("RGB")
        k = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * k + 0.5), int(im.height * k + 0.5)), Image.LANCZOS)
        x0, y0 = (im.width - W) // 2, (im.height - H) // 2
        self.cielo = im.crop((x0, y0, x0 + W, y0 + H))
        self.terra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.nome = "immagine"
        self.ora = "giorno"
        self.W, self.H = W, H
        self.terra_y = int(pavimento * H if pavimento <= 1.5 else pavimento * H / 1080)
        rnd = random.Random(seme)
        self.neve = neve
        self.fiocchi = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(2, 6), rnd.uniform(0.04, 0.1),
                         rnd.uniform(0, 6.28)) for _ in range(160)]

    def anima_cielo(self, img, t):
        pass

    def anima_davanti(self, img, t):
        if self.neve:
            Scenario.anima_davanti(self, img, t)


class Scenario:
    def __init__(self, nome, ora, W, H, decori=(), seme=1):
        self.nome = nome if nome in SCENARI else "prato"
        self.ora = ora if ora in CIELI else "giorno"
        if self.nome == "spazio":
            self.ora = "notte"
        self.W, self.H = W, H
        self.terra_y = int(H * 0.86)
        self.seme = seme
        rnd = random.Random(seme)
        self.nuvole = [(rnd.uniform(0, 1.2), rnd.uniform(0.08, 0.32), rnd.uniform(0.7, 1.3), rnd.uniform(6, 14))
                       for _ in range(5)]
        self.stelle = [(rnd.uniform(0, 1), rnd.uniform(0, 0.55), rnd.uniform(0, 6.28), rnd.uniform(1.5, 4)) for _ in range(90)]
        self.fiocchi = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(2, 6), rnd.uniform(0.05, 0.12), rnd.uniform(0, 6.28)) for _ in range(140)]
        self.cielo = self._cielo()
        self.terra = self._terra(decori)

    # --- strati fissi
    def _cielo(self):
        W, H = self.W, self.H
        if self.nome in ("cameretta", "casa"):
            return self._interno()
        if self.nome == "spazio":
            return gradiente(W, H, "#0B0E2A", "#2B1E5C")
        a, b = CIELI[self.ora]
        return gradiente(W, H, a, b)

    def _interno(self):
        W, H = self.W, self.H
        parete = rgb("#FBE3C8" if self.nome == "casa" else "#CFE6F7")
        img = Image.new("RGB", (W * SS, H * SS), parete)
        pn = Pennello(img, W, SS)
        # carta da parati a pois
        for yy in range(30, self.terra_y - 60, 70):
            for xx in range(30 + (35 if (yy // 70) % 2 else 0), W, 70):
                pn.ell(xx, yy, 7, 7, chiaro(parete, 0.45))
        pn.rett(0, self.terra_y - 120, W, self.terra_y - 100, scuro(parete, 0.12))
        # finestra con cielo
        fx0, fy0, fx1, fy1 = W * 0.62, H * 0.12, W * 0.82, H * 0.45
        a, b = CIELI[self.ora]
        cielo = gradiente(int((fx1 - fx0) * SS), int((fy1 - fy0) * SS), a, b)
        pn.rett(fx0 - 14, fy0 - 14, fx1 + 14, fy1 + 14, (255, 255, 255), r=10, ol=CONTORNO, olw=4)
        img.paste(cielo, (int(fx0 * SS), int(fy0 * SS)))
        if self.ora == "notte":
            pn.ell(fx0 + 80, fy0 + 70, 32, 32, (255, 245, 200))
        else:
            pn.ell(fx0 + 90, fy0 + 160, 60, 26, (255, 255, 255))
        pn.rett((fx0 + fx1) / 2 - 7, fy0, (fx0 + fx1) / 2 + 7, fy1, (255, 255, 255))
        pn.rett(fx0, (fy0 + fy1) / 2 - 7, fx1, (fy0 + fy1) / 2 + 7, (255, 255, 255))
        # tende
        for x0, x1 in ((fx0 - 60, fx0 + 10), (fx1 - 10, fx1 + 60)):
            pn.poly([(x0, fy0 - 30), (x1, fy0 - 30), (x1 - 8, fy1 + 40), (x0 + 8, fy1 + 40)], (240, 110, 120), ol=CONTORNO, olw=3)
        # quadro
        pn.rett(W * 0.2, H * 0.15, W * 0.33, H * 0.36, (255, 210, 120), r=6, ol=CONTORNO, olw=4)
        pn.rett(W * 0.21, H * 0.17, W * 0.32, H * 0.34, (150, 210, 240))
        pn.poly([(W * 0.21, H * 0.34), (W * 0.25, H * 0.24), (W * 0.29, H * 0.34)], (110, 190, 100))
        pn.ell(W * 0.295, H * 0.21, 16, 16, (255, 220, 80))
        # mensola con giochi
        pn.rett(W * 0.04, H * 0.42, W * 0.16, H * 0.44, (180, 120, 80), ol=CONTORNO, olw=3)
        pn.ell(W * 0.07, H * 0.42 - 26, 26, 26, (240, 80, 80), ol=CONTORNO, olw=3)
        pn.rett(W * 0.1, H * 0.42 - 55, W * 0.14, H * 0.42, (90, 160, 230), r=4, ol=CONTORNO, olw=3)
        return img.resize((W, H), Image.LANCZOS)

    def _terra(self, decori):
        W, H = self.W, self.H
        img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        pn = Pennello(img, W, SS)
        gy = self.terra_y
        n = self.nome
        if n in ("cameretta", "casa"):
            pav = rgb("#D9A066" if n == "casa" else "#E3B27A")
            pn.rett(0, gy - 100, W, H + 10, pav)
            for i in range(0, W, 160):
                pn.linea([(i, gy - 100), (i - 60, H)], scuro(pav, 0.12), 3)
            pn.ell(W * 0.5, gy + 40, W * 0.3, 70, (250, 170, 190), ol=scuro((250, 170, 190), 0.2), olw=6)
            pn.ell(W * 0.5, gy + 40, W * 0.22, 45, (255, 205, 215))
        elif n == "spiaggia":
            pn.poly([(-10, gy - 110), (W + 10, gy - 140), (W + 10, H + 10), (-10, H + 10)], rgb("#F6DFA4"))
            for i in range(26):
                r = random.Random(i + self.seme)
                pn.ell(r.uniform(0, W), r.uniform(gy - 60, H), 5, 3, rgb("#E8C987"))
            palma(pn, W * 0.88, gy - 70, 1.1)
            for dx in (0.15, 0.6):
                pn.ell(W * dx, gy + 70, 22, 14, (255, 160, 170), ol=CONTORNO, olw=2)
        elif n == "spazio":
            pn.ell(W * 0.5, gy + 900, W * 0.9, 1000, rgb("#B9B4D8"), ol=CONTORNO, olw=5)
            for x, y, r in ((0.2, gy + 30, 50), (0.75, gy + 60, 70), (0.45, gy + 110, 35), (0.92, gy - 10, 30)):
                pn.ell(W * x, y, r, r * 0.45, rgb("#9C96C4"))
        else:
            if n == "neve":
                far, mid, ground = "#DDE8F5", "#EEF4FB", "#FFFFFF"
            elif n == "bosco":
                far, mid, ground = "#5E9E62", "#4E8F50", "#5DAA4E"
            else:
                far, mid, ground = "#A7DA8E", "#86CB6E", "#73C05C"
            collina(pn, W, gy - 260, 70, rgb(far), self.seme, 2, H)
            if n == "bosco":
                for i in range(9):
                    albero(pn, W * (i / 8) + 40 * (i % 2), gy - 120, 0.75, "#3F8445", "pino" if i % 2 else "tondo")
            if n == "neve":
                for i in range(6):
                    albero(pn, W * (i / 5) + 60, gy - 150, 0.6, "#5E9F8A", "pino")
            collina(pn, W, gy - 130, 45, rgb(mid), self.seme + 3, 3, H)
            pn.poly([(-10, gy - 40), (W + 10, gy - 70), (W + 10, H + 10), (-10, H + 10)], rgb(ground))
            r = random.Random(self.seme)
            if n in ("prato", "bosco"):
                for _ in range(40):
                    x, y = r.uniform(0, W), r.uniform(gy - 30, H - 10)
                    pn.linea([(x - 8, y), (x - 2, y - 16)], scuro(rgb(ground), 0.15), 4)
                    pn.linea([(x + 4, y), (x + 8, y - 14)], scuro(rgb(ground), 0.15), 4)
            if n == "prato":
                for i in range(14):
                    fiore(pn, r.uniform(0, W), r.uniform(gy - 20, H - 20), 0.9,
                          ["#FF7AA8", "#FFFFFF", "#FFD84A", "#B48BFF"][i % 4])
            if n == "neve":
                for _ in range(20):
                    pn.ell(r.uniform(0, W), r.uniform(gy, H), r.uniform(30, 80), 10, rgb("#E3ECF7"))
        # decorazioni richieste dalla scheda (sullo sfondo, dietro ai personaggi)
        for d in decori:
            f = DECORI.get(d.get("tipo"))
            if not f:
                continue
            kw = {"colore": d["colore"]} if "colore" in d and d["tipo"] not in ("pino", "melo", "palma") else {}
            f(pn, d.get("x", 0.5) * W, gy - 40 + d.get("y", 0), d.get("scala", 1.0), **kw)
        out = img.resize((W, H), Image.LANCZOS)
        if self.nome not in ("cameretta", "casa", "spazio"):
            out = tinta(out, TINTA_ORA[self.ora])
        return out

    # --- strati animati
    def anima_cielo(self, img, t):
        if self.nome in ("cameretta", "casa"):
            return
        d = ImageDraw.Draw(img, "RGBA")
        W, H = self.W, self.H
        if self.ora == "notte":
            for x, y, ph, r in self.stelle:
                a = 0.55 + 0.45 * math.sin(t * 2.2 + ph)
                rr = r * (0.7 + 0.3 * a)
                cx, cy = x * W, y * H
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 250, 220, int(255 * a)))
            if self.nome != "spazio":
                d.ellipse([W * 0.8 - 70, H * 0.16 - 70, W * 0.8 + 70, H * 0.16 + 70], fill=(255, 246, 200))
                d.ellipse([W * 0.8 - 35, H * 0.16 - 80, W * 0.8 + 95, H * 0.16 + 55], fill=mescola(CIELI["notte"][0], CIELI["notte"][1], 0.15) + (255,))
            else:
                # pianeta con anello
                cx, cy = W * 0.78, H * 0.25
                d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=(255, 150, 120))
                d.ellipse([cx - 60, cy - 80, cx + 20, cy - 40], fill=(255, 185, 160))
                d.arc([cx - 200, cy - 40, cx + 200, cy + 50], 0, 180, fill=(255, 220, 150), width=14)
        else:
            cx, cy = W * 0.86, H * 0.17
            col = (255, 214, 64) if self.ora == "giorno" else (255, 170, 90)
            for i in range(12):
                a = t * 0.4 + i * math.pi / 6
                p1 = (cx + math.cos(a) * 105, cy + math.sin(a) * 105)
                p2 = (cx + math.cos(a + 0.12) * 150, cy + math.sin(a + 0.12) * 150)
                p3 = (cx + math.cos(a - 0.12) * 150, cy + math.sin(a - 0.12) * 150)
                d.polygon([p1, p2, p3], fill=col + (170,))
            d.ellipse([cx - 92, cy - 92, cx + 92, cy + 92], fill=col)
            d.ellipse([cx - 60, cy - 66, cx - 10, cy - 30], fill=(255, 240, 160))
        if self.nome == "spazio":
            return
        for x, y, sc, v in self.nuvole:
            xx = ((x + t * v / W * 3) % 1.4 - 0.2) * W
            yy = y * H
            col = (255, 255, 255, 235) if self.ora != "notte" else (120, 130, 180, 200)
            for dx, dy, r in ((-70, 10, 55), (0, -15, 75), (75, 8, 55), (30, 25, 50), (-30, 25, 50)):
                rr = r * sc
                d.ellipse([xx + dx * sc - rr, yy + dy * sc - rr, xx + dx * sc + rr, yy + dy * sc + rr], fill=col)
        if self.nome == "spiaggia":
            gy = self.terra_y
            top = gy - 260
            colm = (70, 170, 220) if self.ora != "notte" else (40, 70, 130)
            d.rectangle([0, top, W, gy], fill=colm)
            for k in range(4):
                yb = top + 25 + k * 45
                pts = [(x, yb + 7 * math.sin(x / 60 + t * 2 + k)) for x in range(0, W + 30, 30)]
                d.line(pts, fill=(255, 255, 255, 140 - k * 25), width=5)

    def anima_davanti(self, img, t):
        if self.nome not in ("neve", "immagine"):
            return
        d = ImageDraw.Draw(img, "RGBA")
        W, H = self.W, self.H
        for x, y, r, v, ph in self.fiocchi:
            yy = ((y + t * v) % 1.05) * H
            xx = (x * W + math.sin(t * 1.3 + ph) * 25) % W
            rr = r * H / 1080
            d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=(255, 255, 255, 220))


def tinta(img, f):
    if f == (1, 1, 1):
        return img
    r, g, b, a = img.split()
    r = r.point(lambda v: int(v * f[0]))
    g = g.point(lambda v: int(v * f[1]))
    b = b.point(lambda v: int(v * f[2]))
    return Image.merge("RGBA", (r, g, b, a))


# ------------------------------------------------------------------ oggetti di scena (props che compaiono)

def oggetto(tipo, altezza=160):
    """Piccoli oggetti che i personaggi mostrano o trovano. Restituisce RGBA con base in basso al centro."""
    s = altezza / 160 * SS
    img = Image.new("RGBA", (int(260 * s), int(260 * s)), (0, 0, 0, 0))
    pn = Pennello(img, 260, s)
    cx, by = 130, 250
    if tipo == "mela":
        pn.ell(cx, by - 70, 70, 66, (230, 60, 60), ol=CONTORNO, olw=5)
        pn.ell(cx - 25, by - 95, 18, 14, (255, 140, 140))
        pn.linea([(cx, by - 132), (cx + 6, by - 160)], (120, 80, 40), 9)
        pn.ell(cx + 32, by - 150, 26, 12, (90, 180, 70), ol=CONTORNO, olw=3)
    elif tipo == "palla":
        pn.ell(cx, by - 80, 80, 80, (255, 90, 90), ol=CONTORNO, olw=5)
        pn.d.pieslice([(cx - 80) * s, (by - 160) * s, (cx + 80) * s, by * s], 300, 60, fill=(255, 220, 80))
        pn.d.pieslice([(cx - 80) * s, (by - 160) * s, (cx + 80) * s, by * s], 120, 240, fill=(80, 160, 240))
        pn.ell(cx - 30, by - 115, 18, 12, (255, 255, 255))
    elif tipo == "regalo":
        pn.rett(cx - 85, by - 140, cx + 85, by, (120, 110, 230), r=8, ol=CONTORNO, olw=5)
        pn.rett(cx - 95, by - 160, cx + 95, by - 125, (150, 140, 250), r=8, ol=CONTORNO, olw=5)
        pn.rett(cx - 15, by - 160, cx + 15, by, (255, 210, 80))
        pn.ell(cx - 35, by - 180, 38, 24, (255, 210, 80), ol=CONTORNO, olw=4)
        pn.ell(cx + 35, by - 180, 38, 24, (255, 210, 80), ol=CONTORNO, olw=4)
    elif tipo == "stella":
        pts = []
        for i in range(10):
            r = 95 if i % 2 == 0 else 42
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + math.cos(a) * r, by - 100 + math.sin(a) * r))
        pn.poly(pts, (255, 214, 64), ol=CONTORNO, olw=5)
        pn.ell(cx - 12, by - 110, 8, 10, CONTORNO)
        pn.ell(cx + 18, by - 110, 8, 10, CONTORNO)
    elif tipo == "torta":
        pn.rett(cx - 100, by - 110, cx + 100, by, (250, 200, 150), r=14, ol=CONTORNO, olw=5)
        pn.rett(cx - 100, by - 115, cx + 100, by - 75, (255, 150, 190), r=14)
        for dx in (-50, 0, 50):
            pn.rett(cx + dx - 7, by - 170, cx + dx + 7, by - 115, (130, 200, 255), r=3, ol=CONTORNO, olw=2)
            pn.ell(cx + dx, by - 180, 9, 14, (255, 190, 60))
    elif tipo == "libro":
        pn.rett(cx - 100, by - 120, cx + 100, by - 10, (240, 90, 90), r=10, ol=CONTORNO, olw=5)
        pn.rett(cx - 88, by - 110, cx + 88, by - 20, (255, 250, 235), r=6)
        pn.linea([(cx, by - 115), (cx, by - 15)], CONTORNO, 5)
    elif tipo == "fiore":
        fiore(pn, cx, by, 2.4, "#FF7AA8")
    elif tipo == "fungo":
        fungo(pn, cx, by, 1.6)
    elif tipo == "carota":
        pn.poly([(cx - 30, by - 150), (cx + 30, by - 150), (cx, by)], (255, 140, 40), ol=CONTORNO, olw=5)
        for a in (-0.4, 0, 0.4):
            pn.ell(cx + math.sin(a) * 30, by - 175, 12, 34, (90, 180, 70), ol=CONTORNO, olw=3)
    elif tipo == "cuore":
        pn.ell(cx - 42, by - 120, 50, 50, (240, 70, 110), ol=CONTORNO, olw=5)
        pn.ell(cx + 42, by - 120, 50, 50, (240, 70, 110), ol=CONTORNO, olw=5)
        pn.poly([(cx - 90, by - 105), (cx + 90, by - 105), (cx, by - 10)], (240, 70, 110), ol=CONTORNO, olw=5)
        pn.ell(cx - 42, by - 120, 50, 50, (240, 70, 110))
        pn.ell(cx + 42, by - 120, 50, 50, (240, 70, 110))
    elif tipo == "tazza":
        pn.rett(cx - 62, by - 120, cx + 62, by, (214, 48, 49), r=18, ol=CONTORNO, olw=5)
        pn.d.arc([(cx + 40) * s, (by - 100) * s, (cx + 105) * s, (by - 35) * s], 270, 90, fill=CONTORNO, width=int(26 * s))
        pn.d.arc([(cx + 45) * s, (by - 95) * s, (cx + 100) * s, (by - 40) * s], 270, 90, fill=(214, 48, 49), width=int(14 * s))
        pn.ell(cx, by - 120, 62, 14, (110, 60, 40), ol=CONTORNO, olw=4)
        pn.ell(cx - 14, by - 66, 16, 16, (255, 245, 235))
        pn.ell(cx + 14, by - 66, 16, 16, (255, 245, 235))
        pn.poly([(cx - 29, by - 62), (cx + 29, by - 62), (cx, by - 34)], (255, 245, 235))
        pn.rett(cx - 56, by - 112, cx - 40, by - 20, (236, 100, 100), r=8)
    elif tipo == "marshmallow":
        pn.rett(cx - 60, by - 90, cx + 60, by, (255, 250, 244), r=26, ol=CONTORNO, olw=5)
        pn.ell(cx, by - 88, 58, 16, (255, 255, 255))
        pn.ell(cx - 25, by - 50, 12, 20, (245, 232, 225))
    elif tipo == "sacchetto":
        pn.poly([(cx - 70, by), (cx + 70, by), (cx + 60, by - 150), (cx - 60, by - 150)], (226, 196, 150), ol=CONTORNO, olw=5)
        pn.poly([(cx - 60, by - 150), (cx + 60, by - 150), (cx + 50, by - 175), (cx - 50, by - 175)], (210, 178, 130), ol=CONTORNO, olw=4)
        pn.rett(cx - 34, by - 100, cx + 34, by - 60, (255, 250, 244), r=14, ol=CONTORNO, olw=3)
    elif tipo == "cannuccia":
        pn.poly([(cx - 8, by), (cx + 8, by), (cx + 30, by - 230), (cx + 14, by - 230)], (255, 255, 255), ol=CONTORNO, olw=3)
        for k in range(5):
            y0 = by - 20 - k * 44
            pn.poly([(cx - 6 + k * 4.4, y0), (cx + 8 + k * 4.4, y0), (cx + 10 + k * 4.4, y0 - 20), (cx - 4 + k * 4.4, y0 - 20)], (230, 60, 80))
    elif tipo == "sgabello":
        legno = (186, 120, 70)
        for dx in (-55, 55):
            pn.poly([(cx + dx - 10, by), (cx + dx + 10, by), (cx + dx * 0.7 + 8, by - 230), (cx + dx * 0.7 - 8, by - 230)], legno, ol=CONTORNO, olw=4)
        pn.rett(cx - 50, by - 110, cx + 50, by - 96, scuro(legno, 0.1), ol=CONTORNO, olw=3)
        pn.rett(cx - 78, by - 250, cx + 78, by - 225, legno, r=10, ol=CONTORNO, olw=4)
    elif tipo == "coperta":
        pn.rett(cx - 125, by - 120, cx + 125, by, (200, 50, 55), r=30, ol=CONTORNO, olw=5)
        for k in range(-100, 120, 50):
            pn.linea([(cx + k, by - 115), (cx + k, by - 5)], (240, 220, 210), 8)
        pn.linea([(cx - 120, by - 60), (cx + 120, by - 60)], (240, 220, 210), 8)
    else:  # aggiungi altri oggetti qui
        pn.ell(cx, by - 80, 80, 80, (200, 200, 200), ol=CONTORNO, olw=5)
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


OGGETTI = ("tazza", "marshmallow", "sacchetto", "cannuccia", "sgabello", "coperta", "mela", "palla", "regalo", "stella", "torta", "libro", "fiore", "fungo", "carota", "cuore")
