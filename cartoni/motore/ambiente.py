"""Ambiente vivo: anima gli elementi di uno sfondo disegnato senza deformarlo.

Ogni scena può avere una lista `ambiente` di voci. Tipi:
  finestra  {"zona":[x0,y0,x1,y1], "fiocchi":140}   neve che cade solo sui vetri (cielo, neve, alberi lontani)
  fuoco     {"zona":[x0,y0,x1,y1], "forza":1}       le fiamme disegnate "leccano" verso l'alto e pulsano
  ondeggia  {"zona":[...], "perno":"alto"|"basso", "ampiezza":4, "vel":1}   piante, tende, erba mosse dall'aria
  acqua     {"zona":[...], "ampiezza":3}            increspature orizzontali con riflessi che scorrono
  nuvole    {"zona":[...], "vel":8}                 la zona di cielo scorre lentamente in orizzontale (in loop)
  luce      {"x","y","r","forza":0.25,"colore":[255,190,110],"sopra":false}   alone che tremola (lanterne, camino);
            con "sopra": true illumina anche i personaggi (luce del fuoco sulla scena)
  lucine    {"punti":[[x,y],...], "r":22}           lucine che brillano una alla volta
  vapore    {"x","y"} oppure {"oggetto":"<id>", "alto":0.1}   fili di vapore che salgono (tazze, bollitori)
  polvere   {"zona":[...], "n":40}                  pulviscolo che fluttua nella luce
Le coordinate sono in pixel del fotogramma 1920x1080.
"""
import math
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _rumore(t, seme, vel=1.0):
    """Tremolio morbido tra -1 e 1 (somma di sinusoidi non armoniche: niente scatti casuali)."""
    s = seme * 1.7
    return (0.5 * math.sin(t * 7.3 * vel + s) + 0.3 * math.sin(t * 13.1 * vel + s * 2.1)
            + 0.2 * math.sin(t * 3.7 * vel + s * 0.6))


def _bordo(h, w, f=0.18):
    """Peso che sfuma a 0 sui bordi della zona: la deformazione non crea strappi."""
    fy = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / max(1, h * f), 0, 1)
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / max(1, w * f), 0, 1)
    fy = 0.5 - 0.5 * np.cos(np.pi * fy)
    fx = 0.5 - 0.5 * np.cos(np.pi * fx)
    return (fy[:, None] * fx[None, :]).astype(np.float32)


def _alone(r, colore):
    """Alone radiale morbido (float, 0..1 * colore)."""
    d = int(r * 2) + 1
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    q = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    a = np.clip(1 - q, 0, 1) ** 2.2
    return a[..., None] * (np.array(colore, np.float32) / 255.0)[None, None, :]


