"""Audio ASMR v3: SOLO il pennarello. Il respiro (soffio continuo, medio-basso) viene tolto del tutto.
- parte da v2 (rumore di fondo ridotto)
- tiene solo le componenti impulsive (i tratti); il soffio liscio nel tempo viene azzerato
- sotto i 2,5 kHz lascia solo il corpo che accompagna i tratti (attenuato)
- tra un tratto e l'altro: silenzio morbido (nessun soffio)
uso: python3 asmr_audio_v3.py in_v2.wav out.wav
"""
import sys
import numpy as np, soundfile as sf
from scipy.signal import stft, istft, butter, sosfiltfilt
from scipy.ndimage import median_filter, uniform_filter1d

x, sr = sf.read(sys.argv[1])
n, hop = 2048, 256
f, t, Z = stft(x, sr, nperseg=n, noverlap=n - hop)
S = np.abs(Z)
H = median_filter(S, size=(1, 41))       # componente liscia nel tempo: respiro / soffio
P = median_filter(S, size=(21, 1))       # componente a impulsi: tratti del pennarello
Mp = (P**2 / (P**2 + 2.0 * H**2 + 1e-20)) ** 1.2

# attività dei tratti (energia alta, 4-14 kHz, componente impulsiva)
hi = (f >= 4000) & (f < 14000)
act = 10 * np.log10((P[hi]**2).sum(0) + 1e-20)
thr = np.percentile(act, 35)
gate = np.clip((act - thr) / 6, 0, 1)                 # 0 = nessun tratto, 1 = tratto
gate = np.maximum(uniform_filter1d(gate, 5), gate)    # attacco rapido
gate = uniform_filter1d(gate, 9)                      # rilascio morbido (~50 ms)

low = np.where(f < 2500, 0.35, 1.0)[:, None]          # corpo sotto 2,5 kHz solo leggero
G = Mp * low * gate[None, :]
_, y = istft(Z * G, sr, nperseg=n, noverlap=n - hop)
y = y[: len(x)]
y = sosfiltfilt(butter(2, 300, 'hp', fs=sr, output='sos'), y)
sf.write(sys.argv[2], y.astype(np.float32), sr, subtype='FLOAT')
print('tratti attivi nel', round((gate > 0.5).mean() * 100), '% del tempo')
