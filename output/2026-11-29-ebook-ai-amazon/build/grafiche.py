"""Genera copertine e immagini promozionali (HTML -> PNG con Chromium/Playwright).
Uso: python3 build/grafiche.py
"""
import os, asyncio, base64
def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path,"rb").read()).decode()
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "build", "fonts")
FONTS = f"""
@font-face{{font-family:Display;src:url({b64(FD+"/fraunces-latin-300-normal.ttf","font/ttf")});font-weight:300}}
@font-face{{font-family:Display;src:url({b64(FD+"/fraunces-latin-400-normal.ttf","font/ttf")});font-weight:400}}
@font-face{{font-family:Display;src:url({b64(FD+"/fraunces-latin-400-italic.ttf","font/ttf")});font-weight:400;font-style:italic}}
@font-face{{font-family:Display;src:url({b64(FD+"/fraunces-latin-600-normal.ttf","font/ttf")});font-weight:600}}
@font-face{{font-family:Sans;src:url({b64(FD+"/Inter-Regular.otf","font/otf")});font-weight:400}}
@font-face{{font-family:Sans;src:url({b64(FD+"/Inter-SemiBold.otf","font/otf")});font-weight:600}}
@font-face{{font-family:Sans;src:url({b64(FD+"/Inter-Bold.otf","font/otf")});font-weight:700}}
@font-face{{font-family:Heavy;src:url({b64(FD+"/InterDisplay-Black.otf","font/otf")});font-weight:900}}
@font-face{{font-family:Heavy;src:url({b64(FD+"/InterDisplay-ExtraBold.otf","font/otf")});font-weight:800}}
@font-face{{font-family:BkSerif;src:url({b64(FD+"/source-serif-4-latin-400-normal.ttf","font/ttf")})}}
"""
INK, GOLD, CREAM = "#141a26", "#c9a45c", "#f3eee4"

TXT = {
 "it": dict(kicker="Edizione 2026", t=["Intelligenza", "Artificiale", "per Guadagnare Online"],
            sub="Il metodo completo per principianti per creare entrate extra, prodotti digitali e un business online con l'AI",
            badges=["12 metodi", "5 tutorial", "55 prompt", "Piano 30 giorni"],
            promo1="Dall'idea alla prima vendita,<br/>senza promesse irrealistiche",
            inside="Cosa trovi dentro", pages="40 capitoli · glossario · fonti ufficiali",
            stack=["PDF + EPUB", "Aggiornato a novembre 2026", "Per principianti assoluti"],
            prompts="55 prompt professionali", prompts_sub="Business · Marketing · Social · Vendita · Ebook · Copywriting · Immagini · Video · Ricerca · Prodotti digitali",
            plan="Piano operativo di 30 giorni", plan_sub="Scegliere · Costruire · Presentare · Testare",
            weeks=["Settimana 1 — Scegliere", "Settimana 2 — Costruire", "Settimana 3 — Presentare", "Settimana 4 — Testare"]),
 "en": dict(kicker="2026 Edition", t=["Make Money", "Online", "with AI"],
            sub="The Complete Beginner's Blueprint to Side Income, Digital Products and an Online Business with Artificial Intelligence",
            badges=["12 methods", "5 tutorials", "55 prompts", "30-day plan"],
            promo1="From first idea to first sale,<br/>without unrealistic promises",
            inside="What's inside", pages="40 chapters · glossary · official sources",
            stack=["PDF + EPUB", "Updated November 2026", "For complete beginners"],
            prompts="55 professional prompts", prompts_sub="Business · Marketing · Social · Sales · Ebooks · Copywriting · Images · Video · Research · Digital products",
            plan="30-day action plan", plan_sub="Choose · Build · Present · Test",
            weeks=["Week 1 — Choose", "Week 2 — Build", "Week 3 — Present", "Week 4 — Test"]),
}

def motif(w, h, opacity=1):
    """Costellazione geometrica: nodi e linee (rete neurale stilizzata)."""
    import random
    random.seed(7)
    cols = [(0.18, 4), (0.38, 6), (0.62, 6), (0.82, 3)]
    nodes = []
    for x, n in cols:
        nodes.append([(x * w, h * (0.15 + 0.7 * (i + 0.5) / n)) for i in range(n)])
    s = f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" style="opacity:{opacity}">'
    for a, b in zip(nodes, nodes[1:]):
        for (x1, y1) in a:
            for (x2, y2) in b:
                o = 0.10 + random.random() * 0.25
                s += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{GOLD}" stroke-width="1.2" opacity="{o:.2f}"/>'
    for col in nodes:
        for (x, y) in col:
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{INK}" stroke="{GOLD}" stroke-width="2"/>'
    hx, hy = nodes[2][2]
    s += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="13" fill="{GOLD}"/>'
    return s + "</svg>"

ORANGE, PAPER, BLACK = "#ff5a1f", "#f6f1e7", "#111111"

