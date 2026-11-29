"""Materiali per Amazon KDP.
Uso: python3 build/kdp.py svg      -> diagrammi PNG per l'EPUB (prima di build.py)
     python3 build/kdp.py copertine -> copertine ebook JPG + copertina cartaceo completa (dopo build.py)
"""
import os, sys, math, asyncio, base64, importlib.util
from PIL import Image
from pypdf import PdfReader
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KDP = os.path.join(ROOT, "consegna", "kdp"); os.makedirs(KDP, exist_ok=True)
spec = importlib.util.spec_from_file_location("grafiche_mod", os.path.join(ROOT, "build", "grafiche.py"))
G = importlib.util.module_from_spec(spec)
src = open(os.path.join(ROOT, "build", "grafiche.py")).read().split("async def main")[0]
exec(compile(src, "grafiche.py", "exec"), G.__dict__)

DPI = 300
TRIM_W, TRIM_H, BLEED = 6.0, 9.0, 0.125
PAPER = 0.002252  # pollici per pagina, carta bianca, interno B/N (valore pubblicato da KDP)

BOOKS = {
 "it": dict(out="Intelligenza-Artificiale-per-Guadagnare-Online-IT", spine="INTELLIGENZA ARTIFICIALE PER GUADAGNARE ONLINE",
   hook="Vuoi creare un'entrata extra o un business online con l'intelligenza artificiale, partendo da zero?",
   body="Questo libro ti accompagna passo dopo passo con un metodo completo e concreto: dagli strumenti di base alle tecniche professionali, dalla scelta dell'idea alla prima vendita, con esempi, numeri trasparenti ed esercizi pratici.",
   items=["12 metodi per guadagnare con l'AI, con strategie di crescita", "5 tutorial completi dall'idea al lancio", "Tecniche di prompt avanzate e 55 prompt pronti", "Documenti, dati e assistenti autonomi", "Piano operativo di 30 giorni e sistema settimanale", "Modelli pronti: preventivi, report, piani editoriali"],
   foot="Per principianti, dipendenti, freelance, creator e piccoli imprenditori.", cat="BUSINESS · INTELLIGENZA ARTIFICIALE"),
 "en": dict(out="Make-Money-Online-with-AI-EN", spine="MAKE MONEY ONLINE WITH AI",
   hook="Want to build side income or an online business with artificial intelligence, starting from scratch?",
   body="This book guides you step by step with a complete, concrete method: from the basic tools to professional techniques, from choosing your idea to your first sale, with examples, transparent numbers and practical exercises.",
   items=["12 ways to make money with AI, with growth strategies", "5 complete tutorials from idea to launch", "Advanced prompting and 55 ready-to-use prompts", "Documents, data and autonomous assistants", "A 30-day action plan and a weekly work system", "Ready-made templates: quotes, reports, content plans"],
   foot="For beginners, employees, freelancers, creators and small business owners.", cat="BUSINESS · ARTIFICIAL INTELLIGENCE"),
}

async def shot(br, html, W, H, path):
    pg = await br.new_page(viewport={"width": W, "height": H})
    await pg.set_content(html); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
    await pg.screenshot(path=path); await pg.close()

async def svg_to_png():
    d = os.path.join(ROOT, "immagini"); out = os.path.join(d, "png"); os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        for f in sorted(os.listdir(d)):
            if not f.endswith(".svg"): continue
            svg = open(os.path.join(d, f)).read()
            pg = await br.new_page(device_scale_factor=2.5)
            await pg.set_content(f"<html><head><style>{G.FONTS} body{{margin:0;background:#fff}}</style></head><body>{svg}</body></html>")
            await pg.evaluate("document.fonts.ready")
            await pg.locator("svg").first.screenshot(path=os.path.join(out, f.replace(".svg", ".png")))
            await pg.close()
    print("PNG:", sorted(os.listdir(out)))

