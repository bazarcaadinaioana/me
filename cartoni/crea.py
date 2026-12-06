#!/usr/bin/env python3
"""Fabbrica di cartoni animati 2D per YouTube (bambini).

Da una sceneggiatura JSON (personaggi, scene, battute, azioni) crea un episodio completo:
sigla con titolo, scene animate con voci italiane, bocche sincronizzate, musica originale,
effetti sonori, transizioni a cerchio, finale "Ciao ciao!", miniatura per YouTube,
sottotitoli .srt e testo per la descrizione.

Uso:
    python3 cartoni/crea.py cartoni/esempi/bruno-e-il-miele.json            # episodio completo
    python3 cartoni/crea.py episodio.json --foto 12.5                       # solo un fotogramma (prova veloce)
    python3 cartoni/crea.py episodio.json --anteprima                       # video veloce a bassa qualità
    python3 cartoni/crea.py episodio.json -o cartella/                      # cartella di uscita

Tutto gratis e in locale: Python (Pillow, numpy), ffmpeg e le voci Piper (scaricate la prima volta).
Vedi cartoni/LEGGIMI.md per come si scrive una sceneggiatura.
"""
import argparse
import json
import math
import multiprocessing as mp
import os
import pickle
import random
import re
import subprocess
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

from motore import audio  # noqa: E402
from motore.personaggi import COLORI_BASE, TIPI, Posa, rgb, scuro, sprite  # noqa: E402
from motore.scenari import OGGETTI, TINTA_ORA, Scenario, oggetto  # noqa: E402

FONT = QUI / "font" / "Fredoka.ttf"
W, H = 1920, 1080
CARTELLA_SCHEDA = Path(".")
IRIDE = 0.7          # secondi di apertura/chiusura a cerchio
PAUSA_BATTUTA = 0.35  # silenzio dopo ogni battuta
VEL_CAMMINO = 360    # pixel al secondo
GESTI = ("saluta", "balla", "indica", "evviva", "pensa", "applaude", "spallucce", "abbraccia")
EMOZIONI = ("felice", "neutro", "triste", "sorpreso", "arrabbiato", "paura")
VOCI_DEFAULT = {
    "orso": ("riccardo", -1.5, 0.95), "coniglio": ("paola", 3.5, 1.05), "gatto": ("paola", 2.0, 1.0),
    "volpe": ("riccardo", 1.5, 1.05), "pulcino": ("paola", 6.0, 1.1), "bambino": ("paola", 2.5, 1.0),
    "bambina": ("paola", 4.0, 1.0),
}


def font(dim, peso="Bold"):
    f = ImageFont.truetype(str(FONT), dim)
    try:
        f.set_variation_by_name(peso)
    except Exception:
        pass
    return f


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ================================================================== PIANO (timeline)

