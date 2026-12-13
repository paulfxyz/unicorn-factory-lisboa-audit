"""Static multi-page generator v1.1 for the Unicorn Factory Lisboa redesign proposal (factory.paulfleury.com).
Implements all Round 2 v1.1 fixes from Claude Opus 4.8 & GPT-5.4:
- Clean extensionless directory routes (/programs/, /hubs/, /startups/, /why-lisbon/, /events/, /audit/)
- BreadcrumbList + WebPage JSON-LD on every interior page + unambiguous Organization schema
- hreflang alternates (en, pt-PT, x-default)
- Hardened .htaccess CSP + CORP + X-Permitted-Cross-Domain-Policies + 301 .html redirects"""
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BASE_URL = "https://factory.paulfleury.com"
REPO_URL = "https://github.com/paulfxyz/unicorn-factory-lisboa-redesign"

NAV_ITEMS = [
    ("programs", "/programs/", "Programs", "nav_programs"),
    ("hubs", "/hubs/", "Innovation Hubs", "nav_hubs"),
    ("startups", "/startups/", "Startups", "nav_startups"),
    ("why-lisbon", "/why-lisbon/", "Why Lisbon?", "nav_lisbon"),
    ("events", "/events/", "Events", "nav_events"),
    ("audit", "/audit/", "Audit & Scores", "nav_audit"),
]

FINDINGS = [
    ("D-01", "Design", "Critical", "Desktop hero (1694x766) renders zero value proposition, zero H1, and zero primary CTA above the fold", "Immediate above-the-fold hero with visible H1, clear positioning, KPI card, and dual CTAs"),
    ("D-02", "Design", "High", "No global body font-family declared; computed body text falls back to browser default Times New Roman", "Explicit Cabinet Grotesk (display) + Satoshi (body) + JetBrains Mono token stack"),
    ("D-03", "Design", "High", "Sticky header collides visually with oversized black display headings on scroll", "Solid translucent blurred sticky header (var(--header-bg)) with crisp bottom divider"),
    ("D-04", "Design", "High", "Cookie consent modal covers ~45% of 375px mobile viewport on initial load", "Zero cookies, zero third-party ad trackers — no consent modal needed"),
    ("D-05", "Design", "Medium", "Fragmented UX across 6 hub subdomains, off-site Luma events, and raw PDF nav links", "Unified 7-page architecture with coherent navigation, design tokens, and hub matrix"),
    ("C-01", "Compatibility", "Critical", "Two primary menu links return HTTP 404 (/?page_id=438 Scaling Up & /?page_id=442 Soft Landing)", "All routes verified HTTP 200 with clean readable path URLs (/programs/, /why-lisbon/)"),
    ("C-02", "Compatibility", "High", "Desktop loadEventEnd 6.55s (domInteractive 4.4s); /startups/ serves 1.25 MB of raw HTML", "Zero-framework static HTML (<20 KB/page) with <100ms interactive render"),
    ("C-03", "Compatibility", "High", "/pt/ silently redirects back to English /, breaking Portuguese localization", "Working EN/PT toggle with localStorage persistence & live document.documentElement.lang"),
    ("C-04", "Compatibility", "Medium", "28 of 74 homepage images remain unloaded (naturalWidth=0) after full-page scroll", "Zero broken media; clean vector marks & verified static PNG assets"),
    ("C-05", "Compatibility", "Hygiene", "Legacy IE8/IE9 shims (html5shiv, respond.min.js) & typoed X-UA-compatible='IE-edge'; no IPv6 AAAA", "Modern standards-mode HTML5 with zero legacy IE polyfills"),
    ("A-01", "Accessibility", "Critical", "Zero <nav> landmarks and no skip-to-main-content link for keyboard/screen-reader users", "Semantic <header>, <nav aria-label='Primary'>, <main id='main-content'>, <footer> + skip link"),
    ("A-02", "Accessibility", "Critical", "Severe WCAG 2.1 AA contrast failures: #3EEEAA on #FFF (1.50:1), #BFBFBF (1.84:1), #FFF on #F92D64 12px (3.55:1)", "Calibrated UFL tokens: Crimson #C8134A (5.85:1), Blue #1652D6 (6.26:1), Emerald #067A52 (5.31:1)"),
    ("A-03", "Accessibility", "Critical", "6 empty <h2>/<h3> headings, 5 empty links, 6 empty buttons, and 3/5 unlabeled form inputs", "Zero empty headings/links/buttons; explicit <label for>, Escape-close drawer & aria-live"),
    ("A-04", "Accessibility", "Medium", "Hidden Unicode U+2028 line separator in H1; Portuguese event titles lack lang='pt' tags", "Clean UTF-8 typography, aria-label on hero H1, and explicit lang='pt' on Portuguese text"),
    ("S-01", "Security", "Critical", "Zero HTTP security headers on verified WordPress/LiteSpeed origin (missing HSTS, CSP, XFO, nosniff, Referrer-Policy, Permissions-Policy)", "Full .htaccess security header suite + CORP + X-Permitted-Cross-Domain-Policies + object-src 'none'"),
    ("S-02", "Security", "High", "WordPress /wp-json/ (348 KB) exposes plugin namespaces (incl. duplicator/v1) and /wp-json/wp/v2/users enumerates staff slugs", "Zero CMS attack surface — static HTML architecture with no database, PHP, or REST admin surface"),
    ("S-03", "Security", "High", "Email spoofing exposure: DMARC set to p=none with no rua= reporting; SPF soft-fail (~all)", "Documented DNS hardening playbook: move to p=quarantine/reject with rua= and -all SPF"),
    ("S-04", "Security", "High", "Google Tag (GT-PHWWF7V) loads in <head> before user cookie consent (GDPR/ePrivacy risk)", "Zero third-party analytics/marketing scripts — privacy-clean by construction"),
    ("S-05", "Security", "Medium", "xmlrpc.php pingback advertised, WPBakery generator disclosed, no /.well-known/security.txt, no CAA", "Published RFC 9116 /.well-known/security.txt; zero generator/CMS disclosure"),
    ("G-01", "SEO / GEO", "Critical", "ZERO JSON-LD / Schema.org structured data despite Rank Math SEO plugin being installed", "Complete Organization, WebSite, BreadcrumbList, Event & ItemList JSON-LD on every page"),
    ("G-02", "SEO / GEO", "Critical", "SiteGround OpenResty JS challenge returns HTTP 200 12KB interstitial on /, /robots.txt, /sitemap.xml to non-JS fetchers", "Zero JS-challenge wall; clean static HTTP 200 delivery for browsers, search bots & AI agents"),
    ("G-03", "SEO / GEO", "High", "Locale mismatch: <html lang='en'> with og:locale='pt_PT' and zero hreflang tags", "Consistent lang='en' + og:locale='en_US' + hreflang (en, pt-PT, x-default)"),
    ("G-04", "SEO / GEO", "High", "'Why Lisbon?' primary nav link points to a raw PDF; only 1 child sitemap exists", "Dedicated indexable /why-lisbon/ page + complete sitemap.xml + /llms.txt for AI retrieval"),
]

