#!/usr/bin/env python3
"""Fabbrica di cartoni animati 2D per YouTube (bambini).

Da una sceneggiatura JSON (personaggi, scene, battute, azioni) crea un episodio completo:
sigla con titolo, scene animate, musica originale, effetti sonori, transizioni, finale,
miniatura per YouTube, sottotitoli .srt e testo per la descrizione.

I personaggi possono essere:
  - disegnati dall'app (orso, coniglio, gatto, volpe, pulcino, bambino, bambina, panda_rosso);
  - "a ritagli": i disegni ORIGINALI di una scheda del personaggio, animati come marionette
    (vedi strumenti/ritaglia.py e motore/ritagli.py). Così restano identici alla scheda.

Uso:
    python3 cartoni/crea.py cartoni/esempi/la-sorpresa-di-bruno.json   # episodio completo
    python3 cartoni/crea.py episodio.json --foto 12.5                  # solo un fotogramma (prova veloce)
    python3 cartoni/crea.py episodio.json --anteprima                  # video veloce a bassa qualità
    python3 cartoni/crea.py episodio.json -o cartella/                 # cartella di uscita

Tutto gratis e in locale. Vedi cartoni/LEGGIMI.md per come si scrive una sceneggiatura.
"""
import argparse
import copy
import json
import math
import multiprocessing as mp
import os
import pickle
import random
import subprocess
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

from motore import audio  # noqa: E402
from motore.ambiente import Ambiente  # noqa: E402
from motore.personaggi import COLORI_BASE, TIPI, Posa, rgb, sprite  # noqa: E402
from motore.scenari import OGGETTI, TINTA_ORA, Scenario, SfondoImmagine, oggetto  # noqa: E402

FONT = QUI / "font" / "Fredoka.ttf"
W, H = 1920, 1080
OUT_W, OUT_H = 1920, 1080
SCALA_SCENA = 2  # le scene si disegnano in 4K e la camera inquadra dentro: primi piani nitidi
CARTELLA_SCHEDA = Path(".")
IRIDE = 0.7           # secondi di apertura/chiusura a cerchio
PAUSA_BATTUTA = 0.35  # silenzio dopo ogni battuta
VEL_CAMMINO = 240     # pixel al secondo (i personaggi a pezzi fanno ~3 passi al secondo)
VELOCITA = {"cammina": 1.0, "corre": 2.6, "piedi": 0.45}
GESTI = ("saluta", "balla", "indica", "evviva", "pensa", "applaude", "spallucce", "abbraccia", "annusa", "mescola")
EMOZIONI = ("felice", "neutro", "triste", "sorpreso", "arrabbiato", "paura", "ride", "beato", "assonnato",
            "innamorato")
VOCI_DEFAULT = {
    "orso": ("riccardo", -1.5, 0.95), "coniglio": ("paola", 3.5, 1.05), "gatto": ("paola", 2.0, 1.0),
    "volpe": ("riccardo", 1.5, 1.05), "pulcino": ("paola", 6.0, 1.1), "bambino": ("paola", 2.5, 1.0),
    "bambina": ("paola", 4.0, 1.0), "panda_rosso": ("paola", 3.0, 1.0), "ritagli": ("paola", 3.0, 1.0),
}
LIVELLO_SFX = {"swish": 0.7, "plop": 0.8, "ding": 0.6, "tonfo": 0.9, "slurp": 0.7, "punta_di_piedi": 0.6,
               "passetti": 0.6, "cucchiaino": 0.6, "versa": 0.6, "sacchetto": 0.6, "risatina": 0.7, "zzz": 0.45,
               "stupore": 0.7, "scivola": 0.6, "pop": 0.6, "boing": 0.6, "magia": 0.55, "whoosh": 0.35}


def percorso(p):
    p = Path(p)
    return p if p.is_absolute() else (CARTELLA_SCHEDA / p).resolve()


def sfx(nome):
    x = audio.effetto(nome)
    m = np.abs(x).max()
    return x / m * LIVELLO_SFX.get(nome, 0.6) if m > 0 else x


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