def costruisci_piano(ep, fps, cartella_tmp):
    """Legge la sceneggiatura, genera le voci e calcola i tempi di tutto."""
    pg = {}
    for pid, c in ep["personaggi"].items():
        tipo = c.get("tipo", "orso")
        if tipo not in TIPI:
            raise SystemExit(f"Personaggio '{pid}': tipo '{tipo}' sconosciuto. Tipi: {', '.join(TIPI)}")
        v, tono, vel = VOCI_DEFAULT[tipo]
        extra = tuple(sorted((k, c[k]) for k in ("capelli", "pelle", "pantaloni") if k in c))
        pg[pid] = dict(tipo=tipo, colore=c.get("colore", COLORI_BASE[tipo]), extra=extra,
                       nome=c.get("nome", pid.capitalize()), voce=c.get("voce", v), tono=c.get("tono", tono),
                       velocita=c.get("velocita", vel),
                       altezza=c.get("altezza", 0.75 if tipo == "pulcino" else 1.0))
    narr = ep.get("narratore", {})
    narratore = dict(voce=narr.get("voce", "paola"), tono=narr.get("tono", 0.0), velocita=narr.get("velocita", 0.95))

    audio_ev = []   # (t, nome_traccia, array)
    sottotitoli = []
    segmenti = []
    t_glob = 0.0

    def voce_di(chi):
        p = pg[chi] if chi in pg else narratore
        return p["voce"], p["tono"], p["velocita"]

    # ---------------- sigla
    titolo = ep.get("titolo", "Un nuovo episodio")
    dur_sigla = 4.0
    if ep.get("leggi_titolo", True):
        x = audio.parla(titolo.replace("\n", " "), *voce_di("narratore"))
        audio_ev.append((1.2, "voce", x))
        dur_sigla = max(dur_sigla, 1.2 + len(x) / audio.SR + 1.3)
    audio_ev.append((0.3, "sfx", audio.effetto("magia")))
    segmenti.append(dict(tipo="sigla", t0=0.0, t1=dur_sigla))
    t_glob = dur_sigla

    # ---------------- scene
    for si, sc in enumerate(ep["scene"]):
        stato = {}
        tracce = {pid: dict(mov=[], vis=[], salti=[], gesti=[], emo=[], parla=[], guarda=[]) for pid in pg}
        for pid, pos in sc.get("in_scena", {}).items():
            if pid not in pg:
                raise SystemExit(f"Scena {si + 1}: personaggio '{pid}' non definito")
            pos = pos if isinstance(pos, dict) else {"x": pos}
            stato[pid] = dict(x=pos.get("x", 0.5), vis=True)
            tracce[pid]["_x0"] = pos.get("x", 0.5)
            tracce[pid]["vis"].append((0.0, True))
            tracce[pid]["emo"].append((0.0, pos.get("emozione", "felice")))
            if "guarda" in pos:
                tracce[pid]["guarda"].append((0.0, pos["guarda"]))
        for pid in pg:
            if pid not in stato:
                stato[pid] = dict(x=-0.3, vis=False)
                tracce[pid]["vis"].append((0.0, False))
                tracce[pid]["emo"].append((0.0, "felice"))
        props, effetti, camere, sfx = [], [], [], []
        for o in sc.get("oggetti", []):
            if o.get("tipo") in OGGETTI:
                props.append(dict(tipo=o["tipo"], x=o.get("x", 0.5), y=o.get("y", 0), scala=o.get("scala", 1.0),
                                  t0=-1, t1=1e9, id=o.get("id", o["tipo"])))
        t = IRIDE + 0.3
        prec = t
        for a in sc.get("azioni", []):
            inizio = prec if a.get("insieme") else t
            dur = 0.0
            chi = a.get("chi")
            if chi is not None and chi not in pg:
                raise SystemExit(f"Scena {si + 1}: '{chi}' non è tra i personaggi")
            if "pausa" in a:
                dur = max(dur, float(a["pausa"]))
            if "emozione" in a and chi:
                tracce[chi]["emo"].append((inizio, a["emozione"]))
            if "guarda" in a and chi:
                tracce[chi]["guarda"].append((inizio, a["guarda"]))
            if "entra" in a and chi:
                lato = a["entra"]
                x0 = -0.15 if lato == "sinistra" else 1.15
                x1 = a.get("x", stato[chi]["x"] if stato[chi]["vis"] else 0.5)
                d = abs(x1 - x0) * W / VEL_CAMMINO
                tracce[chi]["vis"].append((inizio, True))
                tracce[chi]["mov"].append((inizio, inizio + d, x0, x1))
                stato[chi].update(x=x1, vis=True)
                dur = max(dur, d)
            if "va_a" in a and chi:
                x0, x1 = stato[chi]["x"], float(a["va_a"])
                d = max(0.5, abs(x1 - x0) * W / VEL_CAMMINO)
                tracce[chi]["mov"].append((inizio, inizio + d, x0, x1))
                stato[chi]["x"] = x1
                dur = max(dur, d)
            if "esce" in a and chi:
                x0 = stato[chi]["x"]
                x1 = -0.2 if a["esce"] == "sinistra" else 1.2
                d = abs(x1 - x0) * W / VEL_CAMMINO
                tracce[chi]["mov"].append((inizio, inizio + d, x0, x1))
                tracce[chi]["vis"].append((inizio + d, False))
                stato[chi].update(x=x1, vis=False)
                dur = max(dur, d)
            if a.get("salta") and chi:
                n = int(a["salta"]) if not isinstance(a["salta"], bool) else 1
                for k in range(n):
                    tracce[chi]["salti"].append((inizio + k * 0.75, inizio + k * 0.75 + 0.7))
                    sfx.append((inizio + k * 0.75, "boing"))
                dur = max(dur, n * 0.75)
            testo = a.get("dice") or a.get("narratore")
            if testo:
                parlante = chi if a.get("dice") else "narratore"
                if a.get("file_voce"):  # voce registrata o fatta con un servizio esterno
                    fv = Path(a["file_voce"])
                    fv = fv if fv.is_absolute() else (CARTELLA_SCHEDA / fv)
                    x = audio.ffmpeg_filtro(fv.read_bytes(), "anull")
                else:
                    x = audio.parla(testo, *voce_di(parlante))
                d = len(x) / audio.SR
                audio_ev.append((t_glob + inizio, "voce", x))
                if parlante != "narratore":
                    tracce[chi]["parla"].append((inizio, inizio + d, audio.inviluppo_bocca(x, fps)))
                nome = pg[parlante]["nome"] if parlante in pg else ""
                sottotitoli.append((t_glob + inizio, t_glob + inizio + d, nome, testo))
                dur = max(dur, d + PAUSA_BATTUTA)
            if "gesto" in a and chi:
                gd = max(dur - PAUSA_BATTUTA, 1.6)
                tracce[chi]["gesti"].append((inizio, inizio + gd, a["gesto"]))
                dur = max(dur, gd)
            if "mostra" in a:
                tipo = a["mostra"]
                px = a.get("x", stato[chi]["x"] + 0.09 if chi else 0.5)
                props.append(dict(tipo=tipo, x=px, y=a.get("y", 0), scala=a.get("scala", 1.0), t0=inizio, t1=1e9,
                                  id=a.get("id", tipo)))
                sfx.append((inizio, "pop"))
                dur = max(dur, 0.8)
            if "nascondi" in a:
                for p in props:
                    if p["id"] == a["nascondi"] and p["t1"] > inizio:
                        p["t1"] = inizio + 0.3
                sfx.append((inizio, "pop"))
                dur = max(dur, 0.5)
            if "effetto" in a:
                ex = a.get("x", stato[chi]["x"] if chi else 0.5)
                effetti.append(dict(tipo=a["effetto"], x=ex, t0=inizio, chi=chi))
                sfx.append((inizio, "magia"))
                dur = max(dur, 1.4)
            if "camera" in a:
                camere.append((inizio, inizio + max(dur, 1.5), a["camera"], a.get("su", chi)))
            prec = inizio
            t = max(t, inizio + dur)
        durata = t + 0.8 + IRIDE
        for ts, nome in sfx:
            audio_ev.append((t_glob + ts, "sfx", audio.effetto(nome)))
        audio_ev.append((t_glob + durata - IRIDE, "sfx", audio.effetto("whoosh") * 0.5))
        segmenti.append(dict(tipo="scena", indice=si, t0=t_glob, t1=t_glob + durata,
                             scenario=sc.get("scenario", "prato"), ora=sc.get("ora", "giorno"),
                             decori=[o for o in sc.get("oggetti", []) if o.get("tipo") not in OGGETTI],
                             tracce=tracce, props=props, effetti=effetti, camere=camere,
                             camera=sc.get("camera", "auto"), seme=si + 1))
        t_glob += durata

    # ---------------- finale
    fine = ep.get("finale", {})
    testo_fine = fine.get("dice", "Ciao ciao, amici! Alla prossima avventura!")
    dur_fine = 5.0
    if testo_fine:
        x = audio.parla(testo_fine, *voce_di(fine.get("chi", "narratore")))
        audio_ev.append((t_glob + 0.8, "voce", x))
        sottotitoli.append((t_glob + 0.8, t_glob + 0.8 + len(x) / audio.SR, "", testo_fine))
        dur_fine = max(dur_fine, 0.8 + len(x) / audio.SR + 2.5)
    audio_ev.append((t_glob + 0.2, "sfx", audio.effetto("magia")))
    segmenti.append(dict(tipo="finale", t0=t_glob, t1=t_glob + dur_fine, testo=fine.get("testo", "Ciao ciao!"),
                         sotto=fine.get("sottotitolo", "Alla prossima avventura!")))
    t_glob += dur_fine

    piano = dict(W=W, H=H, fps=fps, pg=pg, segmenti=segmenti, durata=t_glob, titolo=titolo,
                 serie=ep.get("serie", ""), sottotitoli_video=ep.get("sottotitoli", False),
                 sottotitoli=sottotitoli, colori_sigla=ep.get("colori_sigla", ["#FFD43B", "#FFB800"]))
    _camere(piano)
    return piano, audio_ev


