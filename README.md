<div align="center">

<img src=".github/img/banner.png" alt="Unicorn Factory Lisboa — Public 5-Pillar Web Audit & Redesign Proposal v1.1" width="100%">

<br>

**An independent, passive 5-pillar public audit of [unicornfactorylisboa.com](https://unicornfactorylisboa.com/) (cross-checked by 4 frontier AI models) paired with a live, WCAG 2.2 AA, zero-tracker 7-page redesign proposal.**

Live Proposal: **[factory.paulfleury.com](https://factory.paulfleury.com/)** &nbsp;·&nbsp; Interactive Audit Ledger: **[factory.paulfleury.com/audit/](https://factory.paulfleury.com/audit/)**

<br>

[![license: MIT](https://img.shields.io/badge/license-MIT-0a0a0a?style=for-the-badge&labelColor=282828)](LICENSE)
[![live: factory.paulfleury.com](https://img.shields.io/badge/live-factory.paulfleury.com-C8134A?style=for-the-badge&labelColor=282828)](https://factory.paulfleury.com/)
[![version: 1.1.0](https://img.shields.io/badge/version-1.1.0-067A52?style=for-the-badge&labelColor=282828)](#-round-2-self-audit--v11-shipped)

[![4-Model Consensus: 43.3/100](https://img.shields.io/badge/live%20site%20score-43.3%20%2F%20100-FF5C8D?style=flat-square&labelColor=282828)](#-4-model-cross-audit-scorecard)
[![Verified Findings: 23](https://img.shields.io/badge/verified%20findings-23-FFB84D?style=flat-square&labelColor=282828)](#-complete-findings-content-table-all-23-issues)
[![WCAG: 2.2 AA](https://img.shields.io/badge/proposal-WCAG%202.2%20AA-067A52?style=flat-square&labelColor=282828)](https://factory.paulfleury.com/)
[![Security Headers: 8/8](https://img.shields.io/badge/security%20headers-8%2F8-1652D6?style=flat-square&labelColor=282828)](site/.htaccess)
[![Cookies & Trackers: 0](https://img.shields.io/badge/cookies%20%26%20trackers-0-0a0a0a?style=flat-square&labelColor=282828)](site/assets/app.js)
[![Startups HTML: 18 KB vs 1.25 MB](https://img.shields.io/badge/startups%20HTML-18%20KB%20(vs%201.25%20MB)-067A52?style=flat-square&labelColor=282828)](https://factory.paulfleury.com/startups/)
[![Pages: 7 clean routes](https://img.shields.io/badge/routes-7%20clean%20paths-0a0a0a?style=flat-square&labelColor=282828)](site/)
[![Audited via: OpenRouter](https://img.shields.io/badge/cross--audited-OpenRouter%20(4%20models)-6467f2?style=flat-square&labelColor=282828)](audit/)

</div>

---

## Executive Summary

On **13 December 2026**, we ran a strictly **passive, non-intrusive audit** of [unicornfactorylisboa.com](https://unicornfactorylisboa.com/) across five engineering pillars — **Design & Branding**, **Compatibility**, **Accessibility (WCAG 2.1/2.2)**, **Security Posture & Public Breach OSINT**, and **SEO / GEO (Generative Engine Optimization)** — using real desktop (`1694×766`) and mobile (`375×812`) Chromium sessions, Cloudflare DNS-over-HTTPS, and open-source breach checks.

To eliminate single-model bias, all raw evidence was independently cross-audited via **OpenRouter** by three additional frontier models (**Anthropic Claude Opus 4.8**, **OpenAI GPT-5.4**, and **xAI Grok 4.7**). Their 4-model consensus scores the current live site at **43.3 / 100**.

Rather than stopping at critique, we built and deployed a **free, open-source 7-page redesign proposal** at **[factory.paulfleury.com](https://factory.paulfleury.com/)**, audited our own v1.0 codebase against **Claude Opus 4.8** and **GPT-5.4** (Round 2), and immediately shipped all P0/P1 fixes in **v1.1**.

> **Ethics & Scope Note (Security Pillar):** Every security observation in this repository is 100% passive (public HTTP headers, public DNS records, standard browser DOM inspection, and public OSINT searches). Zero active scanning, brute-forcing, or exploitation was performed. No publicly reported data breach of `unicornfactorylisboa.com` was found in open-source records as of December 2026.

---

## 4-Model Cross-Audit Scorecard

<p align="center">
  <img src=".github/img/01_multimodel_matrix.png" alt="4-Model Cross-Audit Score Calibration across 5 pillars" width="100%">
</p>

| Model | Role / Provider | Design | Compatibility | Accessibility | Security | SEO / GEO | Overall |
|---|---|---:|---:|---:|---:|---:|---:|
| **Gemini 4 Neon** | Primary Live Browser Audit | 52 | 48 | 39 | 34 | 38 | **42 / 100** |
| **Claude Opus 4.8** | OpenRouter Cross-Audit (Round 1) | 54 | 50 | 41 | 40 | 40 | **45 / 100** |
| **GPT-5.4** | OpenRouter Cross-Audit (Round 1) | 50 | 45 | 36 | 41 | 34 | **41 / 100** |
| **Grok 4.7** | OpenRouter Cross-Audit (Round 1) | 49 | 46 | 37 | 51 | 42 | **45 / 100** |
| **4-Model Consensus Mean** | **Calibrated Live Baseline** | **51.3** | **47.3** | **38.3** | **41.5** | **38.5** | **43.3 / 100** |

### Key Cross-Model Calibrations Incorporated

All three external reviewers validated the core defects (broken primary navigation 404s, severe WCAG contrast/landmark failures, zero origin security headers, open WordPress user enumeration, zero JSON-LD, and crawler-hostile interstitials), while sharpening four nuances we adopted in this final report:
1. **Security framing (`Grok 4.7`, `Claude Opus 4.8`):** No public breach exists; missing hardening headers + `DMARC p=none` represent an urgent **hardening gap** (~41.5/100), not an active compromise.
2. **Pre-consent tracking (`GPT-5.4`, `Grok 4.7`):** Elevated `gtag/js?id=GT-PHWWF7V` firing in `<head>` prior to cookie acceptance as a high-priority EU GDPR/ePrivacy compliance risk.
3. **Unloaded images nuance (`GPT-5.4`, `Grok 4.7`):** The `28/74` `naturalWidth === 0` images after full scroll may include hidden carousel tabs alongside broken assets — classified accurately as Medium rather than Critical.
4. **Hygiene vs. Critical separation (`GPT-5.4`, `Grok 4.7`):** Separated legacy hygiene items (IE8 shims, IPv6 AAAA, CAA, `security.txt`, `llms.txt`) from primary user-facing and security defects.

---

## Redesign Impact & Engineering Metrics

<p align="center">
  <img src=".github/img/02_before_after_delta.png" alt="Live Site Mean vs factory.paulfleury.com v1.1 Proposal" width="100%">
</p>

<p align="center">
  <img src=".github/img/03_severity_and_metrics.png" alt="23 Verified Findings by Pillar & Severity and Engineering Delta" width="100%">
</p>

| Metric | `unicornfactorylisboa.com` (Live) | `factory.paulfleury.com` (v1.1 Proposal) | Delta |
|---|---:|---:|---:|
| **Homepage Raw HTML** | 195 KB | **18 KB** | **-90.8%** |
| **Startups Directory Raw HTML** | 1,254 KB (1.25 MB) | **18 KB** | **-98.6%** |
| **Desktop Load (`loadEventEnd`)** | 6,550 ms | **< 300 ms** | **~22× faster** |
| **Origin HTTP Security Headers** | 0 / 6 | **8 / 8** (HSTS, CSP, XFO, nosniff, Referrer, Permissions, CORP, X-Permitted) | **+8 headers** |
| **Primary Nav Broken 404 Links** | 2 (`?page_id=438`, `?page_id=442`) | **0** (all 7 clean extensionless routes HTTP 200) | **100% fixed** |
| **Worst Measured Text Contrast** | 1.50:1 (`#3EEEAA` on `#FFF`) | **5.31:1+** (every accent WCAG 2.2 AA calibrated) | **Passes AA** |
| **JSON-LD Schema Nodes** | 0 | **Organization, WebSite, BreadcrumbList, ItemList, Event, TechArticle** | **Full GEO** |
| **Cookies & Pre-Consent Trackers** | GA tag (`GT-PHWWF7V`) + 45% mobile modal | **0 cookies · 0 trackers · 0 banner** | **Privacy-native** |

---

## Complete Findings Content Table (All 23 Issues)

| ID | Pillar | Severity | Observed on `unicornfactorylisboa.com` | Resolved in `factory.paulfleury.com` (v1.1) |
|---|---|---|---|---|
| **D-01** | Design | **Critical** | Desktop hero (`1694×766`) shows only abstract shapes + tiny logo; zero value proposition, zero `<h1>`, and zero CTA above the fold | Immediate above-the-fold hero with visible `<h1>`, positioning copy, ecosystem KPI card, and dual CTAs |
| **D-02** | Design | **High** | No global `body { font-family }` declared; computed body font falls back to `"Times New Roman"` | Explicit `Cabinet Grotesk` (display) + `Satoshi` (body) + `JetBrains Mono` CSS token stack |
| **D-03** | Design | **High** | Sticky header collides visually with giant black display headings (`Active Programs`) on scroll | Solid translucent blurred sticky header (`var(--header-bg)`) with clean divider border |
| **D-04** | Design | **High** | Cookie banner covers ~45% of the `375px` mobile viewport on first paint | Zero cookies and zero third-party ad trackers — eliminates the consent modal entirely |
| **D-05** | Design | **Medium** | Fragmented navigation across 6 hub subdomains, off-site Luma events, and raw PDF nav links | Unified 7-page static architecture with coherent navigation and side-by-side hub comparison |
| **C-01** | Compatibility | **Critical** | Two primary nav links return **HTTP 404**: `/?page_id=438` ("Scaling Up" duplicate) and `/?page_id=442` ("Soft Landing Program") | Clean extensionless directory routes (`/programs/`, `/why-lisbon/`, etc.) — zero 404s |
| **C-02** | Compatibility | **High** | Slow desktop load (`domInteractive: 4.4s`, `loadEventEnd: 6.55s`); `/startups/` serves **1.25 MB** raw HTML | Static zero-framework HTML (< 20 KB/page) with instant client-side search/filter |
| **C-03** | Compatibility | **High** | `/pt/` silently redirects back to `/` (English), breaking Portuguese localization | Working EN/PT switcher with `localStorage` persistence and live `document.documentElement.lang` |
| **C-04** | Compatibility | **Medium** | 28 of 74 homepage images remain `naturalWidth === 0` after full scroll (hidden carousels / lazy-load smell) | Zero broken media; crisp vector marks and verified static PNG assets |
| **C-05** | Compatibility | **Hygiene** | Legacy IE8/IE9 shims (`html5shiv.min.js`, `respond.min.js`), typoed `X-UA-compatible="IE-edge"`, no IPv6 `AAAA` | Standards-mode HTML5 with zero legacy polyfills |
| **A-01** | Accessibility | **Critical** | Zero `<nav>` landmarks (`nav: 0`) and no skip-to-main-content link | Semantic `<header>`, `<nav aria-label="Primary">`, `<main id="main-content">`, `<footer>` + skip link |
| **A-02** | Accessibility | **Critical** | Severe WCAG 2.1 AA contrast failures: `#3EEEAA` on `#FFF` (**1.50:1**), `#BFBFBF` (**1.84:1**), `#FFF` on `#F92D64` 12px (**3.55:1**) | Calibrated brand tokens: Crimson `#C8134A` (**5.85:1**), Blue `#1652D6` (**6.26:1**), Emerald `#067A52` (**5.31:1**) |
| **A-03** | Accessibility | **Critical** | 6 empty `<h2>`/`<h3>` tags, 5 empty links, 6 empty buttons, and 3/5 visible form inputs unlabeled | Zero empty headings/links/buttons; explicit `<label for>`, `Escape`-close drawer & `aria-live` |
| **A-04** | Accessibility | **Medium** | Hidden Unicode `U+2028` line separator in `<h1>`; Portuguese events inside `<html lang="en">` lack `lang="pt"` | Clean UTF-8 typography, coherent `aria-label` on hero `<h1>`, and `lang="pt"` on Portuguese fragments |
| **S-01** | Security | **Critical** | **Zero HTTP security headers** on verified LiteSpeed origin (missing HSTS, CSP, XFO, nosniff, Referrer-Policy, Permissions-Policy) | 8/8 security headers enforced via `site/.htaccess` (`HSTS`, `CSP`, `XFO`, `nosniff`, `Referrer`, `Permissions`, `CORP`, `X-Permitted`) |
| **S-02** | Security | **High** | `/wp-json/` returns **348 KB** exposing plugin namespaces (incl. `duplicator/v1`); `/wp-json/wp/v2/users` enumerates author slugs | Static HTML architecture — zero CMS, PHP, database, or REST admin attack surface |
| **S-03** | Security | **High** | Email spoofing exposure: `DMARC` set to `v=DMARC1; p=none;` with no `rua=`; `SPF` soft-fail (`~all`) | Documented DNS hardening checklist: upgrade to `p=quarantine`/`p=reject` with `rua=` and `-all` |
| **S-04** | Security | **High** | Google Tag (`GT-PHWWF7V`) loads in `<head>` prior to user cookie consent (EU GDPR / ePrivacy exposure) | Zero third-party analytics/marketing scripts — privacy-clean by construction |
| **S-05** | Security | **Medium** | `xmlrpc.php` pingback advertised in `<head>`, WPBakery generator disclosed, no `/.well-known/security.txt`, no CAA | Published RFC 9116 `/.well-known/security.txt`; zero generator disclosure |
| **G-01** | SEO / GEO | **Critical** | **Zero JSON-LD / Schema.org** structured data despite Rank Math SEO plugin being installed | Rich JSON-LD (`Organization`, `WebSite`, `BreadcrumbList`, `ItemList`, `Event`, `TechArticle`) on every page |
| **G-02** | SEO / GEO | **Critical** | SiteGround OpenResty JS challenge (`wsidchk`) returns HTTP 200 12 KB `"One moment, please..."` HTML on `/`, `/robots.txt`, `/sitemap.xml` to non-JS fetchers | Zero bot-challenge wall; instant static HTTP 200 responses for browsers, search bots & LLM crawlers |
| **G-03** | SEO / GEO | **High** | Locale contradiction: `<html lang="en">` paired with `og:locale="pt_PT"` and zero `hreflang` tags | Consistent `lang="en"`, `og:locale="en_US"`, `og:locale:alternate="pt_PT"`, and `hreflang` (`en`, `pt-PT`, `x-default`) |
| **G-04** | SEO / GEO | **High** | "Why Lisbon?" primary nav points to a raw PDF; only 1 child sitemap (`page-sitemap.xml`); missing `/llms.txt` | Dedicated indexable `/why-lisbon/` page + complete `sitemap.xml` + `/llms.txt` AI index |

---

## Round 2 Self-Audit → v1.1 Shipped

Before publishing, we fed our own **v1.0** redesign source (`index.html`, `styles.css`, `app.js`, `.htaccess`) to two top-tier models via OpenRouter (**Claude Opus 4.8**: `82/100`, **GPT-5.4**: `84/100`) and immediately implemented every P0/P1 improvement in **v1.1**:

- **Extensionless canonical directory routes** (`/programs/`, `/hubs/`, `/startups/`, `/why-lisbon/`, `/events/`, `/audit/`) + 301 `.html` redirect in `.htaccess`.
- **Zero dark-mode FOUC** via CSS `@media (prefers-color-scheme: dark) { :root:not([data-theme]) }` + `localStorage` persistence while preserving strict `script-src 'self'` CSP.
- **Fixed `prefers-reduced-motion`** moving `scroll-behavior: auto` onto `html`.
- **Keyboard-complete mobile navigation** with `Escape` key close, outside-click dismissal, and focus restoration.
- **Full EN/PT persistence & dynamic translation** covering `document.documentElement.lang`, interactive Find My Path wizard, and live startup counter.
- **Hardened `.htaccess` security headers** adding `object-src 'none'`, `Cross-Origin-Resource-Policy: same-origin`, and `X-Permitted-Cross-Domain-Policies: none`.
- **Enhanced GEO/SEO schema** adding `BreadcrumbList` JSON-LD on every interior page, `hreflang` alternates, and unambiguous proposal `Organization` naming.

---

## Repository Structure

```text
unicorn-factory-lisboa-redesign/
├── README.md                    # Complete public audit, charts, 23-finding table & v1.1 log
├── LICENSE                      # MIT License
├── .github/img/                 # High-resolution banner & 3 audit charts
├── audit/
│   ├── audit_evidence.json      # Raw live passive measurements (13 Dec 2026)
│   ├── round1_openrouter.json   # 3-model Round 1 cross-audit (Claude Opus 4.8, GPT-5.4, Grok 4.7)
│   └── round2_v1_1_audit.json   # 2-model Round 2 self-audit of v1.0 → v1.1
├── tools/
│   ├── build_site.py            # Zero-dependency Python static site generator
│   ├── generate_charts.py       # Matplotlib infographic generator
│   └── cross_audit_round2.py    # OpenRouter v1.0 → v1.1 verification runner
└── site/                        # Deployed static multi-page site at factory.paulfleury.com
    ├── .htaccess                # 8 security headers + 301 clean-URL redirects
    ├── robots.txt
    ├── sitemap.xml
    ├── llms.txt
    ├── .well-known/security.txt
    ├── assets/                  # styles.css, app.js, og-card.png
    ├── index.html               # Home + Find My Path wizard
    ├── programs/index.html      # Active & Thematic Programs
    ├── hubs/index.html          # 6 Specialized Innovation Hubs
    ├── startups/index.html      # Lightweight Searchable Startups Directory
    ├── why-lisbon/index.html    # Indexable Why Lisbon? HTML Guide
    ├── events/index.html        # Events & Education + Event JSON-LD
    └── audit/index.html         # Interactive 5-Pillar Public Audit & Scorecard
```

---

## Rebuild Locally

```bash
python3 tools/build_site.py
python3 -m http.server 8080 --directory site
```