def costruisci_piano(ep, fps):
    """Legge la sceneggiatura, genera le voci e calcola i tempi di tutto."""
    pg = {}
    for pid, c in ep["personaggi"].items():
        tipo = c.get("tipo", "orso")
        if tipo not in TIPI and tipo != "ritagli":
            raise SystemExit(f"Personaggio '{pid}': tipo '{tipo}' sconosciuto. Tipi: {', '.join(TIPI)}, ritagli")
        v, tono, vel = VOCI_DEFAULT[tipo]
        extra = tuple(sorted((k, c[k]) for k in ("capelli", "pelle", "pantaloni", "crema", "zampe") if k in c))
        pg[pid] = dict(tipo=tipo, colore=c.get("colore", COLORI_BASE.get(tipo, "#888888")), extra=extra,
                       nome=c.get("nome", pid.capitalize()), voce=c.get("voce", v), tono=c.get("tono", tono),
                       velocita=c.get("velocita", vel),
                       altezza=c.get("altezza", 0.75 if tipo == "pulcino" else 1.0),
                       cartella=str(percorso(c["cartella"])) if tipo == "ritagli" else None,
                       andatura=c.get("andatura", "cammina"), mano=tuple(c.get("mano", (0.2, 0.36))))
    narr = ep.get("narratore", {})
    narratore = dict(voce=narr.get("voce", "paola"), tono=narr.get("tono", 0.0), velocita=narr.get("velocita", 0.95))

    audio_ev = []   # (t, traccia, array)
    sottotitoli = []
    segmenti = []
    silenzi = []

    def voce_di(chi):
        p = pg[chi] if chi in pg else narratore
        return p["voce"], p["tono"], p["velocita"]

    # ---------------- sigla
    sig = ep.get("sigla", {})
    titolo = ep.get("titolo", "Un nuovo episodio")
    dur_sigla = sig.get("durata", 4.0)
    if ep.get("leggi_titolo", True):
        x = audio.parla(titolo.replace("\n", " "), *voce_di("narratore"))
        audio_ev.append((1.2, "voce", x))
        dur_sigla = max(dur_sigla, 1.2 + len(x) / audio.SR + 1.3)
    audio_ev.append((0.3, "sfx", sfx("magia")))
    segmenti.append(dict(tipo="sigla", t0=0.0, t1=dur_sigla, sfondo=str(percorso(sig["sfondo"])) if sig.get("sfondo") else None,
                         neve=sig.get("neve", False), sopra=sig.get("sopra", ep.get("serie", "")),
                         con_personaggi=sig.get("personaggi", True), musica=ep.get("musica", "allegra")))
    t_glob = dur_sigla

    # ---------------- scene
    scene = ep["scene"]
    for si, sc in enumerate(scene):
        stato = {}
        tracce = {pid: dict(mov=[], vis=[], salti=[], gesti=[], emo=[], parla=[], guarda=[], pose=[], cadute=[],
                            buio=[], _x0=0.5, _y0=0.0) for pid in pg}
        porte = [v for v in sc.get("ambiente", []) if v.get("tipo") == "porta"]
        for v in porte:
            v["eventi"] = []
        scosse = [v for v in sc.get("ambiente", []) if v.get("tipo") == "scuote"]
        for v in scosse:
            v["eventi"] = []

        def porta_a(x):
            for v in porte:
                z = v["zona"]
                if z[0] - 40 <= x * OUT_W <= z[2] + 40:
                    return v
            return None

        def muovi_porta(v, t0, t1, a1):
            if a1 > 0:  # se qualcuno la riapre, la chiusura già prevista lì vicino non serve più
                v["eventi"] = [e for e in v["eventi"] if not (e[3] == 0 and e[0] >= t0 - 0.3)]
            ev = v["eventi"]
            a0 = ev[-1][3] if ev else 0.0
            ev.append([t0, t1, a0, a1])
            if os.environ.get("DEBUG_PORTA"):
                print("porta", si, [round(x, 2) for x in (t0, t1, a0, a1)])
        for pid, pos in sc.get("in_scena", {}).items():
            if pid not in pg:
                raise SystemExit(f"Scena {si + 1}: personaggio '{pid}' non definito")
            pos = pos if isinstance(pos, dict) else {"x": pos}
            stato[pid] = dict(x=pos.get("x", 0.5), y=pos.get("y", 0.0), vis=True)
            tracce[pid]["_x0"] = pos.get("x", 0.5)
            tracce[pid]["_y0"] = pos.get("y", 0.0)
            tracce[pid]["vis"].append((0.0, True))
            tracce[pid]["emo"].append((0.0, pos.get("emozione", "felice")))
            if "guarda" in pos:
                tracce[pid]["guarda"].append((0.0, pos["guarda"]))
            if "posa" in pos:
                tracce[pid]["pose"].append((0.0, pos["posa"]))
        for pid in pg:
            if pid not in stato:
                stato[pid] = dict(x=-0.3, y=0.0, vis=False)
                tracce[pid]["vis"].append((0.0, False))
                tracce[pid]["emo"].append((0.0, "felice"))
        props, effetti, camere, suoni = [], [], [], []
        for o in sc.get("oggetti", []):
            if o.get("immagine"):
                o = dict(o, tipo=str(percorso(o["immagine"])))
            if o.get("tipo") in OGGETTI or o.get("immagine"):
                props.append(dict(tipo=o["tipo"], cambi=[], scala=o.get("scala", 1.0), id=o.get("id", o["tipo"]),
                                  t0=-1, t1=1e9, chiavi=[(-1, o.get("x", 0.5), o.get("y", 0), None)],
                                  davanti=o.get("davanti", False)))
        apertura = sc.get("apertura", "cerchio")
        t = (IRIDE + 0.3) if apertura != "taglio" else 0.25
        prec = t

        def prop(pid_):
            for p in props:
                if p["id"] == pid_:
                    return p
            raise SystemExit(f"Scena {si + 1}: oggetto '{pid_}' non trovato (usa 'mostra' o 'oggetti' con un id)")

        for a in sc.get("azioni", []):
            inizio = prec if a.get("insieme") else t
            inizio += a.get("ritardo", 0.0)
            dur = 0.0
            chi = a.get("chi")
            if chi is not None and chi not in pg:
                raise SystemExit(f"Scena {si + 1}: '{chi}' non è tra i personaggi")
            stile = "corre" if a.get("veloce") else ("piedi" if a.get("punta_di_piedi") else "cammina")
            vel = VEL_CAMMINO * VELOCITA[stile] * a.get("velocita", 1.0)
            if "pausa" in a:
                dur = max(dur, float(a["pausa"]))
            if "emozione" in a and chi:
                tracce[chi]["emo"].append((inizio, a["emozione"]))
            if "guarda" in a and chi:
                tracce[chi]["guarda"].append((inizio, a["guarda"]))
            if "posa" in a and chi:
                tracce[chi]["pose"].append((inizio, a["posa"]))
            if (a.get("apre") or a.get("chiude")) and porte:  # porta aperta/chiusa a mano
                pv = porta_a(float(a["x"])) if "x" in a else porte[0]
                if pv is not None:
                    muovi_porta(pv, inizio, inizio + 0.7, 1.0 if a.get("apre") else 0.0)
                    suoni.append((inizio + (0 if a.get("apre") else 0.6), "swish" if a.get("apre") else "tonfo"))
                    dur = max(dur, 0.7)
            if a.get("appare") and chi:  # compare sul posto (es. dalla porta di casa)
                stato[chi]["x"] = float(a.get("x", stato[chi]["x"]))
                pv = porta_a(stato[chi]["x"])
                if pv is not None:
                    # la porta si apre, il personaggio esce dal buio di casa, poi la porta si richiude
                    muovi_porta(pv, inizio - 0.7, inizio - 0.05, 1.0)
                    muovi_porta(pv, inizio + 1.9, inizio + 2.6, 0.0)
                    tracce[chi]["buio"].append((inizio, inizio + 0.6, 1.0, 0.0))
                    suoni.append((inizio - 0.7, "swish"))
                tracce[chi]["vis"].append((inizio, True))
                tracce[chi]["mov"].append((inizio, inizio + 0.01, stato[chi]["x"], stato[chi]["x"], "cammina"))
                if "y" in a:
                    stato[chi]["y"] = float(a["y"])
                    tracce[chi]["salti"].append((inizio - 0.01, inizio, 0, a["y"], a["y"]))
                stato[chi]["vis"] = True
            if a.get("sparisce") and chi:
                pv = porta_a(stato[chi]["x"])
                if pv is not None:
                    # entra in casa: la porta si apre mentre arriva, sparisce nel buio, poi si chiude
                    t_arr = tracce[chi]["mov"][-1][1] if tracce[chi]["mov"] else inizio
                    ap = min(inizio, t_arr) - 0.9
                    muovi_porta(pv, ap, ap + 0.6, 1.0)
                    tracce[chi]["buio"].append((inizio - 0.05, inizio + 0.5, 0.0, 1.0))
                    muovi_porta(pv, inizio + 0.6, inizio + 1.3, 0.0)
                    suoni.append((inizio + 1.2, "tonfo"))
                    inizio += 0.5
                    dur = max(dur, 1.4)
                tracce[chi]["vis"].append((inizio, False))
                stato[chi]["vis"] = False
            if "entra" in a and chi:
                lato = a["entra"]
                x0 = -0.15 if lato == "sinistra" else 1.15
                x1 = a.get("x", stato[chi]["x"] if stato[chi]["vis"] else 0.5)
                d = abs(x1 - x0) * W / vel
                if "y" in a:
                    stato[chi]["y"] = a["y"]
                    tracce[chi]["salti"].append((inizio - 0.01, inizio, 0, a["y"], a["y"]))
                tracce[chi]["vis"].append((inizio, True))
                tracce[chi]["mov"].append((inizio, inizio + d, x0, x1, stile))
                stato[chi].update(x=x1, vis=True)
                dur = max(dur, d)
            if "va_a" in a and chi:
                x0, x1 = stato[chi]["x"], float(a["va_a"])
                d = max(0.4, abs(x1 - x0) * W / vel)
                tracce[chi]["mov"].append((inizio, inizio + d, x0, x1, stile))
                stato[chi]["x"] = x1
                dur = max(dur, d)
            if "esce" in a and chi:
                x0 = stato[chi]["x"]
                x1 = -0.2 if a["esce"] == "sinistra" else 1.2
                d = abs(x1 - x0) * W / vel
                tracce[chi]["mov"].append((inizio, inizio + d, x0, x1, stile))
                tracce[chi]["vis"].append((inizio + d, False))
                stato[chi].update(x=x1, vis=False)
                dur = max(dur, d)
            if "a_y" in a and chi and any(k in a for k in ("entra", "va_a", "esce")):
                # cammina anche in profondità (verso la camera o lontano): y cambia senza salto
                d_m = tracce[chi]["mov"][-1][1] - inizio if tracce[chi]["mov"] else 1.0
                tracce[chi]["salti"].append((inizio, inizio + max(0.3, d_m), 0, stato[chi]["y"], float(a["a_y"])))
                stato[chi]["y"] = float(a["a_y"])
            if stile != "cammina" and chi and any(k in a for k in ("entra", "va_a", "esce")) and not a.get("muto"):
                suoni.append((inizio, "passetti" if stile == "corre" else "punta_di_piedi"))
            if (a.get("salta") or "sale" in a) and chi:
                n = 1 if isinstance(a.get("salta", True), bool) else int(a["salta"])
                y0 = stato[chi]["y"]
                y1 = float(a.get("sale", y0))
                dj = a.get("durata_salto", 0.75)
                for k in range(n):
                    ya, yb = (y0, y1) if k == n - 1 else (y0, y0)
                    tracce[chi]["salti"].append((inizio + k * dj, inizio + k * dj + dj - 0.05, a.get("altezza_salto", 170), ya, yb))
                    suoni.append((inizio + k * dj, "boing"))
                    if yb > 1:  # atterra sopra un mobile: quello che c'è sopra sobbalza
                        for v in scosse:
                            if v["zona"][0] <= stato[chi]["x"] * OUT_W <= v["zona"][2]:
                                v["eventi"].append(inizio + k * dj + dj - 0.05)
                stato[chi]["y"] = y1
                dur = max(dur, n * dj)
            if "cade" in a and chi:
                d = float(a["cade"]) if not isinstance(a["cade"], bool) else 2.0
                tracce[chi]["cadute"].append((inizio, inizio + d))
                suoni.append((inizio, "scivola"))
                suoni.append((inizio + 0.3, "tonfo"))
                effetti.append(dict(tipo="stordito", x=None, t0=inizio + 0.35, chi=chi, dur=min(d - 0.4, 2.0)))
                dur = max(dur, d)
            testo = a.get("dice") or a.get("narratore")
            if testo:
                parlante = chi if a.get("dice") else "narratore"
                if a.get("file_voce"):  # voce registrata o fatta con un servizio esterno
                    x = audio.ffmpeg_filtro(percorso(a["file_voce"]).read_bytes(), "anull")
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
                gd = max(dur - PAUSA_BATTUTA, a.get("durata", 1.6))
                tracce[chi]["gesti"].append((inizio, inizio + gd, a["gesto"]))
                dur = max(dur, gd)
            if "mostra" in a:
                tipo = a["mostra"]
                if tipo.endswith(".png"):
                    tipo = str(percorso(tipo))
                px = a.get("x", stato[chi]["x"] + 0.09 if chi else 0.5)
                props.append(dict(tipo=tipo, cambi=[], scala=a.get("scala", 1.0), id=a.get("id", tipo), t0=inizio, t1=1e9,
                                  chiavi=[(inizio, px, a.get("y", 0), chi if a.get("in_mano") else None)],
                                  davanti=a.get("davanti", False)))
                if not a.get("muto"):
                    suoni.append((inizio, "pop"))
                dur = max(dur, 0.6)
            if "prende" in a and chi:
                prop(a["prende"])["chiavi"].append((inizio + 0.15, None, None, chi))
                tracce[chi]["gesti"].append((inizio, inizio + 0.4, "prende"))
                if not a.get("muto"):
                    suoni.append((inizio + 0.1, "swish"))
                dur = max(dur, 0.5)
            if "posa_oggetto" in a:
                po = a["posa_oggetto"]
                prop(po["id"])["chiavi"].append((inizio + 0.2, po.get("x", 0.5), po.get("y", 0), None, po.get("scala")))
                if chi:
                    tracce[chi]["gesti"].append((inizio, inizio + 0.4, "prende"))
                dur = max(dur, 0.5)
            if "cambia" in a:  # cambia l'aspetto di un oggetto (es. la tazza ora ha il marshmallow)
                c = a["cambia"]
                nuovo = c.get("immagine") or c.get("tipo")
                prop(c["id"])["cambi"].append((inizio, str(percorso(nuovo)) if nuovo.endswith(".png") else nuovo))
                dur = max(dur, 0.2)
            if "nascondi" in a:
                for p in props:
                    if p["id"] == a["nascondi"] and p["t1"] > inizio:
                        p["t1"] = inizio + 0.3
                if a.get("suono_nascondi", "pop"):
                    suoni.append((inizio, a.get("suono_nascondi", "pop")))
                dur = max(dur, 0.4)
            if "effetto" in a:
                ex = a.get("x")
                effetti.append(dict(tipo=a["effetto"], x=ex, t0=inizio, chi=chi, dur=a.get("durata_effetto", 1.6)))
                if a["effetto"] in ("stelline", "cuori") and not a.get("muto"):
                    suoni.append((inizio, "magia"))
                if a["effetto"] == "zzz":
                    suoni.append((inizio, "zzz"))
                dur = max(dur, 1.2)
            if "suono" in a:
                for nome in ([a["suono"]] if isinstance(a["suono"], str) else a["suono"]):
                    suoni.append((inizio, nome))
                dur = max(dur, 0.3)
            if "silenzio" in a:
                silenzi.append((t_glob + inizio, t_glob + inizio + float(a["silenzio"])))
                dur = max(dur, float(a["silenzio"]))
            if "camera" in a:
                cam = a["camera"] if isinstance(a["camera"], dict) else {"tipo": a["camera"]}
                cam.setdefault("taglio", a.get("taglio_camera", False))
                camere.append((inizio, inizio + max(dur, a.get("durata_camera", cam.get("durata", 1.5))),
                               cam.get("tipo", "medio"), cam.get("su", a.get("su", chi)), cam))
            prec = inizio
            t = max(t, inizio + dur)
        chiusura = sc.get("chiusura", "cerchio")
        durata = t + (0.8 + IRIDE if chiusura != "taglio" else 0.35) + sc.get("coda", 0.0)
        for ts, nome in suoni:
            audio_ev.append((t_glob + ts, "sfx", sfx(nome)))
        if chiusura == "cerchio":
            audio_ev.append((t_glob + durata - IRIDE, "sfx", sfx("whoosh")))
        segmenti.append(dict(tipo="scena", indice=si, t0=t_glob, t1=t_glob + durata,
                             scenario=sc.get("scenario", "prato"), ora=sc.get("ora", "giorno"),
                             sfondo=str(percorso(sc["sfondo"])) if sc.get("sfondo") else None,
                             pavimento=sc.get("pavimento", 0.92), neve=sc.get("neve", False), ambiente=sc.get("ambiente", []), luce_pg=sc.get("luce_personaggi"), prospettiva=sc.get("prospettiva"), zoom_auto=sc.get("zoom_auto", 1.4), camera_morbida=sc.get("camera_morbida", 3.2),
                             davanti=[str(percorso(d)) if isinstance(d, str) else d for d in sc.get("davanti", [])], altezza_pg=sc.get("altezza_personaggi", 0.42),
                             tinta=tuple(sc["tinta"]) if "tinta" in sc else None,
                             apertura=apertura, chiusura=chiusura, musica=sc.get("musica", ep.get("musica", "allegra")),
                             decori=[o for o in sc.get("oggetti", []) if o.get("tipo") not in OGGETTI and not o.get("immagine")],
                             tracce=tracce, props=props, effetti=effetti, camere=camere,
                             camera=sc.get("camera", "auto"), seme=si + 1))
        t_glob += durata

    # ---------------- finale
    fine = ep.get("finale", {})
    testo_fine = fine.get("dice", "Ciao ciao, amici! Alla prossima avventura!")
    dur_fine = fine.get("durata", 5.0)
    if testo_fine:
        x = audio.parla(testo_fine, *voce_di(fine.get("chi", "narratore")))
        audio_ev.append((t_glob + 0.8, "voce", x))
        sottotitoli.append((t_glob + 0.8, t_glob + 0.8 + len(x) / audio.SR, "", testo_fine))
        dur_fine = max(dur_fine, 0.8 + len(x) / audio.SR + 2.5)
    audio_ev.append((t_glob + 0.2, "sfx", sfx("magia")))
    segmenti.append(dict(tipo="finale", t0=t_glob, t1=t_glob + dur_fine, testo=fine.get("testo", "Ciao ciao!"),
                         sotto=fine.get("sottotitolo", "Alla prossima avventura!"),
                         immagine=str(percorso(fine["immagine"])) if fine.get("immagine") else None,
                         sfondo=str(percorso(fine["sfondo"])) if fine.get("sfondo") else None,
                         personaggi=fine.get("personaggi", list(pg)), musica=ep.get("musica", "allegra")))
    t_glob += dur_fine

    piano = dict(W=W, H=H, fps=fps, pg=pg, segmenti=segmenti, durata=t_glob, titolo=titolo,
                 serie=ep.get("serie", ""), sottotitoli_video=ep.get("sottotitoli", False),
                 sottotitoli=sottotitoli, silenzi=silenzi,
                 colori_sigla=ep.get("colori_sigla", ["#FFD43B", "#FFB800"]))
    _camere(piano)
    return piano, audio_ev


ZOOM_MAX = 2.4
TIPI_CAMERA = {"largo": 1.0, "medio": 1.3, "vicino": 1.6, "primo_piano": 2.0, "segui": 1.35, "dettaglio": 2.3}


