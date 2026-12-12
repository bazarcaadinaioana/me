#!/usr/bin/env python3
"""Montatore automatico dei video "coloriamo insieme" (libro di Ginger).

Prende le clip registrate mentre si colora e crea, pronti da pubblicare (9:16, 1080x1920):
  - versione ASMR      → suono vero delle matite pulito, tempo reale, i momenti migliori
  - versione rilassante → time-lapse dal foglio bianco al disegno finito, con musica o fruscio di matite
  - copertina.jpg       → il disegno finito con il titolo

Uso:
    python3 studio/colora.py ginger/clip/<nome-pagina>/            # entrambe le versioni
    python3 studio/colora.py ginger/clip/<nome-pagina>/ --versioni asmr
    python3 studio/colora.py ginger/clip/<nome-pagina>/ -o output/2026-12-12-ginger-volpe

Nella cartella delle clip può esserci una `scheda.json` (facoltativa) per testi e scelte: vedi ginger/LEGGIMI.md.
Serve solo ffmpeg + Python (Pillow, numpy). Niente crediti.
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
FONT = QUI / "font"
W, H, FPS = 1080, 1920, 30
ESTENSIONI = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm"}

PREDEFINITI = {
    # testi in inglese: i libri di Ginger (panda rossa, Cozy Ginger Studio) sono per amazon.com
    "titolo": "Ginger's Cozy Winter",       # titolo grande sul finale e sulla copertina
    "sottotitolo": "a red panda coloring book",
    "gancio_asmr": "Color with me",          # testo dei primi secondi (versione ASMR)
    "gancio_rilassante": "From blank to cozy",  # sopra il disegno finito all'inizio del time-lapse
    "finale": "Cozy Ginger Studio",          # riga piccola sul finale
    "durata_asmr": 45,                       # secondi
    "durata_rilassante": 30,
    "segmento_asmr": 5.5,                    # lunghezza di ogni momento nella versione ASMR
    "inquadratura": "auto",                  # auto | riempi | intera
    "fuoco_x": 0.5, "fuoco_y": 0.5,          # dove tagliare con "riempi" (0 = sinistra/alto, 1 = destra/basso)
    "musica": None,                          # file audio per la versione rilassante (senza diritti!)
    "audio_rilassante": "auto",              # auto | musica | matite | muto
    "foto_finale": None,                     # foto/scansione del disegno finito (meglio di un fotogramma)
    "momento_finale": None,                  # in alternativa: secondo dell'ultima clip con il disegno finito pulito
    "taglia": {},                            # {"IMG_001.mov": [inizio, fine]} secondi da tenere per clip
    "colore": 1.0,                           # intensità della correzione colore (0 = nessuna)
    "testi": True,                           # False = video senza scritte
    "pulizia_audio": 1.0,                    # intensità della pulizia del fruscio (0 = nessuna)
    "luce": 1.0,                             # correzione automatica di luce e bianco (0 = nessuna)
    "pulizia_video": 1.0,                    # riduzione della grana delle riprese con poca luce (0 = nessuna)
}

ANALISI_FPS = 5


# ------------------------------------------------------------------ utilità

def esegui(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        sys.stderr.write((r.stderr or b"").decode("utf-8", "replace")[-3000:])
        raise SystemExit(f"Errore ffmpeg: {' '.join(map(str, cmd[:6]))} …")
    return r


def sonda(percorso):
    r = esegui(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(percorso)])
    info = json.loads(r.stdout)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if v is None:
        raise SystemExit(f"{percorso.name}: nessuna traccia video")
    a = any(s["codec_type"] == "audio" for s in info["streams"])
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    rot = int(v.get("tags", {}).get("rotate", rot) or rot)
    if abs(rot) % 180 == 90:
        w, h = h, w
    durata = float(v.get("duration") or info["format"].get("duration") or 0)
    hdr = v.get("color_transfer") in ("arib-std-b67", "smpte2084")
    return {"w": w, "h": h, "durata": durata, "audio": a, "hdr": hdr}


def font(nome, dim):
    return ImageFont.truetype(str(FONT / nome), dim)


# ------------------------------------------------------------------ analisi delle clip

def analizza(clip):
    """Movimento (fotogramma per fotogramma) e volume del suono, ANALISI_FPS valori al secondo."""
    pw, ph = 96, 170
    r = esegui(["ffmpeg", "-v", "error", "-i", str(clip["file"]), "-vf",
                f"fps={ANALISI_FPS},scale={pw}:{ph},format=gray", "-f", "rawvideo", "-"])
    fr = np.frombuffer(r.stdout, np.uint8)
    n = len(fr) // (pw * ph)
    fr = fr[: n * pw * ph].reshape(n, ph, pw).astype(np.float32)
    mov = np.zeros(n)
    if n > 1:
        mov[1:] = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    vol = np.zeros(n)
    if clip["audio"]:
        sr = 8000
        r = esegui(["ffmpeg", "-v", "error", "-i", str(clip["file"]), "-vn", "-ac", "1", "-ar", str(sr),
                    "-af", "highpass=f=1500", "-f", "s16le", "-"])
        au = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
        passo = sr // ANALISI_FPS
        m = min(n, len(au) // passo)
        if m:
            vol[:m] = np.sqrt((au[: m * passo].reshape(m, passo) ** 2).mean(axis=1) + 1e-12)
    # luce: il foglio è bianco, lo uso come riferimento per bianco ed esposizione
    lw, lh = 64, 114
    r = esegui(["ffmpeg", "-v", "error", "-i", str(clip["file"]), "-vf",
                f"fps=0.5,scale={lw}:{lh},format=rgb24", "-f", "rawvideo", "-"])
    col = np.frombuffer(r.stdout, np.uint8)
    m = len(col) // (lw * lh * 3)
    clip["luce"] = None
    if m:
        col = col[: m * lw * lh * 3].reshape(m, lh * lw, 3).astype(np.float32)
        lum = col.mean(axis=2)
        carta = []
        for i in range(m):  # pixel più chiari di ogni fotogramma = carta
            sel = col[i][lum[i] >= np.percentile(lum[i], 85)]
            carta.append(np.median(sel, axis=0))
        carta = np.median(np.array(carta), axis=0)
        clip["luce"] = {"carta": carta.tolist(), "mediana": float(np.median(lum))}
    clip["frames"] = fr
    clip["mov"] = liscia(mov, ANALISI_FPS)
    clip["vol"] = liscia(vol, ANALISI_FPS)


def liscia(x, k):
    if len(x) < 2:
        return x
    k = max(1, min(int(k), len(x)))
    return np.convolve(x, np.ones(k) / k, mode="same")


def intervalli_attivi(clips):
    """Parti in cui si sta colorando davvero (scarta pause, mani lontane, scossoni)."""
    tutti_mov = np.concatenate([c["mov"] for c in clips])
    tutti_vol = np.concatenate([c["vol"] for c in clips])
    soglia_mov = max(0.15, np.percentile(tutti_mov, 75) * 0.2)
    tetto_mov = np.percentile(tutti_mov, 97) * 1.2 + 1
    # il suono decide solo se c'è vera differenza tra silenzio e matite
    v5, v90 = np.percentile(tutti_vol, 5), np.percentile(tutti_vol, 90)
    usa_vol = v90 > 1e-3 and v90 > 2.5 * v5
    soglia_vol = v5 + 0.25 * (v90 - v5) if usa_vol else 0
    for c in clips:
        attivo = (c["mov"] > soglia_mov) & (c["mov"] < tetto_mov)
        if usa_vol and c["audio"]:
            attivo &= c["vol"] > soglia_vol
        i0, i1 = c["taglio"]
        tempi = np.arange(len(attivo)) / ANALISI_FPS
        attivo &= (tempi >= i0) & (tempi <= i1)
        c["attivo"] = attivo
        # trasforma in intervalli, unendo i buchi brevi
        segmenti, inizio = [], None
        for i, a in enumerate(list(attivo) + [False]):
            t = i / ANALISI_FPS
            if a and inizio is None:
                inizio = t
            elif not a and inizio is not None:
                segmenti.append([inizio, t])
                inizio = None
        uniti = []
        for s in segmenti:
            if uniti and s[0] - uniti[-1][1] < 1.5:
                uniti[-1][1] = s[1]
            else:
                uniti.append(s)
        c["intervalli"] = [(a, min(b, c["durata"] - 0.05)) for a, b in uniti if b - a >= 1.0]
    return [(c, a, b) for c in clips for a, b in c["intervalli"]]


def scegli_momenti(attivi, n, lung):
    """n finestre di `lung` secondi distribuite lungo tutto il lavoro, scegliendo le più belle da sentire."""
    totale = sum(b - a for _, a, b in attivi)
    if totale <= 0:
        return []
    n = max(1, min(n, int(totale // max(lung * 0.6, 1)) or 1))
    scelti = []
    for i in range(n):
        bersaglio = totale * (i + 0.5) / n
        acc = 0
        for c, a, b in attivi:
            if acc + (b - a) >= bersaglio:
                break
            acc += b - a
        centro = a + (bersaglio - acc)
        durata = min(lung, b - a)
        raggio = max(totale / n / 2, lung)
        migliore, punti = None, -1
        t = max(a, centro - raggio)
        while t + durata <= min(b, centro + raggio) + 1e-6:
            i0, i1 = int(t * ANALISI_FPS), max(int((t + durata) * ANALISI_FPS), int(t * ANALISI_FPS) + 1)
            vol = c["vol"][i0:i1]
            mov = c["mov"][i0:i1]
            p = (vol.mean() if len(vol) else 0) * 100 + 1 / (1 + mov.std())
            p -= abs(t + durata / 2 - centro) / (raggio * 10 + 1e-6)
            if p > punti:
                migliore, punti = t, p
            t += 0.4
        if migliore is None:
            migliore = a
        seg = (c, round(migliore, 2), round(migliore + durata, 2))
        if not scelti or scelti[-1][0] is not c or seg[1] >= scelti[-1][2] - 0.01:
            scelti.append(seg)
    return scelti


def fotogramma_finale(clips, scheda, cartella_tmp):
    """Immagine del disegno finito: foto_finale, momento_finale o il fotogramma più pulito alla fine."""
    if scheda.get("foto_finale"):
        p = Path(scheda["foto_finale"])
        if not p.is_absolute():
            p = scheda["_cartella"] / p
        if not p.exists():
            raise SystemExit(f"foto_finale non trovata: {p}")
        return Image.open(p).convert("RGB"), True
    c = clips[-1]
    if scheda.get("momento_finale") is not None:
        t = float(scheda["momento_finale"])
    else:
        fr = c["frames"]
        n = len(fr)
        ultimo = fr[c["taglio_idx"][1]]
        # cerca verso la fine un fotogramma fermo (niente mano che si muove) e già colorato
        inizio = int(n * 0.6)
        mov = c["mov"]
        cand = [i for i in range(inizio, c["taglio_idx"][1] + 1) if mov[i] < np.percentile(mov, 30)]
        if not cand:
            cand = list(range(inizio, c["taglio_idx"][1] + 1)) or [n - 1]
        # preferisci il più tardo tra i più fermi e il più simile alla fine
        punteggi = [mov[i] + np.abs(fr[i] - ultimo).mean() * 0.3 - i / n for i in cand]
        t = cand[int(np.argmin(punteggi))] / ANALISI_FPS
    t = min(max(0, t), c["durata"] - 0.1)
    out = cartella_tmp / "finale.png"
    # stesso trattamento di luce, colore e inquadratura del video
    esegui(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(c["file"]),
            "-filter_complex", f"[0:v]{filtro_video(c, scheda).replace(',format=yuv420p', '')}[v]",
            "-map", "[v]", "-frames:v", "1", str(out)])
    return Image.open(out).convert("RGB"), False


# ------------------------------------------------------------------ grafica

def adatta_immagine(img, modo, fx, fy):
    """Porta un'immagine a 1080x1920 come i video (riempi o intera con fondo sfocato)."""
    w, h = img.size
    if modo == "riempi":
        s = max(W / w, H / h)
        img = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
        x = int((img.width - W) * fx)
        y = int((img.height - H) * fy)
        return img.crop((x, y, x + W, y + H))
    s = max(W / w, H / h)
    fondo = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
    fondo = fondo.crop(((fondo.width - W) // 2, (fondo.height - H) // 2,
                        (fondo.width - W) // 2 + W, (fondo.height - H) // 2 + H))
    fondo = fondo.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.82))
    s = min(W / w, H / h)
    primo = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
    fondo.paste(primo, ((W - primo.width) // 2, (H - primo.height) // 2))
    return fondo


def scritta(righe, posizione="alto"):
    """PNG trasparente 1080x1920 con testo elegante e ombra morbida, fuori dalle zone dell'interfaccia."""
    tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    misure = []
    for testo, stile in righe:
        if not testo:
            continue
        nome, dim = {"titolo": ("PlayfairDisplay-SemiBold.ttf", 132),
                     "corsivo": ("PlayfairDisplay-Italic.ttf", 72),
                     "piccolo": ("Montserrat-SemiBold.ttf", 34)}[stile]
        f = font(nome, dim)
        if stile == "piccolo":
            testo = " ".join(testo.upper())  # spaziato
        # va a capo se troppo lungo
        parole, linee, cur = testo.split(" "), [], ""
        for p in parole:
            prova = (cur + " " + p).strip()
            if f.getlength(prova) > W - 160 and cur:
                linee.append(cur)
                cur = p
            else:
                cur = prova
        linee.append(cur)
        for l in linee:
            bb = f.getbbox(l)
            misure.append((l, f, bb[3] - bb[1] + int(dim * 0.35), bb))
    alt = sum(m[2] for m in misure)
    y = {"alto": 330, "centro": (H - alt) // 2 - 40, "basso": H - 520 - alt}[posizione]
    ombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    do, dt = ImageDraw.Draw(ombra), ImageDraw.Draw(tela)
    yy = y
    for l, f, h, bb in misure:
        x = (W - f.getlength(l)) / 2
        do.text((x, yy - bb[1] + 4), l, font=f, fill=(0, 0, 0, 190))
        dt.text((x, yy - bb[1]), l, font=f, fill=(255, 255, 255, 255))
        yy += h
    ombra = ombra.filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(ombra, tela)


# ------------------------------------------------------------------ filtri ffmpeg

def filtro_video(clip, scheda, veloce=1.0):
    modo = scheda["inquadratura"]
    if modo == "auto":
        modo = "riempi" if clip["h"] >= clip["w"] else "intera"
    pre = []
    if clip["hdr"]:
        pre.append("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                   "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    k = float(scheda["colore"])
    grado = []
    kl, kp = float(scheda["luce"]), float(scheda["pulizia_video"])
    if kp > 0:
        grado.append(f"hqdn3d={1.5 * kp:.1f}:{1.5 * kp:.1f}:{4 * kp:.1f}:{4 * kp:.1f}")
    if kl > 0 and clip.get("luce"):
        carta = np.array(clip["luce"]["carta"])
        bersaglio = 243.0
        guadagni = np.clip(bersaglio / np.maximum(carta, 1), 0.6, 2.8)
        guadagni = 1 + (guadagni - 1) * kl
        grado.append("lutrgb=r='clip(val*{:.3f},0,255)':g='clip(val*{:.3f},0,255)':b='clip(val*{:.3f},0,255)'"
                     .format(*guadagni))
        # se la ripresa è scura, alzo le ombre senza bruciare la carta
        med = clip["luce"]["mediana"] * float(guadagni.mean())
        if med < 150:
            gam = 1 + min(0.3, (150 - med) / 300) * kl
            grado.append(f"eq=gamma={gam:.3f}")
    if k > 0:
        grado.append(f"eq=contrast={1 + 0.06 * k:.3f}:saturation={1 + 0.14 * k:.3f}:gamma={1 + 0.03 * k:.3f}")
        grado.append(f"colorbalance=rm={0.03 * k:.3f}:bm={-0.03 * k:.3f}:rh={0.02 * k:.3f}")
        grado.append(f"unsharp=5:5:{0.5 * k:.2f}")
    tempo = []
    if veloce > 1.01:
        mix = min(4, max(2, int(veloce / 3)))
        tempo = [f"tmix=frames={mix}", f"setpts=PTS/{veloce:.4f}"]
    fine = ["fps=30", "format=yuv420p", "setsar=1"]
    if modo == "riempi":
        fx, fy = float(scheda["fuoco_x"]), float(scheda["fuoco_y"])
        corpo = [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos",
                 f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}"]
        return ",".join(pre + tempo + corpo + grado + fine)
    # intera: disegno completo al centro, fondo sfocato dello stesso video
    base = ",".join(pre + tempo) or "null"
    return (f"{base},split=2[f][p];"
            f"[f]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},"
            f"gblur=sigma=12,eq=brightness=-0.07,scale={W}:{H}[fs];"
            f"[p]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[ps];"
            f"[fs][ps]overlay=(W-w)/2:(H-h)/2," + ",".join(grado + fine))


def filtro_audio_asmr(scheda):
    k = float(scheda["pulizia_audio"])
    f = ["highpass=f=80", "lowpass=f=16000"]
    if k > 0:
        f.append(f"afftdn=nr={int(8 + 8 * k)}:nf=-45:tn=1")
    f += ["acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=4",
          "aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo"]
    return ",".join(f)


def rendi_pezzo(clip, inizio, fine, uscita, scheda, veloce=1.0, audio=True):
    """Ritaglia un pezzo di clip e lo porta al formato finale (mp4 1080x1920 30fps + audio stereo)."""
    durata_out = (fine - inizio) / veloce
    fc = f"[0:v]{filtro_video(clip, scheda, veloce)}[v]"
    if audio and clip["audio"] and veloce <= 1.01:
        fc += f";[0:a]{filtro_audio_asmr(scheda)}[a]"
        mappa = ["-map", "[v]", "-map", "[a]"]
        extra_in = []
    else:
        extra_in = ["-f", "lavfi", "-t", f"{durata_out:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        mappa = ["-map", "[v]", "-map", "1:a"]
    esegui(["ffmpeg", "-v", "error", "-y", "-ss", f"{inizio:.3f}", "-t", f"{fine - inizio:.3f}",
            "-i", str(clip["file"]), *extra_in, "-filter_complex", fc, *mappa,
            "-t", f"{durata_out:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(uscita)])
    return durata_out


def rendi_fermo(img, durata, uscita, zoom=True):
    """Immagine ferma con lento avvicinamento (finale, apertura)."""
    src = uscita.with_suffix(".png")
    img.save(src)
    n = int(durata * FPS)
    if zoom:
        vf = (f"scale={W * 2}:{H * 2},zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':"
              f"y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},format=yuv420p,setsar=1")
    else:
        vf = f"fps={FPS},format=yuv420p,setsar=1"
    esegui(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(src),
            "-f", "lavfi", "-t", f"{durata:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
            "-vf", vf, "-t", f"{durata:.3f}", "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(uscita)])
    return durata


def unisci(pezzi, durate, scritte, uscita, audio_sotto=None, volume_sotto=1.0, dissolvenza=0.5,
           lufs=-16, audio_pezzi=True):
    """Unisce i pezzi con dissolvenze incrociate, aggiunge le scritte e normalizza il volume.
    scritte: lista di (png, inizio, fine)."""
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for p in pezzi:
        cmd += ["-i", str(p)]
    n = len(pezzi)
    fc, offs = [], 0.0
    vprec, aprec = "[0:v]", "[0:a]"
    for i in range(1, n):
        offs += durate[i - 1] - dissolvenza
        fc.append(f"{vprec}[{i}:v]xfade=transition=fade:duration={dissolvenza}:offset={offs:.3f}[v{i}]")
        fc.append(f"{aprec}[{i}:a]acrossfade=d={dissolvenza}:c1=tri:c2=tri[a{i}]")
        vprec, aprec = f"[v{i}]", f"[a{i}]"
    totale = sum(durate) - dissolvenza * (n - 1)
    idx = n
    for png, t0, t1 in scritte:
        cmd += ["-loop", "1", "-t", f"{t1:.3f}", "-i", str(png)]
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.6:alpha=1,"
                  f"fade=t=out:st={t1 - 0.6:.2f}:d=0.6:alpha=1[s{idx}]")
        fc.append(f"{vprec}[s{idx}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[o{idx}]")
        vprec = f"[o{idx}]"
        idx += 1
    if audio_sotto:
        cmd += ["-stream_loop", "-1", "-i", str(audio_sotto)]
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={volume_sotto},"
                  f"atrim=0:{totale:.3f},afade=t=in:d=0.8,afade=t=out:st={max(0, totale - 2.5):.3f}:d=2.5[m]")
        pesi = "1 1" if audio_pezzi else "0 1"
        fc.append(f"{aprec}[m]amix=inputs=2:weights='{pesi}':normalize=0:duration=first[am]")
        aprec = "[am]"
    fc.append(f"{aprec}afade=t=out:st={max(0, totale - 1.5):.3f}:d=1.5,"
              f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000[afin]")
    fc.append(f"{vprec}format=yuv420p[vfin]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vfin]", "-map", "[afin]", "-t", f"{totale:.3f}",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(uscita)]
    esegui(cmd)
    return totale


# ------------------------------------------------------------------ le due versioni

def versione_asmr(clips, attivi, scheda, finale_img, tmp, uscita):
    D = float(scheda["durata_asmr"])
    lung = float(scheda["segmento_asmr"])
    d_fin, diss = 4.0, 0.5
    n = max(1, round((D - d_fin) / (lung - diss)))
    momenti = scegli_momenti(attivi, n, lung)
    if not momenti:
        raise SystemExit("Non trovo parti in cui si colora: controlla le clip o la scheda (taglia).")
    pezzi, durate = [], []
    for i, (c, a, b) in enumerate(momenti):
        p = tmp / f"asmr_{i:02d}.mp4"
        durate.append(rendi_pezzo(c, a, b, p, scheda))
        pezzi.append(p)
    p = tmp / "asmr_fine.mp4"
    durate.append(rendi_fermo(finale_img, d_fin, p))
    pezzi.append(p)
    totale = sum(durate) - diss * (len(durate) - 1)
    scritte = []
    if scheda["testi"]:
        s1 = tmp / "asmr_gancio.png"
        scritta([(scheda["gancio_asmr"], "corsivo"), (scheda["titolo"], "titolo")], "alto").save(s1)
        scritte.append((s1, 0.3, min(3.6, durate[0] - 0.3)))
        s2 = tmp / "asmr_fine.png"
        scritta([(scheda["titolo"], "titolo"), (scheda["sottotitolo"], "corsivo"),
                 (scheda["finale"], "piccolo")], "basso").save(s2)
        scritte.append((s2, totale - d_fin + 0.4, totale))
    unisci(pezzi, durate, scritte, uscita, dissolvenza=diss, lufs=-17)
    return totale, momenti


def versione_rilassante(clips, attivi, scheda, finale_img, tmp, uscita):
    D = float(scheda["durata_rilassante"])
    d_apre, d_fin, diss = 2.2, 3.5, 0.4
    pezzi_att = [(c, a, b) for c, a, b in attivi]
    totale_att = sum(b - a for _, a, b in pezzi_att)
    spazio = D - d_apre - d_fin + diss * (len(pezzi_att) + 1)
    veloce = max(1.0, totale_att / max(spazio, 1))
    pezzi, durate = [], []
    # apertura: il disegno finito (il "dopo") per agganciare
    p = tmp / "ril_apre.mp4"
    durate.append(rendi_fermo(finale_img, d_apre, p, zoom=False))
    pezzi.append(p)
    for i, (c, a, b) in enumerate(pezzi_att):
        if (b - a) / veloce < diss * 2 + 0.2:
            continue
        p = tmp / f"ril_{i:02d}.mp4"
        durate.append(rendi_pezzo(c, a, b, p, scheda, veloce=veloce, audio=False))
        pezzi.append(p)
    p = tmp / "ril_fine.mp4"
    durate.append(rendi_fermo(finale_img, d_fin, p))
    pezzi.append(p)
    totale = sum(durate) - diss * (len(durate) - 1)

    scelta = scheda["audio_rilassante"]
    musica = scheda.get("musica")
    if musica:
        musica = Path(musica)
        if not musica.is_absolute():
            musica = scheda["_cartella"] / musica
    if scelta == "auto":
        scelta = "musica" if musica else "matite"
    audio_sotto, vol = None, 1.0
    if scelta == "musica" and musica:
        audio_sotto, vol = musica, 0.9
    elif scelta == "matite":
        # suono vero delle matite (a velocità normale) come tappeto rilassante
        lista = tmp / "matite.txt"
        righe, acc, i = [], 0, 0
        for c, a, b in pezzi_att:
            if not c["audio"]:
                continue
            f = tmp / f"matite_{i:02d}.wav"
            esegui(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", str(c["file"]),
                    "-vn", "-af", filtro_audio_asmr(scheda) + ",afade=t=in:d=0.3",
                    "-ar", "48000", "-ac", "2", str(f)])
            righe.append(f"file '{f.name}'")
            acc += b - a
            i += 1
            if acc > totale + 2:
                break
        if righe:
            lista.write_text("\n".join(righe))
            audio_sotto = tmp / "matite.wav"
            esegui(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                    "-c", "pcm_s16le", str(audio_sotto)])
            vol = 1.0
    scritte = []
    if scheda["testi"]:
        s1 = tmp / "ril_gancio.png"
        scritta([(scheda["gancio_rilassante"], "corsivo")], "alto").save(s1)
        scritte.append((s1, 0.15, d_apre + 0.2))
        s2 = tmp / "ril_fine.png"
        scritta([(scheda["titolo"], "titolo"), (scheda["sottotitolo"], "corsivo"),
                 (scheda["finale"], "piccolo")], "basso").save(s2)
        scritte.append((s2, totale - d_fin + 0.3, totale))
    unisci(pezzi, durate, scritte, uscita, audio_sotto=audio_sotto, volume_sotto=vol, dissolvenza=diss,
           lufs=-16, audio_pezzi=False)
    return totale, veloce, scelta


# ------------------------------------------------------------------ principale

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cartella", help="cartella con le clip (e la scheda.json facoltativa)")
    ap.add_argument("-o", "--uscita", help="cartella dei risultati (default output/AAAA-MM-GG-ginger-<nome>)")
    ap.add_argument("--versioni", default="asmr,rilassante", help="asmr, rilassante o entrambe (default)")
    args = ap.parse_args()

    cartella = Path(args.cartella).resolve()
    if not cartella.is_dir():
        raise SystemExit(f"Cartella non trovata: {cartella}")
    scheda = dict(PREDEFINITI)
    if (cartella / "scheda.json").exists():
        scheda.update(json.loads((cartella / "scheda.json").read_text(encoding="utf-8")))
    scheda["_cartella"] = cartella
    file_clip = sorted(p for p in cartella.iterdir() if p.suffix.lower() in ESTENSIONI)
    if not file_clip:
        raise SystemExit(f"Nessuna clip video in {cartella}")

    oggi = datetime.date.today().isoformat()
    uscita = Path(args.uscita) if args.uscita else RADICE / "output" / f"{oggi}-ginger-{cartella.name}"
    uscita.mkdir(parents=True, exist_ok=True)
    versioni = [v.strip() for v in args.versioni.split(",") if v.strip()]

    print(f"Clip trovate: {len(file_clip)}")
    clips = []
    for f in file_clip:
        c = {"file": f, **sonda(f)}
        t = scheda["taglia"].get(f.name, [0, c["durata"]])
        c["taglio"] = (float(t[0]), float(t[1]) if t[1] is not None else c["durata"])
        analizza(c)
        n = len(c["mov"])
        c["taglio_idx"] = (min(n - 1, int(c["taglio"][0] * ANALISI_FPS)),
                           max(0, min(n - 1, int(c["taglio"][1] * ANALISI_FPS) - 1)))
        print(f"  {f.name}: {c['w']}x{c['h']}, {c['durata']:.1f}s, audio {'sì' if c['audio'] else 'no'}"
              f"{', HDR' if c['hdr'] else ''}")
        clips.append(c)
    attivi = intervalli_attivi(clips)
    tot_att = sum(b - a for _, a, b in attivi)
    tot = sum(c["durata"] for c in clips)
    print(f"Tempo in cui si colora: {tot_att:.0f}s su {tot:.0f}s (pause e scossoni tolti)")
    if not attivi:
        raise SystemExit("Non trovo parti in cui si colora.")

    rapporto = [f"# Video Ginger — {cartella.name}", "",
                f"Clip usate: {', '.join(c['file'].name for c in clips)}  ",
                f"Tempo di colorazione utile: {tot_att:.0f} s su {tot:.0f} s registrati.", ""]
    with tempfile.TemporaryDirectory(prefix="colora-") as t:
        tmp = Path(t)
        img, da_foto = fotogramma_finale(clips, scheda, tmp)
        if da_foto:
            modo = "intera" if img.width > img.height * 0.65 else "riempi"
            finale = adatta_immagine(img, modo, float(scheda["fuoco_x"]), float(scheda["fuoco_y"]))
        else:
            finale = img.resize((W, H), Image.LANCZOS)  # già trattato e inquadrato

        cop = finale.convert("RGBA")
        if scheda["testi"]:
            cop = Image.alpha_composite(cop, scritta([(scheda["titolo"], "titolo"),
                                                       (scheda["sottotitolo"], "corsivo")], "centro"))
        cop.convert("RGB").save(uscita / "copertina.jpg", quality=92)

        if "asmr" in versioni:
            print("Monto la versione ASMR…")
            d, momenti = versione_asmr(clips, attivi, scheda, finale, tmp, uscita / "ginger-asmr.mp4")
            print(f"  → ginger-asmr.mp4 ({d:.0f}s, {len(momenti)} momenti)")
            rapporto += ["## ginger-asmr.mp4", f"- Durata {d:.0f} s, suono vero delle matite ripulito dal fruscio, "
                         f"{len(momenti)} momenti scelti lungo tutta la colorazione:"]
            rapporto += [f"  - {c['file'].name} da {a:.1f}s a {b:.1f}s" for c, a, b in momenti]
            rapporto.append("")
        if "rilassante" in versioni:
            print("Monto la versione rilassante (time-lapse)…")
            d, vel, aud = versione_rilassante(clips, attivi, scheda, finale, tmp, uscita / "ginger-rilassante.mp4")
            print(f"  → ginger-rilassante.mp4 ({d:.0f}s, {vel:.1f}x più veloce, audio: {aud})")
            nota = {"musica": "musica scelta", "matite": "suono vero delle matite (senza musica: "
                    "puoi aggiungere un audio di tendenza dall'app)", "muto": "senza audio"}.get(aud, aud)
            rapporto += ["## ginger-rilassante.mp4", f"- Durata {d:.0f} s, time-lapse {vel:.1f}x, "
                         f"si apre col disegno finito, audio: {nota}.", ""]
    rapporto += ["## copertina.jpg", "- Il disegno finito con il titolo, da usare come copertina del reel.", ""]
    (uscita / "MONTAGGIO.md").write_text("\n".join(rapporto), encoding="utf-8")
    print(f"Fatto: {uscita}")


if __name__ == "__main__":
    main()
