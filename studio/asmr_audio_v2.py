"""Audio ASMR v2, mano leggera: niente "maschere" che rendono il suono artificiale.
1) rimbombi sotto 120 Hz via; 2) riduzione rumore stazionaria moderata (resta un fondo naturale);
3) respiro: solo nei momenti in cui c'è, abbassato SOLO nella sua banda (250-3000 Hz), il graffio sopra i 3 kHz resta;
4) EQ dolce + volume uniforme li fa ffmpeg.
uso: python3 asmr_audio_v2.py in.wav out.wav start dur
"""
import sys
import numpy as np, soundfile as sf, noisereduce as nr
from scipy.signal import butter, sosfiltfilt, stft, istft
from scipy.ndimage import uniform_filter1d

inp, out, start, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
x, sr = sf.read(inp)
pad = 1.0                                          # un secondo in più ai lati per non avere bordi
a, b = max(0, int((start - pad) * sr)), int((start + dur + pad) * sr)
full = x
x = x[a:b]

x = sosfiltfilt(butter(2, 120, 'hp', fs=sr, output='sos'), x)
# profilo del rumore preso dai momenti più silenziosi di tutta la clip
fh = sosfiltfilt(butter(2, 120, 'hp', fs=sr, output='sos'), full)
w = sr // 10
rms = np.array([np.sqrt(np.mean(fh[i*w:(i+1)*w]**2)) for i in range(len(fh)//w)])
quiet = np.concatenate([fh[i*w:(i+1)*w] for i in np.argsort(rms)[:max(8, len(rms)//8)]])
x = nr.reduce_noise(y=x, y_noise=quiet, sr=sr, stationary=True, prop_decrease=0.8, n_fft=2048)

n, hop = 2048, 256
f, t, Z = stft(x, sr, nperseg=n, noverlap=n - hop)
S = np.abs(Z)**2
band = lambda lo, hi: 10*np.log10(S[(f >= lo) & (f < hi)].sum(0) + 1e-14)
mid, high = band(250, 2500), band(4000, 12000)
flux = np.r_[0, np.maximum(0, np.diff(np.log(np.sqrt(S) + 1e-9), axis=1)).mean(0)]
breath = ((high - mid) < -3) & (uniform_filter1d(flux, 9) < np.percentile(flux, 50))
breath = uniform_filter1d(breath.astype(float), 15) > 0.6            # solo soffi che durano (>~0.1 s)
g = uniform_filter1d(np.where(breath, 0.15, 1.0), 25)               # -16 dB con dissolvenze ~0.13 s
bandmask = ((f >= 250) & (f < 3000)).astype(float)[:, None]
G = 1 - bandmask * (1 - g[None, :])
_, y = istft(Z * G, sr, nperseg=n, noverlap=n - hop)
s0 = int((start - a / sr) * sr)
y = y[s0: s0 + int(dur * sr)]
sf.write(out, y.astype(np.float32), sr, subtype='FLOAT')
print('respiro trattato nel', round(breath.mean() * 100, 1), '% del tempo')