def _camere(piano):
    """Percorso di camera morbido per ogni scena: si avvicina un po' a chi parla."""
    fps = piano["fps"]
    for seg in piano["segmenti"]:
        if seg["tipo"] != "scena":
            continue
        n = int(math.ceil((seg["t1"] - seg["t0"]) * fps)) + 2
        cam = np.zeros((n, 3), dtype=np.float32)
        z, cx, cy = 1.0, W / 2, H / 2
        for i in range(n):
            t = i / fps
            tz, tcx, tcy = 1.0 + 0.03 * min(1, t / 8), W / 2, H / 2
            if seg["camera"] != "fissa":
                for pid, tr in seg["tracce"].items():
                    for (a, b, _) in tr["parla"]:
                        if a <= t < b + 0.3:
                            x = stato_x(tr, t) * W
                            tz, tcx, tcy = 1.12, x, H * 0.6
            for (a, b, tipo, su) in seg["camere"]:
                if a <= t < b:
                    tr = seg["tracce"].get(su)
                    x = stato_x(tr, t) * W if tr else W / 2
                    tz = {"vicino": 1.45, "primo_piano": 1.7, "largo": 1.0}.get(tipo, 1.25)
                    tcx, tcy = x, H * (0.55 if tipo != "largo" else 0.5)
            k = 0.045 if i else 1.0
            z += (tz - z) * k
            cx += (tcx - cx) * k
            cy += (tcy - cy) * k
            cam[i] = (z, cx, cy)
        seg["cam"] = cam


# ================================================================== stato dei personaggi nel tempo