def _camere(piano):
    """Regia della telecamera, fotogramma per fotogramma.
    - "auto" (predefinita): inquadra chi è in scena; segue chi corre lasciandogli spazio davanti; si avvicina
      a chi parla; si allarga quando entra qualcuno.
    - azioni con "camera": largo | medio | vicino | primo_piano | dettaglio | segui (su = personaggio),
      oppure {"tipo": "panoramica", "da": [x, y, zoom], "a": [x, y, zoom]} (x, y in frazioni dello schermo),
      {"tipo": "punto", "x":.., "y":.., "zoom":..}; "taglio": true = stacco netto invece del movimento.
    - "fissa": nessun movimento se non quello chiesto dalle azioni.
    I movimenti seguono una molla smorzata: partono e si fermano dolcemente, come un carrello vero."""
    fps = piano["fps"]
    for seg in piano["segmenti"]:
        if seg["tipo"] != "scena":
            continue
        n = int(math.ceil((seg["t1"] - seg["t0"]) * fps)) + 2
        cam = np.zeros((n, 3), dtype=np.float32)
        piedi = (seg["pavimento"] * H if seg["pavimento"] <= 1.5 else seg["pavimento"]) if seg["sfondo"] else H * 0.86 + 45
        alt = H * seg["altezza_pg"]
        modo = seg["camera"]

        def corpo_di(pid, t):
            tr = seg["tracce"][pid]
            if not (visibile(tr, t) or in_cammino(tr, t)[0]):
                return None
            x = stato_x(tr, t) * W
            if x < -alt * 0.2 or x > W + alt * 0.2:
                return None
            h = alt * piano["pg"][pid]["altezza"]
            yb = piedi - stato_y(tr, t)
            return x, yb - h, yb, h

        def inquadra(pids, t, zmax=1.45):
            box = [c for c in (corpo_di(p, t) for p in pids) if c]
            if not box:
                return None
            x0 = min(b[0] for b in box) - max(b[3] for b in box) * 0.55
            x1 = max(b[0] for b in box) + max(b[3] for b in box) * 0.55
            y0 = min(b[1] for b in box) - max(b[3] for b in box) * 0.18
            y1 = max(b[2] for b in box) + max(b[3] for b in box) * 0.12
            z = max(1.0, min(zmax, W / max(1, x1 - x0), H / max(1, y1 - y0)))
            return z, (x0 + x1) / 2, (y0 + y1) / 2

        def avanti(pid, t):
            """Spazio davanti a chi si muove (la camera anticipa la direzione)."""
            tr = seg["tracce"][pid]
            d = in_cammino(tr, t)[0]
            if not d:
                return 0.0
            return d * W * 0.12

        def bersaglio(t):
            for (a, b, tipo, su, extra) in seg["camere"]:
                if a <= t < b:
                    if tipo == "panoramica":
                        u = ease((t - a) / max(0.01, b - a))
                        da, aa = extra["da"], extra["a"]
                        return ((da[2] + (aa[2] - da[2]) * u), (da[0] + (aa[0] - da[0]) * u) * W,
                                (da[1] + (aa[1] - da[1]) * u) * H), extra.get("taglio") and t - a < 1.0 / fps
                    if tipo == "punto":
                        return (extra.get("zoom", 1.3), extra["x"] * W, extra["y"] * H), extra.get("taglio") and t - a < 1.0 / fps
                    if tipo == "largo":
                        return (1.0, W / 2, H / 2), extra.get("taglio") and t - a < 1.0 / fps
                    if tipo == "insieme":
                        r = inquadra(list(seg["tracce"]), t, extra.get("zoom", 1.45))
                        if r:
                            return r, extra.get("taglio") and t - a < 1.0 / fps
                        continue
                    c = corpo_di(su, t) if su in seg["tracce"] else None
                    if c:
                        x, ytop, yb, h = c
                        z = extra.get("zoom", TIPI_CAMERA.get(tipo, 1.25))
                        fy = {"primo_piano": 0.22, "dettaglio": 0.3, "vicino": 0.35}.get(tipo, 0.5)
                        y = ytop + h * fy if tipo in ("primo_piano", "dettaglio", "vicino") else (ytop + yb) / 2
                        return (z, x + avanti(su, t) / z, y), extra.get("taglio") and t - a < 1.0 / fps
            if modo == "fissa":
                return (1.0, W / 2, H / 2), False
            # regia automatica
            chi = [p for p in seg["tracce"] if corpo_di(p, t)]
            for pid, tr in seg["tracce"].items():
                for (a, b, _) in tr["parla"]:
                    if a <= t < b + 0.3 and corpo_di(pid, t):
                        x, ytop, yb, h = corpo_di(pid, t)
                        return (1.35, x, ytop + h * 0.4), False
            if not chi:
                return (1.0, W / 2, H / 2), False
            mov = [p for p in chi if in_cammino(seg["tracce"][p], t)[0]]
            r = inquadra(chi, t, float(seg.get("zoom_auto", 1.4)))
            if r is None:
                return (1.0, W / 2, H / 2), False
            z, x, y = r
            if len(mov) == 1:
                x += avanti(mov[0], t) / z
            return (z, x, y), False

        om = float(seg.get("camera_morbida", 3.2))  # rigidità della molla (più alto = più pronta)
        st = None
        vel = np.zeros(3)
        dt = 1.0 / fps
        for i in range(n):
            t = i / fps
            (tz, tx, ty), stacco = bersaglio(t)
            om_t = om
            for (a_, b_, _, _, ex_) in seg["camere"]:
                if a_ <= t < b_ and ex_.get("frusta"):
                    om_t = 11.0  # panoramica a frusta: veloce, con sfocatura di movimento
            tz = min(ZOOM_MAX, max(1.0, tz))
            tgt = np.array([tz, tx, ty], np.float64)
            if st is None or stacco:
                st = tgt.copy()
                vel[:] = 0
            else:
                for _ in range(2):  # due mezzi passi: più stabile
                    h_ = dt / 2
                    acc = om_t * om_t * (tgt - st) - 2 * om_t * vel
                    vel += acc * h_
                    st += vel * h_
            z = max(1.0, st[0])
            hw, hh = W / (2 * z), H / (2 * z)
            cam[i] = (z, min(max(st[1], hw), W - hw), min(max(st[2], hh), H - hh))
        seg["cam"] = cam


# ================================================================== stato dei personaggi nel tempo

def stato_x(tr, t):
    x = None
    for m in tr["mov"]:
        a, b, x0, x1 = m[:4]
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


def stato_y_base(tr, t):
    """Altezza del piano d'appoggio sotto i piedi (senza l'arco del salto): serve per l'ombra."""
    y = tr.get("_y0", 0.0)
    for (a, b, h, y0, y1) in tr["salti"]:
        if t >= b:
            y = y1
        elif t >= a:
            u = (t - a) / (b - a)
            if h == 0:
                return y0 + (y1 - y0) * u
            return y0 if u < 0.5 else y1
    return y


def stato_y(tr, t):
    """Altezza dei piedi sopra il pavimento (pixel su 1080), compresi i salti."""
    y = tr.get("_y0", 0.0)
    for (a, b, h, y0, y1) in tr["salti"]:
        if t >= b:
            y = y1
        elif t >= a:
            u = (t - a) / (b - a)
            return y0 + (y1 - y0) * u + math.sin(math.pi * u) * h
    return y


def in_salto(tr, t):
    for (a, b, h, y0, y1) in tr["salti"]:
        if a <= t < b and h > 0:
            return (t - a) / (b - a)
    return None


def ultimo(eventi, t, default=None):
    v = default
    for (a, val) in eventi:
        if a <= t:
            v = val
    return v


def visibile(tr, t):
    return ultimo(tr["vis"], t, False)


def in_cammino(tr, t):
    for m in tr["mov"]:
        a, b, x0, x1 = m[:4]
        if a <= t < b:
            return (1 if x1 > x0 else -1), t - a, (m[4] if len(m) > 4 else "cammina"), b - t
    return 0, 0, None, 0


def parla_ora(tr, t, fps):
    for (a, b, env) in tr["parla"]:
        if a <= t < b:
            i = int((t - a) * fps)
            return float(env[min(i, len(env) - 1)]), True
    return 0.0, False


def gesto_ora(tr, t):
    g = None
    for (a, b, nome) in tr["gesti"]:
        if a <= t < b:
            g = (nome, t - a, b - t)
    return g


def verso_auto(pid, seg, t, fps, posizioni):
    tr = seg["tracce"][pid]
    x = posizioni[pid]
    esplicito = ultimo(tr["guarda"], t, None)
    if esplicito in ("sinistra", "destra"):
        return -1 if esplicito == "sinistra" else 1, True
    if esplicito == "camera":
        return 0, True
    altri = {q: posizioni[q] for q in posizioni if q != pid}
    if esplicito in altri:
        return (1 if altri[esplicito] >= x else -1), True
    bersaglio = None
    for q, tq in seg["tracce"].items():
        if q != pid and q in altri and parla_ora(tq, t, fps)[1]:
            bersaglio = altri[q]
    if bersaglio is None and altri:
        bersaglio = min(altri.values(), key=lambda v: abs(v - x))
    if bersaglio is not None:
        return (1 if bersaglio >= x else -1), False
    return (1 if x < 0.5 else -1), False


def posa_di(pid, seg, t, fps, posizioni):
    """Posa dei personaggi disegnati dall'app (vettoriali)."""
    tr = seg["tracce"][pid]
    emo = ultimo(tr["emo"], t, "felice")
    bocca, parlando = parla_ora(tr, t, fps)
    direzione, tw, stile, _ = in_cammino(tr, t)
    verso, _ = verso_auto(pid, seg, t, fps, posizioni)
    if direzione:
        verso = direzione
    verso = verso or 1
    seme = sum(map(ord, pid))
    bs = bd = 20 + 4 * math.sin(t * 1.7 + seme)
    passo = 0.0
    dy = 0.0
    sy = 1.0 + 0.012 * math.sin(t * 2.4 + seme)
    if direzione:
        f = {"corre": 4.0, "piedi": 1.2}.get(stile, 2.3)
        ph = tw * f * 2 * math.pi
        passo = math.sin(ph)
        bs = 20 + 18 * math.sin(ph)
        bd = 20 - 18 * math.sin(ph)
        dy = -abs(math.sin(ph)) * (22 if stile == "piedi" else 14)
    g = gesto_ora(tr, t)
    if g:
        nome, da, manca = g
        f = ease(min(da, manca) / 0.25)
        gs, gd = bs, bd
        if nome == "saluta":
            gd = 125 + 25 * math.sin(da * 11)
        elif nome == "balla":
            gs = 120 + 40 * math.sin(da * 7)
            gd = 120 - 40 * math.sin(da * 7)
            dy -= abs(math.sin(da * 7)) * 22
            passo = 0.6 * math.sin(da * 7)
        elif nome in ("indica", "prende"):
            gd = 95
        elif nome == "evviva":
            gs = gd = 155 + 8 * math.sin(da * 16)
            dy -= abs(math.sin(da * 6)) * 12
        elif nome == "pensa":
            gd = 150
        elif nome == "applaude":
            gs = gd = 55 + 22 * math.sin(da * 18)
        elif nome == "spallucce":
            gs = gd = 62
        elif nome == "abbraccia":
            gs = gd = 85
        elif nome == "mescola":
            gd = 80 + 15 * math.sin(da * 9)
        bs = bs + (gs - bs) * f
        bd = bd + (gd - bd) * f
    u = in_salto(tr, t)
    if u is not None:
        sy = 0.88 if u < 0.08 or u > 0.92 else 1.07
        bs = bd = 120
    if emo == "ride":
        bocca = max(bocca, 0.4 + 0.5 * abs(math.sin(t * 13)))
        dy -= abs(math.sin(t * 13)) * 6
    per = 3.3 + (seme % 7) * 0.31
    chiusi = ((t + seme * 0.37) % per) < 0.13
    posa = Posa(bocca=round(bocca * 5) / 5, occhi_chiusi=chiusi, emozione=emo,
                braccio_s=round(bs / 5) * 5, braccio_d=round(bd / 5) * 5, passo=round(passo * 4) / 4, sguardo=0.5)
    return posa, verso, dy, sy


# ------------------------------------------------------------------ personaggi a ritagli

_ritagli = {}


def ritagli_di(cartella):
    if cartella not in _ritagli:
        from motore.ritagli import Personaggio
        _ritagli[cartella] = Personaggio(cartella)
    return _ritagli[cartella]


ESPR_RITAGLI = {"felice": "felice", "neutro": "felice", "beato": "ride", "innamorato": "felice", "paura": "sorpreso",
                "ride": "ride", "sorpreso": "sorpreso", "triste": "triste", "arrabbiato": "arrabbiato",
                "assonnato": "assonnato"}


