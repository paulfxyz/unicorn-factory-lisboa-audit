"""English proofread of every visible string on the v2.1 English pages. Model: openai/gpt-5.6-terra via OpenRouter.
Run: pplx credentials run <openrouter handle> -- python3 tools/proof_en.py"""
import json, os, sys, re, concurrent.futures
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from strings3 import strings, pages
from translate_pt import call
import build as b
OUT = os.path.join(ROOT, "i18n", "v21"); os.makedirs(OUT, exist_ok=True)
names = {s["n"] for s in b.STARTUPS}
seen, items = set(), []
for pg, p in pages(os.path.join(ROOT, "site"), "en"):
    for s in strings(os.path.join(ROOT, p) if not os.path.isabs(p) else p):
        if s in seen or s in names or not re.search(r"[A-Za-z]{3}", s): continue
        seen.add(s); items.append({"id": len(items), "page": pg, "text": s})
GUIDE = """You are a senior English copy editor proofreading a website: an independent redesign proposal of Unicorn Factory Lisboa (the City of Lisbon's startup platform), written by Paul Fleury.
House style: British English spelling (colour, recognised, programme is NOT used: keep "program" everywhere, it is the official name, e.g. "Incubation Program"), sentence case headings, short confident copy, Oxford comma not required, en dash for ranges, curly or straight apostrophes both acceptable.
Check: spelling, grammar, punctuation, typos, wrong or awkward words, inconsistent terminology, contradictory facts between strings, unclear accessibility labels, and text that reads machine-written.
Do NOT change: brand, product, program, company and people's names; numbers, prices, dates; email addresses; URLs; quoted official text (e.g. the misspelled email hello@unicronfactorylisboa.com and 'Falta colocar partners nesta categoria.' are quoted on purpose); placeholders like {n}. Many strings are fragments of a larger sentence or labels: judge them as such. Startup one-line descriptions come from the startups themselves: fix only clear errors.
Only report strings that genuinely need a change. Return JSON: {"fixes": [{"id": <id>, "fixed": "<full corrected string>", "why": "<very short reason>"}]}. Return {"fixes": []} if nothing needs fixing."""
batches = [items[i:i + 260] for i in range(0, len(items), 260)]
def run(i):
    cache = os.path.join(OUT, f"proof_en_{i:02d}.json")
    if os.path.exists(cache): return json.load(open(cache))
    out, u = call("openai/gpt-5.6-terra", GUIDE, json.dumps([{"id": x["id"], "text": x["text"]} for x in batches[i]], ensure_ascii=False), max_tokens=12000, temperature=0)
    out["usage"] = u; json.dump(out, open(cache, "w"), ensure_ascii=False, indent=1); return out
res = list(concurrent.futures.ThreadPoolExecutor(6).map(run, range(len(batches))))
fixes = []
for r in res:
    for f in r.get("fixes", []):
        f["text"] = items[f["id"]]["text"]; f["page"] = items[f["id"]]["page"]; fixes.append(f)
json.dump(fixes, open(os.path.join(OUT, "proof_en_fixes.json"), "w"), ensure_ascii=False, indent=1)
tok = sum((r.get("usage") or {}).get("total_tokens", 0) for r in res)
print(len(items), "strings,", len(batches), "batches,", len(fixes), "fixes,", tok, "tokens")
