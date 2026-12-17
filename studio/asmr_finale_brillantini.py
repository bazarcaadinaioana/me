"""Video finali brillantini: scene continue (pause tagliate), luce originale, stabilizzate, volume morbido."""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/tmp/claude-0/s/333693166561')
import asmr_continuo as A

W = '/tmp/claude-0/s/333693166561/scratchpad'
SEG = f'{W}/fb'
OUT = '/home/user/me/output/2026-12-17-asmr-brillantini'
os.makedirs(SEG, exist_ok=True); os.makedirs(f'{OUT}/master', exist_ok=True); os.makedirs(f'{OUT}/social', exist_ok=True)
BEST = json.load(open(f'{W}/best2.json'))
ROT = {'0538': 'transpose=2,', '0539': 'transpose=2,', '0545': 'transpose=2,', '0540': 'transpose=1,'}
XF = 0.3

# clip: secondi da tenere (il massimo che serve tra completo e brevi)
NEED = {'0525': 12, '0526': 9, '0527': 6, '0529': 5, '0530': 7, '0531': 7, '0533': 6, '0534': 5,
        '0535': 7, '0537': 5, '0539': 6, '0540': 5, '0541': 8, '0545': 6}

def seg(c):
    s, w = BEST[c][0], BEST[c][1]
    k = A.make(c, s, s + w, f'{SEG}/{c}', max_keep=NEED[c], rot=ROT.get(c, ''))
    return c, k

def reveal():
    """finale: pagina finita (0548), senza tagli, ultimi 5 s"""
    c, s, d = '0548', 6.0, 5.0
    o = f'{SEG}/0548'
    A.run(f'python3 {A.SCR}/asmr_audio_v2.py {W}/wav2/IMG_{c}.wav {o}_v2.wav {s} {d}')
    A.run(f'python3 {A.SCR}/asmr_audio_v3.py {o}_v2.wav {o}.wav')
    src = f'-ss {s} -t {d} -i {W}/raw2/IMG_{c}.MOV'
    pre = 'fps=30,scale=1080:1920:flags=lanczos,format=yuv420p'
    A.run(f'ffmpeg -v error -y {src} -vf "{pre},vidstabdetect=shakiness=8:accuracy=15:result={o}.trf" -f null -')
    A.run(f'ffmpeg -v error -y {src} -vf "{pre},vidstabtransform=input={o}.trf:smoothing=60:optzoom=1:crop=black,unsharp=3:3:0.2" '
          f'-an -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p {o}.mp4')
    return '0548', d

def assemble(name, items):
    """items: lista di (clip, secondi). Taglia ogni scena ai primi N secondi e unisce con dissolvenze brevi."""
    vids, auds, durs = [], [], []
    for c, n in items:
        y, sr = sf.read(f'{SEG}/{c}.wav')
        n = min(n, len(y) / sr)
        sf.write(f'{SEG}/{name}_{c}.wav', y[:int(n * sr)].astype(np.float32), sr, subtype='FLOAT')
        A.run(f'ffmpeg -v error -y -i {SEG}/{c}.mp4 -t {n} -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p {SEG}/{name}_{c}.mp4')
        vids.append(f'{SEG}/{name}_{c}.mp4'); auds.append(f'{SEG}/{name}_{c}.wav'); durs.append(n)
    k = len(vids)
    ins = ''.join(f'-i {v} ' for v in vids) + ''.join(f'-i {a} ' for a in auds)
    fc, v, a, t = [], '[0:v]', f'[{k}:a]', durs[0]
    for i in range(1, k):
        fc.append(f'{v}[{i}:v]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[v{i}]')
        fc.append(f'{a}[{k + i}:a]acrossfade=d={XF}:c1=qsin:c2=qsin[a{i}]')
        v, a, t = f'[v{i}]', f'[a{i}]', t + durs[i] - XF
    fc.append(f'{v}format=yuv420p[vo]'); fc.append(f'{a}anull[ao]')
    A.run(f'ffmpeg -v error -y {ins} -filter_complex "{";".join(fc)}" -map "[vo]" -c:v libx264 -preset fast -crf 12 {SEG}/{name}_v.mp4 '
          f'-map "[ao]" -c:a pcm_f32le {SEG}/{name}_a.wav')
    A.finish(f'{SEG}/{name}_v.mp4', f'{SEG}/{name}_a.wav', f'{OUT}/master/{name}-MASTER.mp4', f'{OUT}/social/{name}.mp4')
    print(name, round(t, 1), 's', flush=True)

if __name__ == '__main__':
    if '--scene' in sys.argv:
        with ThreadPoolExecutor(3) as ex:
            futs = [ex.submit(seg, c) for c in NEED] + [ex.submit(reveal)]
            K = dict(f.result() for f in futs)
        print('scene pronte', K, flush=True)
    assemble('ASMR-brillantini-completo', [('0525', 8), ('0526', 6), ('0527', 6), ('0529', 5), ('0530', 5), ('0531', 4),
                                          ('0533', 6), ('0534', 5), ('0535', 5), ('0537', 5), ('0539', 5), ('0540', 5),
                                          ('0541', 6), ('0545', 5), ('0548', 5)])
    assemble('ASMR-brillantini-sciarpa', [('0525', 12), ('0526', 9)])
    assemble('ASMR-brillantini-gomitoli', [('0535', 7), ('0539', 6), ('0541', 8)])
    assemble('ASMR-brillantini-orecchie', [('0530', 7), ('0531', 7), ('0545', 6)])
