#!/usr/bin/env python3
"""Ritaglia le pose e le espressioni da una scheda del personaggio (model sheet) e le prepara per l'animazione.

Uso:
    python3 cartoni/strumenti/ritaglia.py scheda-ritagli.json

La scheda-ritagli.json indica l'immagine della scheda, i riquadri di ogni posa e di ogni testa
(in pixel dell'immagine originale) e la cartella di uscita. Lo strumento:
  1. ingrandisce la scheda x4 con Real-ESRGAN (anime), una volta sola: linee nitide, personaggio identico;
  2. stacca ogni posa dallo sfondo seguendo il contorno scuro del disegno (niente ombre a terra né scritte);
  3. salva un PNG trasparente per posa e per testa in <uscita>/.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

QUI = Path(__file__).resolve().parent
MODELLO = QUI.parent / ".modelli" / "RealESRGAN_x4plus_anime_6B.pth"
URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth"


def ingrandito(sorgente):
    cache = QUI.parent / ".cache" / f"x4-{Path(sorgente).stem}.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    if not MODELLO.exists():
        import urllib.request
        MODELLO.parent.mkdir(parents=True, exist_ok=True)
        print("  scarico il modello di ingrandimento (una volta sola)...")
        urllib.request.urlretrieve(URL, MODELLO)
    sys.path.insert(0, str(QUI))
    import torch
    from esrgan import carica, ingrandisci
    torch.set_num_threads(4)
    print("  ingrandisco la scheda x4 (circa un minuto)...")
    im = ingrandisci(carica(str(MODELLO)), Image.open(sorgente))
    cache.parent.mkdir(parents=True, exist_ok=True)
    im.save(cache)
    return im


def stacca(rgb, soglia=185, chiusura=7, pulisci=True):
    """Maschera del personaggio: lo sfondo viene "allagato" dai bordi e si ferma sui contorni del disegno.
    Ombre a terra, scritte e linee di movimento restano fuori."""
    a = np.asarray(rgb).astype(np.int16)
    lum = (a[..., 0] * 30 + a[..., 1] * 59 + a[..., 2] * 11) // 100
    linee = (lum < soglia).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (chiusura, chiusura))
    muri = cv2.morphologyEx(linee, cv2.MORPH_CLOSE, k) > 0
    lab, _ = ndimage.label(~muri)
    bordo = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    sfondo = np.isin(lab, bordo[bordo > 0])
    fg = ~sfondo
    return pulisci_pezzi(fg) if pulisci else fg


def pulisci_pezzi(fg):
    """Tiene solo i pezzi grandi (via scritte, puntini, linee di movimento) e ammorbidisce il bordo."""
    lab, n = ndimage.label(fg)
    if n > 1:
        dim = ndimage.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, 1 + np.flatnonzero(dim > dim.max() * 0.08))
    m = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.0)
    return np.clip((m - 0.2) / 0.6, 0, 1)


def main():
    cfg_p = Path(sys.argv[1])
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))
    base = cfg_p.parent
    sorg = base / cfg["scheda"]
    out = base / cfg["uscita"]
    out.mkdir(parents=True, exist_ok=True)
    big = ingrandito(sorg)
    k = big.width / Image.open(sorg).width
    pezzi = dict(cfg.get("pose", {}))
    pezzi.update({"testa_" + n: b for n, b in cfg.get("teste", {}).items()})
    # lo sfondo si stacca sull'intera scheda: così i riquadri non tagliano mai il contorno
    print("  stacco lo sfondo...")
    maschera = stacca(big, cfg.get("soglia", 185), cfg.get("chiusura", 7), pulisci=False)
    for nome, box in pezzi.items():
        x0, y0, x1, y1 = [int(v * k) for v in box]
        crop = big.crop((x0, y0, x1, y1))
        mc = maschera[y0:y1, x0:x1]
        if nome.startswith("testa_") and cfg.get("teste_a_colore"):
            # teste col mento "aperto" (pelo soffice bianco): lo sfondo crema si riconosce dal colore
            a = np.asarray(crop).astype(np.int16)
            lum = (a[..., 0] * 30 + a[..., 1] * 59 + a[..., 2] * 11) // 100
            passa = ((a[..., 0] - a[..., 2]) >= 18) & (lum > 215)
            lab, _ = ndimage.label(passa)
            bordo = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
            mc = ~np.isin(lab, bordo[bordo > 0])
            mc = ndimage.binary_opening(mc, iterations=2)
        m = pulisci_pezzi(mc)
        rgba = np.dstack([np.asarray(crop), (m * 255).astype(np.uint8)])
        im = Image.fromarray(rgba, "RGBA")
        bb = im.getbbox()
        im = im.crop(bb)
        im.save(out / f"{nome}.png")
        print(f"  {nome:18s} {im.size}")


if __name__ == "__main__":
    main()
