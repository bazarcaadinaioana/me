"""Audio del cartone: voci dei personaggi (Piper, gratis e in locale), musica originale generata
al momento e piccoli effetti sonori. Tutto a 44,1 kHz mono, in array numpy float32.
"""
import hashlib
import io
import math
import subprocess
import urllib.request
import wave
from pathlib import Path

import numpy as np

SR = 44100
QUI = Path(__file__).resolve().parent.parent
MODELLI = QUI / ".modelli"
CACHE = QUI / ".cache" / "voci"

VOCI_PIPER = {
    "paola": "it/it_IT/paola/medium/it_IT-paola-medium",
    "riccardo": "it/it_IT/riccardo/x_low/it_IT-riccardo-x_low",
}
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"


# ------------------------------------------------------------------ utilità

def leggi_wav(dati):
    with wave.open(io.BytesIO(dati)) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return x, sr


def scrivi_wav(percorso, x, sr=SR):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    with wave.open(str(percorso), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def ffmpeg_filtro(dati_wav, filtro):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-af", filtro, "-ar", str(SR), "-ac", "1",
                        "-f", "wav", "pipe:1"], input=dati_wav, capture_output=True, check=True)
    return leggi_wav(r.stdout)[0]


# ------------------------------------------------------------------ voci

_voci_caricate = {}


def _modello(nome):
    rel = VOCI_PIPER[nome]
    onnx = MODELLI / (Path(rel).name + ".onnx")
    if not onnx.exists():
        MODELLI.mkdir(parents=True, exist_ok=True)
        print(f"  scarico la voce '{nome}' (una volta sola)...")
        for ext in (".onnx", ".onnx.json"):
            urllib.request.urlretrieve(HF + rel + ext, MODELLI / (Path(rel).name + ext))
    if nome not in _voci_caricate:
        import warnings
        warnings.filterwarnings("ignore", category=DeprecationWarning)
        from piper import PiperVoice
        _voci_caricate[nome] = PiperVoice.load(str(onnx))
    return _voci_caricate[nome]


def parla(testo, voce="paola", tono=0.0, velocita=1.0):
    """Sintetizza una battuta. tono in semitoni (+ più acuta, - più grave); velocita 1 = normale."""
    voce = voce if voce in VOCI_PIPER else "paola"
    chiave = hashlib.sha1(f"{testo}|{voce}|{tono}|{velocita}|v2".encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{chiave}.wav"
    if f.exists():
        return leggi_wav(f.read_bytes())[0]
    from piper import SynthesisConfig
    v = _modello(voce)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(testo, w, syn_config=SynthesisConfig(length_scale=1.0 / velocita, noise_scale=0.75,
                                                                noise_w_scale=0.9))
    fattore = 2 ** (tono / 12)
    filtri = []
    if abs(tono) > 0.01:
        sr0 = v.config.sample_rate
        filtri += [f"asetrate={int(sr0 * fattore)}", f"aresample={SR}", f"atempo={1 / fattore:.4f}"]
    filtri += ["highpass=f=70", "acompressor=threshold=0.2:ratio=3:attack=5:release=80",
               "silenceremove=start_periods=1:start_threshold=-45dB",
               "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"]
    x = ffmpeg_filtro(buf.getvalue(), ",".join(filtri))
    x = x / (np.abs(x).max() + 1e-6) * 0.9
    scrivi_mono(f, x)
    return x


def scrivi_mono(percorso, x):
    with wave.open(str(percorso), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def inviluppo_bocca(x, fps):
    """Apertura della bocca (0..1) per ogni fotogramma, dal volume della voce."""
    passo = SR / fps
    n = int(math.ceil(len(x) / passo))
    env = np.zeros(n, dtype=np.float32)
    for i in range(n):
        seg = x[int(i * passo):int((i + 1) * passo)]
        env[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
    if env.max() > 0:
        env = env / np.percentile(env[env > 0.01] if (env > 0.01).any() else env, 90)
    env = np.clip((env - 0.12) * 1.3, 0, 1)
    # niente bocca "ferma a metà": piccolo tremolio naturale e chiusure tra le sillabe
    out = env.copy()
    for i in range(1, n - 1):
        out[i] = 0.6 * env[i] + 0.2 * env[i - 1] + 0.2 * env[i + 1]
    return out


# ------------------------------------------------------------------ musica originale

def nota(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d):
    return np.arange(int(d * SR)) / SR


def marimba(f, d=0.6):
    t = _t(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 28)
    x[:150] *= np.linspace(0, 1, 150)
    return x * 0.5


def carillon(f, d=1.2):
    t = _t(d)
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
         + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16))
    x[:80] *= np.linspace(0, 1, 80)
    return x * 0.4


def basso(f, d=0.45):
    t = _t(d)
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4)
    x[:200] *= np.linspace(0, 1, 200)
    x[-400:] *= np.linspace(1, 0, 400)
    return x * 0.45


