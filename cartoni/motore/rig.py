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


def _morbido(nome, val):
    """Quanto si piega il pezzo vicino all'articolazione (frazione della sua lunghezza). 0 = rigido."""
    if val is not None:
        return float(val)
    # braccia, gambe e testa ruotano RIGIDE attorno all'articolazione (come nei cartoni a pezzi veri):
    # si piegano solo coda e orecchie, che sono morbide davvero
    for pref, v in (("coda", 0.6), ("orecch", 0.55)):
        if nome.startswith(pref):
            return v
    return 0.0


def _piega(img, M_padre, perno, ang, morbido, CW, CH):
    """Disegna un pezzo che si PIEGA invece di ruotare rigido: vicino all'articolazione segue il padre,
    poi la rotazione cresce dolcemente lungo il pezzo (come un braccio o una coda veri, senza giunture).
    Mappa inversa per punto fisso: s = R(perno, -ang*w(s)) * u, con u = punto nel sistema del padre."""
    h, w = img.shape[:2]
    lung = max(h, w) * morbido
    px, py = perno
    # ingombro sullo schermo: angoli del pezzo ruotati a 0 e ad ang
    ang_r = math.radians(ang)
    pts = []
    for a in (0.0, ang_r * 0.5, ang_r):
        c, s_ = math.cos(a), math.sin(a)
        for (x, y) in ((0, 0), (w, 0), (0, h), (w, h)):
            xr = px + (x - px) * c - (y - py) * s_
            yr = py + (x - px) * s_ + (y - py) * c
            q = M_padre @ np.array([xr, yr, 1.0])
            pts.append(q[:2])
    pts = np.array(pts)
    x0, y0 = np.floor(pts.min(0)).astype(int) - 3
    x1, y1 = np.ceil(pts.max(0)).astype(int) + 3
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(CW, x1), min(CH, y1)
    if x1 <= x0 or y1 <= y0:
        return None
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    Mi = np.linalg.inv(M_padre)
    ux = (Mi[0, 0] * gx + Mi[0, 1] * gy + Mi[0, 2]) - px
    uy = (Mi[1, 0] * gx + Mi[1, 1] * gy + Mi[1, 2]) - py
    sx, sy = ux, uy
    for _ in range(6):
        d = np.sqrt(sx * sx + sy * sy)
        wgt = np.clip(d / lung, 0, 1)
        wgt = wgt * wgt * (3 - 2 * wgt)
        a = -ang_r * wgt
        c, s_ = np.cos(a), np.sin(a)
        sx, sy = ux * c - uy * s_, ux * s_ + uy * c
    mx = (sx + px).astype(np.float32)
    my = (sy + py).astype(np.float32)
    out = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return out, x0, y0


def _liscia(poli, giri=3):
    """Arrotonda un poligono (Chaikin): niente spigoli nella sagoma del corpo."""
    p = np.asarray(poli, np.float64)
    for _ in range(giri):
        q = np.roll(p, -1, axis=0)
        p = np.stack([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], 1).reshape(-1, 2)
    return p