def growth(w, h):
    """Grafico di crescita stilizzato: barre ascendenti + freccia."""
    bars = [0.22, 0.34, 0.30, 0.48, 0.62, 0.80]
    bw = w / (len(bars) * 1.6)
    out = f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">'
    for i, v in enumerate(bars):
        x = i * bw * 1.6; bh = v * h
        col = ORANGE if i == len(bars) - 1 else BLACK
        out += f'<rect x="{x:.0f}" y="{h-bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="{col}"/>'
    pts = [(i * bw * 1.6 + bw / 2, h - v * h - h * 0.08) for i, v in enumerate(bars)]
    out += '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in pts) + f'" fill="none" stroke="#ffffff" stroke-width="{w*0.018:.0f}" stroke-linejoin="round" stroke-linecap="round"/>'
    x2, y2 = pts[-1]; a = w * 0.05
    out += f'<polygon points="{x2+a*0.9:.0f},{y2-a*0.9:.0f} {x2-a*0.2:.0f},{y2-a*0.75:.0f} {x2+a*0.75:.0f},{y2+a*0.2:.0f}" fill="#ffffff"/>'
    return out + "</svg>"

SFONDO = os.path.join(ROOT, "copertine", "sfondo.jpg")

def cover_html(lang, W, H):
    t = TXT[lang]; u = W / 100
    feats = "".join(f"<span>{x}</span>" for x in t["badges"])
    big = 14.6 if lang == "it" else 15.6
    bg = b64(SFONDO, "image/jpeg")
    return f"""<html><head><style>{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:radial-gradient(ellipse at 50% 30%, #0d1220 0%, #05070c 70%);color:#fff;font-family:Sans;position:relative;overflow:hidden}}
.bg{{position:absolute;left:0;right:0;top:{H-W*0.79}px;bottom:0;background:url({bg}) 44% 100%/140% auto no-repeat;-webkit-mask-image:linear-gradient(to bottom, transparent 0%, #000 38%);mask-image:linear-gradient(to bottom, transparent 0%, #000 38%)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg, rgba(5,7,12,0) 0%, rgba(5,7,12,0) 75%, rgba(5,7,12,.75) 88%, #05070c 100%)}}
.kicker{{position:absolute;top:{6.5*u}px;left:0;right:0;text-align:center;font-weight:700;font-size:{2.2*u}px;letter-spacing:.42em;text-transform:uppercase;color:{ORANGE}}}
.title{{position:absolute;left:{6*u}px;right:{6*u}px;top:{12*u}px;text-align:center;font-family:Heavy;font-weight:900;line-height:.92;letter-spacing:-.03em;text-shadow:0 {0.4*u}px {2*u}px rgba(0,0,0,.45)}}
.title .a,.title .b{{display:block;font-size:{big*u}px}}
.title .c{{display:block;font-size:{(8.6 if lang=='it' else 15.6)*u}px;color:{ORANGE};margin-top:{1.6*u}px;letter-spacing:-.02em}}
.rule{{width:{12*u}px;height:{0.5*u}px;background:{ORANGE};margin:{3.2*u}px auto {2.6*u}px}}
.sub{{font-family:BkSerif;font-size:{3.05*u}px;line-height:1.38;color:#e9ebf0;font-weight:400;letter-spacing:0;text-shadow:none;max-width:{80*u}px;margin:0 auto}}
.band{{position:absolute;left:{6*u}px;right:{6*u}px;bottom:{H*0.115}px;display:flex;justify-content:center;gap:{1.6*u}px}}
.band span{{border:{0.25*u}px solid rgba(255,255,255,.75);background:rgba(5,7,12,.55);color:#fff;font-family:Heavy;font-weight:800;font-size:{2.35*u}px;letter-spacing:.03em;text-transform:uppercase;padding:{1.1*u}px {1.8*u}px;border-radius:{0.6*u}px}}
.au{{position:absolute;left:0;right:0;bottom:{H*0.04}px;text-align:center;font-family:Heavy;font-weight:800;font-size:{4*u}px;letter-spacing:.34em;color:#fff}}
</style></head><body><div class="bg"></div><div class="shade"></div>
<div class="kicker">{t['kicker']}</div>
<div class="title"><span class="a">{t['t'][0]}</span><span class="b">{t['t'][1]}</span><span class="c">{t['t'][2]}</span>
<div class="rule"></div><div class="sub">{t['sub']}</div></div>
<div class="band">{feats}</div><div class="au">IRINA B.</div></body></html>"""

