"""Personaggi "a ritagli": animano i disegni ORIGINALI della scheda del personaggio, senza ridisegnarli.

Ogni posa (fronte, cammina, corre, salta...) è un PNG ritagliato dalla scheda. Per ogni posa il file
`personaggio.json` indica le "ossa": testa, braccia, gambe, coda, orecchie, ognuna con il suo perno e la
zona del disegno che muove. A ogni fotogramma il disegno viene deformato in modo morbido (come le
marionette digitali dei cartoni): niente tagli visibili, il tratto resta quello della scheda.

Sulla posa di fronte si possono cambiare le espressioni (le teste della scheda vengono allineate e
sostituite) e il personaggio sbatte gli occhi.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

MARGINE = 0.35  # spazio attorno alla posa per le parti che si muovono


def _rgba(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255


def _allinea(base, testa, zona_y, scale=np.arange(0.84, 1.18, 0.01)):
    """Trova scala e posizione della testa `testa` sulla posa `base` (confronto dei disegni)."""
    def grigio(a, bianco=True):
        g = (a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11)
        return (g * a[..., 3] + (1 - a[..., 3])) if bianco else g
    q = 4
    B = cv2.resize(grigio(base[: int(base.shape[0] * zona_y)]), None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA)
    T0 = grigio(testa)
    migliore = (-2, None)
    for s in scale:
        T = cv2.resize(T0, None, fx=s / q, fy=s / q, interpolation=cv2.INTER_AREA)
        if T.shape[0] >= B.shape[0] or T.shape[1] >= B.shape[1]:
            continue
        r = cv2.matchTemplate(B.astype(np.float32), T.astype(np.float32), cv2.TM_CCOEFF_NORMED)
        _, v, _, pos = cv2.minMaxLoc(r)
        if v > migliore[0]:
            migliore = (v, (s, pos[0] * q, pos[1] * q))
    v, (s, x, y) = migliore
    # rifinitura a piena risoluzione
    T = cv2.resize(T0, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
    Bf = grigio(base).astype(np.float32)
    x0, y0 = max(0, x - 10), max(0, y - 10)
    x1, y1 = min(Bf.shape[1], x + T.shape[1] + 10), min(Bf.shape[0], y + T.shape[0] + 10)
    if x1 - x0 > T.shape[1] and y1 - y0 > T.shape[0]:
        r = cv2.matchTemplate(Bf[y0:y1, x0:x1], T, cv2.TM_CCOEFF_NORMED)
        _, v2, _, pos = cv2.minMaxLoc(r)
        x, y = x0 + pos[0], y0 + pos[1]
    return s, x, y, v


def _incolla(dst, src, x, y):
    """Sovrappone src (RGBA float) su dst in (x, y)."""
    h, w = src.shape[:2]
    X0, Y0 = max(0, x), max(0, y)
    X1, Y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    s = src[Y0 - y:Y1 - y, X0 - x:X1 - x]
    d = dst[Y0:Y1, X0:X1]
    a = s[..., 3:4]
    out_a = a + d[..., 3:4] * (1 - a)
    rgb = (s[..., :3] * a + d[..., :3] * d[..., 3:4] * (1 - a)) / np.maximum(out_a, 1e-6)
    dst[Y0:Y1, X0:X1, :3] = rgb
    dst[Y0:Y1, X0:X1, 3:4] = out_a


def _peso(zona, W, H, altre=None):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xx /= W
    yy /= H
    if "ellisse" in zona:
        cx, cy, rx, ry = zona["ellisse"]
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        w = np.clip((1.35 - d) / 0.35, 0, 1)
    elif "sopra" in zona:
        b = zona.get("banda", 0.05)
        w = np.clip((zona["sopra"] + b - yy) / (2 * b), 0, 1)
    elif "sotto" in zona:
        b = zona.get("banda", 0.05)
        w = np.clip((yy - zona["sotto"] + b) / (2 * b), 0, 1)
    else:
        w = np.ones((H, W), np.float32)
    if "x" in zona:  # limita orizzontalmente [x0, x1]
        x0, x1 = zona["x"]
        b = 0.04
        w *= np.clip((xx - x0 + b) / (2 * b), 0, 1) * np.clip((x1 + b - xx) / (2 * b), 0, 1)
    w = w * w * (3 - 2 * w)  # morbido
    return w.astype(np.float32)


class Personaggio:
    def __init__(self, cartella):
        self.dir = Path(cartella)
        self.cfg = json.loads((self.dir / "personaggio.json").read_text(encoding="utf-8"))
        self.pose = self.cfg["pose"]
        rif = self.pose[self.cfg.get("riferimento", "fronte")]
        self.h_rif = Image.open(self.dir / rif["file"]).height * rif.get("scala", 1.0)
        self._varianti = {}

    # ---------------------------------------------------------- espressioni (solo pose con "teste")
    def _immagine_posa(self, posa, espressione):
        chiave = (posa, espressione)
        if chiave in self._varianti:
            return self._varianti[chiave]
        p = self.pose[posa]
        base = _rgba(self.dir / p["file"])
        te = p.get("teste")
        if not te or not espressione or espressione == te.get("propria"):
            self._varianti[chiave] = base
            return base
        cache = self.dir / "varianti" / f"{posa}@{espressione}.png"
        if cache.exists():
            img = _rgba(cache)
            self._varianti[chiave] = img
            return img
        img = base.copy()
        H, W = base.shape[:2]
        collo = te["collo"]
        if espressione == "occhi_chiusi":
            # banda degli occhi presa dalla testa "assonnata", sulla faccia della posa
            nome_t = te.get("chiusi", "assonnato")
        else:
            nome_t = espressione
        f = self.dir / f"testa_{nome_t}.png"
        if not f.exists():
            self._varianti[chiave] = base
            return base
        testa = _rgba(f)
        s, x, y, voto = _allinea(base, testa, collo + 0.08)
        t = cv2.resize(testa, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        if espressione == "occhi_chiusi":
            y0, y1 = te.get("banda_occhi", [0.38, 0.64])
            hh, ww = t.shape[:2]
            yy = np.arange(hh)[:, None] / hh
            xx = np.arange(ww)[None, :] / ww
            m = (np.clip((yy - y0) / 0.04, 0, 1) * np.clip((y1 - yy) / 0.04, 0, 1) *
                 np.clip((xx - 0.1) / 0.05, 0, 1) * np.clip((0.9 - xx) / 0.05, 0, 1))
            t = t.copy()
            t[..., 3] *= m
            _incolla(img, t, x, y)
        else:
            # toglie la testa vecchia dove la nuova non arriva (ma non la coda) e mette la nuova
            nuova = np.zeros((H, W), np.float32)
            hh, ww = t.shape[:2]
            X1, Y1 = min(W, x + ww), min(H, y + hh)
            nuova[max(0, y):Y1, max(0, x):X1] = t[max(0, -y):Y1 - y, max(0, -x):X1 - x, 3]
            nuova = cv2.dilate(nuova, np.ones((5, 5), np.uint8))
            sopra = _peso({"sopra": collo, "banda": 0.015}, W, H)
            if "coda" in p.get("ossa", {}):
                sopra *= 1 - _peso(p["ossa"]["coda"]["zona"], W, H)
            img[..., 3] *= 1 - sopra * (1 - np.clip(nuova, 0, 1))
            _incolla(img, t, x, y)
        cache.parent.mkdir(exist_ok=True)
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").save(cache)
        self._varianti[chiave] = img
        return img

    # ---------------------------------------------------------- preparazione a una data altezza
    @lru_cache(maxsize=256)
    def _preparata(self, posa, espressione, altezza_px):
        p = self.pose[posa]
        src = self._immagine_posa(posa, espressione)
        k = altezza_px / self.h_rif * p.get("scala", 1.0)
        h, w = src.shape[:2]
        W, H = max(2, int(w * k)), max(2, int(h * k))
        im = cv2.resize(src, (W, H), interpolation=cv2.INTER_AREA)
        mx, my = int(W * MARGINE), int(H * MARGINE)
        tela = np.zeros((H + 2 * my, W + 2 * mx, 4), np.float32)
        tela[my:my + H, mx:mx + W] = im
        tela[..., :3] *= tela[..., 3:4]  # premoltiplicato: bordi puliti nella deformazione
        ossa = []
        for nome, o in p.get("ossa", {}).items():
            w = np.zeros(tela.shape[:2], np.float32)
            w[my:my + H, mx:mx + W] = _peso(o["zona"], W, H)
            # la zona "allargata" serve per le parti che si spostano fuori dal disegno
            w = cv2.GaussianBlur(w, (0, 0), max(2, W * 0.015))
            perno = (mx + o["perno"][0] * W, my + o["perno"][1] * H)
            ossa.append((nome, w, perno))
        piedi = (mx + p["piedi"][0] * W, my + p["piedi"][1] * H)
        yy, xx = np.mgrid[0:tela.shape[0], 0:tela.shape[1]].astype(np.float32)
        return tela, ossa, piedi, xx, yy

    def immagine(self, posa, espressione=None, angoli=None, altezza_px=400, verso=None, sposta=None):
        """RGBA (PIL) e punto dei piedi. `angoli`: gradi per osso (+ = orario). `verso` -1/1 = guarda a sx/dx."""
        if posa not in self.pose:
            posa = self.cfg.get("riferimento", "fronte")
        tela, ossa, piedi, xx, yy = self._preparata(posa, espressione, int(altezza_px))
        angoli = angoli or {}
        sposta = sposta or {}
        mx = xx.copy()
        my = yy.copy()
        for nome, w, (cx, cy) in ossa:
            a = angoli.get(nome, 0.0)
            tx, ty = sposta.get(nome, (0.0, 0.0))
            if abs(a) < 0.05 and not tx and not ty:
                continue
            r = math.radians(-a)
            c, s = math.cos(r), math.sin(r)
            dx = xx - cx
            dy = yy - cy
            sx = c * dx - s * dy + cx - tx * altezza_px
            sy = s * dx + c * dy + cy - ty * altezza_px
            mx += w * (sx - xx)
            my += w * (sy - yy)
        out = cv2.remap(tela, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        a = out[..., 3:4]
        out[..., :3] = out[..., :3] / np.maximum(a, 1e-4)
        img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")
        fx, fy = piedi
        vp = self.pose[posa].get("verso", 0)
        if verso and vp and verso != vp:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
            fx = img.width - fx
        return img, (fx, fy)

    def verso_posa(self, posa):
        return self.pose.get(posa, {}).get("verso", 0)

    def ha_posa(self, posa):
        return posa in self.pose