def stato_ritagli(pid, seg, t, fps, posizioni):
    """Sceglie posa, espressione e movimento delle ossa per un personaggio a ritagli.
    Restituisce (posa, espressione, angoli, verso, dy, sx, sy, rotazione)."""
    pgc = _P["pg"][pid]
    R = ritagli_di(pgc["cartella"])
    tr = seg["tracce"][pid]
    seme = sum(map(ord, pid)) * 0.37
    emo = ultimo(tr["emo"], t, "felice")
    esp = ESPR_RITAGLI.get(emo, emo)  # se la scheda non ha quella testa resta il viso normale
    direzione, tw, stile, manca = in_cammino(tr, t)
    verso, esplicito = verso_auto(pid, seg, t, fps, posizioni)
    forzata = ultimo(tr["pose"], t, None)
    ang = {}
    dy, sx, sy, rot = 0.0, 1.0, 1.0, 0.0
    # --- respiro e piccoli movimenti continui (vita)
    resp = math.sin(t * 2.3 + seme)
    sy = 1 + 0.012 * resp
    sx = 1 - 0.006 * resp
    ang["testa"] = 2.2 * math.sin(t * 0.9 + seme) + 1.2 * math.sin(t * 2.1 + seme)
    ang["coda"] = 7 * math.sin(t * 1.7 + seme)
    ang["braccio_a"] = 2 * math.sin(t * 1.3 + seme)
    ang["braccio_b"] = -2 * math.sin(t * 1.3 + seme + 1)
    ang["orecchio_a"] = 4 * math.sin(t * 1.9 + seme)
    ang["orecchio_b"] = -4 * math.sin(t * 1.6 + seme + 2)
    posa = "fronte"
    if esplicito and verso and R.ha_posa("tre_quarti"):
        posa = "tre_quarti"
    # --- camminare / correre / punta di piedi
    if direzione:
        verso = direzione
        andatura = pgc.get("andatura", "cammina")
        if stile == "corre":
            posa = "corre" if R.ha_posa("corre") else "cammina"
            f, A, rimb = 3.4, 16, 0.045
        elif stile == "piedi":
            posa = "punta_di_piedi" if R.ha_posa("punta_di_piedi") else "cammina"
            f, A, rimb = 1.4, 10, 0.03
        elif andatura == "saltella" and R.ha_posa("saltella"):
            posa = "saltella"
            f, A, rimb = 2.2, 10, 0.0
        else:
            posa = "cammina" if R.ha_posa("cammina") else "fronte"
            f, A, rimb = 2.0, 13, 0.028
        ph = tw * f * 2 * math.pi
        s = math.sin(ph)
        if posa == "saltella":  # saltelli del coniglio: archi con orecchie che "volano"
            u = (tw * f) % 1.0
            dy = -math.sin(math.pi * u) * 0.16
            sy = 0.9 if u < 0.07 or u > 0.93 else 1.05
            sx = 2 - sy
            ang.update(orecchio_a=-18 * math.cos(math.pi * u), orecchio_b=-14 * math.cos(math.pi * u),
                       gamba_a=-14 * math.sin(math.pi * u), braccio_a=10 * math.sin(math.pi * u),
                       testa=3 * math.sin(math.pi * u), coda=8 * math.sin(2 * math.pi * u))
        else:
            ang.update(gamba_a=A * s, gamba_b=-A * s, braccio_a=-A * 0.9 * s, braccio_b=A * 0.9 * s,
                       testa=2.5 * math.sin(2 * ph + 0.6), coda=9 * math.sin(ph - 1.2),
                       orecchio_a=-8 * math.sin(2 * ph - 0.8), orecchio_b=-6 * math.sin(2 * ph - 1.1))
            dy = -abs(s) * rimb
            sy = 1 + 0.03 * abs(s)
            sx = 1 - 0.02 * abs(s)
            rot = -(4 if stile == "corre" else 1.5) * verso  # inclinato in avanti (angolo PIL)
        # partenza e arrivo morbidi: piccolo "schiacciamento"
        if tw < 0.1 or manca < 0.1:
            sy *= 0.96
    # --- pose decise dalla sceneggiatura
    if forzata and not direzione and R.ha_posa(forzata):
        posa = forzata
    # --- gesti
    g = gesto_ora(tr, t)
    if g and not direzione:
        nome, da, mancag = g
        f = ease(min(da, mancag) / 0.2)
        if nome == "evviva" and R.ha_posa("salta"):
            posa = "salta"
            dy -= abs(math.sin(da * 7)) * 0.04 * f
            ang["braccio_a"] = 10 * math.sin(da * 12) * f
            ang["braccio_b"] = -10 * math.sin(da * 12) * f
        elif nome == "annusa":
            esp = "ride" if R.ha_posa("fronte") else esp
            ang["testa"] = (-6 + 2.5 * math.sin(da * 14)) * f
            sy *= 1 + 0.02 * f
        elif nome == "mescola":
            ang["braccio_b"] = (-18 + 12 * math.sin(da * 9)) * f
            ang["testa"] = 3 * math.sin(da * 4.5) * f
        elif nome == "prende":
            ang["braccio_b" if (verso or 1) >= 0 else "braccio_a"] = -25 * f
        elif nome == "pensa":
            ang["testa"] = 7 * f
            ang["braccio_b"] = -15 * f
        elif nome == "saluta":
            ang["braccio_b"] = -25 + 10 * math.sin(da * 11)
        elif nome in ("balla", "applaude"):
            ang["braccio_a"] = 14 * math.sin(da * 9) * f
            ang["braccio_b"] = 14 * math.sin(da * 9) * f
            ang["testa"] = 6 * math.sin(da * 4.5) * f
            ang["coda"] = 16 * math.sin(da * 4.5) * f
            rot = 5 * math.sin(da * 4.5) * f
            dy -= abs(math.sin(da * 9)) * 0.025 * f
    # --- salti
    u = in_salto(tr, t)
    if u is not None:
        aria = "salta" if R.ha_posa("salta") else ("saltella" if R.ha_posa("saltella") else posa)
        if u < 0.12:
            sy, sx = 0.86, 1.08  # anticipazione: si piega
        elif u > 0.9:
            sy, sx = 0.88, 1.07  # atterraggio: si schiaccia
        else:
            posa = aria
            sy, sx = 1.06, 0.96
            ang["coda"] = -15 * math.cos(math.pi * u)
            ang["orecchio_a"] = -20 * math.cos(math.pi * u)
            ang["orecchio_b"] = -16 * math.cos(math.pi * u)
    # --- cadute: si gira all'indietro e resta a terra
    for (a, b) in tr["cadute"]:
        if a <= t < b:
            posa = "fronte"
            d = t - a
            giu = ease(d / 0.3) if d < 0.3 else (1 - ease((d - (b - a - 0.4)) / 0.4) if d > b - a - 0.4 else 1)
            rot = 92 * giu * (verso or 1)  # cade all'indietro
            esp = "sorpreso" if d < 0.6 else ("arrabbiato" if emo == "arrabbiato" else "assonnato")
            ang["coda"] = 20 * math.sin(d * 9) * math.exp(-d * 2)
    # --- espressioni animate
    if emo == "ride":
        ang["testa"] = ang.get("testa", 0) + 4 * math.sin(t * 15)
        dy -= abs(math.sin(t * 15)) * 0.012
    if emo == "arrabbiato" and posa == "fronte":
        sx *= 1 + 0.01 * math.sin(t * 30)
    if emo == "sorpreso":
        for (a0, val) in tr["emo"]:
            if val == "sorpreso" and 0 <= t - a0 < 0.35:
                k = 1 - (t - a0) / 0.35
                sy *= 1 + 0.1 * k
                sx *= 1 - 0.05 * k
    # occhi che sbattono (solo di fronte, con l'espressione normale)
    per = 3.1 + (sum(map(ord, pid)) % 7) * 0.33
    if posa == "fronte" and esp == "felice" and ((t + seme) % per) < 0.12:
        esp = "occhi_chiusi"
    if verso == 0:
        verso = None
    return posa, esp, ang, verso, dy, sx, sy, rot


# ------------------------------------------------------------------ personaggi a pezzi (rig)

def rig_per(pid):
    p = _P["pg"][pid]
    if p["tipo"] != "ritagli":
        return {}
    from motore.rig import rig_di
    return rig_di(ritagli_di(p["cartella"]))


def tiene(pid, seg, t):
    """True se il personaggio ha qualcosa in mano adesso."""
    for pr in seg["props"]:
        if not pr["t0"] <= t < pr["t1"]:
            continue
        k = None
        for c in pr["chiavi"]:
            if c[0] <= t:
                k = c
        if k is not None and k[3] == pid:
            return True
    return False


def _ciclo(dist, passo):
    """Fase del passo dalla distanza percorsa: così i piedi non scivolano sul pavimento."""
    return math.pi * dist / max(1.0, passo)


