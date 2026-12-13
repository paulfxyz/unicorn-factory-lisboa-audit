"""Apply reviewer fixes (+ editor overrides) to the PT draft and write the build inputs."""
import json, re, os, copy, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(os.path.dirname(HERE), "i18n")
pt = json.load(open(os.path.join(I, "pt_draft.json")))
fd = json.load(open(os.path.join(I, "draft_findings.json")))["items"]
bl = json.load(open(os.path.join(I, "blurbs_pt.json")))
fixes = json.load(open(os.path.join(I, "review_fixes.json")))
OVR = {"home.close_h[0]": "Até alguém", "home.close_h[1]": "o tornar real", "home.cmp_a_cap": "Capital que levamos", "home.h1[0]": "É só"}
root = {"findings": fd, "blurbs": bl}; root.update(pt)
def setp(path, val):
    toks = re.findall(r"[^.\[\]]+|\[\d+\]", path); o = root
    for t in toks[:-1]: o = o[int(t[1:-1])] if t.startswith("[") else o[t]
    t = toks[-1]
    if t.startswith("["): o[int(t[1:-1])] = val
    else:
        if t not in o: raise KeyError(path)
        o[t] = val
n = 0
for f in fixes:
    if f["path"] in OVR: continue
    try: setp(f["path"], f["pt"]); n += 1
    except Exception as ex: print("skip", f["path"], ex)
for k, v in OVR.items(): setp(k, v)
from content_en import EN as _EN
for i, row in enumerate(_EN["audit"]["content"]): root["audit"]["content"][i][0] = row[0]  # severity keys stay English
for k in ["findings", "blurbs"]: root.pop(k)
MANUAL = json.load(open(os.path.join(I, "manual_pt.json")))
for k, v in MANUAL.items(): root.setdefault(k, {}).update(v)
json.dump(root, open(os.path.join(HERE, "content_pt.json"), "w"), ensure_ascii=False, indent=1)
json.dump(bl, open(os.path.join(HERE, "blurbs_pt.json"), "w"), ensure_ascii=False, indent=1)
c = json.load(open(os.path.join(I, "countries.json"))); c["USA"] = c.get("United States", "Estados Unidos")
json.dump(c, open(os.path.join(HERE, "countries_pt.json"), "w"), ensure_ascii=False, indent=1)
F = json.load(open(os.path.join(HERE, "findings.json")))
F["pt"] = [dict(e, finding=t["finding"], fix=t["fix"]) for e, t in zip(F["en"], fd)]
json.dump(F, open(os.path.join(HERE, "findings.json"), "w"), ensure_ascii=False, indent=1)
print("applied", n, "fixes +", len(OVR), "overrides")