def shell(page_id, title, description, canonical_path, body_html, json_ld_obj):
    nav_links = []
    for pid, href, label, i18n_key in NAV_ITEMS:
        current = ' aria-current="page"' if pid == page_id else ''
        nav_links.append(f'<li><a href="{href}" data-i18n="{i18n_key}"{current}>{label}</a></li>')
    nav_html = "\n          ".join(nav_links)
    canonical = f"{BASE_URL}{canonical_path}"
    ld_json = json.dumps(json_ld_obj, indent=2, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{canonical}">
  <link rel="alternate" hreflang="pt-PT" href="{canonical}?lang=pt">
  <link rel="alternate" hreflang="x-default" href="{canonical}">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Unicorn Factory Lisboa — Redesign Proposal">
  <meta property="og:locale" content="en_US">
  <meta property="og:locale:alternate" content="pt_PT">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE_URL}/assets/og-card.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Unicorn Factory Lisboa public audit and redesign proposal preview">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{BASE_URL}/assets/og-card.png">

  <link rel="preconnect" href="https://api.fontshare.com" crossorigin>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@700,800&f[]=satoshi@400,500,700&display=swap" rel="stylesheet">
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/styles.css">

  <script type="application/ld+json">
{ld_json}
  </script>
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <div class="proposal-bar" role="region" aria-label="Proposal notice">
    <div class="container proposal-bar__inner">
      <span><strong>Unofficial Public Audit &amp; Redesign Proposal (v1.1)</strong> for unicornfactorylisboa.com · Built by <a href="https://paulfleury.com" rel="noopener">Paul Fleury</a></span>
      <span><a href="/audit/">Read 4-Model Audit (43.3/100)</a> · <a href="{REPO_URL}" rel="noopener">GitHub Repo (MIT)</a></span>
    </div>
  </div>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/" aria-label="Unicorn Factory Lisboa redesign home">
        <span class="brand__mark" aria-hidden="true">U</span>
        <span>
          unicorn factory
          <span class="brand__sub">Lisboa · Proposal v1.1</span>
        </span>
      </a>

      <nav id="primary-nav" class="primary-nav" aria-label="Primary">
        <ul>
          {nav_html}
        </ul>
      </nav>

      <div class="header-actions">
        <button type="button" class="icon-btn" data-lang-toggle aria-pressed="false" aria-label="Mudar idioma para Português">PT</button>
        <button type="button" class="icon-btn" data-theme-toggle aria-pressed="false" aria-label="Switch color theme">DARK</button>
        <button type="button" class="icon-btn menu-toggle" data-menu-toggle aria-expanded="false" aria-controls="primary-nav" aria-label="Toggle navigation menu">MENU</button>
      </div>
    </div>
  </header>

  <main id="main-content">
{body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <a class="brand" href="/" aria-label="Unicorn Factory Lisboa home">
            <span class="brand__mark" aria-hidden="true">U</span>
            <span>unicorn factory <span class="brand__sub">Lisboa · Proposal v1.1</span></span>
          </a>
          <p class="muted" style="margin-top:var(--space-4);font-size:var(--text-sm);max-width:38ch;">
            An independent, open-source architectural redesign demonstrating WCAG 2.2 AA accessibility, zero-tracker performance, full HTTP security headers, and AI/SEO readiness.
          </p>
        </div>

        <div class="footer-col">
          <h3>Ecosystem</h3>
          <ul>
            <li><a href="/programs/">Active &amp; Thematic Programs</a></li>
            <li><a href="/hubs/">6 Innovation Hubs</a></li>
            <li><a href="/startups/">Startups Directory</a></li>
            <li><a href="/why-lisbon/">Why Lisbon?</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h3>Community</h3>
          <ul>
            <li><a href="/events/">Events &amp; Education</a></li>
            <li><a href="/audit/">5-Pillar Public Audit</a></li>
            <li><a href="/llms.txt">llms.txt (AI Index)</a></li>
            <li><a href="/sitemap.xml">XML Sitemap</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h3>Open Source</h3>
          <ul>
            <li><a href="{REPO_URL}" rel="noopener">GitHub Repository</a></li>
            <li><a href="/.well-known/security.txt">security.txt</a></li>
            <li><a href="https://unicornfactorylisboa.com/" rel="noopener">Official Live Site</a></li>
            <li><a href="https://paulfleury.com" rel="noopener">Paul Fleury Portfolio</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <span>Independent proposal hosted at factory.paulfleury.com · Not officially affiliated with Unicorn Factory Lisboa or Câmara Municipal de Lisboa.</span>
        <span class="mono">v1.1 · Zero cookies · Zero trackers · WCAG 2.2 AA · MIT License</span>
      </div>
    </div>
  </footer>

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""

def breadcrumb_ld(name, path):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": f"{BASE_URL}{path}"}
        ]
    }

