"""Animazione "a pezzi" (cut-out) dei personaggi fatti con i disegni originali.

Ogni vista del personaggio (es. "lato", "fronte") viene smontata in pezzi rigidi: corpo, testa,
braccia, gambe, coda. I pezzi ruotano sulle loro articolazioni (come le marionette di carta dei
cartoni animati) invece di deformare un unico disegno: così le camminate hanno passi veri, la coda
segue il corpo, le braccia oscillano, la testa si inclina.

Il file `rig.json` nella cartella del personaggio descrive i pezzi:

{
  "lato": {
    "posa": "lato",                  # posa di personaggio.json da cui prendere il disegno
    "corpo": [[x, y], ...],          # sagoma del corpo (frazioni della larghezza/altezza del disegno)
    "pezzi": {
      "testa":   {"poligono": [...], "perno": [x, y], "z": 5},
      "gamba_v": {"poligono": [...], "perno": [x, y], "z": 4},          # gamba vicina
      "gamba_l": {"copia": "gamba_v", "sposta": [dx, dy], "scurisci": 0.82, "z": -1},  # gamba lontana
      ...
    }
  }
}

Il corpo è sempre il pezzo "corpo" (z 0); gli altri pezzi sono figli del corpo.
Sotto i pezzi tolti il corpo viene ricostruito (riempito col colore vicino), così quando un pezzo
ruota non si vedono buchi.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

MARGINE = 0.45


def _maschera(poli, W, H, sfuma=1.2):
    m = np.zeros((H, W), np.uint8)
    pts = np.array([[x * W, y * H] for x, y in poli], np.float32)
    cv2.fillPoly(m, [np.round(pts * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    m = m.astype(np.float32) / 255
    if sfuma:
        m = cv2.GaussianBlur(m, (0, 0), sfuma)
    return m


def _riempi_sotto(rgb, alpha, buco, dentro):
    """Ricostruisce il corpo sotto i pezzi tolti: colore del pelo vicino, senza contorni scuri."""
    rgb8 = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    # i contorni scuri non devono "colare" nel riempimento: li tratto come parte del buco
    lum = rgb8.mean(2)
    scuro = (lum < 70).astype(np.uint8)
    vicino = cv2.dilate((buco > 0.02).astype(np.uint8), np.ones((25, 25), np.uint8))
    m = ((buco > 0.02) | (scuro & vicino & (dentro > 0.5)) | ((alpha < 0.95) & (dentro > 0.02))).astype(np.uint8) * 255
    piccolo = 0.25
    small = cv2.resize(rgb8, None, fx=piccolo, fy=piccolo, interpolation=cv2.INTER_AREA)
    ms = cv2.resize(m, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
    ms = cv2.dilate(ms, np.ones((3, 3), np.uint8))
    f = cv2.inpaint(small, ms, 6, cv2.INPAINT_TELEA)
    f = cv2.resize(f, (rgb8.shape[1], rgb8.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    # il pelo ricostruito non deve prendere colori estranei (guance chiare, contorni): resta vicino al colore del corpo
    sano = (dentro > 0.9) & (m == 0) & (alpha > 0.95)
    if sano.sum() > 100:
        med = np.median(rgb[sano], axis=0)
        dist = np.linalg.norm(f - med, axis=2)
        w = np.clip((dist - 0.12) / 0.15, 0, 1)[..., None]
        f = f * (1 - w) + med * w
    k = (m > 0).astype(np.float32)
    k = cv2.GaussianBlur(k, (0, 0), 1.5)
    out = rgb * (1 - k[..., None]) + f * k[..., None]
    return out


class Rig:
    def __init__(self, personaggio, cfg):
        """`personaggio`: motore.ritagli.Personaggio (per il disegno e le espressioni)."""
        self.P = personaggio
        self.cfg = cfg
        self.posa = cfg["posa"]
        self.pose_cfg = personaggio.pose[self.posa]
        self.verso = self.pose_cfg.get("verso", 0)

    # ------------------------------------------------------------------ smontaggio (alla risoluzione originale)
    @lru_cache(maxsize=16)
    def _pezzi(self, espressione):
        src = self.P._immagine_posa(self.posa, espressione).astype(np.float32)  # RGBA 0..1, non premoltiplicato
        H, W = src.shape[:2]
        rgb, a = src[..., :3].copy(), src[..., 3].copy()
        dentro = _maschera(self.cfg["corpo"], W, H, 0.8)
        pezzi = {}
        buco = np.zeros((H, W), np.float32)
        for nome, p in self.cfg["pezzi"].items():
            if "copia" in p:
                continue
            m = _maschera(p["poligono"], W, H) * a
            pezzi[nome] = dict(rgb=rgb.copy(), a=m, perno=p["perno"], z=p.get("z", 1),
                               padre=p.get("padre", "corpo"), mano=p.get("mano"))
            if not p.get("sopra", False):  # "sopra": il pezzo resta disegnato anche nel corpo
                mb = cv2.dilate((m > 0.25).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
                buco = np.maximum(buco, mb)
        # "stacca": la parte del padre che appartiene solo al figlio (es. le orecchie sopra la testa);
        # il resto del poligono del figlio resta anche nel padre, così all'attacco non si apre nessun buco
        for nome, p in self.cfg["pezzi"].items():
            if "stacca" in p and nome in pezzi and pezzi[nome]["padre"] in pezzi:
                pezzi[pezzi[nome]["padre"]]["a"] *= 1 - _maschera(p["stacca"], W, H)
        # pixel del disegno fuori dal corpo che nessun pezzo ha preso: vanno al pezzo più vicino
        if pezzi:
            presi = np.max([p["a"] for p in pezzi.values()], axis=0)
            togliere = np.zeros((H, W), np.float32)
            for poli in self.cfg.get("togli", []):
                togliere = np.maximum(togliere, _maschera(poli, W, H))
            resto = (a > 0.03) & (dentro < 0.5) & (presi < 0.2) & (togliere < 0.5)
            if resto.any():
                nomi = list(pezzi)
                dist = np.stack([cv2.distanceTransform((pezzi[n]["a"] < 0.25).astype(np.uint8), cv2.DIST_L2, 5)
                                 for n in nomi])
                scelto = dist.argmin(0)
                for i, n in enumerate(nomi):
                    agg = resto & (scelto == i) & (dist[i] < H * 0.05)
                    if agg.any():
                        pezzi[n]["a"] = np.maximum(pezzi[n]["a"], a * agg)
                        buco = np.maximum(buco, agg.astype(np.float32))
        for poli in self.cfg.get("togli", []):  # parti del disegno da eliminare (es. la gamba lontana, rifatta come copia)
            buco = np.maximum(buco, (_maschera(poli, W, H) > 0.25).astype(np.float32))
        # corpo: tolgo i pezzi; dentro la sagoma ricostruisco il pelo, fuori diventa trasparente
        corpo_rgb = _riempi_sotto(rgb, a, buco * dentro, dentro)
        corpo_rgb = np.where((a < 0.95)[..., None] & (buco * dentro < 0.02)[..., None], rgb, corpo_rgb)
        # dove ho tolto un pezzo che copriva il bordo del corpo, ridisegno il contorno
        bordo = np.zeros((H, W), np.uint8)
        pts = np.array([[x * W, y * H] for x, y in self.cfg["corpo"]], np.int32)
        spess = max(2, int(H * self.cfg.get("spessore_contorno", 0.007)))
        cv2.polylines(bordo, [pts], True, 255, spess, cv2.LINE_AA)
        vicino = cv2.dilate((buco > 0.3).astype(np.uint8), np.ones((spess * 2 + 1, spess * 2 + 1), np.uint8))
        bordo = bordo.astype(np.float32) / 255 * vicino
        col = np.array(self.cfg.get("colore_contorno", [0.25, 0.1, 0.04]), np.float32)
        corpo_rgb = corpo_rgb * (1 - bordo[..., None]) + col * bordo[..., None]
        corpo_a = a * (1 - buco * (1 - dentro))
        corpo_a = np.where(buco > 0.5, np.maximum(corpo_a, dentro * a), corpo_a)
        pezzi["corpo"] = dict(rgb=corpo_rgb, a=np.clip(corpo_a, 0, 1), perno=self.cfg.get("perno_corpo", [0.5, 0.9]),
                              z=0, padre=None, mano=None)
        # pezzi copiati (es. la gamba lontana = la gamba vicina un po' spostata e più scura)
        for nome, p in self.cfg["pezzi"].items():
            if "copia" not in p:
                continue
            o = pezzi[p["copia"]]
            dx, dy = p.get("sposta", [0, 0])
            M = np.float32([[1, 0, dx * W], [0, 1, dy * H]])
            rgb2 = cv2.warpAffine(o["rgb"], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            a2 = cv2.warpAffine(o["a"], M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
            rgb2 = rgb2 * p.get("scurisci", 0.8)
            px, py = o["perno"]
            mn = o.get("mano")
            pezzi[nome] = dict(rgb=rgb2, a=a2, perno=[px + dx, py + dy], z=p.get("z", -1),
                               padre=p.get("padre", "corpo"), mano=[mn[0] + dx, mn[1] + dy] if mn else None)
        return pezzi, W, H

    # ------------------------------------------------------------------ pezzi alla misura richiesta (ritagliati)
    @lru_cache(maxsize=64)
    def _scala(self, espressione, altezza_px):
        pezzi, W, H = self._pezzi(espressione)
        k = altezza_px / self.P.h_rif * self.pose_cfg.get("scala", 1.0)
        out = {}
        for nome, p in pezzi.items():
            a = p["a"]
            ys, xs = np.nonzero(a > 0.003)
            if len(xs) == 0:
                continue
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            pre = np.dstack([p["rgb"][y0:y1, x0:x1] * a[y0:y1, x0:x1, None], a[y0:y1, x0:x1]])
            w, h = max(1, int((x1 - x0) * k)), max(1, int((y1 - y0) * k))
            pre = cv2.resize(pre, (w, h), interpolation=cv2.INTER_AREA)
            out[nome] = dict(img=pre, ox=x0 * k, oy=y0 * k, perno=(p["perno"][0] * W * k, p["perno"][1] * H * k),
                             z=p["z"], padre=p["padre"],
                             mano=(p["mano"][0] * W * k, p["mano"][1] * H * k) if p.get("mano") else None)
        piedi = self.pose_cfg.get("piedi", [0.5, 0.98])
        return out, (W * k, H * k), (piedi[0] * W * k, piedi[1] * H * k)

    # ------------------------------------------------------------------ disegno
    def immagine(self, angoli=None, espressione=None, altezza_px=400, verso=None, corpo=None):
        """angoli: gradi per pezzo (+ = orario), relativi al padre.
        corpo: dict(rot=gradi attorno ai piedi, sx, sy = schiacciamento attorno ai piedi, dx, dy in frazioni d'altezza).
        Restituisce (PIL RGBA, (fx, fy) piedi, {pezzo: (x, y) della mano}) — le coordinate sono nell'immagine."""
        angoli = angoli or {}
        corpo = corpo or {}
        pezzi, (W, H), (fx, fy) = self._scala(espressione, int(altezza_px))
        mx, my = int(W * MARGINE), int(H * MARGINE)
        CW, CH = int(W + 2 * mx), int(H + 2 * my)
        # matrice del corpo: schiacciamento e rotazione attorno ai piedi, poi spostamento
        px, py = fx + mx, fy + my
        sx, sy = corpo.get("sx", 1.0), corpo.get("sy", 1.0)
        r = math.radians(corpo.get("rot", 0.0))
        c, s = math.cos(r), math.sin(r)
        T = lambda x, y: np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)  # noqa: E731
        R = lambda cc, ss: np.array([[cc, -ss, 0], [ss, cc, 0], [0, 0, 1]], np.float64)  # noqa: E731
        Mc = T(px + corpo.get("dx", 0) * altezza_px, py + corpo.get("dy", 0) * altezza_px) @ R(c, s) @ \
            np.diag([sx, sy, 1.0]) @ T(-px, -py) @ T(mx, my)
        matrici = {"corpo": Mc}

        def matrice(nome):
            if nome in matrici:
                return matrici[nome]
            p = pezzi[nome]
            padre = matrice(p["padre"]) if p["padre"] in pezzi else Mc
            a = math.radians(angoli.get(nome, 0.0))
            cx, cy = p["perno"]
            M = padre @ T(cx, cy) @ R(math.cos(a), math.sin(a)) @ T(-cx, -cy)
            matrici[nome] = M
            return M

        tela = np.zeros((CH, CW, 4), np.float32)
        for nome in sorted(pezzi, key=lambda n: pezzi[n]["z"]):
            p = pezzi[nome]
            M = matrice(nome) @ T(p["ox"], p["oy"])
            strato = cv2.warpAffine(p["img"], M[:2].astype(np.float32), (CW, CH), flags=cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            al = strato[..., 3:4]
            tela = strato + tela * (1 - al)
        al = tela[..., 3:4]
        rgb = tela[..., :3] / np.maximum(al, 1e-4)
        img = Image.fromarray((np.clip(np.dstack([rgb, al]), 0, 1) * 255).astype(np.uint8), "RGBA")
        piedi = np.array([fx + mx, fy + my, 1.0])
        fxo, fyo = piedi[0], piedi[1]
        mani = {}
        for nome, p in pezzi.items():
            if p.get("mano"):
                q = matrice(nome) @ np.array([p["mano"][0], p["mano"][1], 1.0])
                mani[nome] = (q[0], q[1])
        if verso and self.verso and verso != self.verso:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
            fxo = img.width - fxo
            mani = {k: (img.width - x, y) for k, (x, y) in mani.items()}
        return img, (fxo, fyo), mani


_rig_cache = {}


def rig_di(personaggio):
    """I rig di un personaggio (dict vista -> Rig), o {} se non ha rig.json."""
    k = str(personaggio.dir)
    if k not in _rig_cache:
        f = Path(personaggio.dir) / "rig.json"
        cfg = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        _rig_cache[k] = {vista: Rig(personaggio, c) for vista, c in cfg.items()}
    return _rig_cache[k]