def stato_x(tr, t):
    x = None
    for (a, b, x0, x1) in tr["mov"]:
        if t >= b:
            x = x1
        elif t >= a:
            return x0 + (x1 - x0) * ease((t - a) / (b - a))
        else:
            break
    if x is None:
        if tr["mov"]:
            return tr["mov"][0][2]
        return tr.get("_x0", 0.5)
    return x


def ultimo(eventi, t, default=None):
    v = default
    for (a, val) in eventi:
        if a <= t:
            v = val
    return v


def visibile(tr, t):
    return ultimo(tr["vis"], t, False)


def in_cammino(tr, t):
    for (a, b, x0, x1) in tr["mov"]:
        if a <= t < b:
            return (1 if x1 > x0 else -1), t - a
    return 0, 0


def parla_ora(tr, t, fps):
    for (a, b, env) in tr["parla"]:
        if a <= t < b:
            i = int((t - a) * fps)
            return float(env[min(i, len(env) - 1)]), True
    return 0.0, False


def posa_di(pid, seg, t, fps, posizioni):
    tr = seg["tracce"][pid]
    emo = ultimo(tr["emo"], t, "felice")
    bocca, parlando = parla_ora(tr, t, fps)
    direzione, tw = in_cammino(tr, t)
    x = posizioni[pid]

    # dove guarda
    verso = 1
    esplicito = ultimo(tr["guarda"], t, None)
    if direzione:
        verso = direzione
    elif esplicito in ("sinistra", "destra"):
        verso = -1 if esplicito == "sinistra" else 1
    else:
        altri = {q: posizioni[q] for q in posizioni if q != pid}
        bersaglio = None
        if esplicito in altri:
            bersaglio = altri[esplicito]
        else:
            for q, tq in seg["tracce"].items():
                if q != pid and q in altri and parla_ora(tq, t, fps)[1]:
                    bersaglio = altri[q]
            if bersaglio is None and altri:
                bersaglio = min(altri.values(), key=lambda v: abs(v - x))
        if bersaglio is not None:
            verso = 1 if bersaglio >= x else -1
        else:
            verso = 1 if x < 0.5 else -1

    # braccia, gambe
    seme = sum(map(ord, pid))
    bs = bd = 20 + 4 * math.sin(t * 1.7 + seme)
    passo = 0.0
    dy = 0.0
    sy = 1.0 + 0.012 * math.sin(t * 2.4 + seme)  # respiro
    if direzione:
        ph = tw * 2.3 * 2 * math.pi
        passo = math.sin(ph)
        bs = 20 + 18 * math.sin(ph)
        bd = 20 - 18 * math.sin(ph)
        dy = -abs(math.sin(ph)) * 14
    gesto = None
    for (a, b, g) in tr["gesti"]:
        if a <= t < b:
            gesto = (g, t - a, b - t)
    if gesto:
        g, da, manca = gesto
        f = ease(min(da, manca) / 0.25)
        gs, gd = bs, bd
        if g == "saluta":
            gd = 125 + 25 * math.sin(da * 11)
        elif g == "balla":
            gs = 120 + 40 * math.sin(da * 7)
            gd = 120 - 40 * math.sin(da * 7)
            dy -= abs(math.sin(da * 7)) * 22
            passo = 0.6 * math.sin(da * 7)
        elif g == "indica":
            gd = 95
        elif g == "evviva":
            gs = gd = 155 + 8 * math.sin(da * 16)
            dy -= abs(math.sin(da * 6)) * 12
        elif g == "pensa":
            gd = 150
        elif g == "applaude":
            gs = gd = 55 + 22 * math.sin(da * 18)
        elif g == "spallucce":
            gs = gd = 62
        elif g == "abbraccia":
            gs = gd = 85
        bs = bs + (gs - bs) * f
        bd = bd + (gd - bd) * f
    for (a, b) in tr["salti"]:
        if a <= t < b:
            u = (t - a) / (b - a)
            dy -= math.sin(math.pi * u) * 170
            sy = 0.88 if u < 0.08 or u > 0.92 else 1.07
            bs = bd = 120
    # sbattere le palpebre
    per = 3.3 + (seme % 7) * 0.31
    chiusi = ((t + seme * 0.37) % per) < 0.13
    if emo == "felice" and bocca > 0.1 and parlando:
        pass
    posa = Posa(bocca=round(bocca * 5) / 5, occhi_chiusi=chiusi, emozione=emo,
                braccio_s=round(bs / 5) * 5, braccio_d=round(bd / 5) * 5, passo=round(passo * 4) / 4,
                sguardo=0.5)
    return posa, verso, dy, sy


@lru_cache(maxsize=3000)
def sprite_finale(tipo, colore, extra, alt, posa, verso, tinta):
    im, (fx, fy) = sprite(tipo, colore, extra, alt, posa)
    if verso < 0:
        im = ImageOps.mirror(im)
        fx = im.width - fx
    if tinta != (1, 1, 1):
        r, g, b, a = im.split()
        im = Image.merge("RGBA", (r.point(lambda v: int(v * tinta[0])), g.point(lambda v: int(v * tinta[1])),
                                  b.point(lambda v: int(v * tinta[2])), a))
    return im, (fx, fy)