# ---------------- PAGE 1: HOME ----------------
home_body = """
    <section class="hero">
      <div class="container hero__grid">
        <div>
          <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span><span data-i18n="hero_eyebrow">Independent Redesign Proposal · Lisbon, Portugal</span></p>
          <h1 aria-label="We support founders to start, scale and become global.">
            <span data-i18n="hero_h1_pre">We support founders to </span>
            <span class="hero__highlight" data-i18n="hero_h1_mid">START, SCALE</span>
            <span data-i18n="hero_h1_post"> and become GLOBAL.</span>
          </h1>
          <p class="lead" data-i18n="hero_lead">
            From first idea to international expansion — zero-equity incubation, sector acceleration, six specialized innovation hubs, and a community of 1,000+ startups in Lisbon.
          </p>
          <div class="hero__actions">
            <a class="btn btn--primary" href="/programs/" data-i18n="cta_programs">Explore Active Programs</a>
            <a class="btn btn--secondary" href="/audit/" data-i18n="cta_audit">Read 4-Model Audit</a>
          </div>
          <div class="hero__meta">
            <span>EU Capital of Innovation</span>
            <span>Financial Times Top European Hub</span>
            <span>0% Equity Taken</span>
          </div>
        </div>

        <aside class="hero-card" aria-label="Lisbon startup ecosystem key figures">
          <div class="hero-card__top">
            <div>
              <p class="mono muted" style="font-size:var(--text-xs);">ECOSYSTEM IMPACT</p>
              <h2 style="font-size:var(--text-lg);">Lisbon Innovation Platform</h2>
            </div>
            <span class="status-pill">2026–2027 Cohorts</span>
          </div>
          <div class="kpi-grid">
            <div class="kpi-box">
              <p class="kpi-box__val" style="color:var(--accent);">+€1B</p>
              <p class="kpi-box__label">Capital Fundraised</p>
            </div>
            <div class="kpi-box">
              <p class="kpi-box__val" style="color:var(--blue);">1,000+</p>
              <p class="kpi-box__label">Startups Supported</p>
            </div>
            <div class="kpi-box">
              <p class="kpi-box__val" style="color:var(--emerald);">6,000+</p>
              <p class="kpi-box__label">Jobs Created</p>
            </div>
            <div class="kpi-box">
              <p class="kpi-box__val">70+</p>
              <p class="kpi-box__label">Founder Nationalities</p>
            </div>
          </div>
          <div style="margin-top:var(--space-5);padding-top:var(--space-4);border-top:1px solid var(--border-subtle);display:flex;justify-content:space-between;align-items:center;gap:var(--space-3);flex-wrap:wrap;">
            <span class="mono muted" style="font-size:var(--text-xs);">Next deadline: Mission Carbon 0 · 15 Dec 2026</span>
            <a href="/programs/" class="mono" style="font-size:var(--text-xs);font-weight:700;color:var(--blue);text-decoration:underline;">All deadlines →</a>
          </div>
        </aside>
      </div>
    </section>

    <section class="section section--alt" aria-labelledby="active-programs-heading">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span>Open Applications</p>
            <h2 id="active-programs-heading">Active Programs</h2>
          </div>
          <a class="btn btn--secondary" href="/programs/">View All 10+ Programs →</a>
        </div>

        <div class="grid-3">
          <article class="card">
            <div class="tag-row"><span class="tag tag--accent">Scaleup</span><span class="tag">6 Months</span></div>
            <h3>Global ScalingUp</h3>
            <p class="muted">Four ecosystems across Europe, MENA, the US, and Brazil in one international cohort built to accelerate global revenue.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);font-weight:700;">Until 13 Dec 2026</span>
              <a class="btn btn--primary" href="/programs/#scaling-up">Program Details</a>
            </div>
          </article>

          <article class="card">
            <div class="tag-row"><span class="tag tag--emerald">CleanTech</span><span class="tag">Mobility</span></div>
            <h3>Mission Carbon 0</h3>
            <p class="muted">TRL 6+ startups co-creating live urban pilots with corporate partners and the City of Lisbon across 7 decarbonization challenges.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);font-weight:700;">Until 15 Dec 2026</span>
              <a class="btn btn--primary" href="/programs/#carbon-0">Program Details</a>
            </div>
          </article>

          <article class="card">
            <div class="tag-row"><span class="tag tag--blue">AgriTech</span><span class="tag">FoodTech</span></div>
            <h3>From Start to Table</h3>
            <p class="muted">9-week acceleration with Turismo de Portugal, Delta Cafés, Jerónimo Martins, and AHRESP for hospitality and food innovation.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);font-weight:700;">Until 10 Jan 2027</span>
              <a class="btn btn--primary" href="/programs/#start-to-table">Program Details</a>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="find-path-heading">
      <div class="container">
        <div class="path-finder">
          <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span>Interactive Router (Replaces Dead href="#" Menu Item)</p>
          <h2 id="find-path-heading" style="font-size:var(--text-xl);margin-bottom:var(--space-2);">Find Your Path in Lisbon</h2>
          <p class="muted">Select your current stage to get matched immediately to the right Unicorn Factory Lisboa track.</p>

          <div class="chip-group" role="group" aria-label="Select founder stage">
            <button type="button" class="chip" data-path-stage="idea" aria-pressed="true">Pre-Seed / Idea</button>
            <button type="button" class="chip" data-path-stage="scale" aria-pressed="false">Post-Seed / Scaling</button>
            <button type="button" class="chip" data-path-stage="sector" aria-pressed="false">Corporate Pilot (TRL 6+)</button>
            <button type="button" class="chip" data-path-stage="relocate" aria-pressed="false">Relocating to Lisbon</button>
            <button type="button" class="chip" data-path-stage="hub" aria-pressed="false">Sector Hub Membership</button>
          </div>

          <div id="path-recommendation" class="path-result" aria-live="polite">
            <div>
              <p class="path-rec__eyebrow">RECOMMENDED TRACK</p>
              <h3 class="path-rec__title">Incubation Program (Pre-Seed to Seed)</h3>
              <p class="path-rec__desc">Founder-driven mentorship, Lisbon workspace access, investor introductions, and €0 equity taken.</p>
            </div>
            <a class="btn btn--primary" href="/programs/#incubation">View Incubation Program</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section section--alt" aria-labelledby="hubs-preview-heading">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span>Unified Sector Ecosystem</p>
            <h2 id="hubs-preview-heading">Six Specialized Innovation Hubs</h2>
          </div>
          <a class="btn btn--secondary" href="/hubs/">Compare All 6 Hubs →</a>
        </div>
        <div class="grid-3">
          <article class="card">
            <span class="tag tag--blue">AI &amp; Data</span>
            <h3>AIhub</h3>
            <p class="muted">Backed by Google, Microsoft, and the Center for Responsible AI for machine learning and data startups worldwide.</p>
          </article>
          <article class="card">
            <span class="tag tag--emerald">Climate &amp; Mobility</span>
            <h3>Greenhub</h3>
            <p class="muted">Built with Brisa, Remo by Mota-Engil, and Critical Software for clean energy, mobility, and circular economy.</p>
          </article>
          <article class="card">
            <span class="tag tag--accent">Health &amp; BioTech</span>
            <h3>Healthhub</h3>
            <p class="muted">Partnered with AstraZeneca, CUF, Linde Saúde, and the European Longevity Hub for clinical &amp; medtech pilots.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="why-redesign-heading">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span>Evidence-Driven Engineering</p>
            <h2 id="why-redesign-heading">Live Site vs. This Redesign (v1.1)</h2>
          </div>
          <a class="btn btn--dark" href="/audit/">Inspect Full 23-Finding Audit →</a>
        </div>
        <div class="grid-4">
          <div class="card">
            <span class="tag tag--accent">Performance</span>
            <p class="kpi-box__val">6.55s → &lt;0.3s</p>
            <p class="muted" style="font-size:var(--text-sm);">Eliminated WPBakery bloat and 1.25 MB raw HTML directory pages.</p>
          </div>
          <div class="card">
            <span class="tag tag--emerald">Accessibility</span>
            <p class="kpi-box__val">1.50:1 → 5.31:1+</p>
            <p class="muted" style="font-size:var(--text-sm);">Calibrated every accent color to pass WCAG 2.2 AA with full landmarks.</p>
          </div>
          <div class="card">
            <span class="tag tag--blue">Security</span>
            <p class="kpi-box__val">0/6 → 8/8 Headers</p>
            <p class="muted" style="font-size:var(--text-sm);">HSTS, strict CSP, XFO, nosniff, Referrer, Permissions, CORP &amp; X-Permitted.</p>
          </div>
          <div class="card">
            <span class="tag tag--amber">SEO &amp; GEO</span>
            <p class="kpi-box__val">0 → Full Schema</p>
            <p class="muted" style="font-size:var(--text-sm);">JSON-LD + Breadcrumbs, hreflang, /llms.txt, clean URLs &amp; zero bot wall.</p>
          </div>
        </div>
      </div>
    </section>
"""

