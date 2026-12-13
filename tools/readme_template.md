<div align="center">

<img src=".github/img/banner.png" alt="It's only a myth: Unicorn Factory Lisboa public audit and redesign proposal v2.0" width="100%">

**An independent, passive audit of [unicornfactorylisboa.com](https://unicornfactorylisboa.com/) across five pillars plus content integrity, cross-checked by four frontier models, and a complete bilingual redesign that fixes what we found.**

[Live proposal](https://factory.paulfleury.com/) · [Proposta em português](https://factory.paulfleury.com/pt/) · [The audit, as a page](https://factory.paulfleury.com/audit/) · [Findings data](tools/findings.json)

[![version 2.0](https://img.shields.io/badge/version-2.0-000000?style=flat-square)](#changelog)
[![live site 43.3/100](https://img.shields.io/badge/live%20site-43.3%2F100-f92d64?style=flat-square&labelColor=000000)](#the-verdict)
[![findings {{N}}](https://img.shields.io/badge/findings-{{N}}-2e71ff?style=flat-square&labelColor=000000)](#all-{{N}}-findings)
[![languages EN + PT-PT](https://img.shields.io/badge/languages-EN%20%2B%20PT--PT-3eeeaa?style=flat-square&labelColor=000000)](#portuguese-edition)
[![cookies 0](https://img.shields.io/badge/cookies%20%26%20trackers-0-000000?style=flat-square)](#privacy-and-security)
[![license MIT](https://img.shields.io/badge/license-MIT-4a4a4a?style=flat-square)](LICENSE)

</div>

> [!IMPORTANT]
> This is an unsolicited, independent proposal by Paul Fleury. It is not affiliated with, endorsed by or paid for by Unicorn Factory Lisboa or the Câmara Municipal de Lisboa. All brand names belong to their owners. Every security observation is passive: public headers, public DNS and normal browsing. Nothing was scanned, brute-forced or exploited.

## Contents

- [The verdict](#the-verdict)
- [The five critical findings](#the-five-critical-findings)
- [The proposal, v2.0](#the-proposal-v20)
- [Accessibility widget](#accessibility-widget)
- [Privacy and security](#privacy-and-security)
- [Performance](#performance)
- [Portuguese edition](#portuguese-edition)
- [How the audit was run](#how-the-audit-was-run)
- [All {{N}} findings](#all-{{N}}-findings)
- [Repository layout](#repository-layout)
- [Build and deploy](#build-and-deploy)
- [Image credits](#image-credits)
- [Changelog](#changelog)

## The verdict

On 13 December 2026 we audited the live site in real desktop (1694×766) and mobile (375×812) Chromium sessions, read its public headers and DNS, and rebuilt its content from the official APIs. Four models scored the same evidence independently. Their mean is **43.3 out of 100**.

<img src=".github/img/01_multimodel_matrix.png" alt="Score grid: four models by five pillars; consensus 51.3 design, 47.3 compatibility, 38.3 accessibility, 41.5 security, 38.5 SEO/GEO, 43.3 overall" width="100%">

| Model | Design | Compatibility | Accessibility | Security | SEO / GEO | Overall |
|---|---:|---:|---:|---:|---:|---:|
| Gemini 4 Neon (primary browser audit) | 52 | 48 | 39 | 34 | 38 | 42 |
| Claude Opus 4.8 (OpenRouter) | 54 | 50 | 41 | 40 | 40 | 45 |
| GPT-5.4 (OpenRouter) | 50 | 45 | 36 | 41 | 34 | 41 |
| Grok 4.7 (OpenRouter) | 49 | 46 | 37 | 51 | 42 | 45 |
| **Consensus** | **51.3** | **47.3** | **38.3** | **41.5** | **38.5** | **43.3** |

The site has strong raw brand material (the cream, pink, mint and blue palette, a confident display face, real programs and real numbers) and a weak delivery layer: broken navigation, missing landmarks, no security headers, no structured data and a content layer that has drifted out of date.

<img src=".github/img/03_severity_and_metrics.png" alt="{{N}} findings: {{critical}} critical, {{high}} high, {{medium}} medium, {{low}} low, spread across six pillars" width="100%">

## The five critical findings

{{CRIT}}

No publicly reported data breach of unicornfactorylisboa.com was found in open sources as of December 2026. The security score reflects missing hardening, not a known compromise.

## The proposal, v2.0

A nine-page static site in English and European Portuguese, built from the official program, startup and event data, at [factory.paulfleury.com](https://factory.paulfleury.com/). The direction is "loud and flat": the brand's own four colours as full-bleed panels, black ink on every colour, square corners, one self-hosted typeface (Archivo) in five sizes, and real photographs of Beato, Rossio, Alfama and the river. The idea running through it: the old military bakery in Beato still works, it just makes companies now.

| Page | English | Português | What it fixes |
|---|---|---|---|
| Home | [/](https://factory.paulfleury.com/) | [/pt/](https://factory.paulfleury.com/pt/) | A headline, a one-line explanation and a live "open now" board on the first screen (D1, C3) |
| Programs | [/programs/](https://factory.paulfleury.com/programs/) | [/pt/programas/](https://factory.paulfleury.com/pt/programas/) | One line-up of every call with real deadlines and a stage filter, replacing two 404 menu links (P4) |
| Incubation | [/incubation/](https://factory.paulfleury.com/incubation/) | [/pt/incubacao/](https://factory.paulfleury.com/pt/incubacao/) | Stage finder, monthly cost builder with VAT toggle, intake calendar, criteria and FAQ |
| Hubs | [/hubs/](https://factory.paulfleury.com/hubs/) | [/pt/hubs/](https://factory.paulfleury.com/pt/hubs/) | Six hubs on one page with addresses and partners, instead of six disconnected subdomains (D6) |
| Startups | [/startups/](https://factory.paulfleury.com/startups/) | [/pt/startups/](https://factory.paulfleury.com/pt/startups/) | All 500 companies, searchable and filterable with shareable URLs, merged duplicate labels (C5, P2) |
| Events | [/events/](https://factory.paulfleury.com/events/) | [/pt/eventos/](https://factory.paulfleury.com/pt/eventos/) | This month's events with countdowns and an .ics calendar file for each |
| Education | [/education/](https://factory.paulfleury.com/education/) | [/pt/educacao/](https://factory.paulfleury.com/pt/educacao/) | Programs by age, with dates that are current |
| About | [/about/](https://factory.paulfleury.com/about/) | [/pt/sobre/](https://factory.paulfleury.com/pt/sobre/) | The Manutenção Militar history from 1897 to the 2024 innovation district, sourced |
| Audit | [/audit/](https://factory.paulfleury.com/audit/) | [/pt/auditoria/](https://factory.paulfleury.com/pt/auditoria/) | This report as a page, with the full findings table |

Every page ships with a canonical URL, `hreflang` pairs, Open Graph cards per language, a sitemap with alternates, `robots.txt` and an `llms.txt` summary for AI answer engines. Structured data on the proposal domain describes the proposal honestly (a `WebPage` published by Paul Fleury and about Unicorn Factory Lisboa, plus `BreadcrumbList`, `FAQPage` and `Report`). The production markup the real site should carry (`Organization`, `Event` for every call and event, `Service` for incubation) is generated by the same code with `UFL_OFFICIAL=1`.

## Accessibility widget

A round button fixed to the bottom left opens a panel (shortcut **Alt + A**). Everything is stored on the device only, applied before first paint by a 490-byte boot script so there is no flash, and works in both languages.

| Group | Controls |
|---|---|
| Text size | Five steps for body and interface text: 100, 112, 125, 140 and 160% (display headlines are already set large and refit to the screen) |
| One-tap profiles | Low vision, Dyslexia, Motion sensitive, Keyboard only |
| Adjust | Easy-read font, wider letter and line spacing, left-align all text, high contrast, reduced colour, highlight links, stronger focus outline, stop animations and video, hide images, large cursor, reading guide |
| Read and navigate | Read the page aloud (browser speech, adjustable speed), a page outline that jumps to any section |
| Reset | One button back to defaults |

The site itself respects `prefers-reduced-motion`, `prefers-color-scheme` and `forced-colors`, uses real landmarks, a skip link, visible focus, 44 px targets and native `<dialog>` for menus.

## Privacy and security

| Control | Live site | Proposal |
|---|---|---|
| Content-Security-Policy | None | `default-src 'self'`, no inline executable JavaScript or inline styles, images limited to self, the official directory's logo CDN and Luma event posters |
| Strict-Transport-Security | None | One year, include subdomains |
| X-Content-Type-Options, Referrer-Policy, Permissions-Policy, frame-ancestors, COOP, CORP | None | All set in [`static/.htaccess`](static/.htaccess) |
| Cache busting | n/a | Assets are immutable for a year and referenced by content hash, so every change ships fresh |
| Cookies and trackers | Google tag fires before consent | None. No analytics, no cookies, fonts self-hosted |
| `security.txt` | None | [`/.well-known/security.txt`](static/.well-known/security.txt) |

## Performance

<img src=".github/img/02_before_after_delta.png" alt="Homepage HTML 195 KB live vs 61.8 KB proposal; startups 1,254 KB vs 450.8 KB with all 500 companies; 15 JavaScript files vs 2; 6 stylesheets vs 1" width="100%">

| Asset (proposal) | Size | Gzipped |
|---|---:|---:|
| Homepage HTML | 61.8 KB | 16.3 KB |
| Startups HTML, all 500 companies inline | 450.8 KB | 75.5 KB |
| `styles.css` | 50.3 KB | 11.7 KB |
| `app.js` | 15.5 KB | 5.7 KB |
| `boot.js` | 0.5 KB | 0.4 KB |
| Archivo, Latin subset (woff2) | 90.1 KB | n/a |

No framework, no build step at runtime, no third-party script. Photos are served as WebP at 960 and 1920 px with `srcset`, lazy-loaded below the fold; the one video loads only when it scrolls into view and never plays when motion is reduced.

## Portuguese edition

Every page, menu, label, alt text, ARIA string, JavaScript message, the findings table and all 500 startup descriptions exist in European Portuguese under `/pt/`, with Portuguese slugs. The translation was routed through OpenRouter in two independent passes:

1. **Draft:** Claude Sonnet 5.5 for the site copy and findings, Claude Haiku 5.5 for the startup one-liners and country names, all with a pt-PT style guide (no Brazilianisms, Portuguese money and date formats, two-line headlines kept short).
2. **Review:** GPT-5.6 Terra checked every string against its English source and returned 163 targeted corrections, which were applied, followed by a human editing pass for headlines, gerunds and spacing.

The prompts, drafts and review output are in [`i18n/`](i18n/) and the scripts in [`tools/translate_pt.py`](tools/translate_pt.py), [`tools/review_pt.py`](tools/review_pt.py) and [`tools/apply_pt.py`](tools/apply_pt.py).

## How the audit was run

| Round | What | Models | Output |
|---|---|---|---|
| 1 | Score the live site from the same passive evidence | Gemini 4 Neon, Claude Opus 4.8, GPT-5.4, Grok 4.7 | [`audit/round1_openrouter.json`](audit/round1_openrouter.json) |
| 2 | Audit our v1.0 build, ship v1.1 | Claude Opus 4.8, GPT-5.4 | [`audit/round2_v1_1_audit.json`](audit/round2_v1_1_audit.json) |
| 3 | Review the v2.0 code, built pages and this README | Claude Opus 4.8 (76/100), GPT-5.6 Terra (65/100); Gemini 4 Hydrogen returned unusable output | [`audit/round3_v2_review.json`](audit/round3_v2_review.json), fixes below |

Evidence screenshots of the live site (desktop fold, mobile fold, headless bot challenge) are in [`evidence/`](evidence/) and the raw observations in [`audit/audit_evidence.json`](audit/audit_evidence.json).

### Round 3 fixes shipped in 2.0

| Raised by | Problem | What changed |
|---|---|---|
| Opus 4.8 | Dialogs did not move focus in or restore it on close | Focus goes to the first control on open and back to the trigger on close; the menu link behaves as a button (Space works) |
| Opus 4.8, GPT-5.6 | JSON-LD presented the proposal as the official organisation | Proposal pages now publish a `WebPage` by the author about UFL; official markup only with `UFL_OFFICIAL=1` |
| Opus 4.8 | Server HTML shipped `data-size="m"`, boot script used `0`–`4` | One numeric scheme everywhere |
| Opus 4.8, GPT-5.6 | Read-aloud state could stick after errors; speech continued after leaving | Per-utterance error handling, null guards, speech cancelled on page hide |
| Opus 4.8 | Reading guide ignored keyboard users and could leave the screen | Follows focus as well as the pointer, clamped to the viewport |
| GPT-5.6 | Calendar files escaped only commas and semicolons | RFC 5545 escaping (backslash, comma, semicolon, newlines) and a closing CRLF |
| GPT-5.6 | `?v=2.0` cache busting could serve stale immutable assets | Content-hash query strings generated at build |
| GPT-5.6 | CSP allowed `data:` images that nothing uses | Removed; Cross-Origin-Resource-Policy added |
| GPT-5.6 | README said "no inline scripts" while JSON data blocks are inline | Reworded to "no inline executable JavaScript or inline styles" |

Considered and not changed: the directory keeps all 500 companies in one page so it works without JavaScript and is fully indexable (search keys are precomputed at build, 75.5 KB gzipped); reduced-motion coverage was already global (`animation` and `transition` off for every element) and the reviewer saw only part of the stylesheet.

## All {{N}} findings

{{critical}} critical · {{high}} high · {{medium}} medium · {{low}} low. Sorted by severity. IDs: D design, P compatibility, A accessibility, S security, G SEO/GEO, C content.

| ID | Severity | Pillar | Finding | Fix |
|---|---|---|---|---|
{{ROWS}}

## Repository layout

```
site/        built website, deployed as-is (EN at /, PT-PT at /pt/)
src/         styles.css, app.js, boot.js
tools/       build.py (generator), content_en.py, content_pt.json, findings.json,
             translate_pt.py, review_pt.py, apply_pt.py, make_og.py, make_readme_graphics.py
static/      .htaccess, robots.txt, llms.txt, security.txt, manifest, icons
data/        startups.json (500 companies) and pages.json, from the official APIs, 13 Dec 2026
media/       WebP photo variants and Open Graph cards
assets/      logo, image credits, video loop
fonts/       Archivo (OFL), self-hosted
i18n/        Portuguese drafts, reviews and manual corrections
audit/       raw model replies for every round
evidence/    screenshots of the live site
```

## Build and deploy

```bash
python3 tools/build.py site        # regenerates all 18 pages, sitemap and assets
python3 tools/make_og.py           # Open Graph cards (EN + PT)
python3 tools/make_readme_graphics.py
```

The build needs Python 3.10+ and Pillow for the graphics; the site itself has no dependencies. `site/` is uploaded over FTP to factory.paulfleury.com by a workflow in a separate repository.

> [!NOTE]
> The host for factory.paulfleury.com runs a bot-protection challenge that can block crawlers and link-preview bots. That is a hosting setting, not part of the proposal, and is being switched off.

## Image credits

All photographs and footage come from Wikimedia Commons under the licences below. They are credited on every page footer as well.

| File | Source | Author | Licence |
|---|---|---|---|
{{CREDITS}}

Unicorn Factory Lisboa logo © Câmara Municipal de Lisboa, used to illustrate the proposal. Archivo by Omnibus-Type, SIL Open Font License.

## Changelog

- **2.0** (13 Dec 2026) Round-3 review by Claude Opus 4.8 and GPT-5.6 Terra implemented (focus management, honest structured data, calendar escaping, content-hash caching, stricter CSP). Full rebuild: new "loud and flat" design system, nine pages, complete European Portuguese edition, accessibility widget, real photography, live program board, cost builder, stage finder, event countdowns and calendar files, a 500-company directory, {{N}} findings (up from 23), content-integrity pillar, regenerated graphics with measured numbers only.
- **1.1** Round 2 fixes from Claude Opus 4.8 and GPT-5.4: CSP, clean URLs, breadcrumbs, reduced motion.
- **1.0** First audit and seven-page proposal.

## License

Code and text: [MIT](LICENSE). Photographs keep their own licences listed above.
