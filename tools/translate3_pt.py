"""v2.1 hard-coded copy, EN -> pt-PT. Draft: anthropic/claude-sonnet-5.5. Review: openai/gpt-5.6-terra (source-grounded).
Run: pplx credentials run <openrouter handle> -- python3 tools/translate3_pt.py"""
import json, os, sys, re, concurrent.futures
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from translate_pt import call, GUIDE as G0
OUT = os.path.join(ROOT, "i18n", "v21")
src = json.load(open(os.path.join(OUT, "source_en.json")))
GUIDE = G0.split("- Display headlines are JSON arrays")[0] + """- These strings are interface text, headings, image descriptions, accessibility labels and screen-reader announcements from one website. Some are fragments that are joined in the page (e.g. "It’s only a myth" + "until you make it.", "Every stage," + "one city."): translate fragments so the joined result reads naturally.
- Accessibility vocabulary: leitor de ecrã, contraste elevado, cursor grande, régua de leitura, máscara de leitura, daltonismo (protanopia, deuteranopia, tritanopia, acromatopsia), dislexia, PHDA (for ADHD), epilepsia fotossensível (for seizure safe), mobilidade reduzida (for motor impaired). Keyboard names stay: Alt + A, Esc, Tab.
- Placeholders {n} {i} {t} {s} {l} {x} {d} must be kept exactly.
- Keep names of companies, startups, universities, programs, hubs, models (Gemini 4 Neon, Claude Opus 4.8, GPT-5.4, Grok 4.7) and addresses unchanged; just copy them.
- "Program" -> "programa"; "incubation" -> "incubação"; "hub" stays "hub"; "Apply" -> "Candidatar" / "Candidate-se"; "deadline" -> "prazo".
Input: JSON object {"items": {"<id>": "<english>"}}. Return JSON {"items": {"<id>": "<portuguese>"}} with exactly the same ids. No markdown."""
REVIEW = """You are a senior European Portuguese (pt-PT, Portugal) editor and translator reviewing a website translation from English, string by string, against the source.
Check: meaning and omissions, Brazilian forms (must be pt-PT), unnatural or literal phrasing, wrong terminology, broken placeholders ({n} {i} {t} {s} {l} {x} {d}), inconsistency between strings, accessibility labels that would confuse a screen-reader user, typos and accents.
House rules: """ + GUIDE.split("Rules:")[1].split("Input: JSON object")[0] + """
Return JSON {"fixes": [{"id": "<id>", "pt": "<full corrected Portuguese>", "why": "<short reason>"}]} only for strings that need a change."""
ids = {str(i): s for i, s in enumerate(src)}
keys = list(ids)
batches = [keys[i:i + 150] for i in range(0, len(keys), 150)]
def draft(i):
    cache = os.path.join(OUT, f"pt_draft_{i:02d}.json")
    if os.path.exists(cache): return json.load(open(cache))
    part = {k: ids[k] for k in batches[i]}
    out, u = call("anthropic/claude-sonnet-5.5", GUIDE, json.dumps({"items": part}, ensure_ascii=False), max_tokens=16000)
    it = out["items"]; assert set(it) == set(part), set(it) ^ set(part)
    for k in part:
        for tok in re.findall(r"\{[a-z]\}", part[k]): assert tok in it[k], (k, tok)
    json.dump({"items": it, "usage": u}, open(cache, "w"), ensure_ascii=False, indent=1); return {"items": it, "usage": u}
D = list(concurrent.futures.ThreadPoolExecutor(4).map(draft, range(len(batches))))
pt = {k: v for d in D for k, v in d["items"].items()}
def review(i):
    cache = os.path.join(OUT, f"pt_review_{i:02d}.json")
    if os.path.exists(cache): return json.load(open(cache))
    part = [{"id": k, "en": ids[k], "pt": pt[k]} for k in batches[i]]
    out, u = call("openai/gpt-5.6-terra", REVIEW, json.dumps(part, ensure_ascii=False), max_tokens=12000, temperature=0)
    out["usage"] = u; json.dump(out, open(cache, "w"), ensure_ascii=False, indent=1); return out
RV = list(concurrent.futures.ThreadPoolExecutor(4).map(review, range(len(batches))))
fixes = [f for r in RV for f in r.get("fixes", []) if f.get("id") in pt]
for f in fixes:
    ok = all(t in f["pt"] for t in re.findall(r"\{[a-z]\}", ids[f["id"]]))
    if ok: pt[f["id"]] = f["pt"]
json.dump(fixes, open(os.path.join(OUT, "pt_review_fixes.json"), "w"), ensure_ascii=False, indent=1)
final = {ids[k]: pt[k] for k in keys}
json.dump(final, open(os.path.join(HERE, "strings3_pt.json"), "w"), ensure_ascii=False, indent=1)
tok = sum((d.get("usage") or {}).get("total_tokens", 0) for d in D + RV)
print(len(final), "strings,", len(fixes), "review fixes,", tok, "tokens")