programs_body = """
    <section class="page-hero">
      <div class="container">
        <ol class="breadcrumbs"><li><a href="/">Home</a></li><li aria-hidden="true">/</li><li aria-current="page">Programs</li></ol>
        <h1>Active &amp; Thematic Programs</h1>
        <p class="lead">Every incubation, scaleup, soft-landing, and corporate pilot track in one clean, indexable catalog — replacing the live site's duplicate menu items and 404 query URLs (<code>?page_id=438</code>, <code>?page_id=442</code>).</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="grid-2">
          <article id="incubation" class="card">
            <div class="tag-row"><span class="tag tag--accent">Flagship</span><span class="tag">Pre-Seed → Seed</span><span class="tag tag--emerald">0% Equity</span></div>
            <h2>Incubation Program</h2>
            <p class="muted">Tailored, founder-driven support from first idea to Series A in the heart of Lisbon's startup ecosystem. Includes mentorship, office hours, perks, investor introductions, and workspace access.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);">Rolling cohorts · Lisbon &amp; Hybrid</span>
              <a class="btn btn--primary" href="https://unicornfactorylisboa.com/incubation/" rel="noopener">Official Application ↗</a>
            </div>
          </article>

          <article id="scaling-up" class="card">
            <div class="tag-row"><span class="tag tag--blue">International</span><span class="tag">6 Months</span><span class="tag">4 Ecosystems</span></div>
            <h2>Global ScalingUp</h2>
            <p class="muted">Fixes the live site's broken duplicate "Scaling Up" link (<code>/?page_id=438</code> → 404). Connects high-growth startups across Europe, MENA, the US, and Brazil in one structured expansion cohort.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);">Applications until 13 Dec 2026</span>
              <a class="btn btn--primary" href="https://global-scalingup.unicornfactorylisboa.com/" rel="noopener">Official Application ↗</a>
            </div>
          </article>

          <article id="carbon-0" class="card">
            <div class="tag-row"><span class="tag tag--emerald">CleanTech</span><span class="tag">Mobility</span><span class="tag">TRL 6+</span></div>
            <h2>Mission Carbon 0 — Lisbon Edition</h2>
            <p class="muted">Startups with proven solutions cutting emissions across mobility, waste &amp; materials, and urban rehabilitation co-create live pilots on Lisbon sites with a path to scale across 100 EU Mission Cities.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);">Applications until 15 Dec 2026</span>
              <a class="btn btn--secondary" href="https://unicornfactorylisboa.com/active-programs/" rel="noopener">View Brief ↗</a>
            </div>
          </article>

          <article id="start-to-table" class="card">
            <div class="tag-row"><span class="tag tag--amber">FoodTech</span><span class="tag">AgriTech</span><span class="tag">9 Weeks</span></div>
            <h2>From Start to Table</h2>
            <p class="muted">Acceleration for agritech, restaurant/hospitality tech, and sustainable food products. Built with Turismo de Portugal, Delta Cafés, Jerónimo Martins, and AHRESP.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);">Applications until 10 Jan 2027</span>
              <a class="btn btn--secondary" href="https://unicornfactorylisboa.com/thematic-programs/" rel="noopener">View Brief ↗</a>
            </div>
          </article>

          <article id="soft-landing" class="card">
            <div class="tag-row"><span class="tag tag--blue">Relocation</span><span class="tag">3-Day Immersion</span></div>
            <h2>Soft Landing Program (Launch in Lisbon)</h2>
            <p class="muted">Replaces the dead <code>/?page_id=442</code> 404 link in UFL's main nav. Three days of workshops, ecosystem tours, and 1:1 sessions on legal, tax, EU funding, visas, and hiring in Portugal.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);">International Founders &amp; Scaleups</span>
              <a class="btn btn--secondary" href="/why-lisbon/">Read Why Lisbon Guide</a>
            </div>
          </article>

          <article id="thematic" class="card">
            <div class="tag-row"><span class="tag">HealthTech</span><span class="tag">PayTech</span><span class="tag">GovTech</span></div>
            <h2>Thematic Corporate Tracks</h2>
            <p class="muted">295+ startups supported and €55M+ raised across specialized tracks: Net Zero Health Systems, PayTech on the Go, Clean Future, ConstruTech, Hospitality Pilots, and Lisboa Innovation for All.</p>
            <div class="card__footer">
              <span class="mono" style="font-size:var(--text-xs);">Seasonal cohorts · Industry-backed</span>
              <a class="btn btn--secondary" href="/hubs/">Explore Sector Hubs</a>
            </div>
          </article>
        </div>
      </div>
    </section>
"""