def stato_rig(pid, seg, t, fps, posizioni, alt, _orecchie=True):
    """Vista, angoli dei pezzi, corpo (rot/sx/sy/dy), espressione e verso per un personaggio a pezzi.
    Restituisce None se in questo momento serve una posa disegnata (non smontata)."""
    pgc = _P["pg"][pid]
    rigs = rig_per(pid)
    R = ritagli_di(pgc["cartella"])
    tr = seg["tracce"][pid]
    seme = sum(map(ord, pid)) * 0.37
    emo = ultimo(tr["emo"], t, "felice")
    esp = ESPR_RITAGLI.get(emo, emo)
    direzione, tw, stile, manca = in_cammino(tr, t)
    verso, esplicito = verso_auto(pid, seg, t, fps, posizioni)
    forzata = ultimo(tr["pose"], t, None)
    if forzata and not direzione and R.ha_posa(forzata) and forzata not in rigs:
        return None
    ha = tiene(pid, seg, t)
    vista = "fronte"
    if esplicito and verso and "lato" in rigs:
        vista = "lato"
    ang = {}
    corpo = dict(rot=0.0, sx=1.0, sy=1.0, dy=0.0)
    # vita: respiro, testa e coda che si muovono un poco anche da fermi
    resp = math.sin(t * 2.2 + seme)
    corpo["sy"] = 1 + 0.012 * resp
    corpo["sx"] = 1 - 0.006 * resp
    ang["testa"] = 2.5 * math.sin(t * 0.9 + seme) + 1.0 * math.sin(t * 2.3 + seme)
    ang["coda"] = 7 * math.sin(t * 1.6 + seme)
    for b, k in (("braccio_a", 1), ("braccio_b", -1), ("braccio_v", 1), ("braccio_l", -1)):
        ang[b] = 2.5 * k * math.sin(t * 1.3 + seme)
    if ha:  # tiene un oggetto: la zampa resta in avanti
        ang["braccio_v"] = 72
        ang["braccio_b"] = 32
    # ---------------- camminare, correre, andare in punta di piedi: passi veri
    if direzione and "lato" in rigs:
        vista, verso = "lato", direzione
        m = [m for m in tr["mov"] if m[0] <= t < m[1]][0]
        dist = abs(stato_x(tr, t) - m[2]) * W
        if stile == "corre":
            A, passo, rimb, incl = 42, 0.2 * alt, 0.07, 9
        elif stile == "piedi":
            A, passo, rimb, incl = 24, 0.09 * alt, 0.02, 7
        else:
            A, passo, rimb, incl = 28, 0.15 * alt, 0.03, 3
        ph = _ciclo(dist, passo)
        sn, cs = math.sin(ph), math.cos(ph)
        # il passo cresce alla partenza e si chiude all'arrivo: le zampe non restano mai a metà passo
        amp = ease(min(1.0, tw / 0.18)) * ease(min(1.0, manca / 0.22))
        A, rimb = A * amp, rimb * amp
        ang["gamba_v"] = A * sn
        ang["gamba_l"] = -A * sn
        ang["braccio_v"] = -A * 0.9 * sn if not ha else 72 + 5 * sn
        ang["braccio_l"] = A * 0.9 * sn
        ang["testa"] = 2.5 * math.sin(2 * ph + 0.5)
        ang["coda"] = (-14 if stile == "corre" else -4) + 10 * math.sin(ph - 1.0)
        # il corpo sale quando le gambe passano sotto e scende quando toccano terra
        su = abs(cs)
        corpo["dy"] = -rimb * (su if stile != "corre" else su ** 0.6)
        corpo["sy"] = 1 + 0.03 * (su - 0.5)
        corpo["sx"] = 1 - 0.02 * (su - 0.5)
        corpo["rot"] = -incl  # inclinato in avanti (nel disegno che guarda a sinistra)
        if stile == "piedi":  # di soppiatto: abbassato, zampe davanti al petto
            corpo["sy"] *= 0.95
            if not ha:
                ang["braccio_v"] = 70 + 8 * sn
                ang["braccio_l"] = 60 - 8 * sn
            ang["testa"] = 4 + 3 * math.sin(2 * ph)
        if pgc.get("andatura") == "salti":  # conigli & co.: niente passi a forbice, saltelli a zampe unite
            hp = ph / 2  # un salto per ogni passo doppio
            s_ = abs(math.sin(hp))  # 0 = a terra, 1 = in cima al salto
            alto_ = (0.05 if stile == "piedi" else (0.13 if stile == "corre" else 0.09)) * amp
            corpo["dy"] = -alto_ * s_
            spinta = math.cos(hp) * (1 if math.sin(hp) >= 0 else -1)  # >0 salendo, <0 scendendo
            g_ = (-28 * s_ + 10 * max(0.0, -spinta) * s_) * amp  # in aria le zampe si allungano dietro
            ang["gamba_v"], ang["gamba_l"] = g_, g_ * 0.9
            if not ha:
                ang["braccio_v"], ang["braccio_l"] = (25 + 15 * s_) * amp, (20 + 15 * s_) * amp
            terra = (1 - s_) ** 6  # schiacciata quando tocca terra, allungata in volo
            corpo["sy"] = 1 - 0.09 * terra * amp + 0.05 * s_ * amp
            corpo["sx"] = 1 + 0.07 * terra * amp - 0.03 * s_ * amp
            corpo["rot"] = -(incl + 7 * spinta * s_) * amp
            ang["orecchie"] = ang.get("orecchie", 0) + 18 * spinta * s_
            ang["coda"] = -12 * s_
            ang["testa"] = 3 * spinta * s_
        # partenza e frenata: un piccolo slancio
        if tw < 0.12:
            corpo["rot"] *= tw / 0.12
        if manca < 0.15:
            corpo["rot"] += incl * 1.5 * (1 - manca / 0.15)
    # ---------------- girarsi: chi cambia verso passa un attimo dalla posa di fronte (niente ribaltoni di colpo)
    if vista == "lato" and verso and "fronte" in rigs:
        def _verso_lato(t2):
            d2 = in_cammino(tr, t2)[0]
            if d2:
                return d2
            v2, e2 = verso_auto(pid, seg, t2, fps, posizioni)
            return v2 if (e2 and v2) else None
        for dt_ in (0.05, 0.1, 0.15):
            pv = _verso_lato(t - dt_)
            if pv and pv != verso:
                vista = "fronte"
                corpo["sx"] *= 0.94
                corpo["sy"] *= 1.03
                break
    # ---------------- gesti
    g = gesto_ora(tr, t)
    if g and not direzione:
        nome, da, mancag = g
        f = ease(min(da, mancag) / 0.22)
        if nome == "saluta":
            vista = "fronte"
            ang["braccio_b"] = (-125 + 20 * math.sin(da * 11)) * f
            ang["testa"] += 6 * f
        elif nome in ("evviva", "balla", "applaude"):
            vista = "fronte"
            v = math.sin(da * 9)
            if nome == "evviva":
                ang["braccio_a"], ang["braccio_b"] = (115 + 12 * v) * f, (-115 - 12 * v) * f
            else:
                ang["braccio_a"], ang["braccio_b"] = (40 + 30 * v) * f, (-40 + 30 * v) * f
                corpo["rot"] = 6 * math.sin(da * 4.5) * f
                ang["gamba_a"], ang["gamba_b"] = 12 * v * f, 12 * v * f
            corpo["dy"] = -abs(v) * 0.03 * f
            ang["coda"] = 18 * math.sin(da * 4.5) * f
        elif nome in ("prende", "indica"):
            vista = "lato"
            ang["braccio_v"] = 80 * f if nome == "prende" else 95 * f
            corpo["rot"] = -6 * f
            ang["testa"] = 6 * f
        elif nome == "mescola":
            vista = "lato"
            ang["braccio_v"] = 70 + 14 * math.sin(da * 9)
            ang["braccio_l"] = 55
            ang["testa"] = 8 + 2 * math.sin(da * 4.5)
            corpo["rot"] = -4
        elif nome == "annusa":
            vista = "fronte"
            esp = "ride"
            ang["testa"] = (-7 + 3 * math.sin(da * 13)) * f
            corpo["sy"] *= 1 + 0.03 * f
            corpo["dy"] = -0.01 * f
        elif nome == "pensa":  # testa piegata, zampa che picchietta sul fianco, peso spostato: pensa davvero
            vista = "fronte"
            ang["braccio_b"] = (-16 + 5 * math.sin(da * 9)) * f
            ang["braccio_a"] = 6 * f
            ang["testa"] = (11 + 2 * math.sin(da * 2.2)) * f
            corpo["rot"] = 3 * f
            ang["coda"] = ang.get("coda", 0) + 12 * math.sin(da * 3) * f
        elif nome == "spallucce":
            vista = "fronte"
            ang["braccio_a"], ang["braccio_b"] = 35 * f, -35 * f
            corpo["sy"] *= 1 + 0.03 * f
        elif nome == "abbraccia":
            vista = "fronte"
            ang["braccio_a"], ang["braccio_b"] = -40 * f, 40 * f
        elif nome == "gira":  # piroetta a 360 gradi: fronte, tre quarti, lato, schiena, e di nuovo
            giro = [("fronte", None), ("posa:tre_quarti", 1), ("lato", 1), ("posa:retro", None),
                    ("lato", -1), ("posa:tre_quarti", -1), ("fronte", None)]
            u = min(0.999, da / max(0.3, da + mancag))
            vista, verso = giro[int(u * len(giro))]
            corpo["dy"] = -0.05 * math.sin(math.pi * u)
            ang["braccio_a"], ang["braccio_b"] = 60, -60
            ang["braccio_v"], ang["braccio_l"] = 70, 60
            ang["coda"] = 25 * math.sin(2 * math.pi * u)
    # ---------------- salti: anticipazione, volo, atterraggio
    u = in_salto(tr, t)
    if u is not None:
        if u < 0.14:
            k = math.sin(math.pi * u / 0.14)
            corpo["sy"], corpo["sx"] = 1 - 0.16 * k, 1 + 0.1 * k
            ang["braccio_v"], ang["braccio_l"] = -40 * k, -30 * k
            ang["braccio_a"], ang["braccio_b"] = -20 * k, 20 * k
        elif u > 0.88:
            k = math.sin(math.pi * (u - 0.88) / 0.12)
            corpo["sy"], corpo["sx"] = 1 - 0.14 * k, 1 + 0.09 * k
        else:
            v = (u - 0.14) / 0.74
            corpo["sy"], corpo["sx"] = 1.08 - 0.08 * v, 0.95 + 0.05 * v
            ang["braccio_v"], ang["braccio_l"] = 130, 110
            ang["braccio_a"], ang["braccio_b"] = 140, -140
            ang["gamba_v"], ang["gamba_l"] = 25 - 40 * v, -20 + 30 * v
            ang["gamba_a"], ang["gamba_b"] = 15, -15
            ang["coda"] = -25 * math.cos(math.pi * v)
    # ---------------- cadute (da cartone): scivola, le braccia volano su, PUM sul sedere con schiacciamento,
    # dondola stordita con le stelline, poi si rialza con una scrollata. Vista di fronte: il disegno resta leggibile
    for (a, b) in tr["cadute"]:
        if a <= t < b:
            vista = "fronte" if "fronte" in rigs else vista
            d, dur = t - a, b - a
            br_a, br_b = ("braccio_a", "braccio_b") if "braccio_a" in ang or vista == "fronte" else ("braccio_v", "braccio_l")
            ang.pop("braccio_v", None), ang.pop("braccio_l", None), ang.pop("gamba_v", None), ang.pop("gamba_l", None)
            corpo["dx"] = 0.0
            if d < 0.2:  # scivolone: un saltino, braccia che volano in alto, gambe che si aprono
                k = ease(d / 0.2)
                esp = "sorpreso"
                corpo["dy"] = -0.09 * math.sin(math.pi * 0.5 * k)
                corpo["rot"] = 8 * k * (verso or 1)
                ang[br_a], ang[br_b] = 62 * k, -62 * k
                ang["gamba_a"], ang["gamba_b"] = 14 * k, -14 * k
                ang["coda"] = -18 * k
                corpo["sy"], corpo["sx"] = 1 + 0.06 * k, 1 - 0.04 * k
            elif d < 0.34:  # giù!
                k = ease((d - 0.2) / 0.14)
                esp = "sorpreso"
                corpo["dy"] = -0.09 * (1 - k)
                corpo["rot"] = 8 * (1 - k) * (verso or 1)
                ang[br_a], ang[br_b] = 62 - 20 * k, -62 + 20 * k
                ang["gamba_a"], ang["gamba_b"] = 14 + 6 * k, -14 - 6 * k
                corpo["sy"], corpo["sx"] = 1.06 - 0.06 * k, 0.96 + 0.04 * k
            elif d < dur - 0.55:  # a terra: schiacciata dall'urto, poi molla e dondola stordita
                e = d - 0.34
                molla = math.exp(-e * 7) * math.cos(e * 26)
                corpo["sy"] = 0.9 - 0.12 * molla
                corpo["sx"] = 1.07 + 0.09 * molla
                corpo["dy"] = 0.0
                corpo["rot"] = 7 * math.sin(e * 4.2) * (0.5 + 0.5 * math.exp(-e * 1.2))
                ab = 42 * math.exp(-e * 5) + 22
                ang[br_a], ang[br_b] = ab + 4 * math.sin(e * 4.2), -ab + 4 * math.sin(e * 4.2)
                ang["gamba_a"], ang["gamba_b"] = 20, -20
                ang["testa"] = 6 * math.sin(e * 4.2 + 0.6)
                ang["coda"] = 22 * math.sin(e * 5) * math.exp(-e * 1.5)
                esp = "sorpreso" if e < 0.35 else ("arrabbiato" if emo == "arrabbiato" else "assonnato")
            else:  # si rialza: si allunga e si scrolla di dosso la botta
                u = (d - (dur - 0.55)) / 0.55
                k = 1 - ease(u)
                corpo["sy"] = 0.9 + 0.1 * (1 - k) + 0.05 * math.sin(math.pi * u)
                corpo["sx"] = 1.07 - 0.07 * (1 - k)
                corpo["rot"] = 5 * math.sin(u * 18) * k
                ang[br_a], ang[br_b] = 22 * k, -22 * k
                ang["gamba_a"], ang["gamba_b"] = 20 * k, -20 * k
                ang["testa"] = 8 * math.sin(u * 20) * k
                esp = "assonnato" if u < 0.5 else esp
    # ---------------- espressioni animate
    if emo == "ride":
        ang["testa"] = ang.get("testa", 0) + 5 * math.sin(t * 15)
        corpo["dy"] -= abs(math.sin(t * 15)) * 0.012
    if emo == "arrabbiato" and vista == "fronte" and not g:
        ang["braccio_a"], ang["braccio_b"] = 20, -20
        corpo["sx"] *= 1 + 0.012 * math.sin(t * 30)
    if emo == "sorpreso":
        for (a0, val) in tr["emo"]:
            if val == "sorpreso" and 0 <= t - a0 < 0.4:
                k = 1 - (t - a0) / 0.4
                corpo["sy"] *= 1 + 0.12 * k
                corpo["sx"] *= 1 - 0.06 * k
                ang["braccio_a"], ang["braccio_b"] = 60 * k, -60 * k
                ang["braccio_v"] = 70 * k
    per = 3.1 + (sum(map(ord, pid)) % 7) * 0.33
    if vista == "fronte" and esp in ("felice", None) and ((t + seme) % per) < 0.12:
        esp = "occhi_chiusi"
    if vista not in rigs and not (vista.startswith("posa:") and R.ha_posa(vista[5:])):
        vista = "fronte" if "fronte" in rigs else next(iter(rigs))
    # ---------------- orecchie: movimento secondario (restano indietro quando il corpo si muove)
    if _orecchie and pgc.get("orecchie_mobili", True) and any(
            n.startswith("orecch") for r in rigs.values() for n in r.cfg.get("pezzi", {})):
        dt = 0.07
        prima = stato_rig(pid, seg, max(0.0, t - dt), fps, posizioni, alt, _orecchie=False)
        ritardo = 0.0
        if prima:
            ritardo = -(corpo["dy"] - prima[2]["dy"]) / dt * 260 - (corpo["rot"] - prima[2]["rot"]) * 0.7
            ritardo += (ang.get("testa", 0) - prima[1].get("testa", 0)) * -0.8
        ritardo = max(-30.0, min(30.0, ritardo))
        umore = {"triste": 30, "assonnato": 34, "arrabbiato": 16, "sorpreso": -6, "spaventato": 22}.get(emo, 0)
        for (a0, val) in tr["emo"]:
            if val == "sorpreso" and 0 <= t - a0 < 0.6:  # le orecchie scattano su e vibrano
                umore = -14 * math.exp(-(t - a0) * 4) * math.cos((t - a0) * 30)
        f = umore + ritardo + 3 * math.sin(t * 1.7 + seme) + 1.2 * math.sin(t * 4.3 + seme * 2)
        ang["orecchie"] = f
        ang["orecchio_a"] = -f - 1.5 * math.sin(t * 2.1 + seme)
        ang["orecchio_b"] = f + 1.5 * math.sin(t * 2.6 + seme)
    return vista, ang, corpo, esp, (verso or None)


def stato_rig_morbido(pid, seg, t, fps, posizioni, alt):
    """Come stato_rig, ma ogni passaggio tra un gesto e l'altro è raccordato (media pesata nel tempo):
    niente scatti quando un gesto inizia o finisce. Mentre cammina/corre il filtro è stretto,
    così i passi restano ampi e netti."""
    st = stato_rig(pid, seg, t, fps, posizioni, alt)
    if st is None:
        return None
    vista, ang, corpo, esp, verso = st
    k = 0.3 if in_cammino(seg["tracce"][pid], t)[0] else 1.0
    pesi = ((-0.12, 0.08), (-0.06, 0.24), (0.06, 0.24), (0.12, 0.08))
    sa = {n: v * 0.36 for n, v in ang.items()}
    sc = {n: v * 0.36 for n, v in corpo.items()}
    tot = 0.36
    for (d, w) in pesi:
        tt = t + d * k
        if tt < 0:
            continue
        o = stato_rig(pid, seg, tt, fps, posizioni, alt, _orecchie=False)
        if o is None or o[0] != vista or o[4] != verso:
            continue
        for n in sa:
            sa[n] += o[1].get(n, ang[n]) * w
        for n in sc:
            sc[n] += o[2].get(n, corpo[n]) * w
        tot += w
    ang = {n: v / tot for n, v in sa.items()}
    for n in ("orecchie", "orecchio_a", "orecchio_b"):  # già "in ritardo" per conto loro
        if n in st[1]:
            ang[n] = st[1][n]
    return vista, ang, {n: v / tot for n, v in sc.items()}, esp, verso


def vista_rig(pid, seg, t, fps, posizioni, alt):
    st = stato_rig(pid, seg, t, fps, posizioni, alt)
    return None if st is None else st[0]


@lru_cache(maxsize=4000)
def sprite_finale(tipo, colore, extra, alt, posa, verso, tinta):
    im, (fx, fy) = sprite(tipo, colore, extra, alt, posa)
    if verso < 0:
        im = ImageOps.mirror(im)
        fx = im.width - fx
    if tinta != (1, 1, 1):
        im = applica_tinta(im, tinta)
    return im, (fx, fy)


def applica_tinta(im, tinta):
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r.point(lambda v: int(v * tinta[0])), g.point(lambda v: int(v * tinta[1])),
                                b.point(lambda v: int(v * tinta[2])), a))


@lru_cache(maxsize=64)
def sprite_oggetto(tipo, alt):
    if tipo.endswith(".png"):  # oggetto da un'immagine: alt/150 = scala rispetto alla misura originale
        im = Image.open(tipo).convert("RGBA")
        k = alt / 150
        return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS) if abs(k - 1) > 0.01 else im
    return oggetto(tipo, alt)


