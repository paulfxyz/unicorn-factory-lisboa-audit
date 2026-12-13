"""Round 3: three frontier models review the v2.0 site source, built HTML and the public README."""
import json, pathlib, concurrent.futures, requests, re
R = pathlib.Path(__file__).resolve().parent.parent
def rd(p, n=None): s = (R / p).read_text(encoding="utf-8"); return s[:n] if n else s
home = rd("site/index.html"); home = re.sub(r"<svg.*?</svg>", "<svg/>", home, flags=re.S)
pt_inc = re.sub(r"<svg.*?</svg>", "<svg/>", rd("site/pt/incubacao/index.html"))
readme = rd("README.md"); readme = readme[:readme.index("| ID | Severity")] + "[47-row findings table omitted]\n" + readme[readme.index("## Repository layout"):]
BUNDLE = f"""=== README.md (public repo) ===\n{readme}\n=== static/.htaccess ===\n{rd('static/.htaccess')}\n=== src/boot.js ===\n{rd('src/boot.js')}\n=== src/app.js ===\n{rd('src/app.js')}\n=== src/styles.css (first 30000 chars) ===\n{rd('src/styles.css', 30000)}\n=== site/index.html (built, first 30000 chars) ===\n{home[:30000]}\n=== site/pt/incubacao/index.html (built, first 12000 chars) ===\n{pt_inc[:12000]}\n=== site/robots.txt ===\n{rd('site/robots.txt')}\n=== site/llms.txt (first 3000) ===\n{rd('site/llms.txt', 3000)}"""
PROMPT = """You are a strict principal reviewer (design systems, WCAG 2.2, front-end security, technical SEO/GEO, open-source documentation).
Below is v2.0 of an independent, unsolicited redesign proposal for Unicorn Factory Lisboa (a static, bilingual EN/PT-PT site at factory.paulfleury.com) and the README of its public GitHub repository.
Review it hard. Find real defects in the shipped code and docs, not generic advice. Check: accessibility of the widget and dialogs (focus management, ARIA, keyboard, reduced motion, speech), CSP/headers correctness and gaps, i18n/hreflang/canonical/JSON-LD validity, performance (fonts, images, the 450 KB directory page), robustness of app.js (errors, null checks, timezones in countdowns), README accuracy, honesty and clarity, design-system consistency as it can be judged from CSS and markup.
Return ONLY JSON:
{"scores":{"design":int,"compatibility":int,"accessibility":int,"security":int,"seo_geo":int,"docs":int,"overall":int},
 "verdict":"2 sentences",
 "issues":[{"sev":"critical|high|medium|low","area":"a11y|security|seo|perf|code|i18n|docs|design","file":"path","problem":"specific","fix":"specific, implementable"}],
 "keep":["up to 4 things that are genuinely strong"]}
Max 12 issues, most important first."""
MODELS = ["anthropic/claude-opus-4.8", "openai/gpt-5.6-terra", "google/gemini-4-hydrogen"]
def ask(m):
    cache = R / "audit" / f".r3_{m.split('/')[1]}.json"
    if cache.exists(): return json.loads(cache.read_text())
    last = None
    for strict in (True, False):
        try:
            o = _ask(m, strict); cache.write_text(json.dumps(o, ensure_ascii=False)); return o
        except Exception as ex: last = ex
    return {"model": m, "error": str(last)}
def _ask(m, strict):
    body = {"model": m, "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": BUNDLE}], "temperature": 0.2, "max_tokens": 14000}
    if strict: body["response_format"] = {"type": "json_object"}
    r = requests.post("https://openrouter.ai/api/v1/chat/completions", json=body,
                      headers={"Content-Type": "application/json", "HTTP-Referer": "https://factory.paulfleury.com", "X-Title": "UFL v2.0 round 3 review"}, timeout=400)
    r.raise_for_status(); j = r.json(); c = (j["choices"][0]["message"].get("content") or "").strip(); c = re.sub(r"^```(?:json)?|```$", "", c).strip(); c = c[c.index("{"):c.rindex("}") + 1]
    return {"model": m, "usage": j.get("usage"), "result": json.loads(c)}
with concurrent.futures.ThreadPoolExecutor(3) as ex: out = list(ex.map(ask, MODELS))
(R / "audit" / "round3_v2_review.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for o in out:
    if "error" in o: print("==", o["model"], "ERROR", o["error"]); continue
    r = o["result"]; print("==", o["model"], r["scores"]); print(r["verdict"])
    for i in r["issues"]: print(f" [{i['sev']}] {i['area']} {i['file']}: {i['problem']} -> {i['fix']}")