def promo_html(lang, kind, W, H, cover_png):
    t = TXT[lang]
    base = f"""{FONTS}*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:{CREAM};color:{INK};font-family:Sans;position:relative;overflow:hidden}}
.k{{font-weight:700;font-size:{W*0.016}px;letter-spacing:.3em;text-transform:uppercase;color:#9a7a3a}}
h1{{font-family:Display;font-weight:400;line-height:1.05}}
.book{{box-shadow:0 30px 60px rgba(20,26,38,.35), 0 8px 16px rgba(20,26,38,.2);border-radius:2px 6px 6px 2px}}"""
    if kind == "hero":
        badges = "".join(f'<div class="b">{b}</div>' for b in t["badges"])
        return f"""<html><head><style>{base}
.book{{position:absolute;left:{W*0.07}px;top:{H*0.1}px;height:{H*0.8}px}}
.r{{position:absolute;left:{W*0.5}px;right:{W*0.06}px;top:{H*0.16}px}}
h1{{font-size:{W*0.045}px;margin:{H*0.03}px 0 {H*0.05}px}}
.b{{font-size:{W*0.022}px;font-weight:600;padding:{H*0.022}px 0;border-bottom:1.5px solid #ddd3bf}}
.b::before{{content:"";display:inline-block;width:{W*0.012}px;height:{W*0.012}px;background:#c9a45c;border-radius:50%;margin-right:{W*0.015}px}}
.s{{margin-top:{H*0.05}px;font-size:{W*0.017}px;color:#5f6470;letter-spacing:.05em}}
</style></head><body><img class="book" src="{b64(cover_png,"image/png")}"/><div class="r"><div class="k">{t['kicker']}</div><h1>{t['promo1']}</h1>{badges}<div class="s">{' · '.join(t['stack'])}</div></div></body></html>"""
    if kind == "inside":
        rows = "".join(f'<div class="w"><span>{i+1}</span>{w}</div>' for i, w in enumerate(t["weeks"]))
        return f"""<html><head><style>{base}
body{{background:{INK};color:{CREAM}}}
.c{{position:absolute;left:{W*0.08}px;right:{W*0.08}px;top:{H*0.1}px}}
.k{{color:#c9a45c}}
h1{{font-size:{W*0.05}px;margin:{H*0.03}px 0 {H*0.015}px}}
.p{{font-size:{W*0.018}px;color:#aab0bd;margin-bottom:{H*0.06}px;letter-spacing:.04em}}
.w{{font-family:Display;font-size:{W*0.033}px;padding:{H*0.03}px 0;border-top:1.5px solid rgba(201,164,92,.35);display:flex;align-items:center}}
.w span{{font-family:Sans;font-weight:700;font-size:{W*0.018}px;color:{INK};background:#c9a45c;border-radius:50%;width:{W*0.045}px;height:{W*0.045}px;display:inline-flex;align-items:center;justify-content:center;margin-right:{W*0.03}px}}
</style></head><body><div class="c"><div class="k">{t['inside']}</div><h1>{t['plan']}</h1><div class="p">{t['plan_sub']}</div>{rows}</div></body></html>"""
    if kind == "prompts":
        cats = "".join(f'<div class="g">{c.strip()}</div>' for c in t["prompts_sub"].split("·"))
        return f"""<html><head><style>{base}
.c{{position:absolute;left:{W*0.08}px;right:{W*0.08}px;top:{H*0.1}px}}
h1{{font-size:{W*0.055}px;margin:{H*0.03}px 0 {H*0.05}px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:{W*0.018}px}}
.g{{background:#fff;border:1.5px solid #e2d8c4;border-left:5px solid #c9a45c;padding:{H*0.025}px {W*0.025}px;font-size:{W*0.024}px;font-weight:600}}
.f{{position:absolute;bottom:{H*0.07}px;left:{W*0.08}px;font-size:{W*0.017}px;color:#5f6470;letter-spacing:.05em}}
</style></head><body><div class="c"><div class="k">{t['inside']}</div><h1>{t['prompts']}</h1><div class="grid">{cats}</div></div><div class="f">{t['pages']}</div></body></html>"""

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        async def shot(html, W, H, path):
            pg = await br.new_page(viewport={"width": W, "height": H})
            await pg.set_content(html); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=path); await pg.close()
        for lang in ("it", "en"):
            cov = os.path.join(ROOT, "copertine", f"copertina-{lang}.png")
            await shot(cover_html(lang, 1600, 2400), 1600, 2400, cov)                       # 2:3 — PDF/EPUB/Etsy
            await shot(cover_html(lang, 1600, 2560), 1600, 2560,
                       os.path.join(ROOT, "copertine", f"copertina-{lang}-kindle-1600x2560.png"))  # rapporto 1,6:1 consigliato da KDP
            for kind, (W, H) in {"hero": (2000, 1500), "inside": (2000, 1500), "prompts": (2000, 1500)}.items():
                await shot(promo_html(lang, kind, W, H, cov), W, H, os.path.join(ROOT, "promo", f"{lang}-etsy-{kind}-2000x1500.png"))
            # Amazon A+ (970x600) e post social quadrato
            await shot(promo_html(lang, "hero", 970, 600, cov), 970, 600, os.path.join(ROOT, "promo", f"{lang}-amazon-aplus-970x600.png"))
            await shot(promo_html(lang, "hero", 1080, 1080, cov).replace("left:540.0px", "left:560px"), 1080, 1080, os.path.join(ROOT, "promo", f"{lang}-social-1080x1080.png"))
        await br.close()
asyncio.run(main())
print("ok")