def pad(freqs, d):
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t) for f in freqs)
    a = min(len(t) // 3, int(0.4 * SR))
    env = np.ones_like(t)
    env[:a] = np.linspace(0, 1, a)
    env[-a:] = np.linspace(1, 0, a)
    return x * env * 0.05


def shaker(d=0.08, rnd=None):
    rnd = rnd or np.random.default_rng(0)
    t = _t(d)
    n = rnd.standard_normal(len(t))
    n = np.diff(n, prepend=0)
    return n * np.exp(-t * 60) * 0.06


def cassa(d=0.25):
    t = _t(d)
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.35


def campanelli(d=0.15, rnd=None):
    rnd = rnd or np.random.default_rng(1)
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * t + rnd.uniform(0, 6)) for f in (2900, 3700, 4600, 5300))
    return x * np.exp(-t * 30) * 0.03


STILI = {
    #           bpm, battute per accordo, progressione (gradi), strumento melodia, batteria, tempo
    "allegra": (112, [0, 7, 9, 5], marimba, True, 4),
    "avventura": (124, [9, 5, 0, 7], marimba, True, 4),
    "dolce": (84, [0, 9, 5, 7], carillon, False, 4),
    "nanna": (66, [0, 5, 0, 7], carillon, False, 3),
    "natale": (104, [0, 5, 7, 0], carillon, "campanelli", 4),
}


def musica(durata, stile="allegra", seme=7):
    bpm, prog, strum, batt, tempo = STILI.get(stile, STILI["allegra"])
    rnd = np.random.default_rng(seme)
    beat = 60 / bpm
    battuta = beat * tempo
    tonica = 60  # do
    maggiore = [0, 2, 4, 5, 7, 9, 11]
    penta = [0, 2, 4, 7, 9]

    def accordo(g):
        minore = g in (9, 2, 4)
        return [g, g + (3 if minore else 4), g + 7]

    # frase A e B (4 battute ciascuna), ripetute: ABAB...
    def frase(seme_f):
        r = np.random.default_rng(seme_f)
        note = []
        pos = 7
        for b, g in enumerate(prog):
            acc = accordo(g)
            for e in range(tempo * 2):  # crome
                if r.random() < (0.35 if e % 2 else 0.12):
                    continue
                if e % 4 == 0:
                    cand = [c % 12 for c in acc]
                else:
                    cand = penta
                scala = [o * 12 + c for o in (0, 1) for c in cand]
                pos = min(scala, key=lambda s: abs(s - (pos + r.integers(-3, 4))))
                dur = 0.5 if r.random() < 0.7 else 1.0
                note.append((b * tempo + e * 0.5, tonica + 12 + pos, dur))
        return note

    A, B = frase(seme), frase(seme + 1)
    n_frasi = int(math.ceil(durata / (battuta * 4))) + 1
    out = np.zeros(int((durata + 3) * SR), dtype=np.float32)

    def metti(x, t):
        i = int(t * SR)
        if i >= len(out):
            return
        j = min(len(out), i + len(x))
        out[i:j] += x[:j - i]

    for k in range(n_frasi):
        t0 = k * battuta * 4
        mel = A if k % 2 == 0 else B
        for (b, m, d) in mel:
            metti(strum(nota(m), max(0.4, d * beat * 1.5)), t0 + b * beat)
        for i, g in enumerate(prog):
            tb = t0 + i * battuta
            acc = accordo(g)
            metti(pad([nota(tonica - 12 + c) for c in acc], battuta), tb)
            for bt in range(tempo):
                if tempo == 3 and bt:
                    for c in acc[1:]:
                        metti(carillon(nota(tonica + c), 0.6) * 0.35, tb + bt * beat)
                    continue
                metti(basso(nota(tonica - 24 + g + (7 if bt % 2 else 0))), tb + bt * beat)
            if batt:
                for bt in range(tempo):
                    if batt is True and bt % 2 == 0:
                        metti(cassa(), tb + bt * beat)
                    for h in (0, 0.5):
                        metti(campanelli(rnd=rnd) if batt == "campanelli" else shaker(rnd=rnd), tb + (bt + h) * beat)
    out = out[:int(durata * SR)]
    out = out / (np.abs(out).max() + 1e-6) * 0.8
    f = min(len(out), int(2.5 * SR))
    out[-f:] *= np.linspace(1, 0, f)
    return out


# ------------------------------------------------------------------ effetti sonori

def effetto(nome):
    if nome == "pop":
        t = _t(0.12)
        f = 400 + 1400 * t / 0.12
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25) * 0.5
    if nome == "boing":
        t = _t(0.5)
        f = 180 + 120 * np.exp(-t * 4) * (1 + 0.5 * np.sin(2 * np.pi * 14 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.5
    if nome == "magia":
        x = np.zeros(int(1.0 * SR))
        for i, m in enumerate([84, 88, 91, 96, 100]):
            s = carillon(nota(m), 0.7)
            j = int(i * 0.07 * SR)
            x[j:j + len(s)] += s[:len(x) - j]
        return x * 0.6
    if nome == "whoosh":
        t = _t(0.5)
        n = np.random.default_rng(3).standard_normal(len(t))
        k = np.exp(-((t - 0.25) / 0.12) ** 2)
        y = np.convolve(n, np.ones(20) / 20, mode="same")
        return y * k * 0.5
    if nome == "passi":
        t = _t(0.08)
        return np.sin(2 * np.pi * 110 * t) * np.exp(-t * 60) * 0.25
    return np.zeros(10)
