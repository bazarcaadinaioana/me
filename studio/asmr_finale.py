"""Video ASMR finali: luce originale, stabilizzazione a treppiede, solo suono del pennarello,
tagli sulle pause (pennarello alzato), dissolvenze brevissime. Master + versione social."""
import subprocess, sys, os
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor

W = '/tmp/claude-0/s/333693166561/scratchpad'
SCR = '/tmp/claude-0/s/333693166561'
OUT = '/home/user/me/output/2026-12-17-asmr-ginger'
SEG = f'{W}/fin'
os.makedirs(SEG, exist_ok=True); os.makedirs(f'{OUT}/master', exist_ok=True); os.makedirs(f'{OUT}/social', exist_ok=True)
ROT = {'0361', '0362', '0363', '0368'}
XF = 0.25

def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)

def pen_lift(clip, t, search=0.7):
    """istante vicino a t in cui il pennarello è alzato (meno energia 4-12 kHz)"""
    from scipy.signal import butter, sosfiltfilt
    y, sr = sf.read(f'{W}/wav/IMG_{clip}.wav')
    a, b = max(0, int((t - search - 0.2) * sr)), int((t + search + 0.2) * sr)
    h = sosfiltfilt(butter(4, [4000, 12000], 'bp', fs=sr, output='sos'), y[a:b])
    w = int(0.08 * sr)
    best, bt = 1e9, t
    for k in np.arange(t - search, t + search, 0.02):
        s = int((k - a / sr) * sr)
        e = np.mean(h[s:s + w] ** 2) if 0 <= s < len(h) - w else 1e9
        if e < best: best, bt = e, k
    return round(bt + 0.04, 3)

def segment(key, clip, start, end):
    s, e = pen_lift(clip, start), pen_lift(clip, end)
    d = round(e - s, 3)
    rot = 'transpose=1,' if clip in ROT else ''
    src = f'-ss {s} -t {d} -i {W}/raw/IMG_{clip}.MOV'
    trf = f'{SEG}/{key}.trf'
    run(f'ffmpeg -v error -y {src} -vf "{rot}fps=30,format=yuv420p,vidstabdetect=shakiness=8:accuracy=15:stepsize=4:mincontrast=0.2:result={trf}" -f null -')
    run(f'ffmpeg -v error -y {src} -vf "{rot}fps=30,format=yuv420p,vidstabtransform=input={trf}:tripod=1:optzoom=1:interpol=bicubic:crop=black,'
        f'unsharp=3:3:0.25,scale=1080:1920:flags=lanczos,setsar=1" -an -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p {SEG}/{key}.mp4')
    run(f'python3 {SCR}/asmr_audio_v2.py {W}/wav/IMG_{clip}.wav {SEG}/{key}_v2.wav {s} {d}')
    run(f'python3 {SCR}/asmr_audio_v3.py {SEG}/{key}_v2.wav {SEG}/{key}.wav')
    return key, d

def assemble(name, keys, durs):
    k = len(keys)
    ins = ''.join(f'-i {SEG}/{x}.mp4 ' for x in keys) + ''.join(f'-i {SEG}/{x}.wav ' for x in keys)
    fc, v, a, t = [], '[0:v]', f'[{k}:a]', durs[0]
    for i in range(1, k):
        fc.append(f'{v}[{i}:v]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[v{i}]')
        fc.append(f'{a}[{k+i}:a]acrossfade=d={XF}:c1=qsin:c2=qsin[a{i}]')
        v, a, t = f'[v{i}]', f'[a{i}]', t + durs[i] - XF
    fc.append(f'{v}fade=t=in:d=0.5,fade=t=out:st={t - 0.8:.3f}:d=0.8,format=yuv420p[vo]')
    fc.append(f'{a}highshelf=f=5000:g=1.5,acompressor=threshold=-30dB:ratio=2:attack=5:release=120,'
              f'afade=t=in:d=0.3,afade=t=out:st={t - 0.8:.3f}:d=0.8,loudnorm=I=-16:TP=-1.5:LRA=9,'
              f'aresample=48000,aformat=channel_layouts=stereo[ao]')
    master = f'{OUT}/master/{name}-MASTER.mp4'
    run(f'ffmpeg -v error -y {ins} -filter_complex "{";".join(fc)}" -map "[vo]" -map "[ao]" -c:v libx264 -preset slow '
        f'-crf 14 -profile:v high -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 320k -ar 48000 {master}')
    run(f'ffmpeg -v error -y -i {master} -c:v libx264 -preset slow -b:v 8M -maxrate 10M -bufsize 16M -profile:v high '
        f'-pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 256k -ar 48000 {OUT}/social/{name}.mp4')
    print(name, round(t, 1), 's', flush=True)

PARTS = {  # chiave: (clip, inizio, fine) — in ordine di colorazione
    'lamp1': ('0362', 16.0, 22.0), 'lamp2': ('0363', 17.0, 22.5), 'lamp3': ('0364', 1.75, 6.75),
    'jars': ('0367', 63.0, 69.0), 'marsh': ('0368', 41.25, 47.25),
    'coc1': ('0369', 4.0, 12.0), 'coc2': ('0370', 11.0, 17.0), 'coc3': ('0371', 26.25, 31.25),
    'coc4': ('0375', 21.25, 27.25), 'heart': ('0377', 2.5, 7.5), 'yell': ('0378', 48.75, 54.75),
    'pan1': ('0379', 48.6, 58.6), 'pan2': ('0380', 36.7, 46.7),
}
VIDEOS = {
    'ASMR-ginger-completo': list(PARTS),
    'ASMR-ginger-lampada': ['lamp1', 'lamp2', 'lamp3'],
    'ASMR-ginger-cacao': ['coc1', 'coc2', 'coc3'],
    'ASMR-ginger-panda': ['pan1', 'pan2'],
}
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex:
        D = dict(ex.map(lambda kv: segment(kv[0], *kv[1]), PARTS.items()))
    print('segmenti pronti', D, flush=True)
    for name, keys in VIDEOS.items():
        assemble(name, keys, [D[x] for x in keys])
