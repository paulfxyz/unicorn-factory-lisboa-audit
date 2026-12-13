"""v2.1 generator: English pages rebuilt as a photo-led, logo-rich hub site.
Portuguese pages stay a frozen v2 snapshot (built by build.py, served with /assets/v2/ styles).
Usage: python3 tools/build3.py site"""
import os, sys, json, re, shutil, subprocess, datetime, collections, hashlib, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "site")
sys.argv = sys.argv[:1]
import build as b
from build import e, url, absu, LOGO, BOARD, THEMATIC, HUBS, EVENTS, EVKEY, STARTUPS, FINDINGS, AUDIT, fmt_date, seg, ico, norm, osm, APPLY_INC, REPO, BASE, BUILD_DATE, LOC, LANGS, C, SLUG, ORDER

VERSION = "2.1"
LANG = "en"; L = C["en"]; M = L["meta"]
MEDIA = os.path.join(ROOT, "media")
PSZ = json.load(open(os.path.join(MEDIA, "ufl", "sizes.json")))
from PIL import Image
LSZ = {f[:-5]: Image.open(os.path.join(MEDIA, "logos", f)).size for f in os.listdir(os.path.join(MEDIA, "logos")) if f.endswith(".webp")}

CREDITS = "Photos © Unicorn Factory Lisboa and Beato Innovation District (photographers Carla Pires, Laís Pereira, André Vieira, Andreia Mayer); archive photos of the Manutenção Militar courtesy of the Beato Innovation District. Partner, program and award logos © their owners. All are reproduced only to illustrate this unsolicited proposal."

def h(b_): return hashlib.sha256(b_).hexdigest()[:10]
SRC = {k: open(os.path.join(ROOT, "src", k), "rb").read() for k in ("styles3.css", "app3.js", "boot3.js")}
HASH = {k: h(v) for k, v in SRC.items()}

# ---------- media helpers ----------
LCP = None
def pic(name, alt, cls="", sizes="100vw", eager=False):
    w, hh = PSZ[name]; w9 = min(960, w); h9 = round(hh * w9 / w)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    ss = ", ".join(f"/assets/img/ufl/{name}-{v}.webp {v}w" for v in (640, 960, 1280) if v < w) + f", /assets/img/ufl/{name}-1920.webp {w}w"
    global LCP
    if eager: LCP = (ss, sizes)
    return f'<img{c} src="/assets/img/ufl/{name}-1920.webp" srcset="{ss}" sizes="{sizes}" width="{w}" height="{hh}" alt="{e(alt)}" {load} decoding="async">'

def logo(name, alt, cls="lg"):
    w, hh = LSZ[name]
    return f'<img class="{cls}" src="/assets/img/logos/{name}.webp" width="{w}" height="{hh}" alt="{e(alt)}" loading="lazy" decoding="async">'

ARW = '<span class="arw" aria-hidden="true">→</span>'
EXT = '<span class="arw" aria-hidden="true">↗</span>'
def btn(text, href, kind="", ext=False):
    return f'<a class="btn {kind}" href="{e(href)}">{e(text)} {EXT if ext else ARW}</a>'

PARTNERS = [  # (file, name)
    ("google-3", "Google"), ("meo-3", "MEO"), ("galp-3", "Galp"), ("astrazeneca-3", "AstraZeneca"), ("sonae-3", "Sonae"), ("pwc-3", "PwC"),
    ("edp-ventures-2", "EDP Ventures"), ("mota-engil-3", "Mota-Engil"), ("grupo-brisa-3", "Grupo Brisa"), ("cuf-3", "CUF"), ("delta-cafes-3", "Delta Cafés"),
    ("bpi-caixabank-3", "BPI, Grupo CaixaBank"), ("fidelidade-innovation-and-ventures", "Fidelidade Innovation & Ventures"), ("jose-de-mello-3", "José de Mello"),
    ("remo-3", "REMO"), ("european-longevity-hub-3", "European Longevity Hub"), ("cuatrecasas-3", "Cuatrecasas"), ("caixa-capital-2", "Caixa Capital"),
    ("station-f-2", "Station F"), ("hub-71-2", "Hub71"), ("sosv-2", "SOSV"), ("dmcc-3", "DMCC"), ("london-and-partners-2", "London & Partners"),
    ("misk-foundation-3", "Misk Foundation"), ("alas-3", "Latin American Startup Alliance"), ("startup-valencia-3", "Startup Valencia"),
    ("eit-community-portugal-3", "EIT Community Portugal"), ("42-cap-2", "42CAP"), ("brightpixel-capital-2", "Bright Pixel Capital"), ("bynd-2", "Bynd Venture Capital"),
    ("daphni-2", "daphni"), ("data-tech-fund-2", "Data Tech Fund"), ("faber-2", "Faber"), ("flyer-one-ventures-2", "Flyer One Ventures"), ("fov-ventures-2", "FOV Ventures"),
    ("lince-capital-2", "Lince Capital"), ("shilling-capital-partners-2", "Shilling Capital Partners"),
    ("catolica-lisbon-2", "Católica Lisbon"), ("iseg-2", "ISEG Lisbon School of Economics & Management"),
    ("nova-ims-2", "NOVA IMS"), ("nova-sbe-haddad-2", "Nova SBE Haddad Entrepreneurship Institute"), ("tecnico-ulisboa-2", "Técnico, Universidade de Lisboa"),
]
AWARDS = [
    ("78d84a991c4b9f4e47f473afe1f5eb25c8fdcabc-320x268", "European Capital of Innovation Awards 2023", "Lisbon, European Capital of Innovation 2023"),
    ("d30a589d941ae60973ea5c4697212076d5b89026-320x172", "Financial Times, Europe's Leading Start-Up Hubs 2024, Top 10 in Europe", "Top 10 startup hubs in Europe, Financial Times 2024"),
    ("be15b301e8613f83a6709f326f4565cc9fc5340d-320x320", "Startup Ecosystem Rising Star award", "Startup Ecosystem Rising Star"),
    ("logo-eepa2025-scaled-320x320", "European Enterprise Promotion Awards 2025", "European Enterprise Promotion Awards 2025"),
]
HUBLOGO = {"beato": ("hub-beato", "light"), "ai": ("hub-ai", "light"), "health": ("hub-health", "dark"), "green": ("hub-green", "light"), "eng": ("hub-eng", "light"), "gaming": ("hub-gaming", "dark")}
HUBPIC = {"beato": ("street", "Hub Criativo do Beato: the old army bakery's silos at the end of a cobbled street"),
          "ai": ("aibrain", "AIhub artwork: a glowing brain made of circuit lines"),
          "health": ("healthhub", "healthhub members in the Rossio space"),
          "green": ("greenhub", "The greenhub launch: a crowd listening to a speaker"),
          "eng": ("eng", "Engineers Hub banner with the Ordem dos Engenheiros Região Sul"),
          "gaming": ("gaming", "gaminghub mural with game characters")}
PROGLOGO = {"Global ScalingUp": "prog-gsu", "Mission Carbon 0": "prog-mc0", "From Start to Table": "prog-fstt"}

def cname(c): return b.COUNTRY_PT.get(c, c) if LANG == "pt" else c
def iname(i): return b.IND_PT.get(i, i) if LANG == "pt" else i
def blurb(st): return b.BLURB_PT.get(st["s"], st.get("b") or "") if LANG == "pt" else (st.get("b") or "")
def evloc(loc): return L["ev_loc"].get(loc, loc) if LANG == "pt" else loc
def haddr(key, addr): return L["hub_addr"].get(key, addr) if addr else None
def hpartners(key, partners): return L["hub_partners"].get(key, partners)
JSX = {"a_link": "Link", "a_button": "Button", "a_heading": "Heading level {n}", "a_image": "Image", "a_field": "Field", "a_on": "on", "a_off": "off",
 "r_pause_l": "Pause reading (Alt+R)", "r_play_l": "Read the page aloud (Alt+R)", "r_done": "Finished reading the page.", "r_stopped": "Reading stopped.",
 "r_at": "Reading {i} of {n}.", "r_paused": "Paused at {i} of {n}. Press play to continue.", "r_idle": "Not reading.",
 "r_describe": "This page is {t}. It has {n} sections: {s}. There are {l} links. Press Alt R to read the page, Alt H to jump between headings, Alt A for accessibility options.",
 "a_count": "{n} active", "a_one": "1 active", "a_none": "none active", "r_pause_b": "Pause", "r_play_b": "Read page", "a_ison": "{x} on", "a_isoff": "{x} off",
 "a_size": "Text size {n} percent", "a_pre_on": "{x} profile on", "a_pre_off": "{x} profile off", "a_reset": "All accessibility settings reset",
 "r_select": "Select some text on the page first, then press this button.", "r_voice": "This is the selected voice.", "r_rate": "Reading speed changed.",
 "r_vol": "Volume {n} percent.", "r_page": "Page: {t}. Press Alt R to read it aloud.", "r_default": "Device default"}