def _maschera(poli, W, H, sfuma=1.2, liscia=False):
    m = np.zeros((H, W), np.uint8)
    if liscia:
        poli = _liscia(poli)
    pts = np.array([[x * W, y * H] for x, y in poli], np.float32)
    cv2.fillPoly(m, [np.round(pts * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    m = m.astype(np.float32) / 255
    if sfuma:
        m = cv2.GaussianBlur(m, (0, 0), sfuma)
    return m


def _linea_del_disegno(rgb, a):
    """Spessore (px) e colore delle linee di contorno del disegno: i contorni rifatti devono essere identici."""
    lum = rgb.mean(2)
    scuro = ((lum < 0.2) & (a > 0.9)).astype(np.uint8)
    if scuro.sum() < 50:
        return 4.0, np.array([0.08, 0.03, 0.01], np.float32)
    d = cv2.distanceTransform(scuro, cv2.DIST_L2, 5)
    creste = (d == cv2.dilate(d, np.ones((3, 3), np.uint8))) & (d > 0.9)
    w = float(2 * np.median(d[creste])) if creste.any() else 4.0
    return w, np.median(rgb[scuro > 0], axis=0).astype(np.float32)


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
    @lru_cache(maxsize=6)
    def _pezzi(self, espressione):
        src = self.P._immagine_posa(self.posa, espressione).astype(np.float32)  # RGBA 0..1, non premoltiplicato
        H, W = src.shape[:2]
        rgb, a = src[..., :3].copy(), src[..., 3].copy()
        dentro = _maschera(self.cfg["corpo"], W, H, 0.8, liscia=True)
        linea_px, linea_col = _linea_del_disegno(rgb, a)
        linea_col = np.array(self.cfg.get("colore_linea", linea_col), np.float32)
        linea_r = max(2, int(round(float(self.cfg.get("linea_px", linea_px)))))
        pezzi = {}
        buco = np.zeros((H, W), np.float32)
        buchi = {}  # per ogni pezzo, il buco che lascia nel corpo quando si muove
        for nome, p in self.cfg["pezzi"].items():
            if "copia" in p:
                continue
            arto = nome.startswith(("braccio", "gamba"))
            mp = _maschera(p["poligono"], W, H, liscia=arto)
            if arto:
                # forma da cartone a pezzi: l'arto finisce con una spalla/anca TONDA centrata sul perno,
                # larga quanto l'arto; così ruotando non scopre mai spigoli o tagli dritti
                cx_, cy_ = p["perno"][0] * W, p["perno"][1] * H
                if p.get("mano"):
                    dx_, dy_ = p["mano"][0] * W - cx_, p["mano"][1] * H - cy_
                else:
                    dx_, dy_ = 0.0, 1.0
                nn = math.hypot(dx_, dy_) or 1.0
                dx_, dy_ = dx_ / nn, dy_ / nn
                gy_, gx_ = np.mgrid[0:H, 0:W].astype(np.float32)
                proj = (gx_ - cx_) * dx_ + (gy_ - cy_) * dy_
                perp = -(gx_ - cx_) * dy_ + (gy_ - cy_) * dx_
                fetta = (np.abs(proj) < 2) & (mp > 0.5)
                larg = (perp[fetta].max() - perp[fetta].min()) if fetta.sum() > 4 else H * 0.09
                r = float(p.get("spalla", 0)) * H or larg * 0.5
                mp = mp * np.clip(proj / 1.5 + 0.5, 0, 1)
                disco = np.zeros((H, W), np.uint8)
                cv2.circle(disco, (int(cx_), int(cy_)), int(r), 255, -1, cv2.LINE_AA)
                mp = np.maximum(mp, cv2.GaussianBlur(disco.astype(np.float32) / 255, (0, 0), 1.0))
            # il taglio del pezzo dentro il corpo è sfumato verso l'interno: si fonde col pelo sotto.
            # Negli arti solo all'attaccatura (spalla, anca): il resto del braccio resta netto come nel disegno
            sg = H * float(self.cfg.get("sfuma_tagli", 0.009 if arto else 0.004))
            k = int(sg * 2) * 2 + 1
            sf = cv2.GaussianBlur(cv2.erode(mp, np.ones((k, k), np.uint8)), (0, 0), sg)
            dn = np.clip((dentro - 0.5) * 4, 0, 1)
            if arto:
                dn = dn * np.clip(1 - (np.hypot(gx_ - cx_, gy_ - cy_) - 1.3 * r) / r, 0, 1)
            if arto:
                # arto netto, con il contorno disegnato tutto intorno (anche la spalla tonda):
                # compare solo quando l'arto si muove, a riposo resta il disegno originale
                m = np.clip(mp * a, 0, 1)
                spl = linea_r  # stesso spessore delle linee del disegno
                piena = (m > 0.5).astype(np.uint8)
                anello = (piena - cv2.erode(piena, np.ones((spl * 2 + 1,) * 2, np.uint8))).astype(np.float32)
                anello *= (rgb.mean(2) > 0.33)  # dove il disegno ha già la sua linea scura, non la ripasso
                anello = cv2.GaussianBlur(anello, (0, 0), 0.7)
                colc = linea_col
                rgb_l = rgb * (1 - anello[..., None]) + colc * anello[..., None]
            else:
                m = (sf * dn + mp * (1 - dn)) * a
                rgb_l = None
            pezzi[nome] = dict(rgb=rgb.copy(), a=m, perno=p["perno"], z=p.get("z", 1), rgb_l=rgb_l,
                               padre=p.get("padre", "corpo"), mano=p.get("mano"), morbido=p.get("morbido"))
            if not p.get("sopra", False):  # "sopra": il pezzo resta disegnato anche nel corpo
                mb = cv2.dilate((mp * a > 0.25).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
                buco = np.maximum(buco, mb)
                buchi[nome] = mb.astype(np.float16)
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
                        if n in buchi:
                            buchi[n] = np.maximum(buchi[n], cv2.dilate(agg.astype(np.uint8), np.ones((5, 5), np.uint8)))
        fisso = np.zeros((H, W), np.float32)  # buchi sempre aperti (parti rifatte come copia)
        for poli in self.cfg.get("togli", []):  # parti del disegno da eliminare (es. la gamba lontana, rifatta come copia)
            fisso = np.maximum(fisso, (_maschera(poli, W, H) > 0.25).astype(np.float32))
        buco = np.maximum(buco, fisso)
        # corpo: tolgo i pezzi; dentro la sagoma ricostruisco il pelo, fuori diventa trasparente
        corpo_rgb = _riempi_sotto(rgb, a, buco * dentro, dentro)
        corpo_rgb = np.where((a < 0.95)[..., None] & (buco * dentro < 0.02)[..., None], rgb, corpo_rgb)
        corpo_a = a * (1 - buco * (1 - dentro))
        corpo_a = np.where(buco > 0.5, np.maximum(corpo_a, dentro * a), corpo_a)
        # dove un pezzo copriva il bordo del corpo, il contorno nuovo segue la sagoma vera (tonda) del corpo:
        # solo lungo il bordo scoperto, mai sotto la testa
        spess = linea_r
        pieno = (corpo_a > 0.5).astype(np.uint8)
        anello = pieno - cv2.erode(pieno, np.ones((spess * 2 + 1, spess * 2 + 1), np.uint8))
        zona = cv2.dilate((buco > 0.3).astype(np.uint8), np.ones((spess * 2 + 1,) * 2, np.uint8))
        for n in [n for n in buchi if n.startswith("testa")]:
            zona &= 1 - cv2.dilate(buchi[n].astype(np.uint8), np.ones((spess * 4 + 1,) * 2, np.uint8))
        bordo = cv2.GaussianBlur((anello * zona).astype(np.float32), (0, 0), 0.8)
        col = linea_col
        corpo_rgb = corpo_rgb * (1 - bordo[..., None]) + col * bordo[..., None]
        # il corpo ha due strati: il disegno originale (quando i pezzi sono a riposo è IDENTICO al disegno,
        # senza nessuna giuntura) e quello ricostruito, che compare solo sotto i pezzi che si muovono
        pezzi["corpo"] = dict(rgb=corpo_rgb, a=np.clip(corpo_a, 0, 1), perno=self.cfg.get("perno_corpo", [0.5, 0.9]),
                              z=0, padre=None, mano=None, rgb0=rgb, a0=a, buchi=buchi, fisso=fisso)
        # pezzi copiati (es. la gamba lontana = la gamba vicina un po' spostata e più scura)
        for nome, p in self.cfg["pezzi"].items():
            if "copia" not in p:
                continue
            o = pezzi[p["copia"]]
            dx, dy = p.get("sposta", [0, 0])
            M = np.float32([[1, 0, dx * W], [0, 1, dy * H]])
            fonte = o["rgb_l"] if o.get("rgb_l") is not None else o["rgb"]  # la copia ha sempre il contorno intero
            rgb2 = cv2.warpAffine(fonte, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            a2 = cv2.warpAffine(o["a"], M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
            rgb2 = rgb2 * p.get("scurisci", 0.8)
            px, py = o["perno"]
            mn = o.get("mano")
            pezzi[nome] = dict(rgb=rgb2, a=a2, perno=[px + dx, py + dy], z=p.get("z", -1),
                               padre=p.get("padre", "corpo"), mano=[mn[0] + dx, mn[1] + dy] if mn else None,
                               morbido=p.get("morbido", o.get("morbido")))
        return pezzi, W, H

    # ------------------------------------------------------------------ pezzi alla misura richiesta (ritagliati)
    @lru_cache(maxsize=8)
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
            if "a0" in p:  # il corpo: l'ingombro comprende anche il disegno originale
                ys, xs = np.nonzero((a > 0.003) | (p["a0"] > 0.003))
                x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            pre = np.dstack([p["rgb"][y0:y1, x0:x1] * a[y0:y1, x0:x1, None], a[y0:y1, x0:x1]])
            w, h = max(1, int((x1 - x0) * k)), max(1, int((y1 - y0) * k))
            pre = cv2.resize(pre, (w, h), interpolation=cv2.INTER_AREA)
            extra = {}
            if p.get("rgb_l") is not None:
                extra["img_l"] = cv2.resize(np.dstack([p["rgb_l"][y0:y1, x0:x1] * a[y0:y1, x0:x1, None],
                                                       a[y0:y1, x0:x1]]), (w, h), interpolation=cv2.INTER_AREA)
            if "a0" in p:
                a0 = p["a0"][y0:y1, x0:x1]
                extra["img0"] = cv2.resize(np.dstack([p["rgb0"][y0:y1, x0:x1] * a0[..., None], a0]), (w, h),
                                           interpolation=cv2.INTER_AREA)
                rid = lambda m: cv2.resize(m[y0:y1, x0:x1].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)  # noqa: E731
                extra["buchi"] = {n: rid(m) for n, m in p["buchi"].items() if m[y0:y1, x0:x1].any()}
                extra["fisso"] = rid(p["fisso"])
            out[nome] = dict(img=pre, **extra, ox=x0 * k, oy=y0 * k, perno=(p["perno"][0] * W * k, p["perno"][1] * H * k),
                             z=p["z"], padre=p["padre"], morbido=_morbido(nome, p.get("morbido")),
                             mano=(p["mano"][0] * W * k, p["mano"][1] * H * k) if p.get("mano") else None)
        piedi = self.pose_cfg.get("piedi", [0.5, 0.98])
        return out, (W * k, H * k), (piedi[0] * W * k, piedi[1] * H * k)

    # ------------------------------------------------------------------ disegno
    def immagine(self, angoli=None, espressione=None, altezza_px=400, verso=None, corpo=None, tenuti=None):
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
        # oggetti tenuti in mano: fanno parte della marionetta, stanno DENTRO la zampa
        # (disegnati subito prima del braccio: la zampa ci passa davanti come se lo stringesse)
        mano_pezzo = None
        if tenuti:
            for n in ("braccio_v", "braccio_b", "braccio_a"):
                if n in pezzi and pezzi[n].get("mano"):
                    mano_pezzo = n
                    break

        def metti_tenuti(braccio_a):
            """Oggetto sopra il palmo, ma con le dita (punta della zampa) davanti: sembra stretto in mano."""
            q = matrice(mano_pezzo) @ np.array([pezzi[mano_pezzo]["mano"][0], pezzi[mano_pezzo]["mano"][1], 1.0])
            for ogg, presa in tenuti:
                a_ = np.asarray(ogg, np.float32) / 255.0
                pre = np.dstack([a_[..., :3] * a_[..., 3:4], a_[..., 3:4]])
                if verso and self.verso and verso != self.verso:
                    pre = pre[:, ::-1]  # l'immagine finale verrà specchiata: l'oggetto resta dritto
                hh, ww = pre.shape[:2]
                x0 = int(round(q[0] - ww / 2))
                y0 = int(round(q[1] - hh * presa))
                xa, ya = max(0, x0), max(0, y0)
                xb, yb = min(CW, x0 + ww), min(CH, y0 + hh)
                if xb <= xa or yb <= ya:
                    continue
                st = pre[ya - y0:yb - y0, xa - x0:xb - x0].copy()
                # dita: la parte della zampa vicina al punto di presa resta davanti all'oggetto
                gy, gx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
                r = max(ww, hh) * 0.36  # solo la punta della zampa (le dita), non tutto il braccio
                # bordo netto (1-2 px): niente sfumatura, altrimenti l'oggetto sembra trasparente sotto la zampa
                d_ = np.hypot(gx - q[0], gy - (q[1] + hh * 0.18))
                vicino = np.clip((r - d_) / 1.5, 0, 1)
                dita = np.clip((braccio_a[ya:yb, xa:xb] - 0.5) * 4, 0, 1) * vicino
                st *= (1 - dita)[..., None]
                reg = tela[ya:yb, xa:xb]
                tela[ya:yb, xa:xb] = st + reg * (1 - st[..., 3:4])

        for nome in sorted(pezzi, key=lambda n: pezzi[n]["z"]):
            p = pezzi[nome]
            ang = angoli.get(nome, 0.0)
            if "img0" in p:
                # corpo: disegno originale dove i pezzi sono fermi, ricostruito sotto quelli che si spostano
                B = p["fisso"].copy()
                for n, m in p["buchi"].items():
                    # appena il pezzo si muove il disegno originale sotto deve sparire subito, altrimenti
                    # resta un "fantasma" (doppie orecchie, doppio contorno) ai bordi del pezzo spostato
                    b = min(1.0, abs(angoli.get(n, 0.0)) / 0.8)
                    if b > 0:
                        B = np.maximum(B, m * b)
                B = B[..., None]
                p = dict(p, img=p["img0"] * (1 - B) + p["img"] * B)
            elif "img_l" in p:
                b = min(1.0, abs(ang) / 5.0)
                if b > 0:
                    p = dict(p, img=p["img"] * (1 - b) + p["img_l"] * b)
            if p.get("morbido") and abs(ang) > 0.5 and nome != "corpo":
                padre = matrice(p["padre"]) if p["padre"] in pezzi else Mc
                Mp = padre @ T(p["ox"], p["oy"])
                r = _piega(p["img"], Mp, (p["perno"][0] - p["ox"], p["perno"][1] - p["oy"]), ang, p["morbido"], CW, CH)
                if r is None:
                    continue
                st, x0, y0 = r
                hh, ww = st.shape[:2]
                reg = tela[y0:y0 + hh, x0:x0 + ww]
                tela[y0:y0 + hh, x0:x0 + ww] = st + reg * (1 - st[..., 3:4])
                if mano_pezzo and nome == mano_pezzo:
                    al_b = np.zeros((CH, CW), np.float32)
                    al_b[y0:y0 + hh, x0:x0 + ww] = st[..., 3]
                    metti_tenuti(al_b)
                continue
            M = matrice(nome) @ T(p["ox"], p["oy"])
            strato = cv2.warpAffine(p["img"], M[:2].astype(np.float32), (CW, CH), flags=cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            al = strato[..., 3:4]
            tela = strato + tela * (1 - al)
            if mano_pezzo and nome == mano_pezzo:
                metti_tenuti(strato[..., 3])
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