class Ambiente:
    def __init__(self, voci, sfondo, W, H, seme=1, scala=1.0):
        self.W, self.H = W, H
        self.voci = []
        # le coordinate delle voci sono in pixel 1920x1080: le porto alla risoluzione di lavoro
        voci = [self._scala(dict(v), scala) for v in (voci or [])] if scala != 1 else voci
        base = np.asarray(sfondo.convert("RGB"), np.float32)
        rnd = random.Random(seme * 31 + 7)
        for k, v in enumerate(voci or []):
            v = dict(v)
            v["_k"] = k + seme * 10
            tipo = v.get("tipo")
            if "zona" in v:
                x0, y0, x1, y1 = [int(c) for c in v["zona"]]
                x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
                v["zona"] = (x0, y0, x1, y1)
                h, w = y1 - y0, x1 - x0
                yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
                v["_xx"], v["_yy"] = xx, yy
                v["_bordo"] = _bordo(h, w)
            if tipo == "finestra":
                x0, y0, x1, y1 = v["zona"]
                p = base[y0:y1, x0:x1]
                r, g, b = p[..., 0], p[..., 1], p[..., 2]
                # vetro = cielo, neve e alberi lontani; esclusi legno, foglie, tende, lanterne e contorni
                m = ((b >= r - 10) & (r + g + b > 150)).astype(np.uint8) * 255
                m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                m = cv2.erode(m, np.ones((3, 3), np.uint8))
                v["_vetro"] = cv2.GaussianBlur(m, (0, 0), 0.8).astype(np.float32) / 255.0
                n = int(v.get("fiocchi", 140))
                v["_fiocchi"] = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.choice([1.4, 1.8, 2.3, 3.0, 3.6]),
                                  rnd.uniform(0, 6.28)) for _ in range(n)]
            elif tipo == "fuoco":
                x0, y0, x1, y1 = v["zona"]
                p = base[y0:y1, x0:x1]
                r, g, b = p[..., 0], p[..., 1], p[..., 2]
                fiamma = ((r > 200) & (g > 90) & (b < 150)).astype(np.float32)
                v["_fiamma"] = cv2.GaussianBlur(fiamma, (0, 0), 3)
            elif tipo == "luce":
                v["_alone"] = _alone(float(v.get("r", 120)), v.get("colore", [255, 190, 110]))
            elif tipo == "lucine":
                r = float(v.get("r", 22))
                v["_alone"] = _alone(r, v.get("colore", [255, 210, 120]))
                v["_fasi"] = [rnd.uniform(0, 6.28) for _ in v["punti"]]
            elif tipo == "polvere":
                x0, y0, x1, y1 = v["zona"]
                v["_granelli"] = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.6))
                                  for _ in range(int(v.get("n", 40)))]
            elif tipo == "vapore":
                v["_fili"] = [(rnd.uniform(0, 1), rnd.uniform(-1, 1)) for _ in range(int(v.get("fili", 3)))]
            self.voci.append(v)

    @staticmethod
    def _scala(v, k):
        for c in ("x", "y", "r", "ampiezza"):
            if isinstance(v.get(c), (int, float)):
                v[c] = v[c] * k
        if "zona" in v:
            v["zona"] = [c * k for c in v["zona"]]
        if "punti" in v:
            v["punti"] = [[p[0] * k, p[1] * k] for p in v["punti"]]
        if v.get("tipo") == "vapore" and not v.get("oggetto"):
            v["scala"] = v.get("scala", 1.0) * k
        return v

    # ------------------------------------------------------------- sotto i personaggi
    def sotto(self, img, t):
        if not self.voci:
            return img
        arr = None
        for v in self.voci:
            tipo = v.get("tipo")
            if tipo in ("ondeggia", "fuoco", "acqua", "nuvole"):
                if arr is None:
                    arr = np.asarray(img.convert("RGB")).copy()
                self._deforma(arr, v, t)
        if arr is not None:
            img = Image.fromarray(arr)
        for v in self.voci:
            tipo = v.get("tipo")
            if tipo == "finestra":
                self._neve_vetro(img, v, t)
        luci = [v for v in self.voci if (v.get("tipo") == "luce" and not v.get("sopra")) or v.get("tipo") == "lucine"]
        if luci:
            img = self._luci(img, luci, t)
        return img

    def _deforma(self, arr, v, t):
        x0, y0, x1, y1 = v["zona"]
        h, w = y1 - y0, x1 - x0
        xx, yy, bordo = v["_xx"], v["_yy"], v["_bordo"]
        A = float(v.get("ampiezza", 4))
        vel = float(v.get("vel", 1.0))
        k = v["_k"]
        tipo = v["tipo"]
        if tipo == "ondeggia":
            # più lontano dal perno = più movimento (piante appese: perno in alto; piante in vaso: in basso)
            if v.get("perno", "basso") == "alto":
                leva = yy / max(1, h)
            else:
                leva = 1 - yy / max(1, h)
            leva = leva ** 1.3
            onda = (np.sin(t * 1.6 * vel + k + yy * 0.012) * 0.7
                    + np.sin(t * 2.9 * vel + k * 1.3 + xx * 0.02) * 0.3)
            dx = A * leva * onda * bordo
            dy = 0.35 * A * leva * np.sin(t * 2.2 * vel + k + xx * 0.03) * bordo
        elif tipo == "fuoco":
            su = 1 - yy / max(1, h)  # le punte delle fiamme si muovono di più
            dx = A * (0.4 + su) * np.sin(yy * 0.09 + t * 9.0 * vel + k) * bordo
            dy = A * 1.4 * (0.3 + su) * (0.5 + 0.5 * np.sin(xx * 0.07 - t * 11.0 * vel + k)) * bordo
        elif tipo == "acqua":
            dx = A * np.sin(yy * 0.25 + t * 2.0 * vel + k) * bordo
            dy = 0.5 * A * np.sin(xx * 0.04 + t * 1.5 * vel) * bordo
        else:  # nuvole: scorrimento lento e continuo, con il bordo che rientra dall'altro lato
            sp = (t * float(v.get("vel", 8))) % w
            mx = (xx - sp) % w
            pezzo = arr[y0:y1, x0:x1].copy()
            mov = cv2.remap(pezzo, mx.astype(np.float32), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            a = bordo[..., None]
            arr[y0:y1, x0:x1] = (mov * a + pezzo * (1 - a)).astype(np.uint8)
            return
        pezzo = arr[y0:y1, x0:x1].copy()
        mov = cv2.remap(pezzo, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32),
                        cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if tipo == "fuoco":
            f = v["_fiamma"][..., None]
            luce = 1 + 0.12 * float(v.get("forza", 1)) * _rumore(t, k, 1.2)
            mov = np.clip(mov.astype(np.float32) * (1 + (luce - 1) * f), 0, 255)
        if tipo == "acqua":
            riflesso = (np.sin(xx * 0.05 - t * 1.8 + yy * 0.3) > 0.93) * bordo * 40
            mov = np.clip(mov.astype(np.float32) + riflesso[..., None], 0, 255)
        arr[y0:y1, x0:x1] = mov.astype(np.uint8)

    def _neve_vetro(self, img, v, t):
        x0, y0, x1, y1 = v["zona"]
        w, h = x1 - x0, y1 - y0
        strato = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(strato)
        for (fx, fy, r, ph) in v["_fiocchi"]:
            vel = 18 + r * 16  # i fiocchi grandi (più vicini) cadono più veloci: profondità
            y = (fy * (h + 20) + t * vel) % (h + 20) - 10
            x = (fx * w + math.sin(t * 0.9 + ph) * (6 + r * 3) + t * 6) % w
            d.ellipse([x - r, y - r, x + r, y + r], fill=int(150 + r * 28))
        strato = strato.filter(ImageFilter.GaussianBlur(0.7))
        a = np.asarray(strato, np.float32) / 255.0 * v["_vetro"]
        reg = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB"), np.float32)
        reg = reg * (1 - a[..., None]) + 255 * a[..., None]
        img.paste(Image.fromarray(reg.astype(np.uint8)), (x0, y0))

    def _luci(self, img, voci, t):
        arr = np.asarray(img.convert("RGB"), np.float32)
        for v in voci:
            if v["tipo"] == "luce":
                f = float(v.get("forza", 0.25)) * (1 + 0.25 * _rumore(t, v["_k"], float(v.get("vel", 1))))
                self._aggiungi(arr, v["_alone"], v["x"], v["y"], f)
            else:
                for (p, ph) in zip(v["punti"], v["_fasi"]):
                    f = float(v.get("forza", 0.35)) * (0.65 + 0.35 * math.sin(t * 2.3 + ph))
                    self._aggiungi(arr, v["_alone"], p[0], p[1], f)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    def _aggiungi(self, arr, alone, x, y, f):
        r = alone.shape[0] // 2
        H, W = arr.shape[:2]
        ax0, ay0 = int(x) - r, int(y) - r
        bx0, by0 = max(0, ax0), max(0, ay0)
        bx1, by1 = min(W, ax0 + alone.shape[1]), min(H, ay0 + alone.shape[0])
        if bx1 <= bx0 or by1 <= by0:
            return
        g = alone[by0 - ay0:by1 - ay0, bx0 - ax0:bx1 - ax0]
        reg = arr[by0:by1, bx0:bx1]
        # "screen": schiarisce senza bruciare i bianchi
        arr[by0:by1, bx0:bx1] = 255 - (255 - reg) * (1 - g * f)

    # ------------------------------------------------------------- sopra i personaggi
    def sopra(self, img, t, oggetti=None):
        oggetti = oggetti or {}
        for v in self.voci:
            tipo = v.get("tipo")
            if tipo == "vapore":
                if v.get("oggetto"):
                    pos = oggetti.get(v["oggetto"])
                    if not pos:
                        continue
                    x, y = pos[0], pos[1] + float(v.get("alto", 0.0)) * pos[2]
                    scala = pos[2] / 120.0 * float(v.get("scala", 1.0))
                else:
                    x, y, scala = v["x"], v["y"], float(v.get("scala", 1.0))
                if v.get("da") is not None and t < v["da"]:
                    continue
                if v.get("a") is not None and t > v["a"]:
                    continue
                self._vapore(img, v, t, x, y, scala)
            elif tipo == "polvere":
                d = ImageDraw.Draw(img, "RGBA")
                x0, y0, x1, y1 = v["zona"]
                for (gx, gy, ph, r) in v["_granelli"]:
                    x = x0 + (gx - x0 + math.sin(t * 0.3 + ph) * 30 + t * 4) % (x1 - x0)
                    y = y0 + (gy - y0 + math.sin(t * 0.21 + ph * 2) * 20 - t * 3) % (y1 - y0)
                    a = int(70 + 60 * math.sin(t * 1.1 + ph))
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 200, max(0, a)))
        luci = [v for v in self.voci if v.get("tipo") == "luce" and v.get("sopra")]
        if luci:
            img = self._luci(img, luci, t)
        return img

    def _vapore(self, img, v, t, x, y, scala):
        w, h = int(140 * scala) + 8, int(260 * scala) + 8
        strato = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(strato)
        for i, (ph, lato) in enumerate(v["_fili"]):
            for j in range(9):
                # ogni sbuffo nasce in basso, sale, si allarga e svanisce: ciclo continuo e sfasato
                u = ((t * 0.45 + ph + j / 9.0) % 1.0)
                yy = h - 6 - u * (h - 20)
                xx = w / 2 + lato * 12 * scala + math.sin(u * 5.0 + t * 1.3 + i * 2) * 16 * scala * u
                r = (8 + 22 * u) * scala
                a = int(200 * math.sin(math.pi * min(1, u * 1.15)) * (1 - u) ** 0.5)
                d.ellipse([xx - r, yy - r * 1.2, xx + r, yy + r * 1.2], fill=max(0, a))
        strato = strato.filter(ImageFilter.GaussianBlur(4 * scala + 1))
        bianco = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        bianco.putalpha(strato)
        img.paste(bianco, (int(x - w / 2), int(y - h)), bianco)