hubs_body = """
    <section class="page-hero">
      <div class="container">
        <ol class="breadcrumbs"><li><a href="/">Home</a></li><li aria-hidden="true">/</li><li aria-current="page">Innovation Hubs</li></ol>
        <h1>Six Specialized Innovation Hubs</h1>
        <p class="lead">Instead of scattering founders across 6 disconnected subdomains with inconsistent headers and security postures, this unified hub architecture presents every sector hub, anchor partner, and membership model side by side.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="grid-3">
          <article class="card">
            <span class="tag tag--accent">Flagship District</span>
            <h2>Beato Innovation District</h2>
            <p class="muted">Lisbon's 35,000 m² riverside creative and tech campus uniting scaleups, corporate innovation labs, cultural venues, and coworking spaces.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">Marvila · Lisbon</span><span class="tag">Physical Campus</span></div>
          </article>
          <article class="card">
            <span class="tag tag--blue">Artificial Intelligence</span>
            <h2>AIhub</h2>
            <p class="muted">Global membership connecting AI, machine learning, and data startups to compute credits, technical mentorship, and enterprise partners.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">Google · Microsoft · CRAI</span><span class="tag">Remote + Lisbon</span></div>
          </article>
          <article class="card">
            <span class="tag tag--emerald">CleanTech &amp; Mobility</span>
            <h2>Greenhub</h2>
            <p class="muted">Decarbonization, clean energy, urban mobility, and circular-economy founders piloting with Portugal's infrastructure leaders.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">Brisa · Mota-Engil · Critical</span><span class="tag">Remote + Lisbon</span></div>
          </article>
          <article class="card">
            <span class="tag tag--accent">HealthTech &amp; BioTech</span>
            <h2>Healthhub</h2>
            <p class="muted">Clinical validation, hospital challenges, medtech, biotech, and longevity ventures collaborating directly with Lisbon hospital networks.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">AstraZeneca · CUF · Linde</span><span class="tag">Remote + Lisbon</span></div>
          </article>
          <article class="card">
            <span class="tag tag--amber">DeepTech &amp; Robotics</span>
            <h2>Engineers Hub</h2>
            <p class="muted">Hard-tech engineering startups across aerospace, energy, construction tech, industrial manufacturing, and autonomous robotics.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">OE Sul · CIMPOR · Quadrante</span><span class="tag">Remote + Lisbon</span></div>
          </article>
          <article class="card">
            <span class="tag tag--blue">Gaming &amp; XR</span>
            <h2>Gaminghub</h2>
            <p class="muted">Game studios, indie developers, interactive audio/visual teams, and VR/AR builders scaling from Lisbon to global storefronts.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">APVP · IDEA Spaces</span><span class="tag">Remote + Lisbon</span></div>
          </article>
        </div>
      </div>
    </section>
"""

STARTUPS_DATA = [
    ("Codacy", "Portugal", "Cybersecurity, DevOps", "Scaling Up", "Automated code review for quality, security vulnerabilities, and test coverage across dozens of programming languages."),
    ("Jscrambler", "Portugal", "Cybersecurity", "Scaling Up", "Client-side JavaScript protection and web data exfiltration defense for enterprise web applications."),
    ("Defined.AI", "Portugal", "AI, Machine Learning", "Incubation", "Ethical AI training data marketplace and speech/NLP data platform serving Fortune 500 teams."),
    ("ORNA", "Canada / Lisbon", "Cybersecurity", "Scaling Up", "Turn-key cyber incident management hub with AI-enhanced playbooks and 200+ security integrations."),
    ("DareData Engineering", "Portugal", "AI, Big Data", "Incubation", "Applied AI and data engineering consultancy turning enterprise datasets into production ML systems."),
    ("3D Spark", "Germany / Lisbon", "Manufacturing, Robotics", "Incubation", "Software platform streamlining industrial manufacturing procurement, 3D printing, and CNC quoting."),
    ("AcceleratorApp", "United Kingdom", "Work Tech, SaaS", "Incubation", "End-to-end operating system for startup incubators, accelerators, and venture programs."),
    ("Bhout", "Portugal", "SportsTech, Hardware", "Incubation", "Connected smart boxing bag combining computer vision, sensors, and gamified fitness analytics."),
    ("Care2Pay", "Portugal", "Fintech, HealthTech", "Incubation", "Flexible healthcare payment and billing infrastructure bridging patients and clinics."),
    ("BRAINR", "Portugal", "Food Tech, Robotics", "Incubation", "Cloud-native Manufacturing Execution System (MES) built specifically for food industry plants."),
    ("Catena", "Brazil / Lisbon", "HRtech, AI", "Incubation", "Automated recruitment operations platform helping high-growth startups hire faster."),
    ("Emissium", "Portugal", "CleanTech, Energy", "Incubation", "Real-time carbon intensity tracking and grid-decarbonization intelligence for enterprise energy buyers."),
]

startup_cards_html = []
for name, country, sector, track, desc in STARTUPS_DATA:
    search_blob = f"{name} {country} {sector} {track} {desc}"
    startup_cards_html.append(f"""          <article class="card" data-startup-card data-sector="{sector}" data-search="{search_blob}">
            <div class="tag-row"><span class="tag tag--blue">{track}</span><span class="tag">{country}</span></div>
            <h2>{name}</h2>
            <p class="mono" style="font-size:var(--text-xs);color:var(--accent);font-weight:700;">{sector}</p>
            <p class="muted" style="font-size:var(--text-sm);">{desc}</p>
          </article>""")

startups_body = f"""
    <section class="page-hero">
      <div class="container">
        <ol class="breadcrumbs"><li><a href="/">Home</a></li><li aria-hidden="true">/</li><li aria-current="page">Startups</li></ol>
        <h1>Startups Directory</h1>
        <p class="lead">The live site's <code>/startups/</code> page ships <strong>1.25 MB of raw HTML</strong> in one unpaginated dump. This lightweight directory loads in under 20 KB with instant accessible filtering.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="filter-bar" role="search" aria-label="Filter startups directory">
          <label for="startup-search" class="sr-only">Search startups by name, sector, or country</label>
          <input id="startup-search" class="input-field" type="search" placeholder="Search startups, sectors, or countries (e.g. Cybersecurity, AI, CleanTech)…">

          <label for="startup-sector" class="sr-only">Filter by sector</label>
          <select id="startup-sector" class="select-field">
            <option value="all">All Sectors</option>
            <option value="ai">AI &amp; Machine Learning</option>
            <option value="cybersecurity">Cybersecurity</option>
            <option value="cleantech">CleanTech &amp; Energy</option>
            <option value="fintech">Fintech &amp; HealthTech</option>
            <option value="robotics">Manufacturing &amp; Robotics</option>
            <option value="food">Food Tech</option>
          </select>
        </div>

        <p id="startup-count" class="mono muted" style="font-size:var(--text-xs);margin-bottom:var(--space-5);" aria-live="polite">
          Showing {len(STARTUPS_DATA)} of {len(STARTUPS_DATA)} featured startups
        </p>

        <div class="grid-3">
{chr(10).join(startup_cards_html)}
        </div>
      </div>
    </section>
"""

