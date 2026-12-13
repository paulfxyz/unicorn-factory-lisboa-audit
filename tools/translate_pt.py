"""EN -> European Portuguese for the UFL proposal. Draft: anthropic/claude-sonnet-5.5. Blurbs: anthropic/claude-haiku-5.5.
Run: pplx credentials run <openrouter handle> -- python3 tools/translate_pt.py"""
import json, sys, os, re, copy, concurrent.futures, requests, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content_en import EN
OUT = os.path.join(ROOT, "i18n"); os.makedirs(OUT, exist_ok=True)
URL = "https://openrouter.ai/api/v1/chat/completions"
GUIDE = """You translate website copy from English into European Portuguese (pt-PT, Portugal, Acordo Ortográfico de 1990) for an independent redesign proposal of Unicorn Factory Lisboa, the City of Lisbon's startup platform.
Rules:
- Natural, idiomatic Portuguese as written by a Lisbon copywriter. Never Brazilian Portuguese (use equipa, registar, candidatura, ecrã, telemóvel, contacto, facto, Câmara Municipal de Lisboa; tu/você avoided: address the reader impersonally or with "você" sparingly; prefer infinitive/imperative forms common on Portuguese sites, e.g. "Candidate-se", "Veja", "Encontre").
- Keep the tone: short, blunt, confident poster copy. Keep it about the same length or shorter.
- Keep unchanged: brand and program names (Unicorn Factory Lisboa, Global ScalingUp, Mission Carbon 0, From Start to Table, AIhub, healthhub, greenhub, Engineers Hub, gaminghub, Beato Innovation District, Hub Criativo do Beato, Startup Academia, Future Innovators, Innovation Summer School, My First Startup only when it is a name in a list of names; Luma, F6S, GitHub), people's names, company names, numbers, prices, dates' numerals, emails, URLs, the misspelled 'hello@unicronfactorylisboa.com' (it is quoted on purpose), the Portuguese quote 'Falta colocar partners nesta categoria.', placeholders like {n} {d} {h} {m}.
- Terms common in the Portuguese startup ecosystem may stay in English: startup, scaleup, hub, pitch, Demo Day, pre-seed, seed, Series A, coworking, mentoring is "mentoria". "No equity" -> "sem ficar com capital" / "0% do capital"; "equity" -> "capital" or "participação no capital".
- Money: Portuguese format, "90 €" (number, space, euro sign) and "+1000 M€" style is NOT wanted: keep "+1 mil milhões €" for "+€1B"; "€555K" -> "555 mil €"; "+€55M" -> "+55 M€"; thousands with a space or dot are both fine but be consistent: use "1000", "6000", "2000" without separator only when four digits, i.e. "+1000", "+6000".
- Dates: "13 December" -> "13 de dezembro" (lowercase months).
- Display headlines are JSON arrays of exactly two short strings (one per printed line). Keep exactly two items and keep each line short (ideally 14 characters or fewer, never more than 16). Rewrite freely to fit; meaning over literalness.
- Return ONLY valid JSON with exactly the same keys and array lengths as the input. Translate values only, never keys. No markdown fences."""

def call(model, system, user, max_tokens=16000, temperature=0.2):
    for attempt in range(3):
        try:
            r = requests.post(URL, json={"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "temperature": temperature, "max_tokens": max_tokens, "response_format": {"type": "json_object"}},
                              headers={"Content-Type": "application/json", "HTTP-Referer": "https://factory.paulfleury.com", "X-Title": "UFL proposal PT translation"}, timeout=300)
            r.raise_for_status(); j = r.json()
            c = j["choices"][0]["message"]["content"].strip()
            c = re.sub(r"^```(?:json)?|```$", "", c).strip()
            return json.loads(c), j.get("usage", {})
        except Exception as ex:
            err = ex; time.sleep(4)
    raise err

def shape(a, b, path=""):
    if isinstance(a, dict):
        assert isinstance(b, dict), path; assert set(a) == set(b), (path, set(a) ^ set(b))
        for k in a: shape(a[k], b[k], path + "." + k)
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), (path, len(a), len(b) if isinstance(b, list) else b)
        for i, (x, y) in enumerate(zip(a, b)): shape(x, y, f"{path}[{i}]")
    elif isinstance(a, str):
        assert isinstance(b, str), path
        for tok in re.findall(r"\{[a-z]\}|https?://\S+|[\w.+-]+@[\w-]+\.\w+", a):
            assert tok in b, (path, tok)
    else:
        assert a == b, (path, a, b)