@lru_cache(maxsize=64)
def sprite_oggetto(tipo, alt):
    return oggetto(tipo, alt)


# ================================================================== disegno dei fotogrammi

_P = None
_cache_scenari = {}


def _init(percorso):
    global _P
    with open(percorso, "rb") as f:
        _P = pickle.load(f)


def testo_bordato(d, xy, testo, f, fill=(255, 255, 255), bordo=(60, 40, 60), sw=10, anchor="mm"):
    d.text((xy[0] + 6, xy[1] + 8), testo, font=f, fill=(0, 0, 0, 70), anchor=anchor, stroke_width=sw,
           stroke_fill=(0, 0, 0, 70))
    d.text(xy, testo, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=bordo)


def raggiera(t, c1, c2, centro=(W / 2, H / 2), n=16):
    img = Image.new("RGB", (W, H), rgb(c1))
    d = ImageDraw.Draw(img)
    R = 2400
    for i in range(n):
        if i % 2:
            continue
        a0 = t * 0.25 + i * 2 * math.pi / n
        a1 = a0 + 2 * math.pi / n
        d.polygon([centro, (centro[0] + R * math.cos(a0), centro[1] + R * math.sin(a0)),
                   (centro[0] + R * math.cos(a1), centro[1] + R * math.sin(a1))], fill=rgb(c2))
    return img


def disegna_pg_semplice(img, pid, x, t, alt=430, gesto="saluta", verso=1):
    p = _P["pg"][pid]
    da = t
    gd = 125 + 25 * math.sin(da * 11) if gesto == "saluta" else 20
    posa = Posa(bocca=0.0, emozione="felice", braccio_d=round(gd / 5) * 5, braccio_s=20,
                occhi_chiusi=(t % 3.1) < 0.12)
    im, (fx, fy) = sprite_finale(p["tipo"], p["colore"], p["extra"], int(alt * p["altezza"]), posa, verso, (1, 1, 1))
    dy = -abs(math.sin(t * 3)) * 10
    img.paste(im, (int(x - fx), int(H * 0.97 - fy + dy)), im)


def fotogramma_sigla(seg, t):
    c1, c2 = _P["colori_sigla"][:2]
    img = raggiera(t, c1, c2)
    d = ImageDraw.Draw(img, "RGBA")
    pids = list(_P["pg"])
    if pids:
        u = ease((t - 0.2) / 0.8)
        disegna_pg_semplice(img, pids[0], -200 + u * 520, t, verso=1)
        if len(pids) > 1:
            disegna_pg_semplice(img, pids[1], W + 200 - u * 520, t + 0.5, verso=-1)
    if _P["serie"]:
        u = ease((t - 0.1) / 0.5)
        testo_bordato(d, (W / 2, 190 - (1 - u) * 300), _P["serie"], font(70, "SemiBold"), fill=(255, 255, 255),
                      bordo=(230, 90, 120), sw=8)
    righe = _P["titolo"].split("\n")
    if len(righe) == 1 and len(righe[0]) > 22:
        parole = righe[0].split()
        meta = len(parole) // 2
        righe = [" ".join(parole[:meta]), " ".join(parole[meta:])]
    f = font(150 if max(len(r) for r in righe) < 16 else 118)
    for i, r in enumerate(righe):
        u = (t - 0.4 - i * 0.25) / 0.6
        if u <= 0:
            continue
        s = 1 + 0.25 * math.sin(min(1, u) * math.pi) * (1 - min(1, u))  # rimbalzo
        s = 0.3 + 0.7 * ease(u) + (0.12 * math.sin(u * math.pi) if u < 1 else 0)
        y = H * 0.47 + (i - (len(righe) - 1) / 2) * 170
        lay = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        testo_bordato(ImageDraw.Draw(lay, "RGBA"), (W / 2, 130), r, f, fill=(255, 255, 255), bordo=(80, 50, 110), sw=14)
        if abs(s - 1) > 0.01:
            lay = lay.resize((int(W * s), int(260 * s)), Image.BICUBIC)
        img.paste(lay, (int(W / 2 - lay.width / 2), int(y - lay.height / 2)), lay)
    if t > seg["t1"] - seg["t0"] - IRIDE:
        img = iride(img, 1 - (t - (seg["t1"] - seg["t0"] - IRIDE)) / IRIDE)
    return img