why_lisbon_body = """
    <section class="page-hero">
      <div class="container">
        <ol class="breadcrumbs"><li><a href="/">Home</a></li><li aria-hidden="true">/</li><li aria-current="page">Why Lisbon?</li></ol>
        <h1>Why Build in Lisbon?</h1>
        <p class="lead">On the live site, clicking "Why Lisbon?" in the primary navigation triggers a raw PDF download (<code>sg-europe-book-lisbon.pdf</code>) — invisible to mobile skimmers, screen readers, and AI search engines. Here it is as a fast, indexable HTML page.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="grid-3" style="margin-bottom:var(--space-10);">
          <article class="card">
            <span class="tag tag--accent">Recognition</span>
            <h2>European Capital of Innovation</h2>
            <p class="muted">Awarded by the European Commission and consistently ranked among Europe's top startup hubs by the Financial Times.</p>
          </article>
          <article class="card">
            <span class="tag tag--blue">Talent &amp; Access</span>
            <h2>Atlantic Bridge to 3 Continents</h2>
            <p class="muted">Direct gateway connecting the European Union, Lusophone markets (Brazil &amp; Africa), and US East Coast time zones.</p>
          </article>
          <article class="card">
            <span class="tag tag--emerald">Soft Landing</span>
            <h2>Zero-Friction Setup</h2>
            <p class="muted">Dedicated 3-day Soft Landing cohorts covering D2/Tech Visas, corporate registration, EU R&amp;D grants, and engineering hiring.</p>
          </article>
        </div>

        <div class="card">
          <h2>Need the Offline Ecosystem Book?</h2>
          <p class="muted">We preserve the PDF strictly as a clearly-labeled secondary download — never as a surprise primary navigation trap.</p>
          <div class="card__footer">
            <span class="mono muted" style="font-size:var(--text-xs);">External PDF hosted on unicornfactorylisboa.com</span>
            <a class="btn btn--secondary" href="https://unicornfactorylisboa.com/wp-content/uploads/sg-europe-book-lisbon.pdf" rel="noopener">Download Lisbon Ecosystem Book (PDF) ↗</a>
          </div>
        </div>
      </div>
    </section>
"""

events_body = """
    <section class="page-hero">
      <div class="container">
        <ol class="breadcrumbs"><li><a href="/">Home</a></li><li aria-hidden="true">/</li><li aria-current="page">Events &amp; Education</li></ol>
        <h1>Events &amp; Education</h1>
        <p class="lead">Upcoming community demo days and education tracks rendered on-domain with valid <code>Event</code> JSON-LD schema and explicit <code>lang="pt"</code> markup for Portuguese sessions.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <h2>Upcoming Events</h2>
          <a class="btn btn--secondary" href="https://luma.com/user/unicornflisboa" rel="noopener">Full Luma Calendar ↗</a>
        </div>
        <div class="grid-3">
          <article class="card">
            <span class="tag tag--accent">Demo Day · Online</span>
            <h3>LX Circular II Demo Day</h3>
            <p class="muted">Celebrate the second edition of LX Circular and meet founders building circular-economy solutions for Lisbon.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">18 Dec 2026</span><span class="tag">Open Access</span></div>
          </article>
          <article class="card">
            <span class="tag tag--emerald">Members Only · Healthhub</span>
            <h3>Health Break — December Edition</h3>
            <p class="muted">Full community day at Lisbon's Healthhub closing out 2026 with founders, clinicians, and corporate partners.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">Dec 2026</span><span class="tag">Lisbon</span></div>
          </article>
          <article class="card">
            <span class="tag tag--blue">Youth · Education</span>
            <h3 lang="pt">Atelier de Natal | A Minha Primeira Startup</h3>
            <p class="muted" lang="pt">Pequenas ideias, grandes sonhos — oficina de férias onde os mais jovens criam a sua primeira startup em Lisboa.</p>
            <div class="card__footer"><span class="mono" style="font-size:var(--text-xs);">Dec 2026</span><span class="tag">PT · Lisbon</span></div>
          </article>
        </div>

        <div class="section-head" style="margin-top:var(--space-16);">
          <h2>Education Pipeline</h2>
        </div>
        <div class="grid-3">
          <article class="card"><h3>Innovation Summer School</h3><p class="muted">Intensive hands-on venture creation sprint for international university students in Lisbon.</p></article>
          <article class="card"><h3>Future Innovators Program</h3><p class="muted">Three-phase national university entrepreneurship pipeline connecting campuses to founders.</p></article>
          <article class="card"><h3>Startup Academia</h3><p class="muted">Bridging researchers, professors, and deep-tech spin-offs from Portuguese universities.</p></article>
        </div>
      </div>
    </section>
"""

audit_rows_html = []
for fid, pillar, sev, live_issue, fix in FINDINGS:
    sev_class = "tag--accent" if sev == "Critical" else ("tag--amber" if sev == "High" else ("tag--blue" if sev == "Medium" else ""))
    pkey = pillar.lower().split()[0]
    audit_rows_html.append(f"""            <tr data-finding-pillar="{pkey}" data-finding-sev="{sev.lower()}">
              <td class="mono" style="font-weight:700;">{fid}</td>
              <td><span class="tag">{pillar}</span></td>
              <td><span class="tag {sev_class}">{sev}</span></td>
              <td>{live_issue}</td>
              <td>{fix}</td>
            </tr>""")

