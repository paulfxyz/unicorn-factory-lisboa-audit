"""Collect visible strings (text nodes + user-facing attributes) from built v2.1 pages."""
import os, re, sys, json
from html.parser import HTMLParser
ATTRS = {"alt", "aria-label", "placeholder", "title", "data-pause", "data-play"}
META = {"description", "og:title", "og:description", "og:image:alt"}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.out = []; s.skip = 0
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ("script", "style", "svg"): s.skip += 1
        for k in ATTRS:
            if a.get(k): s.out.append(a[k])
        if t == "meta" and (a.get("name") in META or a.get("property") in META) and a.get("content"): s.out.append(a["content"])
    def handle_endtag(s, t):
        if t in ("script", "style", "svg"): s.skip = max(0, s.skip - 1)
    def handle_data(s, d):
        if s.skip: return
        d = re.sub(r"\s+", " ", d).strip()
        if d: s.out.append(d)
def strings(path):
    p = P(); p.feed(open(path, encoding="utf-8").read()); return p.out
def pages(root, lang):
    sys.path.insert(0, os.path.dirname(__file__))
    from build import url, ORDER
    return [(pg, os.path.join(root, url(lang, pg).lstrip("/"), "index.html")) for pg in ORDER] + [("404", os.path.join(root, ("" if lang == "en" else "pt/") + "404.html"))]
