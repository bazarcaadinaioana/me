"""Montaggio ASMR: segmenti -> clip graded + audio pulito -> dissolvenze -> master."""
import json, subprocess, sys, os
import numpy as np, soundfile as sf

W = '/tmp/claude-0/s/333693166561/scratchpad'
VF = json.load(open(f'{W}/vf.json'))
FONT = '/home/user/me/studio/font/Montserrat-Regular.ttf'
XF = 0.45  # dissolvenza tra le inquadrature
os.makedirs(f'{W}/seg', exist_ok=True)

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:]); sys.exit(1)

def level(y, sr):
    w = sr // 20
    n = len(y) // w
    rms = np.sqrt([np.mean(y[i*w:(i+1)*w]**2) for i in range(n)])
    return np.percentile(rms, 90) + 1e-9

def dethump(y, sr):
    # abbassa i colpi sul tavolo: picchi improvvisi sotto i 400 Hz
    from scipy.signal import butter, sosfiltfilt
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    lo = sosfiltfilt(butter(4, 400, 'lp', fs=sr, output='sos'), y)
    w = sr // 100
    n = len(y) // w
    e = 20*np.log10(np.sqrt([np.mean(lo[i*w:(i+1)*w]**2) for i in range(n)]) + 1e-12)
    hit = e > np.median(e) + 22
    g = np.where(maximum_filter1d(hit.astype(float), 9) > 0, 0.08, 1.0)
    g = uniform_filter1d(g, 3)
    g = np.interp(np.arange(len(y)), np.arange(n)*w + w/2, g)
    return y * g

def make_segment(clip, start, dur, name, freeze=0.0):
    vf = VF[clip] + ",colorbalance=bs=-0.04:bm=-0.03:rm=0.01,scale=1080:1920,fps=30"
    if freeze:
        vf += f",tpad=stop_mode=clone:stop_duration={freeze}"
    run(f'ffmpeg -v error -y -ss {start} -t {dur} -i {W}/raw/IMG_{clip}.MOV -vf "{vf},format=yuv420p" '
        f'-an -c:v libx264 -preset medium -crf 16 {W}/seg/{name}.mp4')
    y, sr = sf.read(f'{W}/clean/IMG_{clip}.wav')
    y = y[int(start*sr): int((start+dur)*sr)]
    y = dethump(y, sr)
    y = y * (10**(-24/20) / level(y, sr))          # stessa "presenza" del pennarello in ogni scena
    y = np.tanh(y * 1.4) / 1.4                     # limitatore morbido sui picchi
    if freeze:
        k = int(0.4*sr); y[-k:] *= np.linspace(1, 0, k)
        y = np.r_[y, np.zeros(int(freeze*sr))]
    sf.write(f'{W}/seg/{name}.wav', y.astype(np.float32), sr, subtype='FLOAT')
    return dur + freeze

def build(out, segments, title=None):
    names, durs = [], []
    for i, s in enumerate(segments):
        clip, start, dur = s[:3]
        freeze = s[3] if len(s) > 3 else 0
        nm = f'{os.path.basename(out)[:-4]}_{i:02d}'
        durs.append(make_segment(clip, start, dur, nm, freeze)); names.append(nm)
    inputs = ''.join(f'-i {W}/seg/{n}.mp4 ' for n in names) + ''.join(f'-i {W}/seg/{n}.wav ' for n in names)
    k = len(names)
    fc, v, a, t = [], '[0:v]', f'[{k}:a]', durs[0]
    for i in range(1, k):
        off = t - XF
        fc.append(f'{v}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[v{i}]')
        fc.append(f'{a}[{k+i}:a]acrossfade=d={XF}:c1=qsin:c2=qsin[a{i}]')
        v, a, t = f'[v{i}]', f'[a{i}]', t + durs[i] - XF
    total = t
    post = f'fade=t=in:st=0:d=0.6,fade=t=out:st={total-1.2:.3f}:d=1.2'
    if title:
        post += (f",drawtext=fontfile={FONT}:text='{title}':fontcolor=white:fontsize=46:"
                 f"x=(w-tw)/2:y=h*0.80:shadowcolor=black@0.45:shadowx=0:shadowy=2:"
                 f"alpha='if(lt(t,0.4),0,if(lt(t,0.9),(t-0.4)/0.5,if(lt(t,2.6),1,if(lt(t,3.2),(3.2-t)/0.6,0))))'")
    fc.append(f'{v}{post}[vo]')
    fc.append(f'{a}afade=t=in:st=0:d=0.5,afade=t=out:st={total-1.2:.3f}:d=1.2,'
              f'acompressor=threshold=-26dB:ratio=2.5:attack=5:release=120:makeup=2,'
              f'loudnorm=I=-17:TP=-1.5:LRA=9,aformat=sample_rates=48000:channel_layouts=stereo[ao]')
    run(f'ffmpeg -v error -y {inputs} -filter_complex "{";".join(fc)}" -map "[vo]" -map "[ao]" '
        f'-c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p -movflags +faststart '
        f'-c:a aac -b:a 256k -r 30 {out}')
    print(out, round(total, 1), 's')

if __name__ == '__main__':
    O = '/home/user/me/output/2026-12-17-asmr-ginger'
    os.makedirs(O, exist_ok=True)
    which = sys.argv[1:] or ['main', 'lampada', 'cacao', 'panda']
    if 'main' in which:
        build(f'{O}/ASMR-ginger-completo.mp4', [
            ('0380', 48.6, 3.2),          # gancio: arancione in primo piano
            ('0362', 16.0, 6), ('0363', 17.0, 5.5), ('0364', 1.75, 5),   # lampada
            ('0367', 63.0, 6),            # barattoli
            ('0368', 41.25, 6),           # marshmallow
            ('0369', 9.25, 5), ('0370', 11.25, 6), ('0371', 26.25, 5), ('0375', 21.25, 6),  # cacao
            ('0377', 2.5, 5),             # cuore rosa
            ('0378', 48.75, 6),           # giallo
            ('0379', 51.0, 7), ('0380', 42.0, 6.3),   # il panda
            ('0379', 89.5, 2.4, 2.2),     # la pagina finita (fermo immagine)
        ], title='alza il volume')
    if 'lampada' in which:
        build(f'{O}/ASMR-ginger-lampada.mp4', [
            ('0362', 16.0, 6), ('0363', 17.0, 5.5), ('0364', 1.75, 5)])
    if 'cacao' in which:
        build(f'{O}/ASMR-ginger-cacao.mp4', [
            ('0369', 9.25, 5), ('0370', 11.25, 6), ('0371', 26.25, 5), ('0372', 0.25, 4), ('0375', 21.25, 6)])
    if 'panda' in which:
        build(f'{O}/ASMR-ginger-panda.mp4', [
            ('0378', 48.75, 6), ('0379', 51.0, 7), ('0380', 42.5, 7), ('0379', 89.5, 2.4, 2.2)])