def fotogramma_finale(seg, t):
    c1, c2 = _P["colori_sigla"][:2]
    img = raggiera(t, c2, c1)
    d = ImageDraw.Draw(img, "RGBA")
    pids = list(_P["pg"])
    n = len(pids)
    for i, pid in enumerate(pids):
        x = W * (0.5 + (i - (n - 1) / 2) * min(0.22, 0.8 / max(1, n)))
        disegna_pg_semplice(img, pid, x, t + i * 0.4, alt=380, verso=1 if x < W / 2 else -1)
    u = ease((t - 0.2) / 0.6)
    testo_bordato(d, (W / 2, 200 - (1 - u) * 400), seg["testo"], font(170), fill=(255, 255, 255),
                  bordo=(80, 50, 110), sw=14)
    if t > 0.8:
        testo_bordato(d, (W / 2, 360), seg["sotto"], font(70, "SemiBold"), fill=(255, 255, 255),
                      bordo=(80, 50, 110), sw=8)
    dur = seg["t1"] - seg["t0"]
    if t < IRIDE:
        img = iride(img, t / IRIDE)
    if t > dur - 1.0:
        img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), min(1.0, t - dur + 1.0))
    return img


def iride(img, u, centro=(W / 2, H / 2)):
    u = max(0.0, min(1.0, u))
    if u >= 1:
        return img
    r = math.hypot(W, H) / 2 * ease(u) * 1.05
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([centro[0] - r, centro[1] - r, centro[0] + r, centro[1] + r], fill=255)
    nero = Image.new("RGB", (W, H), (20, 14, 30))
    return Image.composite(img, nero, m)


def particelle(img, eff, t, piedi_y, alt):
    u = (t - eff["t0"]) / 1.5
    if not 0 <= u < 1:
        return
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(int(eff["t0"] * 100))
    cx = eff["x"] * W
    cy = piedi_y - alt * 0.6
    for k in range(16):
        ang = rnd.uniform(0, 2 * math.pi)
        v = rnd.uniform(160, 330)
        x = cx + math.cos(ang) * v * u
        y = cy + math.sin(ang) * v * u * 0.7 - 120 * u
        a = int(255 * (1 - u))
        s = rnd.uniform(14, 26) * (1 - 0.4 * u)
        tipo = eff["tipo"]
        if tipo == "cuori":
            col = (240, 70, 110, a)
            d.ellipse([x - s, y - s, x, y], fill=col)
            d.ellipse([x, y - s, x + s, y], fill=col)
            d.polygon([(x - s, y - s / 2), (x + s, y - s / 2), (x, y + s)], fill=col)
        elif tipo == "note":
            col = (90, 80, 200, a)
            d.ellipse([x - s * 0.6, y, x + s * 0.4, y + s * 0.7], fill=col)
            d.line([(x + s * 0.35, y + s * 0.3), (x + s * 0.35, y - s * 1.2)], fill=col, width=5)
        else:  # stelline
            col = [(255, 214, 64, a), (255, 255, 255, a), (120, 200, 255, a)][k % 3]
            pts = []
            for i in range(10):
                r = s if i % 2 == 0 else s * 0.42
                aa = -math.pi / 2 + i * math.pi / 5 + t * 3
                pts.append((x + math.cos(aa) * r, y + math.sin(aa) * r))
            d.polygon(pts, fill=col)


def fotogramma_scena(seg, t, forza=None):
    key = seg["indice"]
    if key not in _cache_scenari:
        _cache_scenari[key] = Scenario(seg["scenario"], seg["ora"], W, H, seg["decori"], seg["seme"])
    sc = _cache_scenari[key]
    fps = _P["fps"]
    img = sc.cielo.copy()
    sc.anima_cielo(img, t)
    img.paste(sc.terra, (0, 0), sc.terra)
    interno = sc.nome in ("cameretta", "casa")
    piedi_y = sc.terra_y + (10 if interno else 45)
    tinta = TINTA_ORA[sc.ora] if not interno and sc.nome != "spazio" else (1, 1, 1)
    if sc.nome == "spazio":
        tinta = (0.92, 0.92, 1.0)
    alt_base = int(H * 0.42)

    # oggetti di scena
    for p in seg["props"]:
        if not p["t0"] <= t < p["t1"]:
            continue
        s = 1.0
        if t - p["t0"] < 0.35:
            u = (t - p["t0"]) / 0.35
            s = ease(u) * (1 + 0.25 * math.sin(u * math.pi))
        if p["t1"] - t < 0.3:
            s = max(0.01, (p["t1"] - t) / 0.3)
        im = sprite_oggetto(p["tipo"], int(150 * p["scala"]))
        if s < 0.99 or s > 1.01:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
        img.paste(im, (int(p["x"] * W - im.width / 2), int(piedi_y + 12 - p["y"] - im.height)), im)

    # personaggi
    posizioni = {}
    for pid, tr in seg["tracce"].items():
        if visibile(tr, t) or in_cammino(tr, t)[0]:
            posizioni[pid] = stato_x(tr, t)
    ombre = ImageDraw.Draw(img, "RGBA")
    for pid, x in posizioni.items():
        p = _P["pg"][pid]
        posa, verso, dy, sy = posa_di(pid, seg, t, fps, posizioni)
        if forza:
            posa = Posa(bocca=forza.get("bocca", 0.6), emozione="felice", braccio_s=posa.braccio_s,
                        braccio_d=posa.braccio_d, passo=posa.passo)
        alt = int(alt_base * p["altezza"])
        im, (fx, fy) = sprite_finale(p["tipo"], p["colore"], p["extra"], alt, posa, verso, tinta)
        if abs(sy - 1) > 0.02:
            im = im.resize((im.width, int(im.height * sy)), Image.BILINEAR)
            fy *= sy
        cx = x * W
        ow = alt * 0.32 * (1 - min(0.5, -dy / 400))
        ombre.ellipse([cx - ow, piedi_y - 16, cx + ow, piedi_y + 16], fill=(0, 0, 0, 45))
        img.paste(im, (int(cx - fx), int(piedi_y - fy + dy)), im)

    for eff in seg["effetti"]:
        particelle(img, eff, t, piedi_y, alt_base)
    sc.anima_davanti(img, t)

    # camera
    i = min(int(t * fps), len(seg["cam"]) - 1)
    z, cx, cy = seg["cam"][i] if not forza else (1.0, W / 2, H / 2)
    if z > 1.001:
        w, h = W / z, H / z
        x0 = min(max(0, cx - w / 2), W - w)
        y0 = min(max(0, cy - h / 2), H - h)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

    dur = seg["t1"] - seg["t0"]
    if t < IRIDE:
        img = iride(img, t / IRIDE)
    elif t > dur - IRIDE:
        img = iride(img, (dur - t) / IRIDE)
    return img


