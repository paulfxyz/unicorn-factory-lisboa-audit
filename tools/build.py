# -*- coding: utf-8 -*-
"""Static generator for the UFL redesign proposal v2.0 (EN + PT-PT).
Usage: python3 tools/build.py <out_dir>"""
import json, os, re, shutil, sys, html, collections, datetime, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content_en import EN
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "site")
BASE = "https://factory.paulfleury.com"
REPO = "https://github.com/paulfxyz/unicorn-factory-lisboa-redesign"
BUILD_DATE = "2026-12-13"
VERSION = "2.0"
DATA = os.environ.get("UFL_DATA", os.path.join(ROOT, "data"))
PT = json.load(open(os.path.join(HERE, "content_pt.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "content_pt.json")) else None
LANGS = ["en"] + (["pt"] if PT else [])
C = {"en": EN, "pt": PT}
SLUG = {"en": {"home": "", "programs": "programs/", "incubation": "incubation/", "hubs": "hubs/", "startups": "startups/", "events": "events/", "education": "education/", "about": "about/", "audit": "audit/"},
        "pt": {"home": "", "programs": "programas/", "incubation": "incubacao/", "hubs": "hubs/", "startups": "startups/", "events": "eventos/", "education": "educacao/", "about": "sobre/", "audit": "auditoria/"}}
ORDER = ["home", "programs", "incubation", "hubs", "startups", "events", "education", "about", "audit"]
LOC = {"en": "en", "pt": "pt-PT"}

def e(s): return html.escape(str(s), quote=True)
def url(lang, page): return ("/" if lang == "en" else "/pt/") + SLUG[lang][page]
def absu(lang, page): return BASE + url(lang, page)

LOGO = open(os.path.join(ROOT, "assets", "ufl-logo.svg"), encoding="utf-8").read()
LOGO = re.sub(r'\s(width|height)="\d+"', "", LOGO, count=2).replace('fill="black"', 'fill="currentColor"').replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
CREDITS = json.load(open(os.path.join(ROOT, "assets", "credits.json"), encoding="utf-8"))

def img(name, alt, cls="", w=1920, h=1280, sizes="(max-width: 820px) 100vw, 50vw", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img class="{cls}" src="/assets/img/{name}-1920.webp" srcset="/assets/img/{name}-960.webp 960w, /assets/img/{name}-1920.webp 1920w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {load}>')
IMGSZ = {"ribeira": (1920, 1353), "comercio": (1866, 1245), "oriente": (1920, 1380), "ev-desktop": (1440, 810), "ev-mobile": (750, 1624), "ev-challenge": (1440, 810), "beato-night": (1920, 1280), "beato-crowd": (1920, 1280), "rossio": (1920, 1439), "bridge": (1920, 1481), "tram": (1920, 1440), "fontes": (1920, 1453), "alfama": (1920, 1080), "tram-loop-poster": (1920, 1080), "xabregas": (1874, 1405)}
def pic(name, alt, cls="", sizes="(max-width: 820px) 100vw, 50vw", eager=False):
    w, h = IMGSZ[name]; return img(name, alt, cls, w, h, sizes, eager)

def lines(parts, cls=""):
    return "".join(f'<span class="ln"><span>{e(p)}</span></span>' for p in parts)

# ---------- data ----------
def clean_country(c):
    if not c: return None
    return {"USA": "United States"}.get(c, c)
IND_MERGE = {"Media Tech": "MediaTech", "Mobility Tech": "MobilityTech", "Pet Tech": "PetTech", "Retail Tech": "RetailTech", "Travel Tech": "TravelTech", "Work Tech": "WorkTech", "Food Tech": "FoodTech"}
STARTUPS = json.load(open(os.path.join(DATA, "startups.json"), encoding="utf-8"))
for s in STARTUPS:
    s["c"] = clean_country(s.get("c"))
    s["i"] = sorted(set(IND_MERGE.get(x, x) for x in (s.get("i") or [])))
PAGES = json.load(open(os.path.join(DATA, "pages.json"), encoding="utf-8"))
EVENTS = [x for m in PAGES["ev"].values() for x in m["itens"]]
EVKEY = {"https://luma.com/ljjg63sp": ("bloom", "Beato Innovation District"), "https://luma.com/lj4xf03m": ("health", "healthhub, Rossio"), "https://luma.com/rvjnfhh0": ("circular", "Online"),
         "https://luma.com/j6ef7j1j": ("atelier", "Beato Innovation District"), "https://luma.com/nvgzm4wv": ("intl", "Online"), "https://luma.com/rhrhkrzr": ("expats", "Beato Innovation District")}
COUNTRY_PT = json.load(open(os.path.join(HERE, "countries_pt.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "countries_pt.json")) else {}
IND_PT = json.load(open(os.path.join(HERE, "industries_pt.json"), encoding="utf-8"))
BLURB_PT = json.load(open(os.path.join(HERE, "blurbs_pt.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "blurbs_pt.json")) else {}

APPLY_INC = "https://portal.unicornfactorylisboa.com/apply/incubation"
HUBS = [
    ("beato", "p-pink", "beato-crowd", "Av. Infante Dom Henrique 143, 1950-406 Lisboa", "—", "https://www.beato.unicornfactorylisboa.com/"),
    ("ai", "p-blue", None, "Rua João Saraiva 38, 1700-250 Lisboa", "Google, Portugal AI Innovation Factory (Microsoft with Accenture and Avanade), sitio, MEO", "https://aihub.unicornfactorylisboa.com/"),
    ("health", "p-green", "rossio", "Praça Dom Pedro IV 74, 3rd floor, 1100-203 Lisboa", "AstraZeneca, European Longevity Hub, CUF, Linde, AdvanceCare, sitio, MEO", "https://healthhub.unicornfactorylisboa.com/"),
    ("green", "p-ink", "alfama", "Praça Dom Pedro IV 74, 3rd floor, 1100-203 Lisboa", "Grupo Brisa, REMO (Mota-Engil), Critical Software, sitio, MEO", "https://greenhub.unicornfactorylisboa.com/"),
    ("eng", "p-pink", "fontes", "Av. Fontes Pereira de Melo 17, 1st floor, 1050-115 Lisboa", "Ordem dos Engenheiros Região Sul, CIMPOR, Quadrante", "https://engineershub.unicornfactorylisboa.com/"),
    ("gaming", "p-blue", None, None, "APVP (Portuguese Game Developer Association), IDEA Spaces", "https://gaminghub.unicornfactorylisboa.com/"),
]
HUB_ALT = {"beato-crowd": "Founders at long tables in a converted factory hall, Hub Criativo do Beato", "rossio": "Rossio square in Lisbon with the National Theatre and a bronze fountain", "alfama": "Alfama rooftops running down to the Tagus estuary", "fontes": "Slatted white facade of an office tower on Avenida Fontes Pereira de Melo"}

# board rows: (group, name, fmt_key, where_key, end_iso|None, status_text_key|None, fit, url)
BOARD = [
    ("g_deadline", "Global ScalingUp", "b_gsu_f", "b_gsu_w", "2026-12-13T23:59:59+00:00", None, "seed scale", "https://www.f6s.com/scalingupbyunicornfactorylisboa/apply"),
    ("g_deadline", "Mission Carbon 0", "b_mc_f", "b_mc_w", "2026-12-15T23:59:59+00:00", None, "seed scale corp", "https://mission-carbonzero.com/"),
    ("g_deadline", "From Start to Table", "b_fstt_f", "b_fstt_w", "2027-01-10T23:59:59+00:00", None, "preseed seed", "https://www.fromstart-to-table.com/"),
    ("g_batch", "b_inc_spring", "b_inc_f", "b_inc_w", None, "b_inc_spring_s", "preseed seed", APPLY_INC),
    ("g_batch", "b_inc_winter", "b_inc_f", "b_inc_w", "2026-12-01T23:59:59+00:00", None, "preseed seed", "https://unicornfactorylisboa.com/incubation/"),
    ("g_rolling", "AIhub", "b_hub_f", "Alvalade", None, "b_rolling", "idea preseed seed scale corp", "https://aihub.unicornfactorylisboa.com/"),
    ("g_rolling", "healthhub", "b_hub_f", "Rossio", None, "b_rolling", "idea preseed seed scale corp", "https://healthhub.unicornfactorylisboa.com/"),
    ("g_rolling", "greenhub", "b_hub_f", "Rossio", None, "b_rolling", "idea preseed seed scale corp", "https://greenhub.unicornfactorylisboa.com/"),
    ("g_rolling", "Engineers Hub", "b_hub_f", "Fontes Pereira de Melo", None, "b_rolling", "idea preseed seed scale corp", "https://engineershub.unicornfactorylisboa.com/"),
    ("g_rolling", "gaminghub", "b_hub_f", "Lisboa", None, "b_rolling", "idea preseed seed scale corp", "https://gaminghub.unicornfactorylisboa.com/"),
    ("g_rolling", "b_net", "b_net_f", "b_net_w", None, "b_rolling", "corp", "https://unicornfactorylisboa.com/contacts/"),
    ("g_young", "My First Startup", "b_mfs_f", "Beato", None, "b_mfs_s", "young", "https://luma.com/j6ef7j1j"),
    ("g_young", "Innovation Summer School", "b_iss_f", "b_iss_w", None, "b_iss_s", "young", "https://unicornfactorylisboa.fillout.com/iss2027preregistrations"),
    ("g_young", "Future Innovators", "b_fi_f", "b_online", None, "b_rolling", "young idea", "https://academia.futureinnovators.pt/"),
]
THEMATIC = [
    ("Mission Carbon Zero", "th_mc", "Via Verde, Grupo Terris, Ponto Urbano", "open", "https://mission-carbonzero.com/"),
    ("From Start to Table", "th_fstt", "Turismo de Portugal, Delta Cafés, AHRESP", "open", "https://www.fromstart-to-table.com/"),
    ("healthhub Open Innovation", "th_hoi", "AstraZeneca, European Longevity Hub, CUF", "progress", "https://healthhubopeninnovation.unicornfactorylisboa.com/"),
    ("Hospitality Open Innovation", "th_hosp", "Turismo de Portugal, Pestana Hotel Group, Feel Group", "progress", "https://hospitality.unicornfactorylisboa.com/"),
    ("Launch in Lisbon", "th_lil", "PwC, NGA, Damia, Here Partners", "closed", "https://launchinlisbon.com/"),
    ("Clean Future", "th_cf", "Mext, EMEL, GS1, Electrão, Galp", "closed", "https://cleanfuture.pt/"),
    ("Lisboa Innovation for All", "th_lifa", "City of Lisbon, European Innovation Council", "closed", "https://lisboainnovationforall.com/"),
    ("LX Circular", "th_lxc", "Impact Hub Lisbon, IES Social Business School, Lisboa E-Nova", "closed", "https://lxcircular.pt/"),
    ("Digital Built Accelerator", "th_dba", "Técnico Venture Lab", "closed", "https://digitalbuiltaccelerator.pt/"),
    ("HealthTech · Climate", "th_htc", "AstraZeneca, A.Catalyst Network", "closed", None),
    ("PayTech · Tourism", "th_pay", "NEST, Mastercard", "closed", None),
]
AUDIT = json.load(open(os.path.join(ROOT, "audit", "audit_evidence.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "audit", "audit_evidence.json")) else None
FINDINGS = json.load(open(os.path.join(HERE, "findings.json"), encoding="utf-8"))

def fmt_date(iso, lang, with_time=False):
    d = datetime.datetime.fromisoformat(iso)
    mon_en = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    mon_pt = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"]
    wd_en = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]; wd_pt = ["seg","ter","qua","qui","sex","sáb","dom"]
    if lang == "pt": s = f"{wd_pt[d.weekday()]}, {d.day} {mon_pt[d.month-1]}"
    else: s = f"{wd_en[d.weekday()]} {d.day} {mon_en[d.month-1]}"
    if with_time: s += f" · {d:%H:%M}"
    return s

# content hashes for cache busting (assets are served immutable for a year)
import hashlib
def _h(b): return hashlib.sha256(b).hexdigest()[:10]
_css = open(os.path.join(ROOT, "src", "styles.css"), "rb").read() + b"".join(f'.b[data-w="{i}"]{{width:{i}%}}'.encode() for i in range(101))
HASH = {"styles.css": _h(_css), "app.js": _h(open(os.path.join(ROOT, "src", "app.js"), "rb").read()), "boot.js": _h(open(os.path.join(ROOT, "src", "boot.js"), "rb").read())}

# ---------- structured data ----------
# On the proposal domain we must not claim to be the organisation. Official-entity nodes (Organization, Event,
# Service) are kept in the generator for the real domain (UFL_OFFICIAL=1) and replaced here by a WebPage that is
# published by the author and is *about* Unicorn Factory Lisboa.
OFFICIAL = os.environ.get("UFL_OFFICIAL") == "1"
AUTHOR = {"@type": "Person", "name": "Paul Fleury", "url": "https://paulfleury.com/"}
UFL_REF = {"@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/", "parentOrganization": {"@type": "GovernmentOrganization", "name": "Câmara Municipal de Lisboa"}}
def proposal_ld(lang, page, title, desc, ld):
    if OFFICIAL: return ld
    keep = [x for x in ld if x.get("@type") in ("FAQPage", "BreadcrumbList", "Report", "WebSite")]
    for x in keep:
        if x.get("@type") == "WebSite": x.update({"publisher": AUTHOR, "about": UFL_REF})
    keep.append({"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": absu(lang, page), "inLanguage": LOC[lang],
                 "isPartOf": {"@type": "WebSite", "name": C[lang]["meta"]["site"], "url": absu(lang, "home")}, "author": AUTHOR, "publisher": AUTHOR,
                 "about": UFL_REF, "isBasedOn": "https://unicornfactorylisboa.com/", "license": "https://opensource.org/licenses/MIT"})
    return keep

# ---------- chrome ----------
GEAR = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M3 6h11.2a3 3 0 0 1 5.6 0H21v2h-1.2a3 3 0 0 1-5.6 0H3V6zm14 2a1 1 0 1 0 0-2 1 1 0 0 0 0 2zM3 16h1.2a3 3 0 0 1 5.6 0H21v2H9.8a3 3 0 0 1-5.6 0H3v-2zm4 2a1 1 0 1 0 0-2 1 1 0 0 0 0 2z"/></svg>'

def head(lang, page, title, desc, ld):
    L = C[lang]; alt = "pt" if lang == "en" else "en"
    hre = ""
    for l in LANGS:
        hre += f'<link rel="alternate" hreflang="{LOC[l]}" href="{absu(l, page)}">'
    hre += f'<link rel="alternate" hreflang="x-default" href="{absu("en", page)}">'
    og = "og-pt.png" if lang == "pt" else "og.png"
    i18n = json.dumps(L["js"], ensure_ascii=False)
    dl = json.dumps([{"name": b[1], "end": b[4]} for b in BOARD if b[4]], ensure_ascii=False)
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in proposal_ld(lang, page, title, desc, ld))
    return f'''<!doctype html>
<html lang="{LOC[lang]}" data-theme="system" data-size="0" data-motion="auto" data-contrast="normal">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{absu(lang, page)}">
{hre}
<meta name="theme-color" content="#f9f5ef" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0b0b" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(L["meta"]["site"])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{absu(lang, page)}">
<meta property="og:locale" content="{"pt_PT" if lang == "pt" else "en_GB"}">
<meta property="og:locale:alternate" content="{"en_GB" if lang == "pt" else "pt_PT"}">
<meta property="og:image" content="{BASE}/assets/img/{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(" ".join(L["home"]["h1"]))}: {e(L["meta"]["site"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={HASH["styles.css"]}">
<script src="/assets/boot.js?v={HASH["boot.js"]}"></script>
<script src="/assets/app.js?v={HASH["app.js"]}" defer></script>
<script type="application/json" id="i18n">{i18n}</script>
<script type="application/json" id="deadlines">{dl}</script>
{lds}
</head>'''

def header(lang, page):
    L = C[lang]; M = L["meta"]; alt = "pt" if lang == "en" else "en"
    lang_link = ""
    if alt in LANGS:
        lang_link = f'<a class="lang" href="{url(alt, page)}" hreflang="{LOC[alt]}" lang="{LOC[alt]}" aria-label="{e(M["lang_switch_label"])}">{e(M["lang_switch"])}</a>'
    first = next(b for b in BOARD if b[4])
    return f'''<body>
<a class="skip" href="#main">{e(M["skip"])}</a>
<header class="hdr">
<a class="logo" href="{url(lang, "home")}" aria-label="Unicorn Factory Lisboa, {e(L["nav"]["home"])}">{LOGO}</a>
<a class="pill" data-pill href="{url(lang, "programs")}#board"><span class="dot" aria-hidden="true"></span><span>{e(M["pill_prefix"])}:</span> <b>{e(first[1])}</b> <span class="pl num">{e(fmt_date(first[4], lang))}</span></a>
<span class="hdr-sp"></span>
{lang_link}
<button class="ibtn" type="button" data-open-settings aria-haspopup="dialog" aria-expanded="false" aria-controls="settings" aria-label="{e(M["settings"])}">{GEAR}</button>
<a class="ibtn" href="#footer-nav" data-open-menu aria-haspopup="dialog" aria-expanded="false" aria-controls="menu">{e(M["menu"])}</a>
<a class="btn btn-sm apply-h" href="{url(lang, "programs")}#board">{e(M["apply"])}</a>
</header>
{menu(lang, page)}{settings(lang, page)}'''

def menu(lang, page):
    L = C[lang]; M = L["meta"]
    items = "".join(f'<li><a href="{url(lang, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(L["nav"][p])}</a></li>' for p in ORDER)
    return f'''<dialog class="menu" id="menu" aria-label="{e(M["menu"])}">
<div class="menu-top"><a class="logo" href="{url(lang, "home")}" aria-label="Unicorn Factory Lisboa">{LOGO}</a><button class="x" type="button" data-close>{e(M["close"])}</button></div>
<nav aria-label="{e(M["menu"])}"><ol>{items}</ol></nav>
<div class="menu-foot"><a href="https://unicornfactorylisboa.com/">{e(M["official"])} ↗</a><a href="{REPO}">GitHub ↗</a><span>{e(L["footer"]["email"])}</span></div>
</dialog>'''

def seg(name, opts, legend):
    o = "".join(f'<label><input type="radio" name="{name}" value="{v}"><span>{e(t)}</span></label>' for v, t in opts)
    return f'<fieldset><legend>{e(legend)}</legend><div class="seg">{o}</div></fieldset>'

A11Y_ICON = {
 "person": '<circle cx="12" cy="4.5" r="2.2"/><path d="M4 8.2l8 1.6 8-1.6.5 2-5.5 1.3V15l2.2 6.3-2 .7L13 16h-2l-2.2 6-2-.7L9 15v-3.5L3.5 10.2z"/>',
 "font": '<path d="M3 19L8.5 5h2L16 19h-2.3l-1.3-3.6H6.6L5.3 19zm4.3-5.6h4.4L9.5 7.6zM17 13.5a3 3 0 0 1 3-1.5c2 0 3 1 3 3V19h-2v-.8a3 3 0 0 1-2.2 1c-1.6 0-2.6-1-2.6-2.3 0-1.5 1.2-2.3 3-2.3h1.8c0-.9-.5-1.4-1.4-1.4-.7 0-1.2.3-1.5.8z"/>',
 "spacing": '<path d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/>',
 "align": '<path d="M3 5h18v2H3zm0 4h12v2H3zm0 4h18v2H3zm0 4h12v2H3z"/>',
 "contrast": '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 2v16a8 8 0 0 1 0-16z"/>',
 "saturate": '<path d="M12 2.5S5 10 5 14.5a7 7 0 0 0 14 0C19 10 12 2.5 12 2.5zm0 17A5 5 0 0 1 7 14.5c0-2.6 3.2-6.7 5-8.9z"/>',
 "links": '<path d="M10.6 13.4a1 1 0 0 0 1.4 0l4-4a2.8 2.8 0 0 0-4-4l-1.5 1.5 1.4 1.4L13.4 7a.8.8 0 0 1 1.2 1.2l-4 4a1 1 0 0 0 0 1.2zM13.4 10.6a1 1 0 0 0-1.4 0l-4 4a2.8 2.8 0 0 0 4 4l1.5-1.5-1.4-1.4-1.5 1.5a.8.8 0 0 1-1.2-1.2l4-4a1 1 0 0 0 0-1.4z"/>',
 "focus": '<path d="M3 3h6v2H5v4H3zm12 0h6v6h-2V5h-4zM3 15h2v4h4v2H3zm16 0h2v6h-6v-2h4zM9 9h6v6H9z"/>',
 "motion": '<path d="M7 5h4v14H7zm6 0h4v14h-4z"/>',
 "images": '<path d="M3 5h18v14H3zm2 2v8.6l4-4 3 3 2-2 5 5V7zM4.3 2.9l16.8 16.8-1.4 1.4L2.9 4.3z"/>',
 "cursor": '<path d="M5 3l14 7.5-6 1.5-3 6z"/>',
 "guide": '<path d="M2 10h20v4H2zm0-5h20v2H2zm0 12h20v2H2z"/>',
 "speak": '<path d="M4 9h4l5-4v14l-5-4H4zm12.5-1.5a6 6 0 0 1 0 9l-1.4-1.4a4 4 0 0 0 0-6.2zm2.8-2.8a10 10 0 0 1 0 14.6l-1.4-1.4a8 8 0 0 0 0-11.8z"/>',
}
def ico(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="currentColor">{A11Y_ICON[k]}</g></svg>'

def settings(lang, page):
    S = C[lang]["settings"]; M = C[lang]["meta"]
    langs = "".join(f'<a class="btn {"btn-ink" if l != lang else ""} btn-sm" href="{url(l, page)}" hreflang="{LOC[l]}" lang="{LOC[l]}"{" aria-current=\"true\"" if l == lang else ""}>{"English" if l == "en" else "Português"}</a>' for l in LANGS)
    return f'''<dialog class="settings" id="settings" aria-labelledby="settings-h">
<header><h2 id="settings-h">{e(S["title"])}</h2><button class="btn btn-ink btn-sm" type="button" data-close>{e(M["close"])}</button></header>
<form>
<fieldset><legend>{e(S["language"])}</legend><div class="fit">{langs}</div></fieldset>
{seg("theme", [("light", S["light"]), ("dark", S["dark"]), ("system", S["system"])], S["theme"])}
<p class="note t-sm">{e(S["note"])} <span id="settings-live" role="status" aria-live="polite"></span></p>
</form>
</dialog>''' + a11y(lang)

def a11y(lang):
    A = C[lang]["a11y"]
    toggles = ["font", "spacing", "align", "contrast", "saturate", "links", "focus", "motion", "images", "cursor", "guide"]
    lis = "".join(f'<li><label class="tg">{ico(k)}<span>{e(A["t_" + k])}</span><input type="checkbox" role="switch" data-a11y="{k}"></label></li>' for k in toggles)
    pres = "".join(f'<button type="button" data-preset="{k}" aria-pressed="false">{e(A["p_" + k])}</button>' for k in ["low", "dys", "motion", "kbd"])
    return f'''<button class="a11y-fab" type="button" data-open-a11y aria-haspopup="dialog" aria-expanded="false" aria-controls="a11y" aria-label="{e(A["open"])} (Alt+A)">{ico("person")}</button>
<div class="guide" aria-hidden="true"></div>
<dialog class="a11y" id="a11y" aria-labelledby="a11y-h">
<header><span class="ic">{ico("person")}</span><h2 id="a11y-h">{e(A["title"])}</h2><button class="x" type="button" data-close aria-label="{e(A["close"])}">×</button></header>
<div class="in">
<p class="lab" id="a11y-size">{e(A["size"])}</p>
<div class="sz" role="group" aria-labelledby="a11y-size"><button type="button" class="a1" data-size-step="-1" aria-label="{e(A["smaller"])}">A</button><output aria-live="polite"><span class="pct">100%</span><span class="dots" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></output><button type="button" class="a2" data-size-step="1" aria-label="{e(A["bigger"])}">A</button></div>
<p class="lab" id="a11y-pre">{e(A["profiles"])}</p>
<div class="pre" role="group" aria-labelledby="a11y-pre">{pres}</div>
<p class="lab">{e(A["adjust"])}</p>
<ul>{lis}</ul>
<div class="sec2"><p class="lab" id="a11y-listen">{e(A["listen"])}</p>
<div class="speech" role="group" aria-labelledby="a11y-listen"><button class="btn btn-ink" type="button" data-speak data-read="{e(A["read"])}" data-stop="{e(A["stop"])}">{ico("speak")} <span>{e(A["read"])}</span></button>
<label class="vh" for="a11y-rate">{e(A["speed"])}</label><select id="a11y-rate"><option value="0.8">{e(A["slow"])}</option><option value="1" selected>{e(A["normal"])}</option><option value="1.3">{e(A["fast"])}</option></select></div>
<p class="t-sm soft" data-nospeech hidden>{e(A["no_speech"])}</p></div>
<div class="sec2"><p class="lab" id="a11y-out">{e(A["outline"])}</p><nav class="outline" aria-labelledby="a11y-out" data-outline></nav></div>
</div>
<div class="ft"><button class="btn btn-ink" type="button" data-a11y-reset>{e(A["reset"])}</button><p>{e(A["note"])}</p></div>
</dialog>'''

def footer(lang, page):
    L = C[lang]; F = L["footer"]; M = L["meta"]
    items = "".join(f'<li><a href="{url(lang, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(L["nav"][p])}</a></li>' for p in ORDER if p != "home")
    used = [c for c in CREDITS if os.path.basename(c.get("file", "")).split(".")[0] in USED_MEDIA]
    cred = "; ".join(f'<a href="{e(c["page"])}">“{e(c["title"])}”</a> by {e(c.get("creator") or c.get("author") or "")}, <a href="{e(c.get("licenseUrl") or c.get("license_url") or "")}">{e(c.get("license") or "")}</a>' for c in used)
    return f'''<footer class="foot" id="footer">
<figure class="foot-ph">{pic("beato-crowd", F["photo_cap"], sizes="(max-width: 820px) 100vw, 50vw")}<figcaption>{e(F["photo_cap"])}</figcaption></figure>
<div class="foot-r">
<a class="logo" href="{url(lang, "home")}" aria-label="Unicorn Factory Lisboa">{LOGO}</a>
<nav class="foot-menu" id="footer-nav" aria-label="{e(M["menu"])}"><ul>{items}</ul></nav>
<div class="foot-cols">
<div><h3>{e(F["contact"])}</h3><ul><li><a href="mailto:{F["email"]}">{F["email"]}</a></li><li>{e(F["address"])}</li></ul></div>
<div><h3>{e(F["follow"])}</h3><ul><li><a href="https://unicornfactorylisboa.com/">{e(M["official"])} ↗</a></li><li><a href="https://luma.com/user/unicornflisboa">Luma ↗</a></li><li><a href="{REPO}">{e(F["source"])} ↗</a></li></ul></div>
</div>
<div class="foot-legal">
<p>{e(F["disclaimer"])}</p>
<p>{e(F["trademark"])}</p>
<p class="credits">{e(F["credits_lead"])} {cred}.</p>
<p>v{VERSION} · <a href="{url(lang, "audit")}">{e(L["nav"]["audit"])}</a> · <a href="{REPO}">GitHub</a></p>
</div>
</div>
</footer>
<aside class="pbar" aria-label="{e(M["proposal_bar"])}"><p>{e(M["proposal_bar"])}</p><a class="btn" href="{url(lang, "audit")}">{e(M["proposal_cta"])} <span class="arrow" aria-hidden="true">→</span></a><button class="x" type="button" aria-label="{e(M["proposal_close"])}">×</button></aside>
</body>
</html>'''
USED_MEDIA = {"beato-night", "beato-crowd", "rossio", "bridge", "tram", "fontes", "alfama", "tram-loop", "ribeira", "comercio", "oriente", "xabregas"}

def page(lang, pg, title, desc, body, ld=()):
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": C[lang]["nav"]["home"], "item": absu(lang, "home")}]}
    if pg != "home": crumbs["itemListElement"].append({"@type": "ListItem", "position": 2, "name": C[lang]["nav"][pg], "item": absu(lang, pg)})
    return head(lang, pg, title, desc, list(ld) + [crumbs]) + header(lang, pg) + f'<main id="main">{body}</main>' + footer(lang, pg)

# ---------- components ----------
def board(lang, tid, show_filter=True, heading=None):
    L = C[lang]; B = L["board"]; H = L["home"]
    groups = collections.OrderedDict()
    for row in BOARD: groups.setdefault(row[0], []).append(row)
    body = ""
    for g, rows in groups.items():
        trs = ""
        for (grp, name, f, w, end, st, fit, link) in rows:
            nm = B.get(name, name); fmt = B.get(f, f); where = B.get(w, w)
            if end:
                c4 = f'<td class="c4" data-deadline="{end}"><span class="left">{e(fmt_date(end, lang))}</span><span class="vh"> · </span><span class="left t-sm">{e(fmt_date(end, lang))}</span></td>'
                c4 = f'<td class="c4" data-deadline="{end}"><span class="left">{e(fmt_date(end, lang))}</span></td>'
                closed = ' closed' if datetime.datetime.fromisoformat(end) < datetime.datetime.fromisoformat(BUILD_DATE + "T00:00:00+00:00") else ''
            else:
                c4 = f'<td class="c4">{e(B.get(st, st))}</td>'; closed = ""
            trs += f'<tr class="row{closed}" data-fit="{fit}"><td class="c1"><a href="{e(link)}">{e(nm)}</a></td><td class="c2">{e(fmt)}</td><td class="c3">{e(where)}</td>{c4}</tr>'
        body += f'<tbody><tr><th scope="rowgroup" colspan="4">{e(B[g])}</th></tr>{trs}</tbody>'
    chips = ""
    if show_filter:
        chips = '<div class="fit" data-fit-filter="%s" role="group" aria-label="%s"><span class="lbl">%s</span>' % (tid, e(H["board_fit"]), e(H["board_fit"]))
        for k, v in H["fit"].items():
            chips += f'<button class="chip" type="button" data-fit="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(v)}</button>'
        chips += f'<span class="vh" role="status" aria-live="polite" data-fit-count></span></div>'
    return f'''<section class="board p-blue" id="board" aria-labelledby="{tid}-h">
<div class="board-head"><h2 id="{tid}-h" class="rv">{e(heading or H["board_h"])}</h2>{chips}</div>
<table class="lineup" id="{tid}"><caption class="vh">{e(heading or H["board_h"])}</caption>
<thead><tr><th scope="col" class="c1">{e(B["h_name"])}</th><th scope="col" class="c2">{e(B["h_format"])}</th><th scope="col" class="c3">{e(B["h_where"])}</th><th scope="col" class="c4">{e(B["h_closes"])}</th></tr></thead>
{body}</table>
</section>'''

def close_block(h, p, cta, href, ext=False):
    return f'''<section class="close" aria-labelledby="close-h"><h2 id="close-h" class="rise">{lines(h)}</h2><p class="rv">{e(p)}</p><a class="btn rv d1" href="{e(href)}">{e(cta)} <span class="arrow" aria-hidden="true">{"↗" if ext else "→"}</span></a></section>'''

def poster_hero(lang, h1, lead, cta, href, colour, photo=None, shape="", alt=""):
    ph = pic(photo, alt, f"ph-ph {shape}", sizes="(max-width: 820px) 44vw, 30vw", eager=True) if photo else ""
    return f'''<section class="ph {colour}" aria-labelledby="h1">{ph}<h1 id="h1" class="rise">{lines(h1)}</h1>
<div class="ph-foot"><p class="after">{e(lead)}</p><a class="btn btn-ink after" href="{e(href)}">{e(cta)} <span class="arrow" aria-hidden="true">↓</span></a></div></section>'''

def figrows(items):
    return '<ul class="rows figs">' + "".join(f'<li class="rv"><span class="k num">{e(a)}</span><p class="v">{e(b)}</p></li>' for a, b in items) + "</ul>"

def band(lang, key):
    name, alt, cap = C[lang]["bands"][key]
    return f'<figure class="band">{pic(name, alt, sizes="100vw")}<figcaption class="p-ink">{e(cap)}</figcaption></figure>'

def org_ld(lang):
    return {"@context": "https://schema.org", "@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/",
            "logo": "https://unicornfactorylisboa.com/wp-content/uploads/logo-unicorn-factory.svg", "email": "hello@unicornfactorylisboa.com",
            "address": {"@type": "PostalAddress", "streetAddress": "Av. Infante Dom Henrique 143", "postalCode": "1950-406", "addressLocality": "Lisboa", "addressCountry": "PT"},
            "parentOrganization": {"@type": "GovernmentOrganization", "name": "Câmara Municipal de Lisboa"},
            "sameAs": ["https://luma.com/user/unicornflisboa"]}

# ---------- pages ----------
def p_home(lang):
    L = C[lang]; H = L["home"]
    hero = f'''<section class="wl" aria-labelledby="h1">
<div class="wl-layer wl-top"><h1 id="h1" class="rise"><span class="vh">{e(H["h1_hidden"])} </span>{lines(H["h1"])}</h1></div>
<div class="wl-layer wl-bot" aria-hidden="true"><div class="h1c rise">{lines(H["h1"])}</div></div>
<p class="wl-sub after">{e(H["sub"])} <a href="#board">{e(H["sub_link"])}</a></p>
</section>'''
    tiles = f'''<section class="tiles" aria-labelledby="t-h">
<div class="tile tile-a p-ink"><h2 id="t-h" class="rise">{lines(H["t_slogan"])}</h2></div>
<div class="tile tile-b p-green"><p class="cap">{e(H["t_word_cap"])}</p><p class="big rv" aria-hidden="false">{e(H["t_word"])}</p></div>
<div class="tile tile-c">{pic("beato-crowd", H["t_photo_alt"], sizes="(max-width: 820px) 50vw, 33vw")}</div>
<div class="tile tile-d p-cream"><p class="rv">{e(H["t_text"])}</p></div>
</section>'''
    sheets = [("incubation", "p-pink", "beato-night", L["incubation"]["h1"], "sh_inc"), ("programs", "p-blue", "bridge", None, "sh_gsu"), ("hubs", "p-green", "rossio", None, "sh_hubs"), ("education", "p-ink", "alfama", None, "sh_edu")]
    S = L["sheets"]
    sh = ""
    for pg, col, ph, _, key in sheets:
        name, tag, p, cta, alt = S[key]
        sh += f'''<article class="sheet {col}"><h3>{e(name)}</h3><p class="tag">{e(tag)}</p><div class="body"><p>{e(p)}</p><a class="btn btn-ink" href="{url(lang, pg)}">{e(cta)} <span class="arrow" aria-hidden="true">→</span></a></div><div class="media">{pic(ph, alt)}</div></article>'''
    stack = f'<div class="stack-h"><h2 class="rise">{lines(H["sheets_h"])}</h2></div><section class="stack" aria-label="{e(" ".join(H["sheets_h"]))}">{sh}</section>'
    cmp = f'''<section class="cmp p-cream" aria-labelledby="cmp-h"><div class="cmp-top"><h2 id="cmp-h" class="rv">{e(H["cmp_h"])}</h2><div class="rv d1"><p>{e(H["cmp_p"])} <a href="{url(lang, "incubation")}#cost"><b>{e(H["cmp_cta"])} →</b></a></p></div></div>
<div class="cmp-specs"><div class="spec"><p class="w">{e(H["cmp_a"])}</p><p class="cap">{e(H["cmp_a_cap"])}</p></div><div class="spec"><p class="w">{e(H["cmp_b"])}</p><p class="cap">{e(H["cmp_b_cap"])}</p></div></div></section>'''
    st = H["stats"]
    steps = f'''<section class="steps" aria-labelledby="st-h"><div class="steps-h"><h2 id="st-h" class="rv">{e(H["stats_h"][0])}<br>{e(H["stats_h"][1])}</h2></div>
<div class="st st-1 p-pink rv"><p class="fig">{e(st[0][0])}</p><p>{e(st[0][1])}</p></div>
<div class="st st-2 p-ink rv d1"><p class="fig">{e(st[1][0])}</p><p>{e(st[1][1])}</p></div>
<div class="st st-3 p-blue rv d2"><p class="fig">{e(st[2][0])}</p><p>{e(st[2][1])}</p></div></section>'''
    act = [s for s in STARTUPS if s["e"] == "ativa"]
    pick = [s for s in act if 3 <= len(s["n"]) <= 14 and s["n"][0].isalpha()][::17][:14]
    made = " ".join(f'<a href="{url(lang, "startups")}?q={e(s["n"])}">{e(s["n"])}</a><span class="sl" aria-hidden="true">/</span>' for s in pick)
    made_sec = f'''<section class="sec wrap p-cream" aria-labelledby="made-h"><div class="sec-head"><h2 id="made-h" class="t-h2 rise">{lines(H["made_h"])}</h2><p class="rv">{e(H["made_p"])}</p></div>
<p class="plain rv">{made}</p><p class="more"><a class="btn" href="{url(lang, "startups")}">{e(H["made_cta"])} <span class="arrow" aria-hidden="true">→</span></a></p></section>'''
    vb = ""
    media = [pic("beato-night", L["alts"]["beato_night"], sizes="100vw"), f'<video data-inview muted loop playsinline preload="none" poster="/assets/img/tram-loop-poster-1920.webp" aria-label="{e(L["alts"]["tram_loop"])}"><source src="/assets/video/tram-loop.webm" type="video/webm"></video>', pic("bridge", L["alts"]["bridge"], sizes="100vw")]
    targets = {"Incubation": "incubation", "Programs": "programs", "About": "about"}
    for i, (verb, sent, tgt) in enumerate(H["verbs"]):
        tp = ["incubation", "programs", "about"][i]
        vb += f'<div class="vp">{media[i]}<div class="vw"><h2>{e(verb)}</h2></div><p class="vs">{e(sent)} <a href="{url(lang, tp)}">{e(L["nav"][tp])} →</a></p></div>'
    verbs = f'<section class="verbs" aria-label="{e(" / ".join(v[0] for v in H["verbs"]))}">{vb}</section>'
    quote = f'''<figure class="quote"><div class="who p-ink"><b>{e(H["quote_who"])}</b><span class="soft">{e(H["quote_role"])}</span></div><div class="what p-green"><blockquote class="rv"><p>“{e(H["quote"])}”</p></blockquote></div></figure>'''
    close = close_block(H["close_h"], H["close_p"], H["close_cta"], url(lang, "programs") + "#board")
    web = {"@context": "https://schema.org", "@type": "WebSite", "name": L["meta"]["site"], "url": absu(lang, "home"), "inLanguage": LOC[lang]}
    body = hero + tiles + board(lang, "lineup-home") + stack + cmp + steps + quote + made_sec + verbs + close
    return page(lang, "home", H["title"], H["desc"], body, [org_ld(lang), web])

def p_programs(lang):
    L = C[lang]; P = L["programs"]
    hero = poster_hero(lang, P["h1"], P["lead"], P["cta"], "#board", "p-green", "bridge", "tilt-l blunt", L["alts"]["bridge"])
    act = ""
    cols = ["p-pink", "p-blue", "p-green"]
    for i, k in enumerate(["gsu", "mc", "fstt"]):
        name, tag, p, partners, cta, href, _big = L["active"][k]
        b = BOARD[i]
        act += f'''<article class="sheet {cols[i]}"><h3>{e(name)}</h3><p class="tag" data-deadline="{b[4]}">{e(P["closes"])} {e(fmt_date(b[4], lang))} · <span class="left">{e(fmt_date(b[4], lang))}</span></p>
<div class="body"><p>{e(p)}</p><dl class="meta"><dt>{e(P["partners"])}</dt><dd>{e(partners)}</dd></dl><a class="btn btn-ink" href="{e(href)}">{e(cta)} <span class="arrow" aria-hidden="true">↗</span></a></div>
<div class="media">{pic(["oriente", "tram", "ribeira"][i], P["active_alt"][k])}</div></article>'''
    active = f'<div class="stack-h"><h2 class="rise">{lines(P["active_h"])}</h2></div><section class="stack" aria-label="{e(" ".join(P["active_h"]))}">{act}</section>'
    ts = P["thematic_stats"]
    tstats = f'''<section class="sec wrap" aria-labelledby="th-h"><div class="sec-head"><h2 id="th-h" class="t-h2 rv">{e(P["thematic_h"])}</h2><p class="rv">{e(P["thematic_p"])}</p></div>
{figrows(ts)}</section>'''
    tstats = tstats.replace(" style-none", "")
    th_rows = ""
    for name, key, partners, status, href in THEMATIC:
        sec = L["thematic"][key]
        stt = {"open": P["status_open"], "closed": P["status_closed"], "progress": P["status_progress"]}[status]
        nm = f'<a href="{e(href)}">{e(name)} ↗</a>' if href else e(L["thematic"].get(key + "_n", name))
        th_rows += f'<li><span class="k">{nm}</span><p class="v">{e(sec)}<br><span class="soft t-sm">{e(P["partners"])}: {e(partners)}</span></p><span class="e">{e(stt)}</span></li>'
    past = f'<section class="sec wrap" aria-labelledby="past-h"><div class="sec-head"><h2 id="past-h" class="t-h2 rise">{lines(P["past_h"])}</h2></div><ul class="rows">{th_rows}</ul></section>'
    how = f'<section class="sec wrap p-cream" aria-labelledby="how-h"><div class="sec-head"><h2 id="how-h" class="t-h2 rv">{e(P["how_h"])}</h2></div><div class="blocks">' + "".join(f'<div class="{c} rv d{i}"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, ((a, b), c) in enumerate(zip(P["how"], ["p-ink", "p-pink", "p-blue", "p-green"]))) + '</div></section>'
    quote = f'<figure class="quote"><div class="who p-ink"><b>{e(P["fstt_who"])}</b><span class="soft">{e(P["fstt_role"])}</span></div><div class="what p-pink"><blockquote class="rv"><p>“{e(P["fstt_quote"])}”</p></blockquote></div></figure>'
    close = close_block(P["close_h"], P["close_p"], P["close_cta"], url(lang, "hubs"))
    evs = []
    for i, k in enumerate(["gsu", "mc", "fstt"]):
        evs.append({"@context": "https://schema.org", "@type": "Event", "name": L["active"][k][0] + " — " + ("applications" if lang == "en" else "candidaturas"), "startDate": BUILD_DATE, "endDate": BOARD[i][4][:10], "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled", "location": {"@type": "VirtualLocation", "url": BOARD[i][7]}, "organizer": {"@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/"}})
    body = hero + board(lang, "lineup-programs", heading=P["board_h"]) + active + tstats + how + past + quote + close
    return page(lang, "programs", P["title"], P["desc"], body, evs)

def p_incubation(lang):
    L = C[lang]; I = L["incubation"]
    hero = poster_hero(lang, I["h1"], I["lead"], I["cta"], APPLY_INC, "p-pink", "beato-night", "arch", L["alts"]["beato_night"]).replace('<span class="arrow" aria-hidden="true">↓</span>', '<span class="arrow" aria-hidden="true">↗</span>')
    st = I["stages"]; tones = {"idea": "p-blue", "preseed": "p-green", "seed": "p-green", "series": "p-blue"}
    links = {"idea": "https://academia.futureinnovators.pt/", "preseed": APPLY_INC, "seed": APPLY_INC, "series": "https://global-scalingup.unicornfactorylisboa.com/"}
    btns = "".join(f'<button type="button" data-stage="{k}" data-tone="{tones[k]}" aria-pressed="{"true" if k == "preseed" else "false"}" aria-controls="verdict"><b>{e(v[0])}</b><span>{e(v[1])}</span></button>' for k, v in st.items())
    tpls = "".join(f'<template id="v-{k}"><h3>{e(v[2])}</h3><p>{e(v[3])}</p><a class="btn btn-ink" href="{links[k]}">{e(v[4])} <span class="arrow" aria-hidden="true">↗</span></a></template>' for k, v in st.items())
    pv = st["preseed"]
    stage = f'''<section class="sec wrap" aria-labelledby="stage-h"><div class="sec-head"><h2 id="stage-h" class="t-h2 rv">{e(I["stage_h"])}</h2><p class="rv">{e(I["stage_p"])}</p></div>
<div class="stages" data-stages role="group" aria-label="{e(I["stage_h"])}">{btns}</div>
<div class="verdict p-green" id="verdict" aria-live="polite"><h3>{e(pv[2])}</h3><p>{e(pv[3])}</p><a class="btn btn-ink" href="{APPLY_INC}">{e(pv[4])} <span class="arrow" aria-hidden="true">↗</span></a></div>{tpls}</section>'''
    cad = "".join(f'<div class="{c} rv d{i}"><p class="t-sm caps">{e(a)}</p><h3>{e(b)}</h3><p>{e(d)}</p></div>' for i, ((a, b, d), c) in enumerate(zip(I["cadence"], ["p-pink", "p-blue", "p-green"])))
    gets = "".join(f'<li><span class="k">{e(a)}</span><p class="v">{e(b)}</p></li>' for a, b in I["gets"])
    get = f'''<section class="sec wrap" aria-labelledby="get-h"><div class="sec-head"><h2 id="get-h" class="t-h2 rise">{lines(I["get_h"])}</h2></div>
<div class="blocks blocks-3">{cad}<div class="p-ink rv d3"><p class="t-sm caps">{e(I["criteria_note"])}</p><h3>+250</h3><p>{e(L["incubation_extra"]["active"])}</p></div></div><ul class="rows">{gets}</ul></section>'''
    calc = f'''<section class="sec wrap p-cream" id="cost" aria-labelledby="cost-h"><div class="sec-head"><h2 id="cost-h" class="t-h2 rv">{e(I["cost_h"])}</h2><p class="rv">{e(I["cost_p"])}</p></div>
<div class="calc"><form id="cost-form" onsubmit="return false">
<fieldset><legend>{e(I["ws"])}</legend><div class="opt">
<label><input type="radio" name="ws" value="none" checked><span><b>{e(I["ws_none"])}</b><br><span class="t-sm">{e(I["ws_none_d"])}</span></span><span class="pr">+0 €</span></label>
<label><input type="radio" name="ws" value="desk"><span><b>{e(I["ws_desk"])}</b><br><span class="t-sm">{e(I["ws_desk_d"])}</span></span><span class="pr">+100 €</span></label>
<label><input type="radio" name="ws" value="office"><span><b>{e(I["ws_office"])}</b><br><span class="t-sm">{e(I["ws_office_d"])}</span></span><span class="pr">+260 €</span></label>
</div></fieldset>
<fieldset id="seat-row" hidden><legend>{e(I["seats"])}</legend><div class="stepper"><button type="button" data-seat="-1" aria-label="{e(I["seat_less"])}">−</button><output id="seats-out" aria-live="polite">1</output><button type="button" data-seat="1" aria-label="{e(I["seat_more"])}">+</button></div></fieldset>
<label class="toggle"><input type="checkbox" id="vat"> {e(I["vat"])}</label>
</form>
<div class="out p-ink" aria-live="polite"><div><p class="total" id="t-month">90 €</p><p>{e(I["per_month"])}, <span id="t-vat">{e(L["js"]["exVat"])}</span></p></div>
<dl><dt>{e(I["membership"])}</dt><dd id="t-base">90 €</dd><dt>{e(I["workspace"])}</dt><dd id="t-ws">0 €</dd><dt>{e(I["enrolment"])}</dt><dd id="t-enrol">120 €</dd><dt>{e(I["first_year"])}</dt><dd id="t-year">1200 €</dd></dl></div></div></section>'''
    calc = calc.replace(' onsubmit="return false"', "")
    bt = "".join(f'<div class="batch {c}" data-apply-month="{m}"><h3>{e(n)}</h3><p><b>{e(a)}</b><br>{e(s)}<br><span class="badge" hidden>{e(I["batch_next"])}</span></p></div>' for (n, a, s, m), c in zip(I["batches"], ["p-blue", "p-green", "p-pink", "p-ink"]))
    batches = f'<section class="sec-batches" aria-labelledby="b-h"><div class="stack-h"><h2 id="b-h" class="rise">{lines(I["batches_h"])}</h2></div><div class="batches">{bt}</div></section>'
    crit = "".join(f'<li><span class="k">{e(a)}</span><p class="v">{e(b)}</p></li>' for a, b in I["criteria"])
    steps = "".join(f'<div class="{c} rv d{i}"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, ((a, b), c) in enumerate(zip(I["steps"], ["p-ink", "p-pink", "p-blue"])))
    prep = "".join(f"<li>{e(x)}</li>" for x in I["prep"]); tips = "".join(f"<li>{e(x)}</li>" for x in I["tips"])
    criteria = f'''<section class="sec wrap" aria-labelledby="cr-h"><div class="sec-head"><h2 id="cr-h" class="t-h2 rv">{e(I["criteria_h"])}</h2><p class="rv">{e(I["criteria_note"])}</p></div><ul class="rows">{crit}</ul></section>
<section class="sec wrap p-cream" aria-labelledby="sp-h"><div class="sec-head"><h2 id="sp-h" class="t-h2 rv">{e(I["steps_h"])}</h2></div><div class="blocks blocks-3">{steps}<div class="p-green rv d3"><h3>{e(I["prep_h"])}</h3><ul class="prose">{prep}</ul><h3>{e(I["tips_h"])}</h3><ul class="prose">{tips}</ul></div></div></section>'''
    q1, q2 = I["quotes"]
    quotes = f'<figure class="quote"><div class="who p-ink"><b>{e(q1[1])}</b><span class="soft">{e(q1[2])}</span></div><div class="what p-blue"><blockquote class="rv"><p>“{e(q1[0])}”</p></blockquote></div></figure><figure class="quote"><div class="who p-ink"><b>{e(q2[1])}</b><span class="soft">{e(q2[2])}</span></div><div class="what p-pink"><blockquote class="rv"><p>“{e(q2[0])}”</p></blockquote></div></figure>'
    faq = "".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q, a in I["faq"])
    faqsec = f'<section class="sec wrap" aria-labelledby="faq-h"><div class="sec-head"><h2 id="faq-h" class="t-h2 rv">{e(I["faq_h"])}</h2></div><div class="faq">{faq}</div></section>'
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in I["faq"]]}
    offer = {"@context": "https://schema.org", "@type": "Service", "name": "Incubation Program — Unicorn Factory Lisboa", "provider": {"@type": "Organization", "name": "Unicorn Factory Lisboa"}, "areaServed": "Worldwide", "offers": {"@type": "Offer", "price": "90", "priceCurrency": "EUR", "description": "€90 + VAT per month, 12-month minimum, €120 enrolment fee", "url": APPLY_INC}}
    close = close_block(I["close_h"], I["close_p"], I["close_cta"], APPLY_INC, ext=True)
    body = hero + stage + get + band(lang, "inc_crowd") + calc + batches + criteria + band(lang, "inc_comercio") + quotes + faqsec + close
    return page(lang, "incubation", I["title"], I["desc"], body, [faq_ld, offer])

def osm(addr): return "https://www.openstreetmap.org/search?query=" + re.sub(r"\s+", "+", re.sub(r",\s*\d+(st|rd|nd|th)? (floor|andar)", "", addr))

def p_hubs(lang):
    L = C[lang]; Hh = L["hubs"]
    hero = poster_hero(lang, Hh["h1"], Hh["lead"], Hh["cta"], "#tiers", "p-blue", "rossio", "circ", (HUB_ALT["rossio"] if lang == "en" else L["hub_alt"]["rossio"]))
    sh = ""
    for key, col, ph, addr, partners, site in HUBS:
        name, tag, p = Hh["list"][key]
        addr_t = L["hub_addr"].get(key, addr) if addr else Hh["no_address"]
        parts = L["hub_partners"].get(key, partners)
        med = f'<div class="media">{pic(ph, L["hub_alt"].get(ph, HUB_ALT.get(ph, "")))}</div>' if ph else f'<div class="media drawn {"p-green" if col != "p-green" else "p-pink"}"><p class="big" aria-hidden="true">{e(name)}</p></div>'
        maplink = f' · <a href="{osm(addr)}">{e(Hh["map"])} ↗</a>' if addr else ""
        prt = f'<dt>{e(Hh["partners"])}</dt><dd>{e(parts)}</dd>' if key != "beato" else ""
        sh += f'''<article class="sheet {col}" id="hub-{key}"><h3>{e(name)}</h3><p class="tag">{e(tag)}</p><div class="body"><p>{e(p)}</p><dl class="meta"><dt>{e(Hh["address"])}</dt><dd>{e(addr_t)}{maplink}</dd>{prt}</dl><a class="btn btn-ink" href="{site}">{e(Hh["visit"])} <span class="arrow" aria-hidden="true">↗</span></a></div>{med}</article>'''
    stack = f'<div class="stack-h"><h2 class="rise">{lines(Hh["sheets_h"])}</h2></div><section class="stack" aria-label="{e(" ".join(Hh["sheets_h"]))}">{sh}</section>'
    inside = f'<section class="sec wrap" aria-labelledby="in-h"><div class="sec-head"><h2 id="in-h" class="t-h2 rv">{e(Hh["inside_h"])}</h2></div><div class="blocks">' + "".join(f'<div class="{c} rv d{i}"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, ((a, b), c) in enumerate(zip(Hh["inside"], ["p-pink", "p-ink", "p-blue", "p-green"]))) + "</div></section>"
    tiers = f'''<section class="cmp p-cream" id="tiers" aria-labelledby="tiers-h"><div class="cmp-top"><h2 id="tiers-h" class="rv">{e(Hh["tiers_h"])}</h2><div class="rv d1"><p>{e(Hh["tiers_p"])}</p><p><b>Immersion</b>: {e(Hh["tier_a_d"])}</p><p><b>Catalyst</b>: {e(Hh["tier_b_d"])}</p></div></div>
<div class="cmp-specs"><div class="spec"><p class="w">{e(Hh["tier_a"])}</p><p class="cap">{e(Hh["tier_a_cap"])}</p></div><div class="spec"><p class="w">{e(Hh["tier_b"])}</p><p class="cap">{e(Hh["tier_b_cap"])}</p></div></div></section>'''
    tiers = tiers.replace('class="cmp p-cream"', 'class="cmp p-cream cmp-tall"')
    places = []
    for key, col, ph, addr, partners, site in HUBS:
        if not addr: continue
        a = addr.split(",")
        places.append({"@context": "https://schema.org", "@type": "Place", "name": Hh["list"][key][0], "url": site, "address": {"@type": "PostalAddress", "streetAddress": a[0], "addressLocality": "Lisboa", "addressCountry": "PT"}})
    close = close_block(Hh["close_h"], Hh["close_p"], Hh["close_cta"], "https://tally.so/r/mZB1Mo", ext=True)
    body = hero + stack + inside + tiers + close
    return page(lang, "hubs", Hh["title"], Hh["desc"], body, places)

def norm(s): return unicodedata.normalize("NFD", (s or "").lower()).encode("ascii", "ignore").decode()

def p_startups(lang):
    L = C[lang]; S = L["startups"]
    hero = poster_hero(lang, S["h1"], S["lead"], S["cta"], "#dir-tools", "p-ink", None)
    inds = collections.Counter(i for s in STARTUPS for i in s["i"])
    ctry = collections.Counter(s["c"] for s in STARTUPS if s["c"])
    cname = (lambda c: COUNTRY_PT.get(c, c)) if lang == "pt" else (lambda c: c)
    iname = (lambda i: IND_PT.get(i, i)) if lang == "pt" else (lambda i: i)
    iopt = "".join(f'<option value="{e(i)}">{e(iname(i))} ({n})</option>' for i, n in sorted(inds.items(), key=lambda x: norm(iname(x[0]))))
    copt = "".join(f'<option value="{e(c)}">{e(cname(c))} ({n})</option>' for c, n in sorted(ctry.items(), key=lambda x: cname(x[0])))
    tools_ = f'''<div class="dir-tools" id="dir-tools">
<label for="q">{e(S["search"])}<input id="q" type="search" placeholder="{e(S["search_ph"])}" autocomplete="off" enterkeyhint="search"></label>
<label for="fi">{e(S["industry"])}<select id="fi"><option value="">{e(S["any_industry"])}</option>{iopt}</select></label>
<label for="fc">{e(S["country"])}<select id="fc"><option value="">{e(S["any_country"])}</option>{copt}</select></label>
<label for="fs">{e(S["status"])}<select id="fs"><option value="">{e(S["any_status"])}</option><option value="ativa">{e(S["active"])}</option><option value="alumni">{e(S["alumni"])}</option></select></label></div>
<div class="dir-count"><b id="dir-n" role="status" aria-live="polite">{e(L["js"]["companies"].replace("{n}", str(len(STARTUPS))))}</b><button class="btn btn-ink btn-sm" type="button" id="dir-reset">{e(S["reset"])}</button></div>'''
    lis = ""
    for i, s in enumerate(sorted(STARTUPS, key=lambda x: x["n"].lower())):
        bl = BLURB_PT.get(s["s"], s.get("b") or "") if lang == "pt" else (s.get("b") or "")
        key = norm(" ".join([s["n"], s.get("b") or "", bl if lang == "pt" else "", s["c"] or "", cname(s["c"]) if s["c"] else "", " ".join(iname(x) for x in s["i"])]))
        logo = f'<img class="lg" src="{e(s["l"])}" alt="" width="56" height="56" loading="lazy" decoding="async" referrerpolicy="no-referrer">' if s.get("l") else f'<span class="mono" aria-hidden="true">{e(s["n"][:1].upper())}</span>'
        nm = f'<a href="{e(s["w"])}" rel="noopener nofollow">{e(s["n"])}<span class="vh"> ({e(S["website"])})</span></a>' if s.get("w") else e(s["n"])
        country = cname(s["c"]) if s["c"] else S["no_country"]
        status = S["active"] if s["e"] == "ativa" else S["alumni"]
        hid = " hidden" if i >= 60 else ""
        lis += f'<li data-k="{e(key)}" data-i="{e(" ".join(x.replace(" ", "_") for x in s["i"]))}" data-c="{e(s["c"] or "")}" data-s="{s["e"]}"{hid}>{logo}<div><p class="nm">{nm}</p></div><p class="bl">{e(bl)}</p><p class="tg">{e(", ".join(iname(x) for x in s["i"]))}<br><span class="soft">{e(country)}</span></p><span class="stt {"alumni" if s["e"] != "ativa" else ""}">{e(status)}</span></li>'
    # industry filter values use underscores for multiword
    tools_ = re.sub(r'<option value="([^"]+)">', lambda m: f'<option value="{m.group(1).replace(" ", "_")}">' if m.group(1) and "(" not in m.group(1) else m.group(0), tools_)
    top_i = inds.most_common(10); mx = top_i[0][1]
    bars_i = "".join(f'<li><span>{e(iname(i))}</span><span class="b" style-w="{round(n/mx*100)}"></span><span class="n">{n}</span></li>' for i, n in top_i)
    top_c = ctry.most_common(10); mxc = top_c[0][1]
    bars_c = "".join(f'<li><span>{e(cname(c))}</span><span class="b" style-w="{round(n/mxc*100)}"></span><span class="n">{n}</span></li>' for c, n in top_c)
    stats = f'''<section class="sec wrap p-cream" aria-labelledby="sx-h"><h2 id="sx-h" class="vh">{e(S["sectors_h"])}</h2><div class="cols2"><div class="l"><h3 class="t-lead">{e(S["sectors_h"])}</h3><ul class="bars">{bars_i}</ul></div><div class="r"><h3 class="t-lead">{e(S["countries_h"])}</h3><ul class="bars">{bars_c}</ul></div></div><p class="t-sm soft prose">{e(S["data_note"])}</p></section>'''
    body = hero + f'<section class="sec wrap" aria-labelledby="dir-h"><h2 id="dir-h" class="vh">{e(" ".join(S["h1"]))}</h2>{tools_}<ul class="dir" id="dir">{lis}</ul><p class="board-empty" id="dir-empty" hidden>{e(S["empty"])}</p><p class="more"><button class="btn" type="button" id="more">{e(S["more"])}</button></p></section>' + stats
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": " ".join(S["h1"]), "numberOfItems": len(STARTUPS)}
    return page(lang, "startups", S["title"], S["desc"], body, [il])

def p_events(lang):
    L = C[lang]; V = L["events"]
    hero = poster_hero(lang, V["h1"], V["lead"], V["cta"], "#board", "p-pink", "tram", "tilt-l", L["alts"]["tram"])
    evs = sorted(EVENTS, key=lambda x: x["starts_at"])
    now = datetime.datetime.fromisoformat(BUILD_DATE + "T12:00:00+00:00")
    up = [x for x in evs if datetime.datetime.fromisoformat(x["ends_at"]) >= now]; past = [x for x in evs if x not in up]
    nx = up[0]; k, loc = EVKEY[nx["url"]]; nm, fmt, ds = V["ev"][k]
    ics = lambda x, k, loc: e(json.dumps({"id": x["id"], "s": x["starts_at"], "e": x["ends_at"], "n": V["ev"][k][0], "l": loc, "u": x["url"], "f": k}, ensure_ascii=False))
    nexts = f'''<section class="evt-next" aria-labelledby="nx-h"><div class="p-blue"><div><p class="t-sm caps">{e(V["next"])}</p><h2 id="nx-h" class="rv">{e(nm)}</h2></div><div><p>{e(ds)}</p><p class="t-lead"><b>{e(fmt_date(nx["starts_at"], lang, True))}</b> · {e(loc if lang == "en" else L["ev_loc"].get(loc, loc))}</p></div></div>
<aside class="p-ink"><img class="poster" src="{e(nx["image_url_pequena"])}" alt="{e(V["poster_alt"])}: {e(nm)}" width="800" height="800" loading="lazy" decoding="async" referrerpolicy="no-referrer"><div><p class="t-sm caps">{e(V["starts_in"])}</p><p class="cd" data-until="{nx["starts_at"]}">—</p></div><div><p><a class="btn" href="{nx["url"]}">{e(V["register"])} <span class="arrow" aria-hidden="true">↗</span></a></p><p><button class="ics" type="button" data-ics="{ics(nx, k, loc)}">{e(V["ics"])}</button></p></div></aside></section>'''
    def rows(lst, closed=False):
        r = ""
        for x in lst:
            k, loc = EVKEY[x["url"]]; nm, fmt, ds = V["ev"][k]
            locs = loc if lang == "en" else L["ev_loc"].get(loc, loc)
            r += f'<tr class="row{" closed" if closed else ""}"><td class="c1"><a href="{x["url"]}">{e(nm)}</a></td><td class="c2">{e(fmt)}</td><td class="c3">{e(locs)}</td><td class="c4">{e(fmt_date(x["starts_at"], lang, True))}</td></tr>'
        return r
    B = L["board"]
    tbl = f'''<section class="board p-cream" id="board" aria-labelledby="ev-h"><div class="board-head"><h2 id="ev-h" class="rv">{e(V["board_h"])}</h2><a class="btn btn-ink" href="https://luma.com/user/unicornflisboa">{e(V["all"])} <span class="arrow" aria-hidden="true">↗</span></a></div>
<table class="lineup"><caption class="vh">{e(V["board_h"])}</caption><thead><tr><th scope="col" class="c1">{e(B["h_event"])}</th><th scope="col" class="c2">{e(B["h_format"])}</th><th scope="col" class="c3">{e(B["h_where"])}</th><th scope="col" class="c4">{e(B["h_when"])}</th></tr></thead>
<tbody><tr><th scope="rowgroup" colspan="4">{e(V["upcoming"])}</th></tr>{rows(up)}</tbody><tbody><tr><th scope="rowgroup" colspan="4">{e(V["past"])}</th></tr>{rows(past, True)}</tbody></table></section>'''
    ld = []
    for x in evs:
        k, loc = EVKEY[x["url"]]
        online = loc == "Online"
        ld.append({"@context": "https://schema.org", "@type": "Event", "name": V["ev"][k][0], "description": V["ev"][k][2], "startDate": x["starts_at"], "endDate": x["ends_at"], "url": x["url"],
                   "eventAttendanceMode": "https://schema.org/" + ("OnlineEventAttendanceMode" if online else "OfflineEventAttendanceMode"), "eventStatus": "https://schema.org/EventScheduled",
                   "location": {"@type": "VirtualLocation", "url": x["url"]} if online else {"@type": "Place", "name": loc, "address": {"@type": "PostalAddress", "addressLocality": "Lisboa", "addressCountry": "PT"}},
                   "organizer": {"@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/"}})
    close = close_block(V["close_h"], V["close_p"], V["close_cta"], "https://luma.com/user/unicornflisboa", ext=True)
    body = hero + nexts + band(lang, "ev_night") + tbl + close
    return page(lang, "events", V["title"], V["desc"], body, ld)

def p_education(lang):
    L = C[lang]; D = L["education"]
    hero = poster_hero(lang, D["h1"], D["lead"], D["cta"], "#ages", "p-green", "alfama", "arch", L["alts"]["alfama"])
    links = ["https://luma.com/j6ef7j1j", "https://unicornfactorylisboa.fillout.com/iss2027preregistrations", "https://academia.futureinnovators.pt/", None]
    sh = ""
    for (age, name, p, when, cta, st), col, link in zip(D["progs"], ["p-pink", "p-blue", "p-green", "p-ink"], links):
        btn = f'<a class="btn btn-ink" href="{link}">{e(cta)} <span class="arrow" aria-hidden="true">↗</span></a>' if link else f'<p class="t-lead"><b>{e(cta)}</b></p>'
        sh += f'<article class="sheet {col}"><h3>{e(name)}</h3><p class="tag">{e(age)}</p><div class="body"><p>{e(p)}</p><p><b>{e(when)}</b></p>{btn}</div><div class="media drawn {"p-cream" if col != "p-ink" else "p-pink"}"><p class="big" aria-hidden="true">{e(age)}</p></div></article>'
    stack = f'<div class="stack-h" id="ages"><h2 class="rise">{lines([D["pick_h"]]) if isinstance(D["pick_h"], str) else lines(D["pick_h"])}</h2></div><section class="stack" aria-label="{e(D["pick_h"])}">{sh}</section>'
    s = D["stats"]
    stats = f'<section class="sec wrap" aria-labelledby="es-h"><div class="sec-head"><h2 id="es-h" class="t-h2 rise">{lines(D["stats_h"])}</h2></div>' + figrows(s) + "</section>"
    how = f'<section class="sec wrap p-cream" aria-labelledby="eh-h"><div class="sec-head"><h2 id="eh-h" class="t-h2 rv">{e(D["how_h"])}</h2></div><ul class="rows">' + "".join(f'<li><span class="k">{e(a)}</span><p class="v">{e(b)}</p></li>' for a, b in D["how"]) + "</ul></section>"
    close = close_block(D["close_h"], D["close_p"], D["close_cta"], "mailto:education@unicornfactorylisboa.com", ext=True)
    ld = {"@context": "https://schema.org", "@type": "EducationalOrganization", "name": "Unicorn Factory Lisboa — Education", "email": "education@unicornfactorylisboa.com", "url": absu(lang, "education")}
    body = hero + stack + band(lang, "edu_xabregas") + stats + how + band(lang, "edu_comercio") + close
    return page(lang, "education", D["title"], D["desc"], body, [ld])

def p_about(lang):
    L = C[lang]; A = L["about"]
    hero = poster_hero(lang, A["h1"], A["lead"], A["cta"], "#contact", "p-cream", "fontes", "blunt", HUB_ALT["fontes"] if lang == "en" else L["hub_alt"]["fontes"])
    story = "".join(f'<li><span class="k num">{e(y)}</span><p class="v">{e(t)}</p></li>' for y, t in A["story"])
    storysec = f'<section class="sec wrap p-pink" aria-labelledby="sy-h"><div class="sec-head"><h2 id="sy-h" class="t-h2 rise">{lines(A["story_h"])}</h2><p class="rv"><a href="https://www.beato.unicornfactorylisboa.com/sobre">{e(A["story_src"])} ↗</a></p></div><ol class="rows">{story}</ol></section>'
    areas = f'<section class="sec wrap" aria-labelledby="ar-h"><div class="sec-head"><h2 id="ar-h" class="t-h2 rv">{e(A["areas_h"])}</h2></div><div class="blocks blocks-6">' + "".join(f'<div class="{c} rv d{i%4}"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, ((a, b), c) in enumerate(zip(A["areas"], ["p-ink", "p-blue", "p-pink", "p-green", "p-blue", "p-ink"]))) + "</div></section>"
    cts = "".join(f'<li><span class="k">{e(a)}</span><p class="v"><a href="mailto:{b}">{b}</a></p></li>' for a, b in A["contacts"])
    routes = "".join(f'<li><span class="k">{e(a)}</span><p class="v">{e(b)}</p><span class="e"><a href="https://unicornfactorylisboa.com/contacts/">↗</a></span></li>' for a, b in A["routes"])
    contact = f'''<section class="sec wrap p-cream" id="contact" aria-labelledby="ct-h"><div class="sec-head"><h2 id="ct-h" class="t-h2 rv">{e(A["contact_h"])}</h2><p class="rv">{e(A["contact_note"])}</p></div><ul class="rows">{cts}</ul>
<h3 class="t-lead" id="rt-h">{e(A["routes_h"])}</h3><ul class="rows" aria-labelledby="rt-h">{routes}</ul></section>'''
    contact = contact.replace('<h3 class="t-lead" id="rt-h">', '<h3 class="t-lead rt" id="rt-h">')
    close = close_block(A["close_h"], A["close_p"], A["close_cta"], "mailto:hello@unicornfactorylisboa.com", ext=True)
    body = hero + storysec + band(lang, "about_comercio") + areas + contact + close
    return page(lang, "about", A["title"], A["desc"], body, [org_ld(lang)])

def p_audit(lang):
    L = C[lang]; U = L["audit"]
    hero = poster_hero(lang, U["h1"], U["lead"], U["cta"], "#findings", "p-ink", None)
    pill = AUDIT["pillars"]
    side = "".join(f'<div class="{c} rv d{i%4}"><span>{e(U["pillar_names"][k])}</span><b>{v["primary_score_out_of_100"]}</b></div>' for i, ((k, v), c) in enumerate(zip(pill.items(), ["p-pink", "p-blue", "p-green", "p-pink", "p-blue"])))
    score = f'<section class="score" aria-labelledby="sc-h"><div class="s-main p-green"><h2 id="sc-h" class="t-sm caps">{e(U["score_cap"])}</h2><p class="fig">43.3</p><p>{e(U["models_p"])}</p></div><div class="s-side">{side}</div></section>'
    models = [("Gemini 4 Neon", 42), ("Claude Opus 4.8", 45), ("GPT-5.4", 41), ("Grok 4.7", 45)]
    mb = "".join(f'<li><span>{e(m)}</span><span class="b" style-w="{v}"></span><span class="n">{v}</span></li>' for m, v in models)
    msec = f'<section class="sec wrap" aria-labelledby="md-h"><div class="cols2"><div class="l"><h2 id="md-h" class="t-h2 rv">{e(U["models_h"])}</h2></div><div class="r"><ul class="bars">{mb}</ul><p class="t-sm soft">{e(U["no_breach"])}</p></div></div></section>'
    cf = "".join(f'<li><span class="k"><span class="sev sev-{s.lower()}">{e(L["sev"][s])}</span></span><p class="v">{e(t)}</p></li>' for s, t in U["content"])
    content = f'<section class="sec wrap p-cream" aria-labelledby="cf-h"><div class="sec-head"><h2 id="cf-h" class="t-h2 rise">{lines(U["content_h"])}</h2><p class="rv">{e(U["content_p"])}</p></div><ul class="rows">{cf}</ul></section>'
    trs = ""
    for f in FINDINGS[lang]:
        trs += f'<tr><td class="id">{e(f["id"])}</td><td><span class="sev sev-{f["sev"]}">{e(L["sev"][f["sev"].capitalize()])}</span></td><td>{e(U["pillar_names"][f["pillar"]])}</td><td>{e(f["finding"])}</td><td>{e(f["fix"])}</td></tr>'
    table = f'''<section class="sec wrap" id="findings" aria-labelledby="fd-h"><div class="sec-head"><h2 id="fd-h" class="t-h2 rv">{e(U["findings_h"])}</h2><p class="rv">{e(U["method"])}</p></div><div class="tscroll"><table class="ftable"><caption class="vh">{e(U["findings_h"])}</caption><thead><tr><th scope="col">{e(U["f_id"])}</th><th scope="col">{e(L["sev"]["label"])}</th><th scope="col">{e(U["f_pillar"])}</th><th scope="col">{e(U["f_finding"])}</th><th scope="col">{e(U["f_fix"])}</th></tr></thead><tbody>{trs}</tbody></table></div></section>'''
    fx = "".join(f'<article class="sheet {c}"><h3>{e(a)}</h3><div class="body"><p>{e(b)}</p></div><div class="media drawn {d}"><p class="big" aria-hidden="true">{i+1:02d}</p></div></article>' for i, ((a, b), c, d) in enumerate(zip(U["fixes"], ["p-pink", "p-blue", "p-green", "p-ink", "p-pink", "p-blue"], ["p-ink", "p-cream", "p-ink", "p-green", "p-cream", "p-green"])))
    fx = re.sub(r'<p class="big" aria-hidden="true">\d\d</p>', "", fx)
    fixes = f'<div class="stack-h"><h2 class="rise">{lines(U["fixes_h"])}</h2></div><section class="stack" aria-label="{e(" ".join(U["fixes_h"]))}">{fx}</section>'
    close = close_block(U["close_h"], U["close_p"], U["close_cta"], REPO, ext=True)
    rep = {"@context": "https://schema.org", "@type": "Report", "name": U["title"], "about": "https://unicornfactorylisboa.com/", "author": {"@type": "Person", "name": "Paul Fleury", "url": "https://paulfleury.com/"}, "datePublished": BUILD_DATE, "inLanguage": LOC[lang]}
    body = hero + score + band(lang, "audit_desktop") + msec + content + band(lang, "audit_challenge") + table + band(lang, "audit_mobile") + fixes + close
    return page(lang, "audit", U["title"], U["desc"], body, [rep])

def p_404(lang):
    L = C[lang]; N = L["nf"]
    body = f'<section class="nf p-pink"><h1 class="rise">{lines(N["h1"])}</h1><p class="after">{e(N["p"])}</p><p class="after"><a class="btn btn-ink" href="{url(lang, "home")}">{e(N["cta"])} →</a></p></section>'
    return head(lang, "home", N["title"], N["p"], []).replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"') + header(lang, "home") + f'<main id="main">{body}</main>' + footer(lang, "home")

PAGEFN = {"home": p_home, "programs": p_programs, "incubation": p_incubation, "hubs": p_hubs, "startups": p_startups, "events": p_events, "education": p_education, "about": p_about, "audit": p_audit}

def _longify(m):
    tag, cls, inner = m.group(1), m.group(2), m.group(3)
    txt = re.sub(r"<[^>]+>", "", inner)
    if "rise" in cls or len(txt) <= 16: return m.group(0)
    return f'<{tag} class="{cls} long"' + m.group(0)[len(f'<{tag} class="{cls}"'):]

def post(htmls):
    htmls = re.sub(r'<(h2|h3)(?: id="[^"]*")? class="([^"]*t-h2[^"]*)"[^>]*>(.*?)</\1>', lambda m: m.group(0).replace(f'class="{m.group(2)}"', f'class="{m.group(2)} long"', 1) if ("rise" not in m.group(2) and len(re.sub(r"<[^>]+>", "", m.group(3))) > 16) else m.group(0), htmls)
    # inline width hints become CSS custom properties via a class map (CSP: no style attributes)
    def rep(m):
        return f' data-w="{m.group(1)}"'
    htmls = re.sub(r' style-w="(\d+)"', rep, htmls)
    # keep amounts with their currency and units (Portuguese "90 €", "55 M€", "3.º andar")
    htmls = re.sub(r'(?<=\d) (?=M?€|mil\b|%)', '\u00a0', htmls)
    return htmls

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for lang in LANGS:
        for pg in ORDER:
            path = os.path.join(OUT, url(lang, pg).lstrip("/"), "index.html")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf-8").write(post(PAGEFN[pg](lang)))
        p404 = os.path.join(OUT, ("" if lang == "en" else "pt/") + "404.html")
        open(p404, "w", encoding="utf-8").write(post(p_404(lang)))
    # static assets
    A = os.path.join(OUT, "assets"); os.makedirs(os.path.join(A, "fonts")); os.makedirs(os.path.join(A, "video"))
    css = open(os.path.join(ROOT, "src", "styles.css"), encoding="utf-8").read()
    css += "\n/* width hints (generated, CSP-safe) */\n" + "".join(f'.b[data-w="{i}"]{{width:{i}%}}' for i in range(0, 101))
    open(os.path.join(A, "styles.css"), "w", encoding="utf-8").write(css)
    for f in ("app.js", "boot.js"): shutil.copy(os.path.join(ROOT, "src", f), A)
    for f in ("archivo-latin.woff2", "archivo-latin-ext.woff2"): shutil.copy(os.path.join(ROOT, "fonts", f), os.path.join(A, "fonts"))
    shutil.copytree(os.path.join(ROOT, "media"), os.path.join(A, "img"))
    shutil.copy(os.path.join(ROOT, "assets", "tram-loop.webm"), os.path.join(A, "video", "tram-loop.webm"))
    for f in os.listdir(os.path.join(ROOT, "static")):
        s = os.path.join(ROOT, "static", f)
        (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, os.path.join(OUT, f))
    # sitemap
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang in LANGS:
        for pg in ORDER:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{LOC[l]}" href="{absu(l, pg)}"/>' for l in LANGS) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{absu("en", pg)}"/>'
            sm.append(f'<url><loc>{absu(lang, pg)}</loc><lastmod>{BUILD_DATE}</lastmod>{alts}</url>')
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm))
    print("built", OUT, sum(len(fs) for _, _, fs in os.walk(OUT)), "files")

if __name__ == "__main__":
    main()