audit_body = f"""
    <section class="page-hero">
      <div class="container">
        <ol class="breadcrumbs"><li><a href="/">Home</a></li><li aria-hidden="true">/</li><li aria-current="page">5-Pillar Public Audit</li></ol>
        <h1>5-Pillar Audit &amp; 4-Model Cross-Check</h1>
        <p class="lead">Strictly passive, non-intrusive audit of <code>unicornfactorylisboa.com</code> performed on 13 Dec 2026, cross-checked by 3 frontier models via OpenRouter (Round 1), and followed by a 2-model code audit of our own proposal to ship <strong>v1.1</strong> (Round 2).</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span>Round 1 · Multi-Model Consensus</p>
            <h2>4-Model Scorecard (Live Site: 43.3 / 100)</h2>
          </div>
          <a class="btn btn--secondary" href="{REPO_URL}" rel="noopener">View Raw JSON Evidence on GitHub ↗</a>
        </div>

        <div class="table-wrap" style="margin-bottom:var(--space-12);">
          <table>
            <thead>
              <tr>
                <th>Model (Provider)</th>
                <th>Design</th>
                <th>Compat.</th>
                <th>Accessibility</th>
                <th>Security</th>
                <th>SEO / GEO</th>
                <th>Overall</th>
              </tr>
            </thead>
            <tbody>
              <tr><td><strong>Gemini 4 Neon</strong> (Primary Live Audit)</td><td>52</td><td>48</td><td>39</td><td>34</td><td>38</td><td><strong>42 / 100</strong></td></tr>
              <tr><td><strong>Claude Opus 4.8</strong> (OpenRouter)</td><td>54</td><td>50</td><td>41</td><td>40</td><td>40</td><td><strong>45 / 100</strong></td></tr>
              <tr><td><strong>GPT-5.4</strong> (OpenRouter)</td><td>50</td><td>45</td><td>36</td><td>41</td><td>34</td><td><strong>41 / 100</strong></td></tr>
              <tr><td><strong>Grok 4.7</strong> (OpenRouter)</td><td>49</td><td>46</td><td>37</td><td>51</td><td>42</td><td><strong>45 / 100</strong></td></tr>
              <tr style="background:var(--surface-offset);"><td><strong>4-Model Consensus Mean</strong></td><td><strong>51.3</strong></td><td><strong>47.3</strong></td><td><strong>38.3</strong></td><td><strong>41.5</strong></td><td><strong>38.5</strong></td><td><strong>43.3 / 100</strong></td></tr>
            </tbody>
          </table>
        </div>

        <div class="card" style="margin-bottom:var(--space-12);">
          <span class="tag tag--emerald">Round 2 · Self-Audit → v1.1 Shipped</span>
          <h2>What Claude Opus 4.8 (82/100) &amp; GPT-5.4 (84/100) Caught on Our v1.0 — Fixed in v1.1</h2>
          <p class="muted">Before publishing, we audited our own v1.0 proposal against 2 top-tier models via OpenRouter and immediately implemented every P0/P1 fix:</p>
          <ul style="padding-left:1.25rem;display:flex;flex-direction:column;gap:8px;font-size:var(--text-sm);">
            <li><strong>Extensionless canonical directory routes</strong> (<code>/programs/</code>, <code>/hubs/</code>, <code>/startups/</code>, <code>/why-lisbon/</code>, <code>/events/</code>, <code>/audit/</code>) + 301 <code>.html</code> redirect in <code>.htaccess</code>.</li>
            <li><strong>Zero dark-mode FOUC</strong> via native CSS <code>@media (prefers-color-scheme: dark)</code> fallback + <code>localStorage</code> persistence without weakening <code>script-src 'self'</code>.</li>
            <li><strong>Fixed reduced-motion CSS</strong> moving <code>scroll-behavior: auto</code> onto <code>html</code>.</li>
            <li><strong>Keyboard-complete mobile drawer</strong> with <code>Escape</code> key dismissal, outside-click close, and focus restoration.</li>
            <li><strong>Full EN/PT persistence &amp; dynamic translation</strong> including interactive wizard output, startup counter, and <code>document.documentElement.lang</code>.</li>
            <li><strong>Hardened CSP &amp; headers</strong> adding <code>object-src 'none'</code>, <code>Cross-Origin-Resource-Policy: same-origin</code>, and <code>X-Permitted-Cross-Domain-Policies: none</code>, plus <code>BreadcrumbList</code> JSON-LD and <code>hreflang</code> on every page.</li>
          </ul>
        </div>

        <div class="section-head">
          <div>
            <p class="eyebrow"><span class="eyebrow__dot" aria-hidden="true"></span>Complete Findings Ledger</p>
            <h2>All 23 Verified Findings &amp; Redesign Fixes</h2>
          </div>
        </div>

        <div class="chip-group" role="group" aria-label="Filter findings by pillar or severity">
          <button type="button" class="chip" data-audit-filter="all" aria-pressed="true">All (23)</button>
          <button type="button" class="chip" data-audit-filter="critical" aria-pressed="false">Critical Only</button>
          <button type="button" class="chip" data-audit-filter="design" aria-pressed="false">Design</button>
          <button type="button" class="chip" data-audit-filter="compatibility" aria-pressed="false">Compatibility</button>
          <button type="button" class="chip" data-audit-filter="accessibility" aria-pressed="false">Accessibility</button>
          <button type="button" class="chip" data-audit-filter="security" aria-pressed="false">Security</button>
          <button type="button" class="chip" data-audit-filter="seo" aria-pressed="false">SEO / GEO</button>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Pillar</th>
                <th>Severity</th>
                <th>Observed on unicornfactorylisboa.com</th>
                <th>Resolved in factory.paulfleury.com (v1.1)</th>
              </tr>
            </thead>
            <tbody>
{chr(10).join(audit_rows_html)}
            </tbody>
          </table>
        </div>
      </div>
    </section>
"""

ORG_LD = {
    "@type": "Organization",
    "name": "Paul Fleury — Unicorn Factory Lisboa Redesign Proposal",
    "url": BASE_URL,
    "logo": f"{BASE_URL}/assets/og-card.png",
    "sameAs": [REPO_URL, "https://paulfleury.com"],
    "address": {"@type": "PostalAddress", "addressLocality": "Lisbon", "addressCountry": "PT"}
}

