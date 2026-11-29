"""Inserisce approfondimenti nei sorgenti di una lingua. Uso: python3 build/inserisci.py it|en"""
import sys, os, glob, re
L = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(f"{ROOT}/sorgenti/{L}/*.md")); txt = {f: open(f).read() for f in files}
blocks = []
for name in (sys.argv[2:] or ["aggiunte", "crescita"]):
    raw = open(f"{ROOT}/sorgenti/{name}-{L}.md").read()
    for chunk in raw.split("@@")[1:]:
        head, body = chunk.split("\n", 1); kind, target = head.split(": ", 1)
        blocks.append((kind.strip(), target.strip(), body.strip() + "\n"))
def find(pattern):
    for f in files:
        m = re.search(pattern, txt[f], re.M)
        if m: return f, m
    raise SystemExit("non trovato: " + pattern)
for kind, target, body in blocks:
    if kind == "APPENDICE_PRIMA_DI":
        f, m = find(r"^# " + re.escape(target) + r" \{")
        txt[f] = txt[f][:m.start()] + body + "\n" + txt[f][m.start():]; continue
    f, m = find(r"^# " + re.escape(target) + r" \{\.chapter\}")
    r = txt[f].index("::: {.recap}", m.end())
    if kind == "SEZIONE":
        txt[f] = txt[f][:r] + body + "\n" + txt[f][r:]
    else:  # CAPITOLO_NUOVO_DOPO: dopo la chiusura del riepilogo
        end = txt[f].index("\n:::\n", r) + 5
        txt[f] = txt[f][:end] + "\n" + body + txt[f][end:]
for f in files: open(f, "w").write(txt[f])
print(L, len(blocks), "blocchi inseriti")