def OTHER(): return "pt" if LANG == "en" else "en"
STR_PT = json.load(open(os.path.join(HERE, "strings3_pt.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "strings3_pt.json")) else {}
def T(s):
    """Hard-coded v2.1 copy: English source, Portuguese from tools/strings3_pt.json."""
    return STR_PT.get(s, s) if LANG == "pt" else s
def lang_link(page):
    o = OTHER()
    lab = "EN, read in English" if o == "en" else "PT, ler em português"
    return f'<a class="lang" href="{url(o, page)}" hreflang="{LOC[o]}" lang="{LOC[o]}" aria-label="{lab}">{o.upper()}</a>'

# ---------- chrome ----------
GEAR = b.GEAR
NAV = ["programs", "incubation", "hubs", "startups", "events", "education", "about"]

def head(page, title, desc, ld):
    hre = "".join(f'<link rel="alternate" hreflang="{LOC[l]}" href="{absu(l, page)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{absu(LANG, page)}">'
    i18n = json.dumps({**L["js"], **{k: T(v) for k, v in JSX.items()}}, ensure_ascii=False)
    dl = json.dumps([{"name": x[1], "end": x[4]} for x in BOARD if x[4]], ensure_ascii=False)
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in b.proposal_ld(LANG, page, title, desc, ld))
    return f'''<!doctype html>
<html lang="{LOC[LANG]}" data-theme="system" data-size="0" data-motion="auto" data-contrast="normal">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{absu(LANG, page)}">
{hre}
<meta name="theme-color" content="#0d0d0d">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(M["site"])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{absu(LANG, page)}">
<meta property="og:locale" content="{"pt_PT" if LANG == "pt" else "en_GB"}"><meta property="og:locale:alternate" content="{"en_GB" if LANG == "pt" else "pt_PT"}">
<meta property="og:image" content="{BASE}/assets/img/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Unicorn Factory Lisboa redesign proposal">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
{f'<link rel="preload" as="image" imagesrcset="{LCP[0]}" imagesizes="{LCP[1]}" fetchpriority="high">' if LCP else ""}
<link rel="stylesheet" href="/assets/v3/styles.css?v={HASH["styles3.css"]}">
<script src="/assets/v3/boot.js?v={HASH["boot3.js"]}"></script>
<script src="/assets/v3/app.js?v={HASH["app3.js"]}" defer></script>
<script type="application/json" id="i18n">{i18n}</script>
<script type="application/json" id="deadlines">{dl}</script>
{lds}
</head>'''

def header(page):
    navs = "".join(f'<li><a href="{url(LANG, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(L["nav"][p])}</a></li>' for p in NAV)
    return f'''<body class="pg-{page}">
<a class="skip" href="#main">{e(M["skip"])}</a>
<div class="notice" role="region" aria-label="About this site"><p><b>Independent redesign proposal</b><span class="nd"> by Paul Fleury, not the official Unicorn Factory Lisboa site.</span> <a href="{url(LANG, "audit")}">Read the audit</a> · <a href="https://unicornfactorylisboa.com/">Official site ↗</a></p><button class="x" type="button" aria-label="{e(M["proposal_close"])}">×</button></div>
<header class="hdr">
<a class="logo" href="{url(LANG, "home")}" aria-label="Unicorn Factory Lisboa, {e(L["nav"]["home"])}">{LOGO}</a>
<nav class="nav" aria-label="Main"><ul>{navs}</ul></nav>
<div class="hdr-r">
<a class="ver" href="/v2{url(LANG, page)}" aria-label="{e(T("Switch to the vibrant 2.0 design"))}"><span class="ver-l">{e(T("Vibrant"))} </span>2.0</a>
{lang_link(page)}
<button class="ib" type="button" data-open-settings aria-haspopup="dialog" aria-expanded="false" aria-controls="settings" aria-label="{e(M["settings"])}">{GEAR}</button>
<button class="ib menu-b" type="button" data-open-menu aria-haspopup="dialog" aria-expanded="false" aria-controls="menu"><span class="bars" aria-hidden="true"></span><span class="vh">{e(M["menu"])}</span></button>
<a class="btn btn-pink btn-sm" href="{url(LANG, "programs")}#open">{e(M["apply"])}</a>
</div>
</header>
{menu(page)}{settings3(page)}'''

# ---------- accessibility widget (v2.1) ----------
XI = {
 "voice": '<path d="M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zm-7 9h2a5 5 0 0 0 10 0h2a7 7 0 0 1-6 6.9V21h-2v-2.1A7 7 0 0 1 5 12z"/>',
 "play": '<path d="M7 4l13 8-13 8z"/>', "pause": '<path d="M6 4h4v16H6zm8 0h4v16h-4z"/>', "stop": '<path d="M6 6h12v12H6z"/>',
 "next": '<path d="M5 4l10 8-10 8zm11 0h3v16h-3z"/>', "prev": '<path d="M19 4L9 12l10 8zM5 4h3v16H5z"/>',
 "head": '<path d="M4 4h3v7h10V4h3v16h-3v-6H7v6H4z"/>', "eye": '<path d="M12 5C6 5 2 12 2 12s4 7 10 7 10-7 10-7-4-7-10-7zm0 11a4 4 0 1 1 0-8 4 4 0 0 1 0 8z"/>',
 "mag": '<path d="M10 3a7 7 0 1 0 4.2 12.6l5.6 5.6 1.4-1.4-5.6-5.6A7 7 0 0 0 10 3zm0 2a5 5 0 1 1 0 10 5 5 0 0 1 0-10z"/>',
 "target": '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 4a6 6 0 1 1 0 12 6 6 0 0 1 0-12zm0 3a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"/>',
 "invert": '<path d="M12 2a10 10 0 1 0 0 20zm0 0v20a10 10 0 0 0 0-20z" opacity=".35"/><path d="M12 2a10 10 0 0 0 0 20z"/>',
 "book": '<path d="M4 4h6a3 3 0 0 1 2 1 3 3 0 0 1 2-1h6v15h-6a2 2 0 0 0-2 1 2 2 0 0 0-2-1H4zm2 2v11h4l1 .3V7a1 1 0 0 0-1-1zm12 0h-4a1 1 0 0 0-1 1v10.3l1-.3h4z"/>',
 "mask": '<path d="M2 4h20v5H2zm0 11h20v5H2z" opacity=".5"/><path d="M2 11h20v2H2z"/>',
 "alt": '<path d="M3 5h18v14H3zm2 2v10h14V7zm2 7l3-4 2 3 2-2 3 3z"/>',
 "kbd": '<path d="M2 6h20v12H2zm2 2v8h16V8zm1 1h2v2H5zm3 0h2v2H8zm3 0h2v2h-2zm3 0h2v2h-2zm3 0h2v2h-2zM7 13h10v2H7z"/>',
 "heart": '<path d="M12 21l-1.5-1.3C5 15 2 12 2 8.5A5.5 5.5 0 0 1 12 5a5.5 5.5 0 0 1 10 3.5c0 3.5-3 6.5-8.5 11.2z"/>',
 "sun": '<path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zM11 1h2v4h-2zm0 18h2v4h-2zM1 11h4v2H1zm18 0h4v2h-4z"/>',
}
def xico(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="currentColor">{XI[k]}</g></svg>'
def aico(k): return xico(k) if k in XI else ico(k)

A11Y_GROUPS = [
 ("Hearing and blindness: audio", [
   ("speakfocus", "Read aloud what I hover or focus", "voice", "Speaks each link, button, heading and paragraph as you move the pointer or press Tab."),
   ("speakclick", "Read a paragraph when I click it", "speak", "Click any text block to hear it."),
   ("announce", "Announce changes and page title", "speak", "Speaks the page title on load and every setting you change."),
 ]),
 ("Text", [
   ("font", "Easy-to-read font", "font", ""), ("dyslexia", "Dyslexia-friendly text", "book", "Heavier, wider letters with extra spacing."),
   ("spacing", "Wider letter and word spacing", "spacing", ""), ("lineheight", "Taller lines", "spacing", ""),
   ("align", "Align all text left", "align", ""), ("magnify", "Magnify text under the pointer", "mag", "A large text bubble follows the pointer and keyboard focus."),
 ]),
 ("Colour and contrast", [
   ("contrast", "High contrast", "contrast", ""), ("invert", "Invert colours", "invert", ""), ("saturate", "Greyscale", "saturate", ""),
   ("lowsat", "Low saturation", "saturate", ""), ("hisat", "High saturation", "sun", ""),
 ]),
 ("Reading and focus", [
   ("links", "Highlight links", "links", ""), ("headings", "Highlight headings", "head", ""), ("guide", "Reading ruler", "guide", ""),
   ("mask", "Reading mask", "mask", "Dims everything except a band around the pointer."), ("reader", "Simple reading mode", "book", "One column, no decorative photos or moving logos."),
   ("alttext", "Show image descriptions", "alt", ""), ("images", "Hide images", "images", ""),
 ]),
 ("Motor and navigation", [
   ("focus", "Stronger focus outline", "focus", ""), ("targets", "Bigger click targets", "target", ""), ("cursor", "Large cursor", "cursor", ""),
   ("motion", "Stop animations", "motion", "Freezes the logo marquee, transitions and smooth scrolling."), ("kbdhints", "Show keyboard shortcuts on screen", "kbd", ""),
 ]),
]
A11Y_KEYS = [k for _, items in A11Y_GROUPS for k, *_ in items]
PROFILES = [
 ("blind", "Blind or audio only", "voice"), ("low", "Low vision", "eye"), ("dys", "Dyslexia", "book"), ("adhd", "ADHD and focus", "mask"),
 ("cog", "Cognitive and learning", "head"), ("seizure", "Seizure safe", "motion"), ("cb", "Colour blind", "saturate"), ("motor", "Motor impaired", "target"),
 ("elder", "Older readers", "heart"), ("kbd", "Keyboard only", "kbd"),
]
SHORTCUTS = [("Alt + A", "Open or close this panel"), ("Alt + R", "Read the page aloud, or pause"), ("Alt + N", "Next paragraph"), ("Alt + B", "Previous paragraph"),
             ("Alt + S", "Stop reading"), ("Alt + H", "Jump to the next heading and read it"), ("Alt + D", "Describe this page"), ("Esc", "Close any panel")]

def a11y3():
    def tg(k, lab, ic, hint):
        hid = f' aria-describedby="h-{k}"' if hint else ""
        hp = f'<small id="h-{k}">{e(hint)}</small>' if hint else ""
        return f'<li><label class="tg">{aico(ic)}<span>{e(lab)}{hp}</span><input type="checkbox" role="switch" data-a11y="{k}"{hid}></label></li>'
    groups = ""
    for i, (title, items) in enumerate(A11Y_GROUPS):
        extra = ""
        if i == 0:
            extra = '''<div class="reader" role="group" aria-labelledby="rd-l"><p class="lab" id="rd-l">Page reader</p>
<div class="rd-btns"><button type="button" data-rd="prev" aria-label="Previous paragraph (Alt+B)">''' + xico("prev") + '''</button><button type="button" class="rd-main" data-rd="play" aria-label="Read the page aloud (Alt+R)">''' + xico("play") + '''<span>Read page</span></button><button type="button" data-rd="next" aria-label="Next paragraph (Alt+N)">''' + xico("next") + '''</button><button type="button" data-rd="stop" aria-label="Stop reading (Alt+S)">''' + xico("stop") + '''</button></div>
<div class="rd-more"><button type="button" class="btn btn-line btn-sm" data-rd="describe">Describe this page</button><button type="button" class="btn btn-line btn-sm" data-rd="selection">Read selected text</button></div>
<div class="rd-set"><label for="a11y-voice">Voice<select id="a11y-voice"><option value="">Device default</option></select></label>
<label for="a11y-rate">Speed<select id="a11y-rate"><option value="0.7">Very slow</option><option value="0.85">Slow</option><option value="1" selected>Normal</option><option value="1.2">Fast</option><option value="1.5">Very fast</option></select></label>
<label for="a11y-vol">Volume<input id="a11y-vol" type="range" min="0.1" max="1" step="0.1" value="1"></label></div>
<p class="rd-now" role="status" aria-live="polite" data-rd-status>Not reading.</p>
<p class="t-sm" data-nospeech hidden>Your browser can't read aloud. Your own screen reader will work with this site: it uses landmarks, headings and labelled controls throughout.</p></div>'''
        if title == "Text":
            extra = '<p class="lab" id="a11y-size">Text size</p><div class="sz" role="group" aria-labelledby="a11y-size"><button type="button" class="a1" data-size-step="-1" aria-label="Smaller text">A</button><output aria-live="polite"><span class="pct">100%</span><span class="dots" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></output><button type="button" class="a2" data-size-step="1" aria-label="Bigger text">A</button></div>'
        if title == "Colour and contrast":
            extra = '<div class="rd-set one"><label for="a11y-cb">Colour-blind filter<select id="a11y-cb" data-a11y-select="cb"><option value="none">None</option><option value="protan">Protanopia (red-blind)</option><option value="deutan">Deuteranopia (green-blind)</option><option value="tritan">Tritanopia (blue-blind)</option><option value="achro">Achromatopsia (no colour)</option></select></label><label for="a11y-theme">Theme<select id="a11y-theme" data-a11y-select="theme"><option value="system">Follow device</option><option value="light">Light</option><option value="dark">Dark</option></select></label></div>'
        lis = "".join(tg(*it) for it in items)
        gid = f"ag-{i}"
        groups += f'<section class="ag" aria-labelledby="{gid}"><h3 class="lab" id="{gid}">{e(title)}</h3>{extra}<ul>{lis}</ul></section>'
    pres = "".join(f'<button type="button" data-preset="{k}" aria-pressed="false">{aico(ic)}<span>{e(n)}</span></button>' for k, n, ic in PROFILES)
    sc = "".join(f'<dt><kbd>{e(k)}</kbd></dt><dd>{e(v)}</dd>' for k, v in SHORTCUTS)
    return f'''<button class="a11y-fab" type="button" data-open-a11y aria-haspopup="dialog" aria-expanded="false" aria-controls="a11y" aria-label="Accessibility options (Alt+A)">{ico("person")}<span class="fab-n" aria-hidden="true" hidden></span></button>
<div class="guide" aria-hidden="true"></div><div class="mask" aria-hidden="true"><i></i><i></i></div><div class="mag" aria-hidden="true"></div><div class="kbdhints" aria-hidden="true">Alt+A panel · Alt+R read · Alt+N next · Alt+B back · Alt+H heading · Alt+D describe</div>
<p class="vh" role="status" aria-live="polite" data-a11y-live></p>
<svg class="vh" aria-hidden="true" focusable="false"><defs>
<filter id="cb-protan"><feColorMatrix type="matrix" values="0.567 0.433 0 0 0 0.558 0.442 0 0 0 0 0.242 0.758 0 0 0 0 0 1 0"/></filter>
<filter id="cb-deutan"><feColorMatrix type="matrix" values="0.625 0.375 0 0 0 0.7 0.3 0 0 0 0 0.3 0.7 0 0 0 0 0 1 0"/></filter>
<filter id="cb-tritan"><feColorMatrix type="matrix" values="0.95 0.05 0 0 0 0 0.433 0.567 0 0 0 0.475 0.525 0 0 0 0 0 1 0"/></filter>
<filter id="cb-achro"><feColorMatrix type="matrix" values="0.299 0.587 0.114 0 0 0.299 0.587 0.114 0 0 0.299 0.587 0.114 0 0 0 0 0 1 0"/></filter></defs></svg>
<dialog class="a11y" id="a11y" aria-labelledby="a11y-h">
<header><span class="ic">{ico("person")}</span><div><h2 id="a11y-h">Accessibility</h2><p>{e(T("{n} options").replace("{n}", str(len(A11Y_KEYS) + 4)))} · <span data-a11y-count>{e(T("none active"))}</span></p></div><button class="x" type="button" data-close aria-label="Close accessibility options">×</button></header>
<div class="in">
<label class="find" for="a11y-find"><span class="vh">Find an option</span><input id="a11y-find" type="search" placeholder="Find an option, e.g. contrast" autocomplete="off"></label>
<section class="ag" aria-labelledby="a11y-pre"><h3 class="lab" id="a11y-pre">One-tap profiles</h3><div class="pre">{pres}</div></section>
{groups}
<section class="ag" aria-labelledby="a11y-out"><h3 class="lab" id="a11y-out">Jump to a section</h3><nav class="outline" aria-labelledby="a11y-out" data-outline></nav></section>
<section class="ag" aria-labelledby="a11y-sc"><h3 class="lab" id="a11y-sc">Keyboard shortcuts</h3><dl class="sc">{sc}</dl></section>
<p class="t-sm">This site also works with your own screen reader (VoiceOver, NVDA, JAWS, TalkBack): landmarks, a skip link, real headings, labelled controls and no keyboard traps.</p>
</div>
<div class="ft"><button class="btn btn-ink" type="button" data-a11y-reset>Reset all settings</button><p>Saved on this device only. No cookies, no tracking.</p></div>
</dialog>'''

def settings3(page):
    S = C[LANG]["settings"]
    langs = "".join(f'<a class="btn {"btn-ink" if l == LANG else "btn-line"} btn-sm" href="{url(l, page)}" hreflang="{LOC[l]}" lang="{LOC[l]}"{" aria-current=\"true\"" if l == LANG else ""}>{"English" if l == "en" else "Português"}</a>' for l in LANGS)
    langs += f'</div></fieldset><fieldset><legend>{e(T("Design"))}</legend><div class="row"><a class="btn btn-ink btn-sm" href="{url(LANG, page)}" aria-current="true">2.1</a><a class="btn btn-line btn-sm" href="/v2{url(LANG, page)}">{e(T("2.0, vibrant"))}</a>'
    return f'''<dialog class="settings" id="settings" aria-labelledby="settings-h">
<header><h2 id="settings-h">{e(S["title"])}</h2><button class="x" type="button" data-close aria-label="{e(M["close"])}">×</button></header>
<form>
<fieldset><legend>{e(S["language"])}</legend><div class="row">{langs}</div></fieldset>
{seg("theme", [("light", S["light"]), ("dark", S["dark"]), ("system", S["system"])], S["theme"])}
<p class="t-sm">{e(S["note"])} {e(T("More options, including audio reading, are in the accessibility panel (bottom left, Alt+A)."))} <span id="settings-live" role="status" aria-live="polite"></span></p>
</form>
</dialog>''' + a11y3()


def menu(page):
    items = "".join(f'<li><a href="{url(LANG, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(L["nav"][p])}</a></li>' for p in ["home"] + NAV + ["audit"])
    return f'''<dialog class="menu" id="menu" aria-label="{e(M["menu"])}">
<div class="menu-top"><a class="logo" href="{url(LANG, "home")}" aria-label="Unicorn Factory Lisboa">{LOGO}</a><button class="x" type="button" data-close aria-label="{e(M["close"])}">×</button></div>
<nav aria-label="{e(M["menu"])}"><ol>{items}</ol></nav>
<p class="menu-alt"><a href="{url(OTHER(), page)}" hreflang="{LOC[OTHER()]}" lang="{LOC[OTHER()]}">{"English" if LANG == "pt" else "Português"}</a> · <a href="/v2{url(LANG, page)}">{e(T("Vibrant design 2.0"))}</a></p>
<p><a class="btn btn-pink" href="{url(LANG, "programs")}#open">See what's open {ARW}</a></p>
</dialog>'''

FOOT_COLS = [
    ("Start here", [("incubation", "Incubation"), ("programs", "Programs and deadlines"), ("hubs", "Sector hubs"), ("education", "Education")]),
    ("Explore", [("startups", "Startup directory"), ("events", "Events"), ("about", "About and contacts"), ("audit", "The audit")]),
]
def footer(page):
    cols = "".join(f'<div><h2>{e(t)}</h2><ul>' + "".join(f'<li><a href="{url(LANG, p)}">{e(n)}</a></li>' for p, n in items) + "</ul></div>" for t, items in FOOT_COLS)
    return f'''<footer class="foot" id="footer">
<div class="wrap foot-top">
<div class="foot-brand"><a class="logo" href="{url(LANG, "home")}" aria-label="Unicorn Factory Lisboa">{LOGO}</a><p>The City of Lisbon's startup platform, redesigned as an open proposal. Incubation from €90 a month, a global scaleup program, six sector hubs and 500 startups.</p>
<p class="soc"><a href="https://unicornfactorylisboa.com/">Official site ↗</a> <a href="https://luma.com/user/unicornflisboa">Luma ↗</a> <a href="{REPO}">GitHub ↗</a></p></div>
{cols}
<div><h2>{e(L["footer"]["contact"])}</h2><ul><li><a href="mailto:hello@unicornfactorylisboa.com">hello@unicornfactorylisboa.com</a></li><li><a href="mailto:education@unicornfactorylisboa.com">education@unicornfactorylisboa.com</a></li><li><a href="{osm("Av. Infante Dom Henrique 143, 1950-406 Lisboa")}">Av. Infante Dom Henrique 143<br>1950-406 Lisboa ↗</a></li></ul></div>
</div>
<div class="wrap foot-legal">
<p>{e(L["footer"]["disclaimer"])}</p>
<p>{e(T(CREDITS))} {e(L["footer"]["trademark"])}</p>
<p>v{VERSION} · {e(T("Built 13 December 2026"))} · <a href="{url(OTHER(), page)}" hreflang="{LOC[OTHER()]}" lang="{LOC[OTHER()]}">{"Versão em inglês" if LANG == "pt" else "Versão portuguesa"}</a> · <a href="/v2{url(LANG, page)}">{e(T("Vibrant design 2.0"))}</a> · <a href="{REPO}">{e(T("Source on GitHub"))}</a></p>
</div>
</footer>
</body>
</html>'''

def page(pg, title, desc, body, ld=()):
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": absu(LANG, "home")}]}
    if pg != "home": crumbs["itemListElement"].append({"@type": "ListItem", "position": 2, "name": L["nav"][pg], "item": absu(LANG, pg)})
    return head(pg, title, desc, list(ld) + [crumbs]) + header(pg) + f'<main id="main">{body}</main>' + footer(pg)

# ---------- components ----------
def hero(eyebrow, h1, lead, ctas, photo, alt, cls="", extra=""):
    return f'''<section class="hero {cls}" aria-labelledby="h1">
<div class="hero-bg">{pic(photo, alt, sizes="100vw", eager=True)}</div>
<div class="wrap hero-in"><div class="hero-txt"><p class="eyebrow">{e(eyebrow)}</p><h1 id="h1">{h1}</h1><p class="lead">{e(lead)}</p><div class="ctas">{ctas}</div></div>{extra}</div>
</section>'''

def sec_head(id_, eyebrow, h2, p="", side=""):
    pp = f'<p class="sub">{e(p)}</p>' if p else ""
    return f'<div class="sh"><div><p class="eyebrow">{e(eyebrow)}</p><h2 id="{id_}">{e(h2)}</h2>{pp}</div>{side}</div>'

def stats_bar(items, cls=""):
    lis = "".join(f'<li><b>{e(a)}</b><span>{e(c)}</span></li>' for a, c in items)
    return f'<section class="stats {cls}" aria-label="Key figures"><ul class="wrap">{lis}</ul></section>'

def deadline_card(name, fmt, where, end, link, fit):
    lg = PROGLOGO.get(name)
    lgh = f'<div class="dc-logo">{logo(lg, name)}</div>' if lg else f'<div class="dc-logo"><b>{e(name)}</b></div>'
    closed = datetime.datetime.fromisoformat(end) < datetime.datetime.fromisoformat(BUILD_DATE + "T00:00:00+00:00")
    return f'''<li class="dcard fit-item{" closed" if closed else ""}" data-fit="{fit}">{lgh}
<h3><a href="{e(link)}">{e(name)}<span class="vh">, apply (opens the program site)</span></a></h3><p class="fmt">{e(fmt)}</p><p class="where">{e(where)}</p>
<p class="cd" data-deadline="{end}"><span class="dot" aria-hidden="true"></span><span class="left">{e(fmt_date(end, LANG))}</span></p><p class="closes">{e(T("Closes {d}, 23:59 Lisbon time").replace("{d}", fmt_date(end, LANG)))}</p>
<span class="go" aria-hidden="true">Apply ↗</span></li>'''

def open_board(show_filter=True, compact=False):
    B = L["board"]; H = L["home"]
    dl = [r for r in BOARD if r[0] == "g_deadline"]
    cards = "".join(deadline_card(r[1], B.get(r[2], r[2]), B.get(r[3], r[3]), r[4], r[7], r[6]) for r in dl)
    groups = collections.OrderedDict()
    for r in BOARD:
        if r[0] == "g_deadline": continue
        if r[0] == "g_batch" and r[4]: continue  # winter batch already closed: shown on incubation page
        groups.setdefault(r[0], []).append(r)
    rest = ""
    for g, rows in groups.items():
        lis = ""
        for (grp, name, f, w, end, st, fit, link) in rows:
            nm = B.get(name, name); ext = "unicornfactorylisboa.com/contacts" not in link
            lis += f'<li class="fit-item" data-fit="{fit}"><a href="{e(link)}"><b>{e(nm)}</b><span>{e(B.get(f, f))}</span><span class="st">{e(B.get(st, st))}</span></a></li>'
        rest += f'<div class="og" data-fit-group><h3>{e(B[g])}</h3><ul class="ol">{lis}</ul></div>'
    chips = ""
    if show_filter:
        chips = f'<div class="chips" data-fit-filter="open-box" role="group" aria-labelledby="fit-l"><span class="lbl" id="fit-l">{e(H["board_fit"])}:</span>'
        chips += "".join(f'<button class="chip" type="button" data-fit="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(v)}</button>' for k, v in H["fit"].items())
        chips += '<span class="vh" role="status" aria-live="polite" data-fit-count></span></div>'
    return f'''<section class="sec" id="open" aria-labelledby="open-h"><div class="wrap">
{sec_head("open-h", "Live deadlines", "Open right now", "Three calls are closing. Countdowns update live; everything below them is open all year.")}
{chips}
<div id="open-box"><ul class="dcards" data-fit-group>{cards}</ul>{rest}</div>
</div></section>'''

def logo_wall(title="Built with Lisbon's biggest companies, funds and universities", eyebrow="Partners"):
    tiles = "".join(f'<li>{logo(f, "")}</li>' for f, n in PARTNERS)
    names = ", ".join(n for f, n in PARTNERS)
    half = len(PARTNERS) // 2
    row1 = "".join(f'<li>{logo(f, "")}</li>' for f, n in PARTNERS[:half]); row2 = "".join(f'<li>{logo(f, "")}</li>' for f, n in PARTNERS[half:])
    d1 = row1.replace("<li>", '<li class="d">'); d2 = row2.replace("<li>", '<li class="d">')
    return f'''<section class="sec partners" aria-labelledby="pt-h"><div class="wrap">
{sec_head("pt-h", eyebrow, title, "Corporates run pilots with incubated startups, funds sit on juries and universities send founders. A selection of the partners listed on the official site:", f'<button class="btn btn-line btn-sm" type="button" data-marquee-toggle aria-controls="mq" aria-pressed="false" data-pause="Pause logos" data-play="Play logos"><span>Pause logos</span></button>')}
<p class="vh">{e(names)}.</p>
</div>
<div class="mq" id="mq" aria-hidden="true"><ul class="mq-row">{row1}{d1}</ul><ul class="mq-row rev">{row2}{d2}</ul></div>
</section>'''

def awards_row():
    lis = "".join(f'<li>{logo(f, "")}<span>{e(cap)}</span></li>' for f, alt, cap in AWARDS)
    return f'<section class="awards" aria-labelledby="aw-h"><div class="wrap"><h2 id="aw-h" class="eyebrow">Recognised by</h2><ul>{lis}</ul></div></section>'

def quote_card(q, who, role, photo=None):
    ph = pic(photo, f"{who} speaking on stage", sizes="(max-width: 760px) 30vw, 160px") if photo else f'<span class="mono" aria-hidden="true">{e(who[:1])}</span>'
    return f'<figure class="qcard"><blockquote><p>{"«" if LANG == "pt" else "“"}{e(q)}{"»" if LANG == "pt" else "”"}</p></blockquote><figcaption>{ph}<span><b>{e(who)}</b><br>{e(role)}</span></figcaption></figure>'

def cta_band(h2, p, cta, href, photo, alt, ext=False):
    return f'''<section class="ctaband" aria-labelledby="cta-h"><div class="cb-bg">{pic(photo, alt, sizes="100vw")}</div><div class="wrap cb-in"><h2 id="cta-h">{e(h2)}</h2><p>{e(p)}</p><div class="ctas">{btn(cta, href, "btn-pink", ext)}</div></div></section>'''

def org_ld():
    return b.org_ld(LANG)

# ---------- pages ----------
def p_home():
    H = L["home"]
    gsu = BOARD[0]
    nextcard = f'''<aside class="hero-card" aria-labelledby="hc-h"><p class="eyebrow">Next deadline</p><h2 id="hc-h">{logo("prog-gsu", "Global ScalingUp", "lg lg-inv")}</h2><p class="cd" data-deadline="{gsu[4]}"><span class="dot" aria-hidden="true"></span><span class="left">{e(fmt_date(gsu[4], LANG))}</span></p><p class="t-sm">Six months, four ecosystems: Europe, MENA, the US and Brazil.</p><a class="btn btn-pink btn-sm" href="{gsu[7]}">Apply on F6S {EXT}</a></aside>'''
    hr = hero("The City of Lisbon's startup platform", 'It’s only a myth<br><span class="hl">until you make it.</span>',
              "Incubation from €90 a month with no equity, a global scaleup program and six sector hubs, run from a 19th-century army bakery in Beato.",
              btn("See what's open", "#open", "btn-pink") + btn("Is incubation for me?", url(LANG, "incubation") + "#stage", "btn-glass"),
              "silos", "The Unicorn Factory Lisboa silos in Beato, painted with a giant pink 'unicorn' banner", "hero-home", nextcard)
    st = stats_bar([("+1,000", "startups supported since 2012"), ("+€1B", "raised by those startups"), ("+6,000", "jobs created"), ("+40", "nationalities"), ("0%", "equity taken")])
    aud = [("Founder", "I have an idea or an MVP", "Incubation from €90 a month: mentors, 150 investors, 20 corporate partners. Join online, no company needed.", "incubation", "cowork", "Founders working at laptops in the Beato coworking hall"),
           ("Scaleup", "I've raised and want to go global", "Global ScalingUp: one cohort across four ecosystems for six months, plus thematic calls with industry.", "programs", "awards", "The stage of the Unicorn Factory Lisboa Entrepreneurship Awards 2025"),
           ("Corporate or investor", "I want to work with startups", "Run a pilot, sponsor a challenge, sit on a jury or join a sector hub as a partner.", "hubs", "greenhub", "A crowd at the greenhub launch, listening to a speaker"),
           ("Student or school", "I'm 8 to 18+, or I teach", "My First Startup, the Innovation Summer School, Future Innovators and a program for teachers.", "education", "future", "A wall in Beato painted with the words 'The future is here'")]
    cards = "".join(f'<li class="acard">{pic(ph, alt, sizes="(max-width: 760px) 100vw, 25vw")}<div><p class="eyebrow">{e(k)}</p><h3><a href="{url(LANG, pg)}">{e(t)}</a></h3><p>{e(p)}</p><span class="go" aria-hidden="true">{e(L["nav"][pg])} →</span></div></li>' for k, t, p, pg, ph, alt in aud)
    who = f'<section class="sec" aria-labelledby="who-h"><div class="wrap">{sec_head("who-h", "Start here", "Where do you fit?", "Four doors, depending on where you are. Each one goes straight to the page with prices, dates and the application link.")}<ul class="acards">{cards}</ul></div></section>'
    # history
    hist = f'''<section class="sec hist" aria-labelledby="hi-h"><div class="wrap hist-in">
<div class="hist-ph"><figure class="ph-a">{pic("bakery1917", "Archive photo, 1917: workers inside the Manutenção Militar bread factory", sizes="(max-width: 760px) 100vw, 30vw")}<figcaption>1917 · The army bread factory</figcaption></figure>
<figure class="ph-b">{pic("fire", "Today: sparks fly over a crowd at a night event in the same halls", sizes="(max-width: 760px) 100vw, 30vw")}<figcaption>Today · The same halls, full of founders</figcaption></figure></div>
<div class="hist-txt"><p class="eyebrow">Since 1897</p><h2 id="hi-h">The factory still works</h2><p>{e(H["t_text"])}</p><p>{btn("Read the story", url(LANG, "about"), "btn-ink")}</p></div>
</div></section>'''
    # hubs
    hl = L["hubs"]["list"]
    hcards = ""
    for key, col, ph, addr, partners, site in HUBS:
        name, tag, p = hl[key]; lg, tone = HUBLOGO[key]; hp, halt = HUBPIC[key]
        hcards += f'<li class="hcard">{pic(hp, halt, sizes="(max-width: 760px) 100vw, 33vw")}<div><span class="hl-logo {tone}">{logo(lg, "")}</span><h3><a href="{url(LANG, "hubs")}#hub-{key}">{e(name)}</a></h3><p>{e(tag)}</p></div></li>'
    hubs = f'<section class="sec sec-ink" aria-labelledby="hb-h"><div class="wrap">{sec_head("hb-h", "Six hubs, one membership", "Pick your industry floor", "Sector communities from Rossio to Alvalade. Join one from €50 a month and you get the initiatives of all six.", btn("All hubs", url(LANG, "hubs"), "btn-line-w btn-sm"))}<ul class="hcards">{hcards}</ul></div></section>'
    # startups
    act = [s for s in STARTUPS if s["e"] == "ativa" and s.get("l") and s.get("b")]
    pick = act[::max(1, len(act) // 12)][:12]
    sl = "".join(f'<li><img src="{e(s["l"])}" alt="" width="64" height="64" loading="lazy" decoding="async" referrerpolicy="no-referrer"><div><b>{e(s["n"])}</b><span>{e(blurb(s))}</span></div></li>' for s in pick)
    starts = f'<section class="sec" aria-labelledby="mf-h"><div class="wrap">{sec_head("mf-h", "Made in the factory", "260 startups in the program right now", H["made_p"], btn("Search all 500", url(LANG, "startups"), "btn-ink btn-sm"))}<ul class="scards">{sl}</ul></div></section>'
    # quotes
    I = L["incubation"]; q1, q2 = I["quotes"]
    quotes = f'<section class="sec sec-cream" aria-labelledby="qt-h"><div class="wrap">{sec_head("qt-h", "Founders", "In their words")}<div class="qcards">{quote_card(H["quote"], H["quote_who"], H["quote_role"], "goncalo")}{quote_card(q1[0], q1[1], q1[2], "vicente")}{quote_card(q2[0], q2[1], q2[2])}</div></div></section>'
    # events
    evs = sorted(EVENTS, key=lambda x: x["starts_at"])
    now = datetime.datetime.fromisoformat(BUILD_DATE + "T12:00:00+00:00")
    up = [x for x in evs if datetime.datetime.fromisoformat(x["ends_at"]) >= now][:3]
    V = L["events"]
    ec = "".join(event_card(x) for x in up)
    events = f'<section class="sec" aria-labelledby="ev-h"><div class="wrap">{sec_head("ev-h", "On stage", "Coming up this month", "Demo days, community lunches and workshops. Most are free; registration is on Luma.", btn("All events", url(LANG, "events"), "btn-ink btn-sm"))}<ul class="ecards">{ec}</ul></div></section>'
    cta = cta_band("Your startup, our city", "Four incubation intakes a year, sector calls all year round and six hubs that accept members any day.", "See what's open", url(LANG, "programs") + "#open", "street", "The Beato silos at the end of a cobbled street")
    web = {"@context": "https://schema.org", "@type": "WebSite", "name": M["site"], "url": absu(LANG, "home"), "inLanguage": LOC[LANG]}
    body = hr + st + awards_row() + who + open_board() + logo_wall() + hist + hubs + starts + quotes + events + cta
    return page("home", H["title"], H["desc"], body, [org_ld(), web])

def event_card(x, past=False):
    V = L["events"]; k, loc = EVKEY[x["url"]]; nm, fmt, ds = V["ev"][k]
    ics = e(json.dumps({"id": x["id"], "s": x["starts_at"], "e": x["ends_at"], "n": nm, "l": loc, "u": x["url"], "f": k}, ensure_ascii=False))
    d = datetime.datetime.fromisoformat(x["starts_at"])
    act = "" if past else f'<div class="ec-act"><a class="btn btn-ink btn-sm" href="{x["url"]}">{e(V["register"])}<span class="vh">: {e(nm)}</span> {EXT}</a><button class="btn btn-line btn-sm" type="button" data-ics="{ics}">{e(V["ics"])}<span class="vh">: {e(nm)}</span></button></div>'
    return f'''<li class="ecard{" past" if past else ""}"><div class="ec-img"><img src="{e(x["image_url_pequena"])}" alt="" width="800" height="800" loading="lazy" decoding="async" referrerpolicy="no-referrer"><span class="date"><b>{d.day}</b>{d:%b}</span></div>
<div class="ec-body"><p class="eyebrow">{e(fmt)}</p><h3>{e(nm)}</h3><p class="meta">{e(fmt_date(x["starts_at"], LANG, True))} · {e(evloc(loc))}</p><p>{e(ds)}</p>{act}</div></li>'''

def p_programs():
    P = L["programs"]
    hr = hero("Programs and deadlines", "Every stage,<br><span class=\"hl\">one city.</span>", P["lead"], btn("Jump to open calls", "#open", "btn-pink"), "awards", "The stage of the Unicorn Factory Lisboa Entrepreneurship Awards 2025", "hero-sm")
    # active programs detail
    act = ""
    for i, k in enumerate(["gsu", "mc", "fstt"]):
        name, tag, p, partners, cta, href, _ = L["active"][k]; r = BOARD[i]
        act += f'''<article class="pcard" aria-labelledby="pc-{k}"><div class="pc-logo">{logo(PROGLOGO[name], name)}</div><div class="pc-body"><p class="eyebrow">{e(tag)}</p><h3 id="pc-{k}">{e(name)}</h3><p>{e(p)}</p><dl><dt>{e(P["partners"])}</dt><dd>{e(partners)}</dd><dt>{e(P["closes"])}</dt><dd data-deadline="{r[4]}">{e(fmt_date(r[4], LANG))} · <span class="left">{e(fmt_date(r[4], LANG))}</span></dd></dl>{btn(cta, href, "btn-ink", True)}</div></article>'''
    active = f'<section class="sec sec-cream" aria-labelledby="ac-h"><div class="wrap">{sec_head("ac-h", "Closing soon", "The three open calls, in detail")}<div class="pcards">{act}</div></div></section>'
    ts = stats_bar([tuple(x) for x in P["thematic_stats"]], "stats-light")
    steps = "".join(f'<li><span class="n">{i+1}</span><h3>{e(a)}</h3><p>{e(c)}</p></li>' for i, (a, c) in enumerate(P["how"]))
    how = f'<section class="sec" aria-labelledby="how-h"><div class="wrap">{sec_head("how-h", "Thematic programs", P["how_h"], P["thematic_p"])}<ol class="steps">{steps}</ol></div></section>'
    stt = {"open": ("Open", "ok"), "closed": ("Closed", "off"), "progress": ("In progress", "mid")}
    past = ""
    for name, key, partners, status, href in THEMATIC:
        lab, cls = stt[status]
        nm = f'<a href="{e(href)}">{e(name)}<span class="vh"> (program site)</span></a>' if href else e(L["thematic"].get(key + "_n", name))
        past += f'<li class="tcard"><span class="badge b-{cls}">{lab}</span><h3>{nm}</h3><p>{e(L["thematic"][key])}</p><p class="t-sm soft">{e(P["partners"])}: {e(partners)}</p></li>'
    pastsec = f'<section class="sec sec-cream" aria-labelledby="pe-h"><div class="wrap">{sec_head("pe-h", "Archive", "Every thematic program so far")}<ul class="tcards">{past}</ul></div></section>'
    q = f'<section class="sec" aria-labelledby="pq-h"><h2 id="pq-h" class="vh">A founder on From Start to Table</h2><div class="wrap narrow">{quote_card(P["fstt_quote"], P["fstt_who"], P["fstt_role"])}</div></section>'
    evs = [{"@context": "https://schema.org", "@type": "Event", "name": L["active"][k][0] + " — applications", "startDate": BUILD_DATE, "endDate": BOARD[i][4][:10], "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled", "location": {"@type": "VirtualLocation", "url": BOARD[i][7]}, "organizer": {"@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/"}} for i, k in enumerate(["gsu", "mc", "fstt"])]
    cta = cta_band("Missed one? The next one's soon", P["close_p"], "See the hubs", url(LANG, "hubs"), "street", "The Beato silos at the end of a cobbled street")
    body = hr + open_board() + active + ts + how + pastsec + logo_wall("Programs are built with industry", "Partners") + q + cta
    return page("programs", P["title"], P["desc"], body, evs)

def p_incubation():
    I = L["incubation"]
    price = '<aside class="hero-card price" aria-label="Price"><p class="eyebrow">Membership</p><p class="big">€90<small>/month + VAT</small></p><ul class="ticks"><li>0% equity</li><li>€120 one-off enrolment</li><li>12-month minimum</li><li>Online from anywhere</li></ul></aside>'
    hr = hero("Incubation program", '€90 a month.<br><span class="hl">No equity.</span>', I["lead"], btn(I["cta"], APPLY_INC, "btn-pink", True) + btn("Build your cost", "#cost", "btn-glass"), "cowork", "Founders working at laptops in the Beato coworking hall", "", price)
    st = I["stages"]
    links = {"idea": "https://academia.futureinnovators.pt/", "preseed": APPLY_INC, "seed": APPLY_INC, "series": "https://global-scalingup.unicornfactorylisboa.com/"}
    btns = "".join(f'<button type="button" data-stage="{k}" aria-pressed="{"true" if k == "preseed" else "false"}" aria-controls="verdict"><b>{e(v[0])}</b><span>{e(v[1])}</span></button>' for k, v in st.items())
    tpls = "".join(f'<template id="v-{k}"><h3>{e(v[2])}</h3><p>{e(v[3])}</p><a class="btn btn-ink" href="{links[k]}">{e(v[4])} {EXT}</a></template>' for k, v in st.items())
    pv = st["preseed"]
    stage = f'''<section class="sec" id="stage" aria-labelledby="stage-h"><div class="wrap">{sec_head("stage-h", "Two-click check", I["stage_h"], I["stage_p"])}
<div class="stager"><div class="stages" data-stages role="group" aria-label="{e(I["stage_h"])}">{btns}</div>
<div class="verdict" id="verdict" data-tone="preseed" aria-live="polite"><h3>{e(pv[2])}</h3><p>{e(pv[3])}</p><a class="btn btn-ink" href="{APPLY_INC}">{e(pv[4])} {EXT}</a></div></div>{tpls}</div></section>'''
    cad = "".join(f'<li><p class="eyebrow">{e(a)}</p><h3>{e(c)}</h3><p>{e(d)}</p></li>' for a, c, d in I["cadence"])
    gets = "".join(f'<li><h3>{e(a)}</h3><p>{e(c)}</p></li>' for a, c in I["gets"])
    get = f'''<section class="sec sec-cream" aria-labelledby="get-h"><div class="wrap">{sec_head("get-h", "The program", "What you get")}
<ol class="cadence">{cad}</ol><ul class="gets">{gets}</ul></div></section>'''
    calc = f'''<section class="sec" id="cost" aria-labelledby="cost-h"><div class="wrap">{sec_head("cost-h", "Cost builder", I["cost_h"], I["cost_p"])}
<div class="calc"><form id="cost-form">
<fieldset><legend>{e(I["ws"])}</legend><div class="opt">
<label><input type="radio" name="ws" value="none" checked><span><b>{e(I["ws_none"])}</b><span class="t-sm">{e(I["ws_none_d"])}</span></span><span class="pr">+0 €</span></label>
<label><input type="radio" name="ws" value="desk"><span><b>{e(I["ws_desk"])}</b><span class="t-sm">{e(I["ws_desk_d"])}</span></span><span class="pr">+100 €</span></label>
<label><input type="radio" name="ws" value="office"><span><b>{e(I["ws_office"])}</b><span class="t-sm">{e(I["ws_office_d"])}</span></span><span class="pr">+260 €</span></label>
</div></fieldset>
<fieldset id="seat-row" hidden><legend>{e(I["seats"])}</legend><div class="stepper"><button type="button" data-seat="-1" aria-label="{e(I["seat_less"])}">−</button><output id="seats-out" aria-live="polite">1</output><button type="button" data-seat="1" aria-label="{e(I["seat_more"])}">+</button></div></fieldset>
<label class="toggle"><input type="checkbox" id="vat"> {e(I["vat"])}</label>
</form>
<div class="out" aria-live="polite"><p class="total" id="t-month">90 €</p><p>{e(I["per_month"])}, <span id="t-vat">{e(L["js"]["exVat"])}</span></p>
<dl><dt>{e(I["membership"])}</dt><dd id="t-base">90 €</dd><dt>{e(I["workspace"])}</dt><dd id="t-ws">0 €</dd><dt>{e(I["enrolment"])}</dt><dd id="t-enrol">120 €</dd><dt>{e(I["first_year"])}</dt><dd id="t-year">1200 €</dd></dl>{btn("Apply on the portal", APPLY_INC, "btn-pink", True)}</div></div></div></section>'''
    bt = "".join(f'<li class="batch" data-apply-month="{m}"><h3>{e(n)}</h3><p><b>{e(a)}</b><br>{e(s)}</p><span class="badge b-ok" hidden>{e(I["batch_next"])}</span></li>' for (n, a, s, m) in I["batches"])
    batches = f'<section class="sec sec-ink" aria-labelledby="b-h"><div class="wrap">{sec_head("b-h", "Calendar", "Four intakes a year", "The Winter batch closed on 1 December. The next one to apply for is highlighted.")}<ul class="batches">{bt}</ul></div></section>'
    crit = "".join(f'<li><h3>{e(a)}</h3><p>{e(c)}</p></li>' for a, c in I["criteria"])
    steps = "".join(f'<li><span class="n">{i+1}</span><h3>{e(a)}</h3><p>{e(c)}</p></li>' for i, (a, c) in enumerate(I["steps"]))
    prep = "".join(f"<li>{e(x)}</li>" for x in I["prep"]); tips = "".join(f"<li>{e(x)}</li>" for x in I["tips"])
    criteria = f'''<section class="sec" aria-labelledby="cr-h"><div class="wrap">{sec_head("cr-h", "Selection", I["criteria_h"], I["criteria_note"])}<ul class="gets crit">{crit}</ul></div></section>
<section class="sec sec-cream" aria-labelledby="sp-h"><div class="wrap">{sec_head("sp-h", "Process", I["steps_h"])}<ol class="steps">{steps}</ol>
<div class="prep"><div><h3>{e(I["prep_h"])}</h3><ul class="ticks">{prep}</ul></div><div><h3>{e(I["tips_h"])}</h3><ul class="ticks">{tips}</ul></div></div></div></section>'''
    q1, q2 = I["quotes"]
    quotes = f'<section class="sec" aria-labelledby="iq-h"><div class="wrap">{sec_head("iq-h", "Founders", "From the program")}<div class="qcards two">{quote_card(q1[0], q1[1], q1[2], "vicente")}{quote_card(q2[0], q2[1], q2[2])}</div></div></section>'
    faq = "".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q, a in I["faq"])
    faqsec = f'<section class="sec sec-cream" aria-labelledby="faq-h"><div class="wrap narrow">{sec_head("faq-h", "FAQ", I["faq_h"])}<div class="faq">{faq}</div></div></section>'
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in I["faq"]]}
    offer = {"@context": "https://schema.org", "@type": "Service", "name": "Incubation Program — Unicorn Factory Lisboa", "provider": {"@type": "Organization", "name": "Unicorn Factory Lisboa"}, "areaServed": "Worldwide", "offers": {"@type": "Offer", "price": "90", "priceCurrency": "EUR", "description": "€90 + VAT per month, 12-month minimum, €120 enrolment fee", "url": APPLY_INC}}
    cta = cta_band("Spring batch: apply by February", I["close_p"], I["close_cta"], APPLY_INC, "fire", "Sparks fly over a crowd at a night event in the old bakery halls", True)
    st = stats_bar([("200", "mentors on the bench"), ("150", "investors in the network"), ("20", "corporate partners"), ("250", "active startups")])
    body = hr + st + stage + get + calc + batches + criteria + quotes + faqsec + cta
    return page("incubation", I["title"], I["desc"], body, [faq_ld, offer])

def p_hubs():
    Hh = L["hubs"]
    hr = hero("Six innovation hubs", 'Six hubs.<br><span class="hl">One pass.</span>', Hh["lead"], btn("Compare memberships", "#tiers", "btn-pink") + btn("Become a member", "https://tally.so/r/mZB1Mo", "btn-glass", True), "street", "The Beato silos at the end of a cobbled street", "hero-sm")
    rows = ""
    for i, (key, col, ph, addr, partners, site) in enumerate(HUBS):
        name, tag, p = Hh["list"][key]; lg, tone = HUBLOGO[key]; hp, halt = HUBPIC[key]
        maplink = f'<a href="{osm(addr)}">{e(haddr(key, addr))} ↗<span class="vh"> ({e(T("map"))})</span></a>' if addr else e(Hh["no_address"])
        prt = f'<dt>{e(Hh["partners"])}</dt><dd>{e(hpartners(key, partners))}</dd>' if key != "beato" else ""
        rows += f'''<article class="hub{" flip" if i % 2 else ""}" id="hub-{key}" aria-labelledby="hub-{key}-h"><div class="hub-ph">{pic(hp, halt, sizes="(max-width: 760px) 100vw, 50vw")}</div>
<div class="hub-txt"><span class="hl-logo {tone}">{logo(lg, "")}</span><p class="eyebrow">{e(tag)}</p><h3 id="hub-{key}-h">{e(name)}</h3><p>{e(p)}</p><dl><dt>{e(Hh["address"])}</dt><dd>{maplink}</dd>{prt}</dl>{btn(Hh["visit"], site, "btn-ink", True)}</div></article>'''
    hubs = f'<section class="sec" aria-labelledby="hl-h"><div class="wrap">{sec_head("hl-h", "The network", "Pick your industry floor")}<div class="hubs">{rows}</div></div></section>'
    inside = "".join(f'<li><h3>{e(a)}</h3><p>{e(c)}</p></li>' for a, c in Hh["inside"])
    ins = f'<section class="sec sec-cream" aria-labelledby="in-h"><div class="wrap">{sec_head("in-h", "Membership", Hh["inside_h"])}<ul class="gets">{inside}</ul></div></section>'
    tiers = f'''<section class="sec" id="tiers" aria-labelledby="tiers-h"><div class="wrap">{sec_head("tiers-h", "Pricing", Hh["tiers_h"], Hh["tiers_p"])}
<div class="tiers"><div class="tier"><p class="eyebrow">Immersion</p><p class="big">€50<small>/month + VAT</small></p><p>{e(Hh["tier_a_d"])}</p>{btn("Join as Immersion", "https://tally.so/r/mZB1Mo", "btn-ink", True)}</div>
<div class="tier hi"><p class="eyebrow">Catalyst</p><p class="big">€100<small>/month + VAT</small></p><p>{e(Hh["tier_b_d"])}</p>{btn("Join as Catalyst", "https://tally.so/r/mZB1Mo", "btn-pink", True)}</div></div></div></section>'''
    places = []
    for key, col, ph, addr, partners, site in HUBS:
        if not addr: continue
        a = addr.split(",")
        places.append({"@context": "https://schema.org", "@type": "Place", "name": Hh["list"][key][0], "url": site, "address": {"@type": "PostalAddress", "streetAddress": a[0], "addressLocality": "Lisboa", "addressCountry": "PT"}})
    cta = cta_band("One membership, six doors", Hh["close_p"], Hh["close_cta"], "https://tally.so/r/mZB1Mo", "fire", "Sparks fly at a night event inside the old bakery halls", True)
    body = hr + hubs + ins + tiers + logo_wall("Hub partners", "Industry") + cta
    return page("hubs", Hh["title"], Hh["desc"], body, places)

def p_startups():
    S = L["startups"]
    hr = hero("Startup directory", '500 companies<br><span class="hl">made in Lisbon.</span>', S["lead"], btn(S["cta"], "#dir-tools", "btn-pink"), "awards", "The stage of the Unicorn Factory Lisboa Entrepreneurship Awards 2025", "hero-sm")
    inds = collections.Counter(i for s in STARTUPS for i in s["i"]); ctry = collections.Counter(s["c"] for s in STARTUPS if s["c"])
    iopt = "".join(f'<option value="{e(i.replace(" ", "_"))}">{e(iname(i))} ({n})</option>' for i, n in sorted(inds.items(), key=lambda x: norm(iname(x[0]))))
    copt = "".join(f'<option value="{e(c)}">{e(cname(c))} ({n})</option>' for c, n in sorted(ctry.items(), key=lambda x: norm(cname(x[0]))))
    tools_ = f'''<div class="dir-tools" id="dir-tools">
<label for="q">{e(S["search"])}<input id="q" type="search" placeholder="{e(S["search_ph"])}" autocomplete="off" enterkeyhint="search"></label>
<label for="fi">{e(S["industry"])}<select id="fi"><option value="">{e(S["any_industry"])}</option>{iopt}</select></label>
<label for="fc">{e(S["country"])}<select id="fc"><option value="">{e(S["any_country"])}</option>{copt}</select></label>
<label for="fs">{e(S["status"])}<select id="fs"><option value="">{e(S["any_status"])}</option><option value="ativa">{e(S["active"])}</option><option value="alumni">{e(S["alumni"])}</option></select></label></div>
<div class="dir-count"><b id="dir-n" role="status" aria-live="polite">{e(L["js"]["companies"].replace("{n}", str(len(STARTUPS))))}</b><button class="btn btn-line btn-sm" type="button" id="dir-reset">{e(S["reset"])}</button></div>'''
    lis = ""
    for i, s in enumerate(sorted(STARTUPS, key=lambda x: x["n"].lower())):
        bl = blurb(s)
        key = norm(" ".join([s["n"], bl, s.get("b") or "", s["c"] or "", cname(s["c"]) if s["c"] else "", " ".join(s["i"]), " ".join(iname(x) for x in s["i"])]))
        lg = f'<img class="lg" src="{e(s["l"])}" alt="" width="56" height="56" loading="lazy" decoding="async" referrerpolicy="no-referrer">' if s.get("l") else f'<span class="mono" aria-hidden="true">{e(s["n"][:1].upper())}</span>'
        nm = f'<a href="{e(s["w"])}" rel="noopener nofollow">{e(s["n"])}<span class="vh"> ({e(S["website"])})</span></a>' if s.get("w") else e(s["n"])
        status = S["active"] if s["e"] == "ativa" else S["alumni"]
        hid = " hidden" if i >= 60 else ""
        lis += f'<li data-k="{e(key)}" data-i="{e(" ".join(x.replace(" ", "_") for x in s["i"]))}" data-c="{e(s["c"] or "")}" data-s="{s["e"]}"{hid}><div class="sc-top">{lg}<span class="badge {"b-ok" if s["e"] == "ativa" else "b-off"}">{e(status)}</span></div><h3>{nm}</h3><p>{e(bl)}</p><p class="tg">{e(", ".join(iname(x) for x in s["i"]))} · {e(cname(s["c"]) if s["c"] else S["no_country"])}</p></li>'
    top_i = inds.most_common(8); mx = top_i[0][1]
    bars_i = "".join(f'<li><span>{e(iname(i))}</span><span class="b" data-w="{round(n/mx*100)}"></span><span class="n">{n}</span></li>' for i, n in top_i)
    top_c = ctry.most_common(8); mxc = top_c[0][1]
    bars_c = "".join(f'<li><span>{e(cname(c))}</span><span class="b" data-w="{round(n/mxc*100)}"></span><span class="n">{n}</span></li>' for c, n in top_c)
    st = stats_bar([("500", "companies listed"), ("260", "in the program now"), ("240", "alumni"), ("30", "countries")])
    dirsec = f'<section class="sec" aria-labelledby="dir-h"><div class="wrap">{sec_head("dir-h", "Directory", "Search every startup")}{tools_}<ul class="dir" id="dir">{lis}</ul><p class="empty" id="dir-empty" hidden>{e(S["empty"])}</p><p class="more"><button class="btn btn-ink" type="button" id="more">{e(S["more"])}</button></p></div></section>'
    stats = f'<section class="sec sec-cream" aria-labelledby="sx-h"><div class="wrap">{sec_head("sx-h", "The data", "Sectors and countries")}<div class="cols2"><div><h3>{e(S["sectors_h"])}</h3><ul class="bars">{bars_i}</ul></div><div><h3>{e(S["countries_h"])}</h3><ul class="bars">{bars_c}</ul></div></div><p class="t-sm soft">{e(S["data_note"])}</p></div></section>'
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": "500 companies", "numberOfItems": len(STARTUPS)}
    return page("startups", S["title"], S["desc"], hr + st + dirsec + stats, [il])

def p_events():
    V = L["events"]
    evs = sorted(EVENTS, key=lambda x: x["starts_at"])
    now = datetime.datetime.fromisoformat(BUILD_DATE + "T12:00:00+00:00")
    up = [x for x in evs if datetime.datetime.fromisoformat(x["ends_at"]) >= now]; past = [x for x in evs if x not in up]
    nx = up[0]; k, loc = EVKEY[nx["url"]]; nm, fmt, ds = V["ev"][k]
    ics = e(json.dumps({"id": nx["id"], "s": nx["starts_at"], "e": nx["ends_at"], "n": nm, "l": loc, "u": nx["url"], "f": k}, ensure_ascii=False))
    card = f'''<aside class="hero-card" aria-labelledby="nx-h"><p class="eyebrow">{e(V["next"])}</p><h2 id="nx-h">{e(nm)}</h2><p class="t-sm">{e(fmt_date(nx["starts_at"], LANG, True))} · {e(evloc(loc))}</p><p class="cd"><span class="dot" aria-hidden="true"></span>{e(V["starts_in"])} <span data-until="{nx["starts_at"]}">—</span></p>
<div class="ec-act"><a class="btn btn-pink btn-sm" href="{nx["url"]}">{e(V["register"])} {EXT}</a><button class="btn btn-line-w btn-sm" type="button" data-ics="{ics}">{e(V["ics"])}</button></div></aside>'''
    hr = hero("Events", 'On stage<br><span class="hl">this month.</span>', V["lead"], btn(V["cta"], "#line", "btn-pink"), "fire", "Sparks fly at a night event inside the old bakery halls", "", card)
    upc = "".join(event_card(x) for x in up); pc = "".join(event_card(x, True) for x in past)
    line = f'<section class="sec" id="line" aria-labelledby="ln-h"><div class="wrap">{sec_head("ln-h", "December 2026", V["upcoming"], "", btn(V["all"], "https://luma.com/user/unicornflisboa", "btn-ink btn-sm", True))}<ul class="ecards">{upc}</ul></div></section>'
    pasts = f'<section class="sec sec-cream" aria-labelledby="pa-h"><div class="wrap">{sec_head("pa-h", "Earlier this month", V["past"])}<ul class="ecards">{pc}</ul></div></section>' if past else ""
    ld = []
    for x in evs:
        k, loc = EVKEY[x["url"]]; online = loc == "Online"
        ld.append({"@context": "https://schema.org", "@type": "Event", "name": V["ev"][k][0], "description": V["ev"][k][2], "startDate": x["starts_at"], "endDate": x["ends_at"], "url": x["url"],
                   "eventAttendanceMode": "https://schema.org/" + ("OnlineEventAttendanceMode" if online else "OfflineEventAttendanceMode"), "eventStatus": "https://schema.org/EventScheduled",
                   "location": {"@type": "VirtualLocation", "url": x["url"]} if online else {"@type": "Place", "name": loc, "address": {"@type": "PostalAddress", "addressLocality": "Lisboa", "addressCountry": "PT"}},
                   "organizer": {"@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/"}})
    cta = cta_band("See you in Beato", V["close_p"], V["close_cta"], "https://luma.com/user/unicornflisboa", "arches", "The arched hall of the Beato Innovation District", True)
    return page("events", V["title"], V["desc"], hr + line + pasts + cta, ld)

def p_education():
    D = L["education"]
    hr = hero("Education", 'Start<br><span class="hl">young.</span>', D["lead"], btn(D["cta"], "#ages", "btn-pink"), "future", "A wall in Beato painted with the words 'The future is here'", "hero-sm")
    links = ["https://luma.com/j6ef7j1j", "https://unicornfactorylisboa.fillout.com/iss2027preregistrations", "https://academia.futureinnovators.pt/", None]
    cards = ""
    for (age, name, p, when, cta, st), link in zip(D["progs"], links):
        bt = btn(cta, link, "btn-ink", True) if link else f'<span class="badge b-off">{e(cta)}</span>'
        cards += f'<li class="agecard{" closed" if st == "closed" else ""}"><p class="age">{e(age)}</p><h3>{e(name)}</h3><p>{e(p)}</p><p class="meta">{e(when)}</p>{bt}</li>'
    ages = f'<section class="sec" id="ages" aria-labelledby="ag-h"><div class="wrap">{sec_head("ag-h", "By age", D["pick_h"])}<ul class="agecards">{cards}</ul></div></section>'
    st = stats_bar([tuple(x) for x in D["stats"]])
    how = "".join(f'<li><h3>{e(a)}</h3><p>{e(c)}</p></li>' for a, c in D["how"])
    hows = f'''<section class="sec sec-cream" aria-labelledby="eh-h"><div class="wrap hist-in"><div class="hist-ph one"><figure class="ph-a">{pic("rations", "Archive photo: women working on a production line at the Manutenção Militar", sizes="(max-width: 760px) 100vw, 40vw")}<figcaption>The Manutenção Militar production line. The halls have been a place of work and learning for more than a century.</figcaption></figure></div>
<div class="hist-txt"><p class="eyebrow">Method</p><h2 id="eh-h">{e(D["how_h"])}</h2><ul class="gets one">{how}</ul></div></div></section>'''
    unis = [("catolica-lisbon-2", "Católica Lisbon"), ("iseg-2", "ISEG"), ("nova-ims-2", "NOVA IMS"), ("nova-sbe-haddad-2", "Nova SBE Haddad Entrepreneurship Institute"), ("tecnico-ulisboa-2", "Técnico, Universidade de Lisboa"), ("eit-community-portugal-3", "EIT Community Portugal")]
    ul = "".join(f'<li>{logo(f, n)}</li>' for f, n in unis)
    uni = f'<section class="sec" aria-labelledby="un-h"><div class="wrap">{sec_head("un-h", "Academic partners", "With Lisbon's universities")}<ul class="lgrid">{ul}</ul></div></section>'
    ld = {"@context": "https://schema.org", "@type": "EducationalOrganization", "name": "Unicorn Factory Lisboa — Education", "email": "education@unicornfactorylisboa.com", "url": absu(LANG, "education")}
    cta = cta_band("Bring your school", D["close_p"], D["close_cta"], "mailto:education@unicornfactorylisboa.com", "cowork", "Founders working at laptops in the Beato coworking hall", True)
    return page("education", D["title"], D["desc"], hr + st + ages + hows + uni + cta, [ld])

def p_about():
    A = L["about"]
    hr = hero("About", 'From local<br><span class="hl">to global.</span>', A["lead"], btn(A["cta"], "#contact", "btn-pink"), "arches", "The arched hall of the Beato Innovation District filled with people", "hero-sm")
    photos = {"1897": ("bakery1917", "Archive photo, 1917: inside the army bread factory"), "2011": ("ovens", "Archive photo: the ovens of the bread factory"), "2016": ("silos-old", "Archive photo: the grain silos of the Manutenção Militar"),
              "2021": ("clock", "The clock building of the Manutenção Militar"), "2023": ("silos", "The silos painted with the pink 'unicorn' banner"), "2024": ("street", "The Beato silos at the end of a cobbled street")}
    tl = "".join(f'<li><figure>{pic(photos[y][0], photos[y][1], sizes="(max-width: 760px) 100vw, 33vw")}</figure><p class="yr">{e(y)}</p><p>{e(t)}</p></li>' for y, t in A["story"])
    story = f'<section class="sec" aria-labelledby="sy-h"><div class="wrap">{sec_head("sy-h", "1897 to today", "A factory, again", "", f"<a class=\"src\" href=\"https://www.beato.unicornfactorylisboa.com/sobre\">{e(A['story_src'])} ↗</a>")}<ol class="tline">{tl}</ol></div></section>'
    areas = "".join(f'<li><span class="n">{i+1:02d}</span><h3>{e(a)}</h3><p>{e(c)}</p></li>' for i, (a, c) in enumerate(A["areas"]))
    ar = f'<section class="sec sec-ink" aria-labelledby="ar-h"><div class="wrap">{sec_head("ar-h", "Mission", A["areas_h"])}<ul class="areas">{areas}</ul></div></section>'
    plan = f'<section class="sec" aria-labelledby="pl-h"><div class="wrap">{sec_head("pl-h", "The campus", "Beato Innovation District", "The south wing of the Manutenção Militar, on the riverside four kilometres east of Praça do Comércio.")}<figure class="plan">{pic("plan", "Illustrated plan of the Beato Innovation District campus and its buildings", sizes="100vw")}</figure></div></section>'
    cts = "".join(f'<li><h3>{e(a)}</h3><p><a href="mailto:{x}">{x}</a></p></li>' for a, x in A["contacts"])
    routes = "".join(f'<li><h3>{e(a)}</h3><p>{e(x)}</p><a href="https://unicornfactorylisboa.com/contacts/">Official contact page ↗<span class="vh">: {e(a)}</span></a></li>' for a, x in A["routes"])
    contact = f'''<section class="sec sec-cream" id="contact" aria-labelledby="ct-h"><div class="wrap">{sec_head("ct-h", "Contact", A["contact_h"])}
<ul class="gets two">{cts}</ul><p class="warn"><b>Heads-up:</b> {e(A["contact_note"])}</p><h3 class="sub-h">{e(A["routes_h"])}</h3><ul class="gets">{routes}</ul></div></section>'''
    cta = cta_band("Write to the team", A["close_p"], A["close_cta"], "mailto:hello@unicornfactorylisboa.com", "fire", "Sparks fly at a night event inside the old bakery halls", True)
    return page("about", A["title"], A["desc"], hr + awards_row() + story + ar + plan + contact + cta, [org_ld()])

def p_audit():
    U = L["audit"]
    pill = AUDIT["pillars"]
    score = f'<aside class="hero-card" aria-labelledby="sc-h"><p class="eyebrow" id="sc-h">{e(U["score_cap"])}</p><p class="big">{"43,3" if LANG == "pt" else "43.3"}<small>/100</small></p><ul class="pills">' + "".join(f'<li><span>{e(U["pillar_names"][k])}</span><b>{v["primary_score_out_of_100"]}</b></li>' for k, v in pill.items()) + "</ul></aside>"
    hr = hero("The audit", '43 out<br><span class="hl">of 100.</span>', U["lead"], btn(U["cta"], "#findings", "btn-pink") + btn("Full repo on GitHub", REPO, "btn-glass", True), "silos", "The Unicorn Factory Lisboa silos in Beato", "", score)
    models = [("Gemini 4 Neon", 42), ("Claude Opus 4.8", 45), ("GPT-5.4", 41), ("Grok 4.7", 45)]
    mb = "".join(f'<li><span>{e(m)}</span><span class="b" data-w="{v}"></span><span class="n">{v}</span></li>' for m, v in models)
    msec = f'<section class="sec" aria-labelledby="md-h"><div class="wrap">{sec_head("md-h", "Method", U["models_h"], U["models_p"])}<div class="cols2"><ul class="bars">{mb}</ul><div><p>{e(U["method"])}</p><p class="t-sm soft">{e(U["no_breach"])}</p></div></div></div></section>'
    cf = "".join(f'<li><span class="sev sev-{s.lower()}">{e(L["sev"][s])}</span><p>{e(t)}</p></li>' for s, t in U["content"])
    content = f'<section class="sec sec-cream" aria-labelledby="cf-h"><div class="wrap">{sec_head("cf-h", "Content", "Found while rebuilding", U["content_p"])}<ul class="flist">{cf}</ul></div></section>'
    trs = "".join(f'<tr><td class="id">{e(f["id"])}</td><td><span class="sev sev-{f["sev"]}">{e(L["sev"][f["sev"].capitalize()])}</span></td><td>{e(U["pillar_names"][f["pillar"]])}</td><td>{e(f["finding"])}</td><td>{e(f["fix"])}</td></tr>' for f in FINDINGS[LANG])
    sevc = collections.Counter(f["sev"] for f in FINDINGS[LANG])
    sst = stats_bar([(str(len(FINDINGS[LANG])), "findings in total"), (str(sevc["critical"]), "critical"), (str(sevc["high"]), "high"), (str(sevc["medium"]), "medium"), (str(sevc["low"]), "low")], "stats-light")
    table = f'''<section class="sec" id="findings" aria-labelledby="fd-h"><div class="wrap">{sec_head("fd-h", "Every finding", U["findings_h"])}<div class="tscroll" tabindex="0" role="region" aria-label="Findings table, scrolls sideways on small screens"><table class="ftable"><caption class="vh">{e(U["findings_h"])}</caption><thead><tr><th scope="col">{e(U["f_id"])}</th><th scope="col">{e(L["sev"]["label"])}</th><th scope="col">{e(U["f_pillar"])}</th><th scope="col">{e(U["f_finding"])}</th><th scope="col">{e(U["f_fix"])}</th></tr></thead><tbody>{trs}</tbody></table></div></div></section>'''
    fx = "".join(f'<li><span class="n">{i+1:02d}</span><h3>{e(a)}</h3><p>{e(c)}</p></li>' for i, (a, c) in enumerate(U["fixes"]))
    fixes = f'<section class="sec sec-ink" aria-labelledby="fx-h"><div class="wrap">{sec_head("fx-h", "This proposal", "What we changed")}<ul class="areas">{fx}</ul></div></section>'
    shots = f'''<section class="sec" aria-labelledby="sh-h"><div class="wrap">{sec_head("sh-h", "Evidence", "The official site today")}<div class="shots"><figure><img src="/assets/img/ev-desktop-1920.webp" srcset="/assets/img/ev-desktop-960.webp 960w, /assets/img/ev-desktop-1920.webp 1440w" sizes="(max-width: 760px) 100vw, 60vw" width="1440" height="810" alt="{e(L["bands"]["audit_desktop"][1])}" loading="lazy" decoding="async"><figcaption>{e(L["bands"]["audit_desktop"][2])}</figcaption></figure>
<figure class="m"><img src="/assets/img/ev-mobile-960.webp" width="750" height="1624" alt="{e(L["bands"]["audit_mobile"][1])}" loading="lazy" decoding="async"><figcaption>{e(L["bands"]["audit_mobile"][2])}</figcaption></figure></div></div></section>'''
    rep = {"@context": "https://schema.org", "@type": "Report", "name": U["title"], "about": "https://unicornfactorylisboa.com/", "author": {"@type": "Person", "name": "Paul Fleury", "url": "https://paulfleury.com/"}, "datePublished": BUILD_DATE, "inLanguage": LOC[LANG]}
    cta = cta_band("Every finding, open source", U["close_p"], U["close_cta"], REPO, "street", "The Beato silos at the end of a cobbled street", True)
    return page("audit", U["title"], U["desc"], hr + msec + shots + content + sst + table + fixes + cta, [rep])

def p_404():
    N = L["nf"]
    body = f'<section class="hero hero-sm nf" aria-labelledby="h1"><div class="hero-bg">{pic("silos-old", "Archive photo of the grain silos", eager=True)}</div><div class="wrap hero-in"><div class="hero-txt"><p class="eyebrow">404</p><h1 id="h1">Not <span class="hl">here.</span></h1><p class="lead">{e(N["p"])}</p><div class="ctas">{btn(N["cta"], url(LANG, "home"), "btn-pink")}</div></div></div></section>'
    return head("home", N["title"], N["p"], []).replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"') + header("home") + f'<main id="main">{body}</main>' + footer("home")

PAGEFN = {"home": p_home, "programs": p_programs, "incubation": p_incubation, "hubs": p_hubs, "startups": p_startups, "events": p_events, "education": p_education, "about": p_about, "audit": p_audit}

import html as _html
_TXT = re.compile(r'(<(script|style)\b.*?</\2>)|>([^<]+)<', re.S)
_ATT = re.compile(r'\b(alt|aria-label|placeholder|title|content|data-pause|data-play|data-read|data-stop)="([^"]*)"')
def tr_html(h):
    """Portuguese pages: swap any remaining hard-coded English text node or attribute for its reviewed translation."""
    if LANG != "pt" or not STR_PT: return h
    def txt(m):
        if m.group(1): return m.group(1)
        raw = m.group(3); core = _html.unescape(raw).strip()
        if core in STR_PT:
            lead = raw[:len(raw) - len(raw.lstrip())]; tail = raw[len(raw.rstrip()):]
            return ">" + lead + _html.escape(STR_PT[core], quote=False) + tail + "<"
        return m.group(0)
    def att(m):
        v = _html.unescape(m.group(2))
        return f'{m.group(1)}="{_html.escape(STR_PT[v], quote=True)}"' if v in STR_PT else m.group(0)
    return _ATT.sub(att, _TXT.sub(txt, h))

def post(s):
    s = tr_html(s)
    return re.sub(r'(?<=\d) (?=M?€|%)', '\u00a0', s)

V2_SWITCH = {"en": ("2.1", "2.1, back to the new design"), "pt": ("2.1", "2.1, voltar ao novo design")}
def v2ify(html, lang, pg):
    """Turn a v2.0 page into the /v2/ archive copy: own assets, internal links kept inside /v2/, noindex, a switch back to 2.1."""
    html = html.replace('href="/assets/styles.css', 'href="/assets/v2/styles.css').replace('src="/assets/app.js', 'src="/assets/v2/app.js').replace('src="/assets/boot.js', 'src="/assets/v2/boot.js')
    paths = sorted({url(l, p_) for l in LANGS for p_ in ORDER}, key=len, reverse=True)
    for u in paths:
        html = re.sub(r'href="' + re.escape(u) + r'(?=["#?])', 'href="/v2' + u, html)
    html = html.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"', 1)
    html = re.sub(r'(<a class="lang" href="[^"]*" hreflang="en" lang="en") aria-label="[^"]*">[A-Z]+</a>', r'\1 aria-label="EN, read in English">EN</a>', html)
    html = re.sub(r'(<a class="lang" href="[^"]*" hreflang="pt-PT" lang="pt-PT") aria-label="[^"]*">[A-Z]+</a>', r'\1 aria-label="PT, ler em português">PT</a>', html)
    txt, lab = V2_SWITCH[lang]
    sw = f'<a class="ibtn" href="{url(lang, pg)}" aria-label="{lab}">{txt}</a>\n'
    html = html.replace('<button class="ibtn" type="button" data-open-settings', sw + '<button class="ibtn" type="button" data-open-settings', 1)
    return html

def main():
    global LANG, L, M, LCP
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "build.py"), tmp], check=True)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(tmp, OUT)
    A = os.path.join(OUT, "assets"); V2 = os.path.join(A, "v2"); os.makedirs(V2)
    for f in ("styles.css", "app.js", "boot.js"): shutil.copy(os.path.join(A, f), os.path.join(V2, f))  # originals stay for stale cached pages
    with open(os.path.join(V2, "styles.css"), "a", encoding="utf-8") as fh: fh.write("\n@media (max-width:820px){.lineup tr.row td.c2,.lineup tr.row td.c3,.lineup tr.row.closed,.lineup tr.row.closed a{color:inherit}}\n@media (max-width:400px){header .logo{width:110px}}@media (max-width:350px){header .logo{width:92px}}@media (max-width:480px){.steps .st .fig{overflow-wrap:anywhere}}\n")  # archive fix: AA contrast in coloured sections
    # 1) the vibrant v2.0 design, kept at /v2/ (EN) and /v2/pt/ (PT)
    for lang in LANGS:
        for pg in ORDER:
            src = os.path.join(tmp, url(lang, pg).lstrip("/"), "index.html")
            dst = os.path.join(OUT, "v2", url(lang, pg).lstrip("/"), "index.html"); os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf-8").write(v2ify(open(src, encoding="utf-8").read(), lang, pg))
    # 2) v2.1 assets
    V3 = os.path.join(A, "v3"); os.makedirs(V3)
    css = SRC["styles3.css"].decode() + "\n" + "".join(f'.b[data-w="{i}"]{{width:{i}%}}' for i in range(101))
    open(os.path.join(V3, "styles.css"), "w", encoding="utf-8").write(css)
    shutil.copy(os.path.join(ROOT, "src", "cursor.svg"), V3); open(os.path.join(V3, "app.js"), "wb").write(SRC["app3.js"]); open(os.path.join(V3, "boot.js"), "wb").write(SRC["boot3.js"])
    # 3) v2.1 pages, both languages
    for lang in LANGS:
        LANG = lang; L = C[lang]; M = L["meta"]
        for pg in ORDER:
            p = os.path.join(OUT, url(lang, pg).lstrip("/"), "index.html"); os.makedirs(os.path.dirname(p), exist_ok=True)
            LCP = None; open(p, "w", encoding="utf-8").write(post(PAGEFN[pg]()))
        LCP = None; open(os.path.join(OUT, ("" if lang == "en" else "pt/") + "404.html"), "w", encoding="utf-8").write(post(p_404()))
    LANG = "en"; L = C["en"]; M = L["meta"]
    shutil.rmtree(tmp)
    n = sum(len(fs) for _, _, fs in os.walk(OUT)); big = [(os.path.join(dp, f), os.path.getsize(os.path.join(dp, f))) for dp, _, fs in os.walk(OUT) for f in fs if os.path.getsize(os.path.join(dp, f)) > 1_900_000]
    print("built", OUT, n, "files", "oversize:", big)

if __name__ == "__main__":
    main()
