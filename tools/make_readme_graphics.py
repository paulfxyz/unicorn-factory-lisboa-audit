"""README graphics for v2.0, drawn in the proposal's own system (Archivo, flat panels, black ink).
Run from repo root: python3 tools/make_readme_graphics.py"""
import json, collections
from PIL import Image, ImageDraw, ImageFont
CREAM, INK, PINK, BLUE, GREEN, GREY = "#f9f5ef", "#000000", "#f92d64", "#2e71ff", "#3eeeaa", "#4a4a4a"
def F(sz, wght=900, wdth=120):
    f = ImageFont.truetype("fonts/Archivo-var.ttf", sz); f.set_variation_by_axes([wght, wdth]); return f
def ctext(d, x, y, t, f, fill, w=None, anchor="l"):
    tw = d.textlength(t, font=f)
    if anchor == "c": x = x + (w - tw) / 2
    if anchor == "r": x = x - tw
    d.text((x, y), t, font=f, fill=fill); return tw
OUT = ".github/img/"
# 1 banner: waterline headline
W, H = 1600, 640
top = Image.new("RGB", (W, H), CREAM); bot = Image.new("RGB", (W, H), PINK)
f = F(176)
for im, col in ((top, BLUE), (bot, INK)):
    d = ImageDraw.Draw(im)
    for t, y in (("IT'S ONLY", 70), ("A MYTH", 70 + 152)):
        ctext(d, 0, y, t, f, col, W, "c")
top.paste(bot.crop((0, 300, W, H)), (0, 300)); d = ImageDraw.Draw(top)
ctext(d, 0, 470, "Unicorn Factory Lisboa · public audit, redesign and audit kit 3.0", F(38, 700, 100), INK, W, "c")
ctext(d, 0, 528, "47 findings · 4-model consensus 43.3/100 · 9 pages × EN + PT-PT · factory.paulfleury.com", F(26, 500, 100), INK, W, "c")
top.save(OUT + "banner.png", optimize=True)
# 2 scorecard: pillars x models, stepped tiles
models = [("Gemini 4 Neon", [52, 48, 39, 34, 38], 42), ("Claude Opus 4.8", [54, 50, 41, 40, 40], 45), ("GPT-5.4", [50, 45, 36, 41, 34], 41), ("Grok 4.7", [49, 46, 37, 51, 42], 45)]
pillars = ["Design", "Compatibility", "Accessibility", "Security", "SEO / GEO"]
W, H = 1600, 820; im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
d.text((48, 40), "THE LIVE SITE SCORES 43 OUT OF 100", font=F(56), fill=INK)
d.text((48, 112), "Four frontier models scored the same passive evidence, pillar by pillar (0–100).", font=F(26, 500, 100), fill=GREY)
x0, y0, cw, rh = 300, 190, 210, 104
for j, p in enumerate(pillars + ["Overall"]):
    ctext(d, x0 + j * cw, y0, p.upper(), F(20, 800, 110), INK, cw - 12, "c")
for i, (m, sc, ov) in enumerate(models + [("Consensus", [51.3, 47.3, 38.3, 41.5, 38.5], 43.3)]):
    y = y0 + 44 + i * rh
    d.text((48, y + 30), m, font=F(28, 800 if m == "Consensus" else 600, 100), fill=INK)
    for j, v in enumerate(sc + [ov]):
        col = PINK if v < 40 else (BLUE if v < 50 else GREEN)
        if m == "Consensus": col = INK
        d.rectangle([x0 + j * cw, y, x0 + j * cw + cw - 12, y + rh - 12], fill=col)
        t = (f"{v:.1f}" if isinstance(v, float) else str(v))
        ctext(d, x0 + j * cw, y + 18, t, F(50, 900, 115), CREAM if m == "Consensus" else INK, cw - 12, "c")
d.text((48, H - 48), "Pink: under 40 · Blue: 40–49 · Green: 50+. Raw replies in audit/round1_openrouter.json.", font=F(22, 500, 100), fill=GREY)
im.save(OUT + "01_multimodel_matrix.png", optimize=True)
# 3 findings by severity and pillar
FD = json.load(open("tools/findings.json"))["en"]
sev = collections.Counter(f["sev"] for f in FD); pil = collections.Counter(f["pillar"] for f in FD)
W, H = 1600, 740; im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
d.text((48, 40), f"{len(FD)} FINDINGS, RANKED", font=F(56), fill=INK)
d.text((48, 112), "Every finding has an ID, a pillar, a severity and a concrete fix (tools/findings.json).", font=F(26, 500, 100), fill=GREY)
cols = [("critical", PINK), ("high", BLUE), ("medium", GREEN), ("low", GREY)]
mx = max(sev.values()); x = 48
for k, c in cols:
    h = int(330 * sev[k] / mx); w = 170
    d.rectangle([x, 600 - h, x + w, 600], fill=c)
    ctext(d, x, 600 - h - 76, str(sev[k]), F(64), INK, w, "c")
    ctext(d, x, 616, k.upper(), F(22, 800, 110), INK, w, "c"); x += w + 14
names = {"1_design_branding": "Design & branding", "2_compatibility": "Compatibility", "3_accessibility": "Accessibility", "4_security_passive": "Security (passive)", "5_seo_geo": "SEO / GEO", "6_content": "Content integrity"}
y = 200; mxp = max(pil.values())
for k in names:
    d.text((820, y + 8), names[k], font=F(26, 700, 100), fill=INK)
    bw = int(380 * pil[k] / mxp); d.rectangle([1130, y, 1130 + bw, y + 50], fill=INK)
    d.text((1130 + bw + 14, y + 6), str(pil[k]), font=F(34), fill=INK); y += 72
d.text((48, 680), "By severity", font=F(24, 700, 100), fill=GREY); d.text((820, 680), "By pillar", font=F(24, 700, 100), fill=GREY)
im.save(OUT + "03_severity_and_metrics.png", optimize=True)
# 4 weight: live vs proposal (measured)
rows = [("Homepage HTML", 195, 61.8, "KB"), ("Startups HTML (all 500 companies)", 1254, 450.8, "KB"), ("JavaScript files on the homepage", 15, 2, "files"), ("Stylesheets", 6, 1, "files")]
W, H = 1600, 760; im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
d.text((48, 40), "LIGHTER BY CONSTRUCTION", font=F(56), fill=INK)
d.text((48, 112), "Live site measured 13 Dec 2026 in Chromium; proposal measured from site/ in this repo (uncompressed).", font=F(26, 500, 100), fill=GREY)
y = 190
for name, a, b, u in rows:
    d.text((48, y), name, font=F(28, 700, 100), fill=INK)
    m = max(a, b); L = 900
    d.rectangle([48, y + 44, 48 + int(L * a / m), y + 84], fill=PINK); d.text((60 + int(L * a / m), y + 46), f"{a:g} {u} live", font=F(26, 800, 105), fill=INK)
    d.rectangle([48, y + 90, 48 + max(6, int(L * b / m)), y + 130], fill=GREEN); d.text((60 + max(6, int(L * b / m)), y + 92), f"{b:g} {u if b != 1 else u.rstrip('s')} proposal", font=F(26, 800, 105), fill=INK)
    y += 140
im.save(OUT + "02_before_after_delta.png", optimize=True)
print("ok")
