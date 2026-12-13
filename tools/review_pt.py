"""Independent pt-PT review by openai/gpt-5.6-terra: returns targeted fixes, applied to the draft."""
import json, sys, os, re, random, concurrent.futures
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import importlib.util
spec = importlib.util.spec_from_file_location("t", os.path.join(HERE, "translate_pt.py"))
src = open(os.path.join(HERE, "translate_pt.py")).read().replace("\nmain()\n", "\n")
g = {"__file__": os.path.join(HERE, "translate_pt.py")}; exec(compile(src, "t", "exec"), g)
call, GUIDE = g["call"], g["GUIDE"]
from content_en import EN
I = os.path.join(ROOT, "i18n")
pt = json.load(open(os.path.join(I, "pt_draft.json")))
REV = """You are a senior European Portuguese (pt-PT) editor from Lisbon reviewing a machine translation of a website against its English source.
Check: Brazilianisms, unnatural or literal phrasing, mistranslations, wrong facts/numbers vs source, inconsistent terminology across the set, untranslated English that should be Portuguese (brand/program/person/company names stay as they are), typos, agreement, punctuation (Portuguese uses « » or " " consistently; use " " here), capitalisation (Portuguese uses sentence case in headings and lowercase months).
Two-item arrays that are display headlines must stay two short lines (<=16 characters each).
Style guide the translator followed:
""" + GUIDE + """
Return ONLY JSON: {"fixes":[{"path":"<dot path exactly as given, e.g. home.h1[0] or audit.intro>","pt":"<corrected full string>","why":"<short reason>"}], "verdict":"<one sentence on overall quality>"}. Only include real improvements; empty list if none."""
def flat(a, b, p, out):
    if isinstance(a, dict):
        for k in a: flat(a[k], b[k], f"{p}.{k}" if p else k, out)
    elif isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)): flat(x, y, f"{p}[{i}]", out)
    elif isinstance(a, str): out.append((p, a, b))
pairs = []; flat(EN, pt, "", pairs)
F = json.load(open(os.path.join(HERE, "findings.json")))["en"]; fd = json.load(open(os.path.join(I, "draft_findings.json")))["items"]
for i, (e, t) in enumerate(zip(F, fd)):
    pairs += [(f"findings[{i}].finding", e["finding"], t["finding"]), (f"findings[{i}].fix", e["fix"], t["fix"])]
S = {s["s"]: s["b"] for s in json.load(open("/home/user/workspace/ufl-data/startups.json")) if s.get("b")}
B = json.load(open(os.path.join(I, "blurbs_pt.json")))
random.seed(7); sample = random.sample(sorted(B), 120)
pairs += [(f"blurbs.{k}", S[k], B[k]) for k in sample]
pairs = [p for p in pairs if p[1].strip() and not p[0].endswith("bands") and not re.match(r"^https?://", p[1])]
chunks = [pairs[i:i + 140] for i in range(0, len(pairs), 140)]
def run(ix):
    cache = os.path.join(I, f"review_{ix}.json")
    if os.path.exists(cache): return json.load(open(cache))
    body = "\n".join(json.dumps({"path": p, "en": e, "pt": t}, ensure_ascii=False) for p, e, t in chunks[ix])
    out, u = call("openai/gpt-5.6-terra", REV, body, 12000, 0.1)
    out["usage"] = u; json.dump(out, open(cache, "w"), ensure_ascii=False, indent=1); return out
with concurrent.futures.ThreadPoolExecutor(8) as ex: res = list(ex.map(run, range(len(chunks))))
fixes = [f for r in res for f in r.get("fixes", [])]
print(len(pairs), "strings reviewed in", len(chunks), "chunks;", len(fixes), "fixes")
for r in res: print("-", r.get("verdict"))
json.dump(fixes, open(os.path.join(I, "review_fixes.json"), "w"), ensure_ascii=False, indent=1)