def back_html(lang, W, H, spine_px):
    b = BOOKS[lang]; s = W / 6.125  # px per pollice
    items = "".join(f"<li>{x}</li>" for x in b["items"])
    return f"""<html><head><style>{G.FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:radial-gradient(ellipse at 70% 85%, #1a2133 0%, #05070c 65%);color:#ffffff;font-family:Sans;position:relative;overflow:hidden}}
.c{{position:absolute;left:{0.125*s+0.55*s}px;right:{0.55*s}px;top:{0.125*s+0.75*s}px}}
.k{{font-weight:600;font-size:{0.11*s}px;letter-spacing:.3em;color:{G.ORANGE};margin-bottom:{0.25*s}px}}
.h{{font-family:Heavy;font-weight:800;font-size:{0.29*s}px;line-height:1.15;letter-spacing:-.01em;margin-bottom:{0.25*s}px}}
.b{{font-family:BkSerif;font-size:{0.155*s}px;line-height:1.5;color:#d7dae2;margin-bottom:{0.25*s}px}}
ul{{list-style:none;margin-bottom:{0.25*s}px}}
li{{font-size:{0.15*s}px;font-weight:600;padding:{0.07*s}px 0 {0.07*s}px {0.25*s}px;position:relative;border-bottom:1px solid rgba(255,255,255,.14)}}
li::before{{content:"";position:absolute;left:0;top:{0.14*s}px;width:{0.08*s}px;height:{0.08*s}px;border-radius:50%;background:{G.ORANGE}}}
.f{{font-family:BkSerif;font-style:italic;font-size:{0.15*s}px;color:#b9bdc8}}
.au{{position:absolute;left:{0.125*s+0.55*s}px;bottom:{0.125*s+0.6*s}px;font-family:Heavy;font-weight:800;font-size:{0.2*s}px;letter-spacing:.3em;color:#ffffff}}
</style></head><body><div class="c"><div class="k">{b['cat']}</div><div class="h">{b['hook']}</div>
<div class="b">{b['body']}</div><ul>{items}</ul><div class="f">{b['foot']}</div></div><div class="au">IRINA B.</div></body></html>"""

def spine_html(lang, W, H):
    b = BOOKS[lang]; fs = min(W * 0.42, 70)
    return f"""<html><head><style>{G.FONTS}
*{{margin:0;padding:0}} body{{width:{W}px;height:{H}px;background:#05070c;overflow:hidden;position:relative}}
.r{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(90deg);white-space:nowrap;
font-family:Heavy;font-weight:900;font-size:{fs}px;color:#ffffff;letter-spacing:.04em}}
.r span{{color:{G.ORANGE};margin-left:{fs*1.2}px;letter-spacing:.16em}}</style></head>
<body><div class="r">{b['spine']}<span>IRINA B.</span></div></body></html>"""

async def copertine():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        for lang, b in BOOKS.items():
            # 1) copertina ebook Kindle: JPG RGB 1600x2560
            Image.open(os.path.join(ROOT, "copertine", f"copertina-{lang}-kindle-1600x2560.png")).convert("RGB").save(
                os.path.join(KDP, f"{b['out']}-copertina-ebook-1600x2560.jpg"), quality=92)
            # 2) copertina cartaceo: retro + dorso + fronte, con 0,125" di bleed
            pages = len(PdfReader(os.path.join(KDP, b["out"] + "-cartaceo-interno-6x9.pdf")).pages)
            pages_even = pages + (pages % 2)
            spine_in = pages_even * PAPER
            Hpx = round((TRIM_H + 2 * BLEED) * DPI)
            panel = round((TRIM_W + BLEED) * DPI); spine = round(spine_in * DPI)
            tmp = os.path.join(KDP, "_tmp"); os.makedirs(tmp, exist_ok=True)
            front_html = G.cover_html(lang, panel, Hpx)
            await shot(br, front_html, panel, Hpx, f"{tmp}/f.png")
            await shot(br, back_html(lang, panel, Hpx, spine), panel, Hpx, f"{tmp}/b.png")
            await shot(br, spine_html(lang, spine, Hpx), spine, Hpx, f"{tmp}/s.png")
            full = Image.new("RGB", (panel * 2 + spine, Hpx))
            full.paste(Image.open(f"{tmp}/b.png").convert("RGB"), (0, 0))
            full.paste(Image.open(f"{tmp}/s.png").convert("RGB"), (panel, 0))
            full.paste(Image.open(f"{tmp}/f.png").convert("RGB"), (panel + spine, 0))
            name = f"{b['out']}-copertina-cartaceo-{pages_even}pag"
            full.save(os.path.join(KDP, name + ".pdf"), resolution=DPI)
            full.resize((full.width // 4, full.height // 4)).save(os.path.join(KDP, name + "-anteprima.png"))
            for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
            os.rmdir(tmp)
            print(lang, "pagine", pages, "-> conteggio KDP", pages_even, "| dorso", round(spine_in, 3), "in | copertina",
                  round((2 * (TRIM_W + BLEED) + spine_in), 3), "x", TRIM_H + 2 * BLEED, "in")
        await br.close()

asyncio.run(svg_to_png() if sys.argv[1] == "svg" else copertine())
