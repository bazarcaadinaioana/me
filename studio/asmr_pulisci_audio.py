"""Pulizia audio ASMR: toglie ronzio/fruscio e respiro, tiene il suono del pennarello.
uso: python3 clean_audio.py in.wav out.wav
"""
import sys
import numpy as np
import soundfile as sf
import noisereduce as nr
from scipy.signal import butter, sosfiltfilt, stft, istft
from scipy.ndimage import median_filter, uniform_filter1d

inp, out = sys.argv[1], sys.argv[2]
x, sr = sf.read(inp)
if x.ndim > 1:
    x = x.mean(1)

# 1) taglia rimbombo e frequenze basse del respiro / tavolo
x = sosfiltfilt(butter(4, 250, 'hp', fs=sr, output='sos'), x)
x = sosfiltfilt(butter(4, 15000, 'lp', fs=sr, output='sos'), x)

# 2) rumore stazionario (ronzio 1.1-1.4 kHz, fruscio del microfono)
x = nr.reduce_noise(y=x, sr=sr, stationary=True, prop_decrease=0.95, n_fft=2048)

# 3) separazione "colpetti" (pennarello) da "soffio lento" (respiro)
n, hop = 2048, 512
f, t, Z = stft(x, sr, nperseg=n, noverlap=n - hop)
S = np.abs(Z)
H = median_filter(S, size=(1, 31))   # liscio nel tempo  -> respiro, ronzi
P = median_filter(S, size=(17, 1))   # verticale        -> tratti del pennarello
Mp = P**2 / (P**2 + H**2 + 1e-20)

# riconoscimento frame di respiro: energia medio-bassa (0.3-4.5k) > alta (5-12k), senza transienti
def band(a, b):
    return 10 * np.log10((S[(f >= a) & (f < b)] ** 2).sum(0) + 1e-20)
mid, high = band(300, 4500), band(5000, 12000)
flux = np.r_[0, np.maximum(0, np.diff(np.log(S + 1e-9), axis=1)).mean(0)]
dark = (high - mid) < -1.5
smooth = uniform_filter1d(flux, 5) < np.percentile(flux, 55)
breath = uniform_filter1d((dark & smooth).astype(float), 9) > 0.5
breath_gain = np.where(breath, 0.12, 1.0)          # -18 dB sul respiro
breath_gain = uniform_filter1d(breath_gain, 7)      # dissolvenze morbide

# maschera finale: tieni i tratti, lascia un filo di "aria" naturale sopra i 4 kHz
floor = np.where(f[:, None] > 4000, 0.18, 0.06)
G = np.clip(Mp + floor, 0, 1) * breath_gain[None, :]
_, y = istft(Z * G, sr, nperseg=n, noverlap=n - hop)
y = y[: len(x)]

# 4) presenza ASMR: un po' di brillantezza 4-9 kHz
pres = sosfiltfilt(butter(2, [4000, 9000], 'bp', fs=sr, output='sos'), y)
y = y + 0.5 * pres

sf.write(out, y.astype(np.float32), sr, subtype='FLOAT')
print(out, 'respiro attenuato in', round(breath.mean() * 100, 1), '% dei frame')