def sottotitolo(img, t_glob):
    for (a, b, nome, testo) in _P["sottotitoli"]:
        if a <= t_glob < b:
            d = ImageDraw.Draw(img, "RGBA")
            f = font(52, "SemiBold")
            righe, riga = [], ""
            for p in testo.split():
                if d.textlength(riga + " " + p, font=f) > W * 0.7:
                    righe.append(riga)
                    riga = p
                else:
                    riga = (riga + " " + p).strip()
            righe.append(riga)
            y = H - 60 - 66 * len(righe)
            for k, r in enumerate(righe):
                testo_bordato(d, (W / 2, y + k * 66), r, f, fill=(255, 255, 255), bordo=(30, 30, 40), sw=6)


def fotogramma(n):
    t = n / _P["fps"]
    for seg in _P["segmenti"]:
        if seg["t0"] <= t < seg["t1"]:
            break
    tl = t - seg["t0"]
    if seg["tipo"] == "sigla":
        img = fotogramma_sigla(seg, tl)
    elif seg["tipo"] == "finale":
        img = fotogramma_finale(seg, tl)
    else:
        img = fotogramma_scena(seg, tl)
    if _P["sottotitoli_video"]:
        sottotitolo(img, t)
    return img.convert("RGB").tobytes()


# ================================================================== audio, miniatura, testi