_TENUTI_FATTI = set()  # chi ha già l'oggetto disegnato dentro la zampa (rig)
_MANI = {}  # punto della zampa (nelle coordinate dell'immagine) per tenere gli oggetti


def immagine_personaggio(pid, seg, t, fps, posizioni, alt, tinta, forza=None, tenuti=None):
    """Immagine RGBA del personaggio, punto dei piedi, spostamento verticale extra e verso."""
    p = _P["pg"][pid]
    rigs = rig_per(pid)
    st = stato_rig_morbido(pid, seg, t, fps, posizioni, alt) if rigs else None
    if st is not None:
        vista, ang, corpo, esp, verso = st
        if forza:
            esp = forza.get("espressione", "felice")
        # girarsi: per un attimo si vede la vista di tre quarti (come nei cartoni)
        prima = stato_rig(pid, seg, t - 0.1, fps, posizioni, alt) if t > 0.1 else None
        R = ritagli_di(p["cartella"])
        if vista.startswith("posa:"):
            im, (fx, fy) = R.immagine(vista[5:], None, {"coda": ang.get("coda", 0)}, alt, verso)
            mani = {}
        elif prima is not None and prima[0] != vista and not prima[0].startswith("posa:") and R.ha_posa("tre_quarti"):
            v3 = verso or prima[4] or 1
            im, (fx, fy) = R.immagine("tre_quarti", None, {"coda": ang.get("coda", 0)}, alt, v3)
            mani = {}
        else:
            im, (fx, fy), mani = rigs[vista].immagine(ang, esp, alt, verso, corpo, tenuti=tenuti)
            if tenuti:
                _TENUTI_FATTI.add(pid)
            if abs(corpo.get("rot", 0)) > 45:  # sdraiato: appoggia il corpo a terra
                bb = im.getbbox()
                if bb:
                    fy = bb[3] - 4
        if tinta != (1, 1, 1):
            im = applica_tinta(im, tinta)
        mano = None
        for nome in ("braccio_v", "braccio_b", "braccio_a"):
            if nome in mani:
                mano = mani[nome]
                break
        _MANI[pid] = mano
        return im, (fx, fy), 0.0, (verso or 0)  # il rimbalzo del corpo è già nel disegno
    if p["tipo"] == "ritagli":
        _MANI[pid] = None
        posa, esp, ang, verso, dy, sx, sy, rot = stato_ritagli(pid, seg, t, fps, posizioni)
        if forza:
            esp = forza.get("espressione", "felice")
        R = ritagli_di(p["cartella"])
        im, (fx, fy) = R.immagine(posa, esp, ang, alt, verso)
        if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
            nw, nh = max(1, int(im.width * sx)), max(1, int(im.height * sy))
            fx, fy = fx * nw / im.width, fy * nh / im.height
            im = im.resize((nw, nh), Image.BILINEAR)
        if abs(rot) > 0.3:
            # ruota attorno ai piedi
            big = Image.new("RGBA", (im.width * 3, im.height * 3), (0, 0, 0, 0))
            ox, oy = int(im.width * 1.5 - fx), int(im.height * 1.5 - fy)
            big.paste(im, (ox, oy))
            big = big.rotate(rot, Image.BICUBIC, center=(im.width * 1.5, im.height * 1.5))
            bb = big.getbbox() or (0, 0, 1, 1)
            im = big.crop(bb)
            fx, fy = big.width / 2 - bb[0], big.height / 2 - bb[1]
            if abs(rot) > 45:  # sdraiato: appoggia il corpo a terra
                fy = im.height - 4
        if tinta != (1, 1, 1):
            im = applica_tinta(im, tinta)
        return im, (fx, fy), dy * alt, (verso or 0)
    posa, verso, dy, sy = posa_di(pid, seg, t, fps, posizioni)
    if forza:
        posa = Posa(bocca=forza.get("bocca", 0.6), emozione="felice", braccio_s=posa.braccio_s,
                    braccio_d=posa.braccio_d, passo=posa.passo)
    im, (fx, fy) = sprite_finale(p["tipo"], p["colore"], p["extra"], int(alt), posa, verso, tinta)
    for (a, b) in seg["tracce"][pid]["cadute"]:
        if a <= t < b:
            im = im.rotate(-88 * verso, Image.BICUBIC, expand=True)
            fx, fy = im.width / 2, im.height - 4
    if abs(sy - 1) > 0.02:
        im = im.resize((im.width, int(im.height * sy)), Image.BILINEAR)
        fy *= sy
    return im, (fx, fy), dy, verso


# ================================================================== disegno dei fotogrammi

_P = None
_cache_scenari = {}
_cache_img = {}


def _init(percorso_piano):
    global _P
    with open(percorso_piano, "rb") as f:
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


def sfondo_immagine(p, neve=False, pavimento=0.92):
    k = (p, neve, pavimento, W)
    if k not in _cache_img:
        _cache_img[k] = SfondoImmagine(p, W, H, pavimento, neve)
    return _cache_img[k]


def disegna_pg_semplice(img, pid, x, t, alt=430, verso=1, y_piedi=None):
    """Personaggio che saluta/sorride (sigla e finale)."""
    p = _P["pg"][pid]
    y_piedi = y_piedi or H * 0.97
    alt = alt * p["altezza"]
    if p["tipo"] == "ritagli":
        R = ritagli_di(p["cartella"])
        seme = sum(map(ord, pid)) * 0.37
        ang = {"testa": 4 * math.sin(t * 2 + seme), "coda": 12 * math.sin(t * 2.4 + seme),
               "braccio_b": -12 + 8 * math.sin(t * 8), "orecchio_a": 8 * math.sin(t * 3 + seme),
               "orecchio_b": -8 * math.sin(t * 2.6 + seme)}
        esp = "occhi_chiusi" if (t + seme) % 3.1 < 0.12 else "felice"
        im, (fx, fy) = R.immagine("fronte", esp, ang, int(alt), None)
        dy = -abs(math.sin(t * 3 + seme)) * 12
        img.paste(im, (int(x - fx), int(y_piedi - fy + dy)), im)
        return
    gd = 125 + 25 * math.sin(t * 11)
    posa = Posa(bocca=0.0, emozione="felice", braccio_d=round(gd / 5) * 5, braccio_s=20,
                occhi_chiusi=(t % 3.1) < 0.12)
    im, (fx, fy) = sprite_finale(p["tipo"], p["colore"], p["extra"], int(alt), posa, verso, (1, 1, 1))
    dy = -abs(math.sin(t * 3)) * 10
    img.paste(im, (int(x - fx), int(y_piedi - fy + dy)), im)


def righe_titolo(titolo):
    righe = titolo.split("\n")
    if len(righe) == 1 and len(righe[0]) > 22:
        parole = righe[0].split()
        meta = len(parole) // 2
        righe = [" ".join(parole[:meta]), " ".join(parole[meta:])]
    return righe


def fotogramma_sigla(seg, t):
    if seg.get("sfondo"):
        sf = sfondo_immagine(seg["sfondo"], seg.get("neve"))
        img = sf.cielo.copy()
        sf.anima_davanti(img, t)
        # lento avvicinamento
        z = 1 + 0.04 * t / max(1, seg["t1"] - seg["t0"])
        w, h = W / z, H / z
        img = img.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
    else:
        c1, c2 = _P["colori_sigla"][:2]
        img = raggiera(t, c1, c2)
    d = ImageDraw.Draw(img, "RGBA")
    pids = list(_P["pg"])
    if pids and seg.get("con_personaggi", True):
        u = ease((t - 0.2) / 0.8)
        disegna_pg_semplice(img, pids[0], -200 + u * 520, t, verso=1)
        if len(pids) > 1:
            disegna_pg_semplice(img, pids[1], W + 200 - u * 520, t + 0.5, verso=-1)
    sopra = seg.get("sopra") or _P["serie"]
    if sopra:
        u = ease((t - 0.1) / 0.5)
        testo_bordato(d, (W / 2, 190 - (1 - u) * 300), sopra, font(76, "SemiBold"), fill=(255, 255, 255),
                      bordo=(230, 90, 120), sw=8)
    righe = righe_titolo(_P["titolo"])
    f = font(150 if max(len(r) for r in righe) < 16 else 124)
    for i, r in enumerate(righe):
        u = (t - 0.4 - i * 0.25) / 0.6
        if u <= 0:
            continue
        s = 0.3 + 0.7 * ease(u) + (0.12 * math.sin(u * math.pi) if u < 1 else 0)
        y = H * 0.42 + (i - (len(righe) - 1) / 2) * 170
        lay = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        testo_bordato(ImageDraw.Draw(lay, "RGBA"), (W / 2, 130), r, f, fill=(255, 255, 255), bordo=(80, 50, 110), sw=14)
        if abs(s - 1) > 0.01:
            lay = lay.resize((int(W * s), int(260 * s)), Image.BICUBIC)
        img.paste(lay, (int(W / 2 - lay.width / 2), int(y - lay.height / 2)), lay)
    if t > seg["t1"] - seg["t0"] - IRIDE:
        img = iride(img, 1 - (t - (seg["t1"] - seg["t0"] - IRIDE)) / IRIDE)
    if t < 0.5:
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, t / 0.5)
    return img