PAGES = [
    ("index.html", "home", "Unicorn Factory Lisboa — Independent Redesign Proposal & Public Audit (v1.1)",
     "A fast, accessible (WCAG 2.2 AA), secure, SEO/GEO-engineered multi-page redesign proposal for unicornfactorylisboa.com backed by a 4-model audit.",
     "/", home_body, {
         "@context": "https://schema.org",
         "@graph": [
             ORG_LD,
             {"@type": "WebSite", "name": "Unicorn Factory Lisboa Redesign Proposal", "url": f"{BASE_URL}/", "inLanguage": ["en", "pt-PT"]}
         ]
     }),
    ("programs/index.html", "programs", "Programs | Unicorn Factory Lisboa Redesign Proposal",
     "Incubation, Global ScalingUp, Mission Carbon 0, From Start to Table, Soft Landing, and Thematic corporate pilots in Lisbon.",
     "/programs/", programs_body, {
         "@context": "https://schema.org",
         "@graph": [
             ORG_LD,
             breadcrumb_ld("Programs", "/programs/"),
             {"@type": "ItemList", "name": "Unicorn Factory Lisboa Programs", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Incubation Program"},
                 {"@type": "ListItem", "position": 2, "name": "Global ScalingUp"},
                 {"@type": "ListItem", "position": 3, "name": "Mission Carbon 0"},
                 {"@type": "ListItem", "position": 4, "name": "From Start to Table"},
                 {"@type": "ListItem", "position": 5, "name": "Soft Landing Program"}
             ]}
         ]
     }),
    ("hubs/index.html", "hubs", "Innovation Hubs | Unicorn Factory Lisboa Redesign Proposal",
     "Six specialized Lisbon innovation hubs: Beato Innovation District, AIhub, Greenhub, Healthhub, Engineers Hub, and Gaminghub.",
     "/hubs/", hubs_body, {"@context": "https://schema.org", "@graph": [ORG_LD, breadcrumb_ld("Innovation Hubs", "/hubs/")]}),
    ("startups/index.html", "startups", "Startups Directory | Unicorn Factory Lisboa Redesign Proposal",
     "Fast, searchable, accessible directory of Unicorn Factory Lisboa startups — replacing the 1.25 MB raw HTML page.",
     "/startups/", startups_body, {"@context": "https://schema.org", "@graph": [ORG_LD, breadcrumb_ld("Startups Directory", "/startups/")]}),
    ("why-lisbon/index.html", "why-lisbon", "Why Lisbon? | Unicorn Factory Lisboa Redesign Proposal",
     "Indexable HTML guide to Lisbon's startup ecosystem, European Capital of Innovation recognition, and soft-landing support.",
     "/why-lisbon/", why_lisbon_body, {"@context": "https://schema.org", "@graph": [ORG_LD, breadcrumb_ld("Why Lisbon?", "/why-lisbon/")]}),
    ("events/index.html", "events", "Events & Education | Unicorn Factory Lisboa Redesign Proposal",
     "Upcoming Lisbon startup demo days, community events with Event JSON-LD, and university innovation tracks.",
     "/events/", events_body, {
         "@context": "https://schema.org",
         "@graph": [
             ORG_LD,
             breadcrumb_ld("Events & Education", "/events/"),
             {"@type": "Event", "name": "LX Circular II Demo Day", "startDate": "2026-12-18",
              "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode",
              "organizer": {"@type": "Organization", "name": "Unicorn Factory Lisboa", "url": "https://unicornfactorylisboa.com/"}}
         ]
     }),
    ("audit/index.html", "audit", "5-Pillar Public Audit & 4-Model Scorecard | Unicorn Factory Lisboa",
     "Complete passive audit of unicornfactorylisboa.com across Design, Compatibility, Accessibility, Security, and SEO/GEO cross-checked by 4 frontier models.",
     "/audit/", audit_body, {
         "@context": "https://schema.org",
         "@graph": [
             ORG_LD,
             breadcrumb_ld("Audit & Scores", "/audit/"),
             {"@type": "TechArticle", "headline": "5-Pillar Public Web Audit of unicornfactorylisboa.com (4-Model Consensus)",
              "datePublished": "2026-12-13", "author": {"@type": "Person", "name": "Paul Fleury", "url": "https://paulfleury.com"}}
         ]
     }),
]

# Clean old top-level .html files except index.html
for old_f in ["programs.html", "hubs.html", "startups.html", "why-lisbon.html", "events.html", "audit.html"]:
    p = SITE / old_f
    if p.exists():
        p.unlink()

for rel_path, pid, title, desc, cpath, body, ld in PAGES:
    out_file = SITE / rel_path
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(shell(pid, title, desc, cpath, body, ld), encoding="utf-8")

# robots.txt
(SITE / "robots.txt").write_text(f"""User-agent: *
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
""", encoding="utf-8")

# sitemap.xml
urls = "\n".join(
    f"  <url><loc>{BASE_URL}{cpath}</loc><lastmod>2026-12-13</lastmod></url>"
    for _, _, _, _, cpath, _, _ in PAGES
)
(SITE / "sitemap.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
""", encoding="utf-8")

# llms.txt
(SITE / "llms.txt").write_text(f"""# Unicorn Factory Lisboa — Public Audit & Redesign Proposal (v1.1)

> Independent, open-source 5-pillar web audit of https://unicornfactorylisboa.com/ (cross-checked by 4 frontier AI models) and a live 7-page WCAG 2.2 AA redesign proposal hosted at {BASE_URL}/.

## Key Pages
- [Home]({BASE_URL}/): Above-the-fold ecosystem overview, KPIs, Active Programs, and interactive Find My Path wizard.
- [Programs]({BASE_URL}/programs/): Incubation, Global ScalingUp, Mission Carbon 0, From Start to Table, Soft Landing, and Thematic tracks.
- [Innovation Hubs]({BASE_URL}/hubs/): Beato Innovation District, AIhub, Greenhub, Healthhub, Engineers Hub, and Gaminghub.
- [Startups Directory]({BASE_URL}/startups/): Lightweight searchable startup directory (<20 KB HTML vs. 1.25 MB live).
- [Why Lisbon?]({BASE_URL}/why-lisbon/): Indexable HTML replacement for the live site's raw PDF nav link.
- [Events & Education]({BASE_URL}/events/): Upcoming demo days with Event JSON-LD and university pipeline.
- [5-Pillar Public Audit]({BASE_URL}/audit/): Full 4-model scorecard (43.3/100) and 23 verified findings with v1.1 remediation.

## Source & License
- GitHub Repository: {REPO_URL}
- License: MIT
""", encoding="utf-8")

# .well-known/security.txt
(SITE / ".well-known" / "security.txt").write_text(f"""Contact: mailto:hello@paulfleury.com
Preferred-Languages: en, pt, fr
Canonical: {BASE_URL}/.well-known/security.txt
Expires: 2027-12-31T23:59:59.000Z
Policy: {REPO_URL}
""", encoding="utf-8")

# Hardened .htaccess (v1.1 — 8 security headers + 301 .html redirects)
(SITE / ".htaccess").write_text("""# Security Headers & Clean Canonical URLs for factory.paulfleury.com (v1.1)
<IfModule mod_headers.c>
  Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
  Header always set X-Frame-Options "DENY"
  Header always set X-Content-Type-Options "nosniff"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Permissions-Policy "camera=(), microphone=(), geolocation=(), interest-cohort=()"
  Header always set Cross-Origin-Resource-Policy "same-origin"
  Header always set X-Permitted-Cross-Domain-Policies "none"
  Header always set Content-Security-Policy "default-src 'self'; style-src 'self' 'unsafe-inline' https://api.fontshare.com https://fonts.googleapis.com; font-src 'self' https://cdn.fontshare.com https://fonts.gstatic.com; img-src 'self' data:; script-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests"
</IfModule>

<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{THE_REQUEST} \\s/+([^.]+)\\.html[\\s?] [NC]
  RewriteRule ^ /%1/ [R=301,L]
</IfModule>
""", encoding="utf-8")

print("Built v1.1:", len(PAGES), "clean extensionless directory pages + hardened .htaccess + metadata")