def main():
    src = copy.deepcopy(EN)
    keep_band_ids = {k: v[0] for k, v in src["bands"].items()}
    for k in src["bands"]: src["bands"][k] = src["bands"][k][1:]
    groups = [["meta", "nav", "settings", "js", "footer", "board", "sev", "a11y", "nf", "alts", "ev_loc", "incubation_extra", "hub_addr", "hub_partners", "hub_alt"], ["home", "sheets"], ["programs", "active", "thematic"], ["incubation"], ["hubs", "startups", "bands"], ["events", "education", "about"], ["audit"]]
    flat = [k for g in groups for k in g]; missing = set(src) - set(flat); assert not missing, missing
    usage = []
    def run(g):
        part = {k: src[k] for k in g}
        cache = os.path.join(OUT, "draft_" + "_".join(g)[:60] + ".json")
        if os.path.exists(cache): return json.load(open(cache))
        out, u = call("anthropic/claude-sonnet-5.5", GUIDE, json.dumps(part, ensure_ascii=False))
        shape(part, out); json.dump(out, open(cache, "w"), ensure_ascii=False, indent=1); usage.append(("draft", g[0], u)); return out
    pt = {}
    with concurrent.futures.ThreadPoolExecutor(7) as ex:
        for res in ex.map(run, groups): pt.update(res)
    for k, fid in keep_band_ids.items(): pt["bands"][k] = [fid] + pt["bands"][k]
    json.dump(pt, open(os.path.join(OUT, "pt_draft.json"), "w"), ensure_ascii=False, indent=1)
    # findings
    F = json.load(open(os.path.join(HERE, "findings.json")))
    fcache = os.path.join(OUT, "draft_findings.json")
    if not os.path.exists(fcache):
        part = {"items": [{"finding": f["finding"], "fix": f["fix"]} for f in F["en"]]}
        out, u = call("anthropic/claude-sonnet-5.5", GUIDE, json.dumps(part, ensure_ascii=False)); shape(part, out); usage.append(("draft", "findings", u))
        json.dump(out, open(fcache, "w"), ensure_ascii=False, indent=1)
    # countries + blurbs (standard tier)
    S = json.load(open("/home/user/workspace/ufl-data/startups.json"))
    ccache = os.path.join(OUT, "countries.json")
    if not os.path.exists(ccache):
        cs = sorted(set(("United States" if s["c"] == "USA" else s["c"]) for s in S if s.get("c")))
        out, u = call("anthropic/claude-haiku-5.5", "Return JSON mapping each English country name to its European Portuguese name (pt-PT). JSON only.", json.dumps({c: c for c in cs}, ensure_ascii=False), 3000)
        shape({c: c for c in cs}, out); usage.append(("draft", "countries", u)); json.dump(out, open(ccache, "w"), ensure_ascii=False, indent=1)
    bl = {s["s"]: s["b"] for s in S if s.get("b")}
    keys = list(bl); chunks = [keys[i:i + 100] for i in range(0, len(keys), 100)]
    def runb(ix):
        cache = os.path.join(OUT, f"blurbs_{ix}.json")
        if os.path.exists(cache): return json.load(open(cache))
        part = {k: bl[k] for k in chunks[ix]}
        out, u = call("anthropic/claude-haiku-5.5", GUIDE + "\nThese are one-line descriptions of startups for a directory. Keep product names, acronyms and tech terms. Keys are slugs; keep them.", json.dumps(part, ensure_ascii=False), 12000)
        shape(part, out); usage.append(("draft", f"blurbs{ix}", u)); json.dump(out, open(cache, "w"), ensure_ascii=False, indent=1); return out
    allb = {}
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        for r in ex.map(runb, range(len(chunks))): allb.update(r)
    json.dump(allb, open(os.path.join(OUT, "blurbs_pt.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(usage, open(os.path.join(OUT, f"usage_draft_{int(time.time())}.json"), "w"), indent=1)
    print("draft ok", len(pt), "sections,", len(allb), "blurbs; usage entries", len(usage))
main()