def mixa(piano, eventi, uscita):
    n = int(piano["durata"] * audio.SR) + audio.SR
    voce = np.zeros(n, np.float32)
    sfx = np.zeros(n, np.float32)
    for (t, traccia, x) in eventi:
        i = int(t * audio.SR)
        j = min(n, i + len(x))
        (voce if traccia == "voce" else sfx)[i:j] += x[:j - i]
    mus = np.zeros(n, np.float32)
    if piano["musica"]:
        m = audio.musica(piano["durata"], piano["musica"], seme=piano["seme_musica"])
        mus[:len(m)] = m[:n]
    # abbassa la musica quando qualcuno parla
    env = np.abs(voce)
    k = int(0.25 * audio.SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = 0.26 - 0.16 * np.clip(env * 12, 0, 1)
    mix = voce * 0.95 + mus * duck + sfx * 0.55
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    audio.scrivi_wav(uscita, mix[:int(piano["durata"] * audio.SR)])


def srt(piano, percorso):
    def ts(s):
        return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
    righe = []
    for i, (a, b, nome, testo) in enumerate(piano["sottotitoli"], 1):
        righe += [str(i), f"{ts(a)} --> {ts(b)}", testo, ""]
    Path(percorso).write_text("\n".join(righe), encoding="utf-8")


def miniatura(piano, ep, percorso):
    m = ep.get("miniatura", {})
    scene = [s for s in piano["segmenti"] if s["tipo"] == "scena"]
    seg = scene[min(m.get("scena", 1), len(scene)) - 1]
    if "secondo" in m:
        t = m["secondo"]
    else:
        t = (seg["t1"] - seg["t0"]) * 0.35
        for tr in seg["tracce"].values():
            if tr["parla"]:
                t = tr["parla"][0][0] + 0.5
                break
    img = fotogramma_scena(seg, t, forza={"bocca": 0.7})
    d = ImageDraw.Draw(img, "RGBA")
    testo = m.get("testo", piano["titolo"]).upper()
    f = font(150)
    while d.textlength(testo, font=f) > W * 0.9 and f.size > 70:
        f = font(f.size - 8)
    testo_bordato(d, (W / 2, 150), testo, f, fill=rgb(m.get("colore", "#FFE14D")), bordo=(50, 30, 70), sw=16)
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(percorso, quality=92)


def testo_youtube(ep, piano, percorso):
    nomi = ", ".join(p["nome"] for p in piano["pg"].values())
    desc = ep.get("descrizione", f"Un nuovo episodio con {nomi}!")
    tag = ep.get("tag", ["cartoni animati", "cartoni per bambini", "storie per bambini", "favole", "italiano"])
    min_, sec = divmod(int(piano["durata"]), 60)
    righe = [
        f"TITOLO: {piano['titolo'].replace(chr(10), ' ')}" + (f" | {piano['serie']}" if piano["serie"] else ""),
        "",
        "DESCRIZIONE:",
        desc,
        "",
        f"Personaggi: {nomi}",
        f"Durata: {min_}:{sec:02d}",
        "",
        "TAG: " + ", ".join(tag),
        "",
        "IMPOSTAZIONI YOUTUBE:",
        "- Pubblico: \"Sì, è destinato ai bambini\" (obbligatorio per legge COPPA)",
        "- Carica anche il file sottotitoli .srt (Sottotitoli > Carica file)",
        "- Miniatura: miniatura.jpg",
        "- Contenuto alterato o sintetico: le voci sono sintetiche; indicalo se YouTube lo chiede",
    ]
    Path(percorso).write_text("\n".join(righe), encoding="utf-8")


# ================================================================== main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scheda", help="sceneggiatura JSON")
    ap.add_argument("-o", "--uscita", help="cartella di uscita (default: cartoni/episodi/<nome>)")
    ap.add_argument("--foto", type=float, help="salva solo il fotogramma a questo secondo (PNG)")
    ap.add_argument("--anteprima", action="store_true", help="12 fotogrammi/s e qualità bassa: veloce")
    ap.add_argument("--processi", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()

    global _P, CARTELLA_SCHEDA
    scheda = Path(a.scheda)
    CARTELLA_SCHEDA = scheda.resolve().parent
    ep = json.loads(scheda.read_text(encoding="utf-8"))
    nome = scheda.stem
    out = Path(a.uscita) if a.uscita else QUI / "episodi" / nome
    out.mkdir(parents=True, exist_ok=True)
    fps = 12 if a.anteprima else ep.get("fps", 24)

    t0 = time.time()
    print(f"▶ {ep.get('titolo', nome)}")
    print("  preparo voci e tempi...")
    tmp = Path(tempfile.mkdtemp(prefix="cartone-"))
    piano, eventi = costruisci_piano(ep, fps, tmp)
    piano["musica"] = ep.get("musica", "allegra")
    piano["seme_musica"] = ep.get("seme_musica", sum(map(ord, nome)) % 1000)
    _P = piano
    n_fot = int(piano["durata"] * fps)
    print(f"  durata {piano['durata']:.1f} s · {n_fot} fotogrammi · {len(piano['sottotitoli'])} battute")

    if a.foto is not None:
        img = Image.frombytes("RGB", (W, H), fotogramma(int(a.foto * fps)))
        f = out / f"fotogramma-{a.foto:.1f}.png"
        img.save(f)
        print(f"✔ {f}")
        return

    pk = tmp / "piano.pkl"
    pk.write_bytes(pickle.dumps(piano))
    wav = tmp / "audio.wav"
    mixa(piano, eventi, wav)
    video = out / f"{nome}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
           "-i", "pipe:0", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast" if a.anteprima else "medium",
           "-crf", "30" if a.anteprima else "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-movflags", "+faststart", "-shortest", str(video)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    print(f"  disegno i fotogrammi con {a.processi} processi...")
    with mp.get_context("fork").Pool(a.processi, initializer=_init, initargs=(str(pk),)) as pool:
        for i, fr in enumerate(pool.imap(fotogramma, range(n_fot), chunksize=6)):
            ff.stdin.write(fr)
            if i % (fps * 10) == 0:
                el = time.time() - t0
                print(f"    {i / fps:6.1f}s / {piano['durata']:.0f}s   ({el:.0f}s trascorsi)", flush=True)
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg non è riuscito a creare il video")
    _init(str(pk))
    miniatura(piano, ep, out / "miniatura.jpg")
    srt(piano, out / f"{nome}.srt")
    testo_youtube(ep, piano, out / "youtube.txt")
    print(f"✔ Fatto in {time.time() - t0:.0f} s → {out}/")
    print(f"   {video.name}, miniatura.jpg, {nome}.srt, youtube.txt")


if __name__ == "__main__":
    main()
