"""Scena ASMR "continua": stabilizza un tratto di clip e taglia via i momenti in cui il pennarello è alzato
(la mano si sposta), così si passa direttamente da un tratto al successivo.
make(clip, start, end, out, max_keep=None, rot='') -> durata tenuta
Produce out.mp4 (video, senza audio) e out.wav (audio pulito: solo pennarello, già tagliato)."""
import subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import stft, istft, butter, sosfiltfilt
from scipy.ndimage import median_filter, uniform_filter1d

W = '/tmp/claude-0/s/333693166561/scratchpad'
SCR = '/tmp/claude-0/s/333693166561'
MIN_GAP = 0.30     # pause più lunghe di così vengono tagliate
PAD = 0.06         # margine attorno a ogni tratto
MIN_RUN = 0.35     # tratti più corti vengono scartati (colpetti isolati)

def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)

def stroke_activity(y, sr):
    n, hop = 2048, 256
    f, t, Z = stft(y, sr, nperseg=n, noverlap=n - hop)
    S = np.abs(Z)
    P = median_filter(S, size=(21, 1))
    hi = (f >= 4000) & (f < 14000)
    act = 10 * np.log10((P[hi]**2).sum(0) + 1e-20)
    thr = np.percentile(act, 35)
    on = uniform_filter1d((act > thr + 3).astype(float), 5) > 0.5
    return t, on

def runs_from(t, on, start_off=0.0):
    runs, i, n = [], 0, len(on)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            runs.append([t[i], t[min(j, n - 1)]]); i = j
        else:
            i += 1
    merged = []
    for a, b in runs:                         # unisci tratti separati da pause brevi
        if merged and a - merged[-1][1] < MIN_GAP: merged[-1][1] = b
        else: merged.append([a, b])
    return [[max(0, a - PAD), b + PAD] for a, b in merged if b - a >= MIN_RUN]

def make(clip, start, end, out, max_keep=None, rot='', raw_dir='raw2', wav_dir='wav2'):
    dur = end - start
    # 1) audio pulito della finestra (v2: rumore, v3: solo pennarello)
    run(f'python3 {SCR}/asmr_audio_v2.py {W}/{wav_dir}/IMG_{clip}.wav {out}_v2.wav {start} {dur}')
    run(f'python3 {SCR}/asmr_audio_v3.py {out}_v2.wav {out}_v3.wav')
    y2, sr = sf.read(f'{out}_v2.wav')
    y3, _ = sf.read(f'{out}_v3.wav')
    t, on = stroke_activity(y2, sr)
    keep = runs_from(t, on)
    if max_keep:
        acc, k2 = 0, []
        for a, b in keep:
            if acc + (b - a) > max_keep:
                k2.append([a, a + (max_keep - acc)]); break
            k2.append([a, b]); acc += b - a
        keep = k2
    # 2) audio: unisci i tratti con micro-dissolvenze (20 ms) per non avere "click"
    xf = int(0.02 * sr)
    parts = []
    for a, b in keep:
        p = y3[int(a * sr): int(b * sr)].copy()
        r = np.linspace(0, 1, xf)
        p[:xf] *= r; p[-xf:] *= r[::-1]
        parts.append(p)
    sf.write(f'{out}.wav', np.concatenate(parts).astype(np.float32), sr, subtype='FLOAT')
    # 3) video: stabilizzazione sull'intera finestra, poi si tengono solo i tratti
    src = f'-ss {start} -t {dur} -i {W}/{raw_dir}/IMG_{clip}.MOV'
    pre = f'{rot}fps=30,scale=1080:1920:flags=lanczos,format=yuv420p'
    run(f'ffmpeg -v error -y {src} -vf "{pre},vidstabdetect=shakiness=8:accuracy=15:stepsize=4:mincontrast=0.2:result={out}.trf" -f null -')
    tripod = 'tripod=1' if dur <= 30 else 'smoothing=120'
    sel = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in keep)
    run(f'ffmpeg -v error -y {src} -vf "{pre},vidstabtransform=input={out}.trf:{tripod}:optzoom=1:interpol=bicubic:crop=black,'
        f'unsharp=3:3:0.2,select=\'{sel}\',setpts=N/30/TB" -an -r 30 -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p {out}.mp4')
    kept = sum(b - a for a, b in keep)
    print(f'{clip} {start}-{end}: tenuti {kept:.1f}s su {dur:.1f}s, {len(keep)} tratti', flush=True)
    return kept

def finish(video, audio, out, social=None, fade_in=0.4, fade_out=0.8):
    d = float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of csv=p=0 {video}', shell=True))
    a = (f'highpass=f=150,lowpass=f=15000,acompressor=threshold=-32dB:ratio=2:attack=8:release=200,'
         f'alimiter=limit=0.5:attack=3:release=80,afade=t=in:d={fade_in},afade=t=out:st={d - fade_out:.3f}:d={fade_out},'
         f'loudnorm=I=-21:TP=-4:LRA=7,aresample=48000,aformat=channel_layouts=stereo')
    run(f'ffmpeg -v error -y -i {video} -i {audio} -filter_complex "[0:v]fade=t=in:d={fade_in},fade=t=out:st={d - fade_out:.3f}:d={fade_out}[v];[1:a]{a}[a]" '
        f'-map "[v]" -map "[a]" -shortest -c:v libx264 -preset slow -crf 14 -profile:v high -pix_fmt yuv420p -movflags +faststart '
        f'-c:a aac -b:a 320k -ar 48000 {out}')
    if social:
        run(f'ffmpeg -v error -y -i {out} -c:v libx264 -preset slow -b:v 8M -maxrate 10M -bufsize 16M -profile:v high -pix_fmt yuv420p '
            f'-movflags +faststart -c:a aac -b:a 256k -ar 48000 {social}')