def fotogramma_finale(seg, t):
    if seg.get("sfondo"):
        img = sfondo_immagine(seg["sfondo"]).cielo.copy()
    else:
        c1, c2 = _P["colori_sigla"][:2]
        img = raggiera(t, c2, c1)
    d = ImageDraw.Draw(img, "RGBA")
    pids = [p for p in seg.get("personaggi", list(_P["pg"])) if p in _P["pg"]]
    con_img = bool(seg.get("immagine"))
    n = len(pids)
    for i, pid in enumerate(pids):
        if con_img:
            x = W * (0.16 + i * 0.16)
        else:
            x = W * (0.5 + (i - (n - 1) / 2) * min(0.22, 0.8 / max(1, n)))
        disegna_pg_semplice(img, pid, x, t + i * 0.4, alt=420, verso=1 if x < W / 2 else -1)
    if con_img:
        if seg["immagine"] not in _cache_img:
            cop = Image.open(seg["immagine"]).convert("RGB")
            cop.thumbnail((620, 800))
            _cache_img[seg["immagine"]] = cop
        cop = _cache_img[seg["immagine"]]
        u = ease((t - 0.3) / 0.6)
        s = 0.6 + 0.4 * u + (0.05 * math.sin(u * math.pi) if u < 1 else 0)
        c = cop.resize((int(cop.width * s), int(cop.height * s)), Image.BICUBIC)
        cx, cy = W * 0.74, H * 0.53 + math.sin(t * 1.5) * 6
        d.rounded_rectangle([cx - c.width / 2 + 10, cy - c.height / 2 + 14, cx + c.width / 2 + 10, cy + c.height / 2 + 14],
                            12, fill=(0, 0, 0, 60))
        img.paste(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
        tx = W * 0.3
    else:
        tx = W / 2
    u = ease((t - 0.2) / 0.6)
    f1 = font(130 if con_img else 170)
    while d.textlength(seg["testo"], font=f1) > (W * 0.56 if con_img else W * 0.9) and f1.size > 60:
        f1 = font(f1.size - 6)
    testo_bordato(d, (tx, 170 - (1 - u) * 400), seg["testo"], f1, fill=(255, 255, 255), bordo=(80, 50, 110), sw=14)
    if t > 0.8:
        f2 = font(64, "SemiBold")
        while d.textlength(seg["sotto"], font=f2) > (W * 0.56 if con_img else W * 0.9) and f2.size > 30:
            f2 = font(f2.size - 4)
        testo_bordato(d, (tx, 310), seg["sotto"], f2, fill=(255, 255, 255), bordo=(80, 50, 110), sw=8)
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


def particelle(img, eff, t, cx, cy, alt):
    durata = eff.get("dur", 1.5)
    u = (t - eff["t0"]) / max(0.3, durata)
    if not 0 <= u < 1:
        return
    d = ImageDraw.Draw(img, "RGBA")
    tipo = eff["tipo"]
    if tipo == "stordito":  # stelline che girano sopra la testa
        for k in range(5):
            a = t * 5 + k * 2 * math.pi / 5
            x = cx + math.cos(a) * alt * 0.24
            y = cy - alt * 0.08 + math.sin(a) * alt * 0.06
            s = alt * 0.045 * (0.8 + 0.25 * (math.sin(a) + 1))  # davanti (giù) più grandi: girano in tondo
            alpha = int(255 * min(1, (1 - u) * 4))
            pts = [(x + math.cos(-math.pi / 2 + i * math.pi / 5) * (s if i % 2 == 0 else s * 0.45),
                    y + math.sin(-math.pi / 2 + i * math.pi / 5) * (s if i % 2 == 0 else s * 0.45)) for i in range(10)]
            d.polygon(pts, fill=(255, 214, 64, alpha), outline=(120, 80, 20, alpha))
        return
    if tipo == "zzz":
        f = font(int(alt * 0.12))
        for k in range(3):
            ph = (t * 0.5 + k / 3) % 1
            x = cx + alt * 0.2 + ph * alt * 0.25
            y = cy - alt * 0.25 - ph * alt * 0.35
            a = int(255 * math.sin(math.pi * ph) * min(1, (1 - u) * 5))
            d.text((x, y), "z", font=f, fill=(255, 255, 255, a), stroke_width=4, stroke_fill=(70, 60, 120, a))
        return
    rnd = random.Random(int(eff["t0"] * 100))
    for k in range(16):
        ang = rnd.uniform(0, 2 * math.pi)
        v = rnd.uniform(160, 330) * alt / 450
        # nascono intorno alla testa (mai appiccicate sulla faccia) e volano via verso l'alto
        r0 = alt * 0.34
        x = cx + math.cos(ang) * (r0 + v * u)
        y = cy + math.sin(ang) * (r0 + v * u) * 0.7 - 120 * u * alt / 450
        a = int(255 * min(1.0, u / 0.12) * (1 - u))
        s = rnd.uniform(14, 26) * (1 - 0.4 * u) * max(0.6, alt / 450)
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


def scenario_di(seg):
    key = seg["indice"]
    if key not in _cache_scenari:
        if seg.get("sfondo"):
            sc = sfondo_immagine(seg["sfondo"], seg.get("neve"), seg.get("pavimento", 0.92))
            davanti = None
            if seg.get("davanti"):
                m = Image.new("L", (W, H), 0)
                dm = ImageDraw.Draw(m)
                for poly in seg["davanti"]:
                    if isinstance(poly, str):  # maschera in bianco e nero (es. ritagliata dallo sfondo)
                        mk = Image.open(poly).convert("L").resize((W, H))
                        m.paste(255, (0, 0), mk)
                    else:
                        dm.polygon([(p[0] * W / OUT_W, p[1] * H / OUT_H) for p in poly], fill=255)
                davanti = sc.cielo.convert("RGBA")
                davanti.putalpha(m)
            sc = copy.copy(sc)  # lo sfondo è condiviso tra scene: l'ambiente è della scena
            sc.vivo = Ambiente(seg.get("ambiente", []), sc.cielo, W, H, seg["seme"], scala=W / OUT_W)
            _cache_scenari[key] = (sc, davanti)
        else:
            _cache_scenari[key] = (Scenario(seg["scenario"], seg["ora"], W, H, seg["decori"], seg["seme"]), None)
    return _cache_scenari[key]


def mosso(img, vx, vy, lung):
    """Sfocatura di movimento lungo (vx, vy) di `lung` pixel."""
    n = max(3, int(lung))
    k = np.zeros((n, n), np.float32)
    a = math.atan2(vy, vx) if (vx or vy) else 0.0
    c, s_ = math.cos(a), math.sin(a)
    for i in range(n):
        d = i - (n - 1) / 2
        k[int(round((n - 1) / 2 + d * s_)), int(round((n - 1) / 2 + d * c))] = 1
    k /= k.sum()
    arr = cv2.filter2D(np.asarray(img), -1, k, borderType=cv2.BORDER_REFLECT)
    return Image.fromarray(arr)


def scia(im, verso, lung):
    """Scia di movimento (smear) dietro a chi corre veloce: copie sfumate verso il lato da cui arriva."""
    a = np.asarray(im, np.float32) / 255.0
    pre = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    n = 5
    acc = pre.copy()
    for i in range(1, n + 1):
        d = int(round(verso * lung * i / n))
        sh = np.roll(pre, d, axis=1)
        if d > 0:
            sh[:, :d] = 0
        elif d < 0:
            sh[:, d:] = 0
        w = 0.45 * (1 - i / (n + 1))
        acc = acc + sh * w * (1 - acc[..., 3:4])
    al = np.clip(acc[..., 3:4], 1e-4, 1)
    out = np.dstack([acc[..., :3] / al, acc[..., 3:4]])
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def illumina(im, luce, cx, cy, t):
    """Luce della scena sul personaggio: il lato verso la sorgente è più caldo e chiaro (tremola col fuoco),
    il lato opposto un po' in ombra. Così il personaggio sta "dentro" l'ambiente e non sembra incollato."""
    a = np.asarray(im, np.float32)
    h, w = a.shape[:2]
    lx, ly = luce.get("x", W), luce.get("y", H / 2)
    dx, dy = lx - cx, ly - cy
    n = math.hypot(dx, dy) or 1.0
    xx = (np.arange(w, dtype=np.float32) - w / 2) / (w / 2)
    yy = (np.arange(h, dtype=np.float32) - h / 2) / (h / 2)
    g = np.clip(0.5 + 0.5 * ((dx / n) * xx[None, :] + (dy / n) * yy[:, None]), 0, 1)
    vicino = max(0.0, 1 - n / float(luce.get("raggio", 2200)))
    tremola = 1 + 0.18 * math.sin(t * 7.3 + 3) * 0.5 + 0.18 * math.sin(t * 13.1 + 1) * 0.3
    ombra = np.array(luce.get("ombra", [0.86, 0.84, 0.88]), np.float32)
    col = np.array(luce.get("colore", [255, 170, 90]), np.float32) / 255.0
    mul = ombra[None, None, :] + (1 - ombra[None, None, :]) * g[..., None]
    rgb = a[..., :3] * mul
    add = (g ** 3)[..., None] * col[None, None, :] * 255 * float(luce.get("forza", 0.25)) * vicino * tremola
    rgb = 255 - (255 - rgb) * (1 - add / 255)
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def fotogramma_scena(seg, t, forza=None):
    """Disegna la scena a SCALA_SCENA volte la risoluzione d'uscita, poi la camera ritaglia e riporta a 1920x1080."""
    global W, H
    W0, H0 = W, H
    sc_k = _P.get("scala_scena", SCALA_SCENA) if seg.get("sfondo") else 1
    W, H = int(OUT_W * sc_k), int(OUT_H * sc_k)
    try:
        return _fotogramma_scena(seg, t, forza, W0, H0)
    finally:
        W, H = W0, H0


def _fotogramma_scena(seg, t, forza, W_out, H_out):
    sc, davanti = scenario_di(seg)
    fps = _P["fps"]
    img = sc.cielo.copy()
    sc.anima_cielo(img, t)
    img.paste(sc.terra, (0, 0), sc.terra)
    vivo = getattr(sc, "vivo", None)
    immagine = sc.nome == "immagine"
    interno = sc.nome in ("cameretta", "casa")
    if immagine:
        piedi_y = sc.terra_y
    else:
        piedi_y = sc.terra_y + (10 if interno else 45)
    tinta = seg.get("tinta") or (TINTA_ORA[sc.ora] if not interno and not immagine and sc.nome != "spazio" else (1, 1, 1))
    if sc.nome == "spazio":
        tinta = (0.92, 0.92, 1.0)
    alt_base = H * seg.get("altezza_pg", 0.42)
    if vivo is not None:
        # chi è in scena, dove e quanto veloce: l'ambiente reagisce (tende, piante, vapore, cuscini)
        attori = []
        for pid, tr in seg["tracce"].items():
            if not (visibile(tr, t) or in_cammino(tr, t)[0]):
                continue
            dt_ = 0.06
            vx = (stato_x(tr, t + dt_) - stato_x(tr, t - dt_)) / (2 * dt_) * W
            su = stato_y(tr, t) * H / 1080
            atterra = [b for (a_, b, h_, y0_, y1_) in tr["salti"] if y1_ > 1 and 0 <= t - b < 0.6]
            attori.append(dict(x=stato_x(tr, t) * W, y=piedi_y - su, vx=vx, su=su,
                               alt=alt_base * _P["pg"][pid]["altezza"], urto=(t - atterra[-1]) if atterra else None))
        vivo.attori = attori
        img = vivo.sotto(img, t)
    if davanti is not None and vivo is not None:
        # i mobili davanti ai personaggi sono presi dallo sfondo di QUESTO fotogramma (cuscini schiacciati, ecc.)
        d_ = img.convert("RGBA")
        d_.putalpha(davanti.getchannel("A"))
        davanti = d_

    # personaggi: prima calcolo posizioni e immagini
    posizioni = {}
    for pid, tr in seg["tracce"].items():
        if visibile(tr, t) or in_cammino(tr, t)[0]:
            posizioni[pid] = stato_x(tr, t)
    disegni = {}
    mani_img = {}
    _TENUTI_FATTI.clear()

    def tenuti_di(pid):
        out = []
        for p in seg["props"]:
            if not p["t0"] <= t < p["t1"]:
                continue
            k = None
            for c in p["chiavi"]:
                if c[0] <= t:
                    k = c
            if not k or k[3] != pid:
                continue
            s_ = 1.0
            if t - p["t0"] < 0.35:
                u = (t - p["t0"]) / 0.35
                s_ = ease(u) * (1 + 0.25 * math.sin(u * math.pi))
            if p["t1"] - t < 0.3:
                s_ = max(0.01, (p["t1"] - t) / 0.3)
            tipo = ultimo(p.get("cambi", []), t, p["tipo"])
            im_ = sprite_oggetto(tipo, int(150 * p["scala"] * H / 1080))
            if abs(s_ - 1) > 0.01:
                im_ = im_.resize((max(1, int(im_.width * s_)), max(1, int(im_.height * s_))), Image.BICUBIC)
            out.append((im_, float(p.get("presa", 0.72))))
        return out or None

    for pid, x in posizioni.items():
        p = _P["pg"][pid]
        alt = alt_base * p["altezza"]
        if seg.get("prospettiva"):  # più in alto sullo schermo = più lontano = più piccolo
            pr = seg["prospettiva"]
            yl = stato_y(seg["tracce"][pid], t)
            u = min(1.0, max(0.0, yl / max(1.0, piedi_y * 1080 / H - float(pr["y_lontano"]))))
            alt *= 1 + (float(pr.get("scala_lontano", 0.5)) - 1) * u
            alt = round(alt / 24) * 24  # pochi formati diversi: la cache dei pezzi resta piccola
        im, (fx, fy), dy, verso = immagine_personaggio(pid, seg, t, fps, posizioni, alt, tinta, forza, tenuti_di(pid))
        mani_img[pid] = _MANI.get(pid)
        y_liv = stato_y(seg["tracce"][pid], t) * H / 1080
        if seg.get("luce_pg"):
            kk = W / OUT_W
            lp = dict(seg["luce_pg"], x=seg["luce_pg"].get("x", OUT_W) * kk, y=seg["luce_pg"].get("y", OUT_H / 2) * kk,
                      raggio=seg["luce_pg"].get("raggio", 2200) * kk)
            im = illumina(im, lp, x * W, piedi_y - y_liv - alt * 0.5, t)
        bu = 0.0
        for (b0, b1, v0, v1) in seg["tracce"][pid].get("buio", []):
            if t >= b1:
                bu = v1
            elif t >= b0:
                u_ = (t - b0) / max(1e-3, b1 - b0)
                bu = v0 + (v1 - v0) * u_ * u_ * (3 - 2 * u_)
        if bu > 0.01:  # nel buio di casa (sulla soglia): scuro e poi sparisce/compare
            arr_ = np.asarray(im, np.float32)
            arr_[..., :3] *= 1 - 0.75 * bu
            arr_[..., 3] *= min(1.0, (1 - bu) * 2.5)
            im = Image.fromarray(arr_.astype(np.uint8), "RGBA")
        dirz, _, stile_m, _ = in_cammino(seg["tracce"][pid], t)
        if dirz and stile_m == "corre":
            im = scia(im, -dirz, alt * 0.05)
        disegni[pid] = (im, fx, fy, dy, verso, alt, x * W, piedi_y - y_liv, y_liv)

    def mano(pid):
        im, fx, fy, dy, verso, alt, cx, py, _ = disegni[pid]
        if mani_img.get(pid):
            hx, hy = mani_img[pid]
            return cx - fx + hx, py - fy + dy + hy
        mx_, my_ = _P["pg"][pid].get("mano", (0.2, 0.36))
        return cx + (verso or 1) * alt * mx_, py + dy - alt * my_

    # oggetti di scena
    def oggetto_ora(p):
        if not p["t0"] <= t < p["t1"]:
            return None
        k = None
        for c in p["chiavi"]:
            if c[0] <= t:
                k = c
        if k is None:
            return None
        s = 1.0
        if t - p["t0"] < 0.35:
            u = (t - p["t0"]) / 0.35
            s = ease(u) * (1 + 0.25 * math.sin(u * math.pi))
        if p["t1"] - t < 0.3:
            s = max(0.01, (p["t1"] - t) / 0.3)
        tipo = ultimo(p.get("cambi", []), t, p["tipo"])
        scala_k = k[4] if len(k) > 4 and k[4] else p["scala"]  # posato può avere un'altra misura (es. dentro la tazza)
        im = sprite_oggetto(tipo, int(150 * scala_k * H / 1080))
        if s < 0.99 or s > 1.01:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
        if k[3] is not None:
            if k[3] not in disegni:
                return None
            mx, my = mano(k[3])
            return im, (int(mx - im.width / 2), int(my - im.height * 0.6)), k[3]
        return im, (int(k[1] * W - im.width / 2), int(piedi_y + 12 - k[2] * H / 1080 - im.height)), None

    in_mano = {}
    davanti_props = []
    pos_oggetti = {}
    for p in seg["props"]:
        r = oggetto_ora(p)
        if not r:
            continue
        if p.get("id"):
            pos_oggetti[p["id"]] = (r[1][0] + r[0].width / 2, r[1][1], r[0].height)
        if r[2]:
            if r[2] not in _TENUTI_FATTI:  # personaggi senza rig: l'oggetto va disegnato sopra
                in_mano.setdefault(r[2], []).append(r)
        elif p.get("davanti"):
            davanti_props.append(r)
        else:
            img.paste(r[0], r[1], r[0])

    # ombre di contatto morbide: restano sul piano d'appoggio e si stringono/schiariscono durante i salti
    ombra = Image.new("L", (W, H), 0)
    do = ImageDraw.Draw(ombra)
    for pid, (im, fx, fy, dy, verso, alt, cx, py, y_liv) in disegni.items():
        tr = seg["tracce"][pid]
        base = stato_y_base(tr, t) * H / 1080
        su = max(0.0, y_liv - base)
        k = max(0.25, 1 - su / (alt * 1.2))
        oy = piedi_y - base
        ow = alt * 0.27 * k
        do.ellipse([cx - ow, oy - alt * 0.028 * k, cx + ow, oy + alt * 0.028 * k], fill=int(130 * k))
    if disegni:
        ombra = ombra.filter(ImageFilter.GaussianBlur(alt_base * 0.012 + 2))
        img.paste((50, 22, 8), (0, 0), ombra)
    # chi è sollevato (y > 0) può stare "dietro" i mobili della maschera `davanti`; chi è a terra sta davanti
    def disegna(gruppo):
        for pid, (im, fx, fy, dy, verso, alt, cx, py, y_liv) in disegni.items():
            if (y_liv > 5) == gruppo:
                img.paste(im, (int(cx - fx), int(py - fy + dy)), im)
                for r in in_mano.get(pid, []):
                    img.paste(r[0], r[1], r[0])
    if davanti is not None:
        disegna(True)
        img.paste(davanti, (0, 0), davanti)
        disegna(False)
    else:
        disegna(True)
        disegna(False)
    for r in davanti_props:
        img.paste(r[0], r[1], r[0])

    for eff in seg["effetti"]:
        if eff.get("chi") in disegni:
            im, fx, fy, dy, verso, alt, cx, py, _ = disegni[eff["chi"]]
            ex = eff["x"] * W if eff.get("x") is not None else cx
            ey = py + dy - alt * 0.75
            if eff["tipo"] == "stordito":
                rot = any(a <= t < b for (a, b) in seg["tracce"][eff["chi"]]["cadute"])
                if _P["pg"][eff["chi"]]["tipo"] == "ritagli":  # i personaggi a pezzi cadono seduti: stelline sopra la testa
                    ey = py + dy - alt * 0.86
                elif rot:
                    ex, ey = cx - (verso or 1) * alt * 0.55, py - alt * 0.25
            particelle(img, eff, t, ex, ey, alt)
        else:
            ex = (eff["x"] if eff.get("x") is not None else 0.5) * W
            particelle(img, eff, t, ex, piedi_y - alt_base * 0.6, alt_base)
    sc.anima_davanti(img, t)
    if vivo is not None:
        img = vivo.sopra(img, t, pos_oggetti)

    # camera
    i = min(int(t * fps), len(seg["cam"]) - 1)
    k_s = W / W_out
    z, cx, cy = seg["cam"][i] if not forza else (1.0, W_out / 2, H_out / 2)
    cx, cy = cx * k_s, cy * k_s
    w, h = W / z, H / z
    x0 = min(max(0, cx - w / 2), W - w)
    y0 = min(max(0, cy - h / 2), H - h)
    img = img.resize((W_out, H_out), Image.LANCZOS if z < 1.9 else Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
    # panoramiche veloci: sfocatura di movimento nella direzione della camera (come le "frustate" dei cartoni)
    if not forza and 0 < i < len(seg["cam"]):
        z0, cx0, cy0 = seg["cam"][i - 1]
        vx, vy = (cx - cx0 * k_s) * z / k_s, (cy - cy0 * k_s) * z / k_s
        vz = (z - z0) * W_out * 0.5
        v = math.hypot(vx, vy) + abs(vz)
        if v > 38:  # solo le panoramiche davvero veloci (frustate), non il normale accompagnare
            img = mosso(img, vx, vy, min(70, (v - 38) * 0.7 + 3))

    dur = seg["t1"] - seg["t0"]
    if t < IRIDE and seg.get("apertura", "cerchio") != "taglio":
        img = iride(img, t / IRIDE) if seg.get("apertura", "cerchio") == "cerchio" else \
            Image.blend(Image.new("RGB", (W_out, H_out), (0, 0, 0)), img, t / IRIDE)
    elif t > dur - IRIDE and seg.get("chiusura", "cerchio") != "taglio":
        u = (dur - t) / IRIDE
        img = iride(img, u) if seg.get("chiusura", "cerchio") == "cerchio" else \
            Image.blend(Image.new("RGB", (W_out, H_out), (0, 0, 0)), img, max(0, u))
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
    effetti = np.zeros(n, np.float32)
    for (t, traccia, x) in eventi:
        i = int(t * audio.SR)
        j = min(n, i + len(x))
        if j > i:
            (voce if traccia == "voce" else effetti)[i:j] += x[:j - i]
    mus = np.zeros(n, np.float32)
    if piano["musica"]:
        # musica per tratti: ogni scena può avere il suo stile; dissolvenze tra i tratti
        tratti = []
        for seg in piano["segmenti"]:
            st = seg.get("musica", piano["musica"])
            if tratti and tratti[-1][2] == st:
                tratti[-1][1] = seg["t1"]
            else:
                tratti.append([seg["t0"], seg["t1"], st])
        xf = int(0.8 * audio.SR)
        for k, (a, b, st) in enumerate(tratti):
            if not st:
                continue
            m = audio.musica(b - a + 1.0, st, seme=piano["seme_musica"] + k)
            i = int(a * audio.SR)
            m = m.copy()
            if k > 0:
                m[:xf] *= np.linspace(0, 1, xf)
            fine_ = int((b - a) * audio.SR)
            if k < len(tratti) - 1 and len(m) > fine_:
                coda = min(xf, len(m) - fine_)
                m[fine_:fine_ + coda] *= np.linspace(1, 0, coda)
                m[fine_ + coda:] = 0
            j = min(n, i + len(m))
            mus[i:j] += m[:j - i]
    # silenzi voluti dalla sceneggiatura
    g = np.ones(n, np.float32)
    for (a, b) in piano.get("silenzi", []):
        i, j = int(a * audio.SR), int(b * audio.SR)
        r = int(0.25 * audio.SR)
        g[max(0, i - r):i] = np.minimum(g[max(0, i - r):i], np.linspace(1, 0, i - max(0, i - r)))
        g[i:j] = 0
        g[j:j + r] = np.minimum(g[j:j + r], np.linspace(0, 1, len(g[j:j + r])))
    mus *= g
    env = np.abs(voce)
    k = int(0.25 * audio.SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = piano.get("volume_musica", 0.26) - 0.16 * np.clip(env * 12, 0, 1)
    mix = voce * 0.95 + mus * duck + effetti * 0.55
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    audio.scrivi_wav(uscita, mix[:int(piano["durata"] * audio.SR)])


def srt(piano, percorso_srt):
    def ts(s):
        return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
    righe = []
    for i, (a, b, nome, testo) in enumerate(piano["sottotitoli"], 1):
        righe += [str(i), f"{ts(a)} --> {ts(b)}", testo, ""]
    Path(percorso_srt).write_text("\n".join(righe), encoding="utf-8")


def miniatura(piano, ep, percorso_jpg):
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
    forza = {"bocca": 0.7, "espressione": m.get("espressione", "felice")} if m.get("forza", True) else None
    img = fotogramma_scena(seg, t, forza=forza)
    d = ImageDraw.Draw(img, "RGBA")
    testo = m.get("testo", piano["titolo"]).upper()
    f = font(150)
    while d.textlength(testo, font=f) > W * 0.9 and f.size > 70:
        f = font(f.size - 8)
    testo_bordato(d, (W / 2, m.get("y", 150)), testo, f, fill=rgb(m.get("colore", "#FFE14D")), bordo=(50, 30, 70), sw=16)
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(percorso_jpg, quality=92)


def testo_youtube(ep, piano, percorso_txt):
    nomi = ", ".join(p["nome"] for p in piano["pg"].values())
    desc = ep.get("descrizione", f"Un nuovo episodio con {nomi}!")
    tag = ep.get("tag", ["cartoni animati", "cartoni per bambini", "storie per bambini", "favole", "italiano"])
    min_, sec = divmod(int(piano["durata"]), 60)
    titolo_yt = ep.get("titolo_youtube", piano["titolo"].replace(chr(10), " ") + (f" | {piano['serie']}" if piano["serie"] else ""))
    righe = [
        f"TITOLO: {titolo_yt}",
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
        "- Miniatura: miniatura.jpg",
    ]
    if piano["sottotitoli"]:
        righe.append("- Carica anche il file sottotitoli .srt (Sottotitoli > Carica file)")
    Path(percorso_txt).write_text("\n".join(righe), encoding="utf-8")


# ================================================================== main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scheda", help="sceneggiatura JSON")
    ap.add_argument("-o", "--uscita", help="cartella di uscita (default: cartoni/episodi/<nome>)")
    ap.add_argument("--foto", type=float, nargs="+", help="salva solo i fotogrammi a questi secondi (PNG)")
    ap.add_argument("--anteprima", action="store_true", help="12 fotogrammi/s e qualità bassa: veloce")
    ap.add_argument("--da", type=float, help="video solo da questo secondo (prova di un pezzo)")
    ap.add_argument("--a", type=float, help="video solo fino a questo secondo")
    ap.add_argument("--processi", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()

    global _P, CARTELLA_SCHEDA
    scheda = Path(a.scheda)
    CARTELLA_SCHEDA = scheda.resolve().parent
    ep = json.loads(scheda.read_text(encoding="utf-8"))
    nome = scheda.stem
    out = Path(a.uscita) if a.uscita else (percorso(ep["uscita"]) if ep.get("uscita") else QUI / "episodi" / nome)
    out.mkdir(parents=True, exist_ok=True)
    fps = 12 if a.anteprima else ep.get("fps", 24)

    t0 = time.time()
    print(f"▶ {ep.get('titolo', nome)}")
    print("  preparo voci e tempi...")
    tmp = Path(tempfile.mkdtemp(prefix="cartone-"))
    piano, eventi = costruisci_piano(ep, fps)
    piano["musica"] = ep.get("musica", "allegra")
    piano["volume_musica"] = ep.get("volume_musica", 0.26)
    piano["seme_musica"] = ep.get("seme_musica", sum(map(ord, nome)) % 1000)
    piano["scala_scena"] = 1 if a.anteprima else ep.get("scala_scena", SCALA_SCENA)
    _P = piano
    n_fot = int(piano["durata"] * fps)
    print(f"  durata {piano['durata']:.1f} s · {n_fot} fotogrammi · {len(piano['sottotitoli'])} battute")
    scene = [s for s in piano["segmenti"] if s["tipo"] == "scena"]
    for s in scene:
        print(f"    scena {s['indice'] + 1:2d}: {s['t0']:6.1f} – {s['t1']:6.1f} s")

    if a.foto is not None:
        for sec in a.foto:
            img = Image.frombytes("RGB", (W, H), fotogramma(int(sec * fps)))
            f = out / f"fotogramma-{sec:.1f}.png"
            img.save(f)
            print(f"✔ {f}")
        return

    pk = tmp / "piano.pkl"
    pk.write_bytes(pickle.dumps(piano))
    wav = tmp / "audio.wav"
    mixa(piano, eventi, wav)
    f0 = int((a.da or 0) * fps)
    f1 = int(a.a * fps) if a.a else n_fot
    video = out / (f"{nome}.mp4" if not (a.da or a.a) else f"{nome}-prova.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
           "-i", "pipe:0", "-ss", f"{f0 / fps:.3f}", "-i", str(wav), "-c:v", "libx264",
           "-preset", "veryfast" if a.anteprima else "medium",
           "-crf", "30" if a.anteprima else "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-movflags", "+faststart", "-shortest", str(video)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    print(f"  disegno i fotogrammi con {a.processi} processi...")
    with mp.get_context("fork").Pool(a.processi, initializer=_init, initargs=(str(pk),)) as pool:
        for i, fr in enumerate(pool.imap(fotogramma, range(f0, f1), chunksize=4)):
            ff.stdin.write(fr)
            if i % (fps * 10) == 0:
                el = time.time() - t0
                print(f"    {(f0 + i) / fps:6.1f}s / {piano['durata']:.0f}s   ({el:.0f}s trascorsi)", flush=True)
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg non è riuscito a creare il video")
    if not (a.da or a.a):
        _init(str(pk))
        miniatura(piano, ep, out / "miniatura.jpg")
        if piano["sottotitoli"]:
            srt(piano, out / f"{nome}.srt")
        testo_youtube(ep, piano, out / "youtube.txt")
    print(f"✔ Fatto in {time.time() - t0:.0f} s → {out}/")


if __name__ == "__main__":
    main()
