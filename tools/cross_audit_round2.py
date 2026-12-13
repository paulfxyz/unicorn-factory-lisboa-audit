"""Round 2 OpenRouter Audit: Have 2 top-tier models audit OUR v1.0 redesign website & findings
so we can immediately implement their feedback and ship v1.1."""
import json
import pathlib
import concurrent.futures
import requests

ROOT = pathlib.Path("/home/user/workspace/unicorn-factory-lisboa-redesign")
SITE = ROOT / "site"

index_html = (SITE / "index.html").read_text(encoding="utf-8")[:6500]
htaccess = (SITE / ".htaccess").read_text(encoding="utf-8")
app_js = (SITE / "assets" / "app.js").read_text(encoding="utf-8")
styles_head = (SITE / "assets" / "styles.css").read_text(encoding="utf-8")[:4000]

PROMPT = f"""You are auditing OUR v1.0 redesign proposal for Unicorn Factory Lisboa (hosted at factory.paulfleury.com) so we can immediately ship a polished v1.1.
Review these actual source excerpts from our v1.0 build:

--- .htaccess ---
{htaccess}

--- index.html (excerpt) ---
{index_html}

--- app.js ---
{app_js}

--- styles.css (tokens excerpt) ---
{styles_head}

Identify concrete, high-impact improvements we can implement RIGHT NOW for v1.1 across:
1. Security (e.g., CSP tightening, SRI/font-src, .htaccess headers, clean URLs)
2. Accessibility (WCAG 2.2 AA edge cases, keyboard/focus, bilingual lang switching, aria-current, reduced motion)
3. Compatibility & Performance (fallback fonts, mobile nav Escape key, dark mode flash prevention, readable URLs without .html)
4. SEO / GEO (canonical URLs without .html vs with .html, BreadcrumbList JSON-LD, hreflang)

Return ONLY valid JSON (no markdown fences, max 6 concise fixes):
{{
  "v1_0_assessment": "2 sentence honest critique of our v1.0 build",
  "v1_0_score_out_of_100": <int>,
  "v1_1_fixes": [
    {{"priority": "P0|P1|P2", "area": "Security|Accessibility|Compatibility|SEO/GEO|Design", "issue": "specific bug/gap in v1.0", "fix": "exact concrete code fix to apply for v1.1"}}
  ]
}}
"""

MODELS = ["anthropic/claude-opus-4.8", "openai/gpt-5.4"]

def call_model(mid):
    r = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        json={
            "model": mid,
            "messages": [
                {"role": "system", "content": "Strict principal code & web auditor. Return strictly valid JSON only, no markdown fences."},
                {"role": "user", "content": PROMPT}
            ],
            "temperature": 0.2,
            "max_tokens": 4000
        },
        headers={
            "Content-Type": "application/json",
            "HTTP-Referer": "https://factory.paulfleury.com",
            "X-Title": "UFL Redesign v1.0 -> v1.1 Audit"
        },
        timeout=120
    )
    r.raise_for_status()
    raw = r.json()
    c = raw["choices"][0]["message"]["content"].strip()
    if c.startswith("```"):
        c = c.split("\n", 1)[1]
        if c.endswith("```"):
            c = c.rsplit("```", 1)[0]
    return {"model": mid, "ok": True, "result": json.loads(c)}

res = []
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    for out in ex.map(call_model, MODELS):
        res.append(out)

(ROOT / "audit" / "round2_v1_1_audit.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
for item in res:
    print("\n===", item["model"], f"(v1.0 score: {item['result']['v1_0_score_out_of_100']}/100) ===")
    print(item["result"]["v1_0_assessment"])
    for f in item["result"]["v1_1_fixes"]:
        print(f"  [{f['priority']}][{f['area']}] {f['issue']} -> {f['fix']}")
