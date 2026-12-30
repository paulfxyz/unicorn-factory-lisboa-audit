#!/usr/bin/env python3
"""Recurring public-record audit of a website, its domain, its privacy notice and its portfolio.

Passive by design: DNS lookups over HTTPS, ordinary GET requests and local CSV files.
No port scans, logins, form submissions, fuzzing or exploitation.
Python 3.11+, standard library only.

    python3 audit.py --config audit.toml
"""
from __future__ import annotations

import argparse, concurrent.futures, csv, datetime as dt, hashlib, html, ipaddress, json, re, socket, ssl, sys, time
import tomllib, urllib.error, urllib.parse, urllib.request
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path

VERSION = "3.0.0"
UA = f"public-audit-kit/{VERSION} (passive self-audit)"
WEIGHT = {"high": 5, "medium": 3, "low": 1, "info": 0}
CHALLENGE = ("one moment, please", "just a moment", "sgcaptcha", "cf-chl", "challenge-platform", "captcha-delivery")


@dataclass
class Finding:
    id: str
    area: str          # email, web, privacy, hygiene, portfolio, funding
    owner: str         # webmaster, security, legal, finance
    severity: str      # high, medium, low, info
    status: str        # pass, warn, fail, unknown
    title: str
    evidence: str = ""
    fix: str = ""


# ---------------------------------------------------------------- network

def blocked_target(url: str) -> str:
    """Why a URL must not be fetched: not http(s), or it points at a private or local address."""
    try:
        parts = urllib.parse.urlsplit(url)
        host = parts.hostname
    except ValueError:
        return "invalid URL"
    if parts.scheme not in ("http", "https") or not host:
        return "not a public http(s) URL"
    try:
        found = {i[4][0].split("%")[0] for i in socket.getaddrinfo(host, None)}
    except (OSError, UnicodeError):
        return ""  # let the request report the DNS error
    return "" if all(ipaddress.ip_address(a).is_global for a in found) else "private or local address refused"


class _Guard(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if blocked_target(newurl):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


@dataclass
class Response:
    url: str
    status: int = 0
    headers: dict | None = None
    cookies: list | None = None
    body: str = ""
    error: str = ""

    @property
    def challenged(self) -> bool:
        """True when a bot wall answered, so headers and HTML do not describe the real site."""
        h = self.headers or {}
        if "sg-captcha" in h or "cf-mitigated" in h:
            return True
        head = self.body[:4000].lower()
        return len(self.body) < 60000 and any(m in head for m in CHALLENGE)

    @property
    def usable(self) -> bool:
        return not self.error and 200 <= self.status < 300 and not self.challenged


def fetch(url: str, timeout: int = 20, redirect: bool = True, limit: int = 2_000_000) -> Response:
    if why := blocked_target(url):
        return Response(url, error=why)
    opener = urllib.request.build_opener(_Guard() if redirect else _NoRedirect())
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json,*/*"})
    try:
        r = opener.open(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        r = e
    except Exception as e:  # DNS, TLS, timeout, reset
        return Response(url, error=f"{type(e).__name__}: {getattr(e, 'reason', e)}")
    try:
        body = r.read(limit).decode("utf-8", "replace")
    except Exception:
        body = ""
    headers = {k.lower(): v for k, v in r.headers.items()}
    return Response(r.geturl() or url, r.getcode(), headers, r.headers.get_all("Set-Cookie") or [], body)


def dns(name: str, rtype: str) -> dict | None:
    """DNS over HTTPS. Returns the resolver's JSON, or None when the lookup itself failed."""
    for base in ("https://dns.google/resolve", "https://cloudflare-dns.com/dns-query"):
        url = f"{base}?{urllib.parse.urlencode({'name': name, 'type': rtype})}"
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/dns-json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.load(r)
            if data.get("Status") in (0, 3):
                return data
        except Exception:
            continue
    return None


def records(data: dict | None, type_no: int) -> list[str]:
    out = []
    for a in (data or {}).get("Answer", []):
        if a.get("type") == type_no:
            d = a.get("data", "")
            if type_no == 16 and d.startswith('"'):
                d = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', d))
            out.append(d)
    return out


# ---------------------------------------------------------------- email and DNS

def check_dns(domain: str, selectors: list[str]) -> list[Finding]:
    F: list[Finding] = []

    def add(i, sev, status, title, ev="", fix="", owner="security"):
        F.append(Finding(i, "email", owner, sev, status, title, ev, fix))

    mx = dns(domain, "MX")
    if mx is None:
        add("dns.lookup", "high", "unknown", "DNS could not be queried", domain)
        return F

    txt = dns(domain, "TXT")
    spf = [t for t in records(txt, 16) if t.lower().startswith("v=spf1")]
    if txt is None:
        add("email.spf", "high", "unknown", "SPF lookup failed")
    elif len(spf) != 1:
        add("email.spf", "high", "fail", "SPF record missing" if not spf else "More than one SPF record",
            " | ".join(spf), "Publish exactly one SPF record.")
    else:
        end = re.search(r"([-~+?]?)all\b", spf[0])
        q = end.group(1) if end else None
        if q == "-":
            add("email.spf", "medium", "pass", "SPF ends in -all", spf[0])
        elif q == "~":
            add("email.spf", "low", "warn", "SPF ends in ~all (soft fail)", spf[0],
                "Once every legitimate sender is listed, consider -all. DMARC is the control that enforces.")
        elif "redirect=" in spf[0]:
            add("email.spf", "medium", "unknown", "SPF delegates with redirect=", spf[0])
        else:
            add("email.spf", "high", "fail", "SPF does not restrict senders", spf[0], "End the record with ~all or -all.")

    d = dns(f"_dmarc.{domain}", "TXT")
    dmarc = [t for t in records(d, 16) if t.lower().startswith("v=dmarc1")]
    if d is None:
        add("email.dmarc", "high", "unknown", "DMARC lookup failed")
    elif not dmarc:
        add("email.dmarc", "high", "fail", "No DMARC record", "", "Publish v=DMARC1; p=none; rua=... then tighten.")
    else:
        tags = dict((k.strip().lower(), v.strip()) for k, _, v in (p.partition("=") for p in dmarc[0].split(";")) if k.strip())
        p = tags.get("p", "none").lower()
        status, sev = {"reject": ("pass", "high"), "quarantine": ("warn", "low"), "none": ("fail", "high")}.get(p, ("fail", "high"))
        add("email.dmarc", sev, status, f"DMARC policy is p={p}", dmarc[0],
            "" if p == "reject" else "Review the aggregate reports, then move to p=reject.")
        if "rua" not in tags:
            add("email.dmarc.rua", "low", "warn", "DMARC sends no aggregate reports", dmarc[0], "Add rua=mailto:...")

    found = []
    for s in selectors:
        r = dns(f"{s}._domainkey.{domain}", "TXT")
        if any("p=" in t for t in records(r, 16)):
            found.append(s)
    if records(mx, 15):
        add("email.dkim", "medium", "pass" if found else "unknown",
            "DKIM key published" if found else "No DKIM key at the configured selectors",
            ", ".join(found or selectors), "" if found else "Add your provider's selector under [site].dkim_selectors.")
        sts = records(dns(f"_mta-sts.{domain}", "TXT"), 16)
        add("email.mtasts", "low", "pass" if sts else "warn", "MTA-STS published" if sts else "No MTA-STS record",
            " ".join(sts), "" if sts else "Publish an MTA-STS policy so inbound mail requires TLS.")
        rpt = records(dns(f"_smtp._tls.{domain}", "TXT"), 16)
        add("email.tlsrpt", "info", "pass" if rpt else "warn", "TLS-RPT published" if rpt else "No TLS reporting record", " ".join(rpt))

    a = dns(domain, "A")
    signed = bool(a and a.get("AD"))
    add("dns.dnssec", "low", "unknown" if a is None else "pass" if signed else "warn",
        "DNSSEC validated" if signed else "DNSSEC not validated by the resolver",
        "", "" if signed else "Enable DNSSEC at the DNS provider and registrar.", "webmaster")
    caa = records(dns(domain, "CAA"), 257)
    add("dns.caa", "low", "pass" if caa else "warn", "CAA restricts certificate issuers" if caa else "No CAA record",
        "; ".join(caa), "" if caa else "Publish CAA records for the certificate authorities you use.", "webmaster")
    return F


# ---------------------------------------------------------------- web

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = ""; self.title = ""; self.meta = {}; self.img = 0; self.img_noalt = 0
        self.scripts = []; self.links = []; self.text = []; self._t = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "html": self.lang = a.get("lang", "")
        elif tag == "meta" and a.get("name"): self.meta[a["name"].lower()] = a.get("content", "")
        elif tag == "img":
            self.img += 1
            self.img_noalt += "alt" not in a
        elif tag == "script" and a.get("src"): self.scripts.append((a["src"], a.get("integrity", "")))
        elif tag == "a" and a.get("href"): self.links.append(a["href"])
        if tag in ("title", "script", "style"): self._t = tag

    def handle_endtag(self, tag):
        if tag == self._t: self._t = None

    def handle_data(self, data):
        if self._t == "title": self.title += data
        elif not self._t: self.text.append(data)


def parse(body: str) -> Page:
    p = Page()
    try:
        p.feed(body)
    except Exception:
        pass
    return p


def check_web(url: str, resp: Response | None = None) -> list[Finding]:
    host = urllib.parse.urlsplit(url).hostname or url
    tag = hashlib.sha1(url.encode()).hexdigest()[:6]
    F: list[Finding] = []

    def add(i, sev, status, title, ev="", fix="", owner="webmaster", area="web"):
        F.append(Finding(f"{i}:{tag}", area, owner, sev, status, f"{host}: {title}", ev, fix))

    r = resp or fetch(url)
    if not r.usable:
        why = r.error or ("a bot-protection challenge answered" if r.challenged else f"HTTP {r.status}")
        add("web.reachable", "medium", "unknown", "page could not be read", why,
            "Allow the audit's IP or user agent through the bot wall, or run it from your own network.")
        return F
    h = r.headers or {}

    plain = fetch("http://" + url.split("://", 1)[1], redirect=False, limit=20000)
    if plain.error or plain.challenged:
        add("web.https_redirect", "medium", "unknown", "HTTP to HTTPS redirect not verifiable", plain.error, owner="security")
    else:
        ok = plain.status in (301, 302, 307, 308) and (plain.headers or {}).get("location", "").startswith("https://")
        add("web.https_redirect", "high", "pass" if ok else "fail",
            "HTTP redirects to HTTPS" if ok else "HTTP is served without a redirect to HTTPS",
            f"status {plain.status}", "" if ok else "Redirect all HTTP requests to HTTPS.", "security")

    hsts = h.get("strict-transport-security", "")
    age = int(m.group(1)) if (m := re.search(r'max-age\s*=\s*"?(\d+)', hsts)) else 0
    add("web.hsts", "medium", "pass" if age >= 15552000 else "warn" if age else "fail",
        "HSTS set" if age >= 15552000 else "HSTS max-age is short" if age else "no HSTS header", hsts,
        "" if age >= 15552000 else "Send Strict-Transport-Security with max-age of at least 15552000.", "security")

    csp, ro = h.get("content-security-policy", ""), h.get("content-security-policy-report-only", "")
    add("web.csp", "medium", "pass" if csp else "warn" if ro else "fail",
        "content security policy enforced" if csp else "content security policy is report-only" if ro else "no content security policy",
        (csp or ro)[:200], "" if csp else "Enforce a Content-Security-Policy once reports are clean.", "security")

    framed = "frame-ancestors" in csp or h.get("x-frame-options", "")
    add("web.framing", "medium", "pass" if framed else "warn", "framing restricted" if framed else "page can be framed by any site",
        h.get("x-frame-options", ""), "" if framed else "Set CSP frame-ancestors or X-Frame-Options.", "security")
    nosniff = "nosniff" in h.get("x-content-type-options", "").lower()
    add("web.nosniff", "low", "pass" if nosniff else "warn", "MIME sniffing disabled" if nosniff else "no X-Content-Type-Options: nosniff")
    ref = h.get("referrer-policy", "")
    add("web.referrer", "low", "pass" if ref else "warn", "referrer policy set" if ref else "no Referrer-Policy", ref)

    leak = [f"{k}: {h[k]}" for k in ("server", "x-powered-by") if re.search(r"\d+\.\d+", h.get(k, ""))]
    add("web.versions", "low", "warn" if leak else "pass", "software versions disclosed" if leak else "no version numbers in headers",
        "; ".join(leak), "Remove version numbers from response headers." if leak else "", "security")

    if h.get("access-control-allow-origin") == "*":
        creds = h.get("access-control-allow-credentials", "").lower() == "true"
        add("web.cors", "high" if creds else "info", "fail" if creds else "warn",
            "wildcard CORS with credentials" if creds else "wildcard CORS on this page",
            "Access-Control-Allow-Origin: *",
            "Restrict origins." if creds else "Usually harmless on public static files. Check your API endpoints separately.", "security")

    for c in r.cookies or []:
        name = c.split("=", 1)[0]
        low = c.lower()
        missing = [n for n, k in (("Secure", "secure"), ("HttpOnly", "httponly"), ("SameSite", "samesite"))
                   if not re.search(rf";\s*{k}\b", low)]
        add(f"web.cookie.{name}", "low", "warn" if missing else "pass",
            f"cookie {name} " + (f"lacks {', '.join(missing)}" if missing else "has safe attributes"),
            "", "Add the attributes unless a script must read the cookie." if missing else "", "security")

    page = parse(r.body)
    ext = [(s, i) for s, i in page.scripts if (n := urllib.parse.urlsplit(urllib.parse.urljoin(url, s)).hostname) and n != host]
    nosri = [s for s, i in ext if not i]
    if ext:
        add("web.sri", "low", "warn" if nosri else "pass",
            f"{len(nosri)} of {len(ext)} third-party scripts lack integrity hashes" if nosri else "third-party scripts are pinned",
            ", ".join(nosri[:5]), "Self-host, or pin with integrity= where the file is versioned." if nosri else "", "security")
    add("seo.title", "low", "pass" if page.title.strip() else "fail", "page title present" if page.title.strip() else "no page title", area="hygiene")
    add("seo.description", "low", "pass" if page.meta.get("description") else "warn",
        "meta description present" if page.meta.get("description") else "no meta description", area="hygiene")
    add("a11y.lang", "medium", "pass" if page.lang else "fail", "page language declared" if page.lang else "no lang attribute", area="hygiene")
    if page.img:
        add("a11y.alt", "medium", "fail" if page.img_noalt else "pass",
            f"{page.img_noalt} of {page.img} images have no alt attribute" if page.img_noalt else "all images carry alt", area="hygiene")
    return F


def check_tls(host: str, today: dt.date) -> list[Finding]:
    def f(sev, status, title, ev="", fix=""):
        return [Finding(f"tls:{host}", "web", "webmaster", sev, status, f"{host}: {title}", ev, fix)]
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as s, ctx.wrap_socket(s, server_hostname=host) as t:
            cert, version = t.getpeercert(), t.version()
    except ssl.SSLCertVerificationError as e:
        return f("high", "fail", "certificate does not verify", str(e.verify_message), "Renew or fix the certificate chain.")
    except Exception as e:
        return f("medium", "unknown", "TLS could not be checked", str(e))
    left = (dt.datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").date() - today).days
    issuer = ", ".join(v for rdn in cert.get("issuer", ()) for k, v in rdn if k in ("organizationName", "commonName"))
    ev = f"{version}, issuer {issuer}, {left} days left. If the issuer is a proxy on your network, this describes the proxy."
    if left < 2 and "gateway" in issuer.lower():
        return f("medium", "unknown", "TLS is intercepted on this network", ev)
    return f("high" if left < 14 else "medium", "fail" if left < 14 else "warn" if left < 30 else "pass",
             "certificate expires soon" if left < 30 else "certificate valid", ev, "Automate renewal." if left < 30 else "")


def check_wellknown(base: str, today: dt.date) -> list[Finding]:
    F = []
    r = fetch(urllib.parse.urljoin(base, "/.well-known/security.txt"), limit=20000)
    if r.challenged or r.error or r.status not in (200, 404, 410):
        F.append(Finding("web.securitytxt", "web", "security", "low", "unknown", "security.txt not verifiable", r.error or f"HTTP {r.status}"))
    elif r.status != 200 or "contact:" not in r.body.lower():
        F.append(Finding("web.securitytxt", "web", "security", "low", "fail", "No security.txt (RFC 9116)", f"HTTP {r.status}",
                         "Publish /.well-known/security.txt with Contact and Expires."))
    else:
        m = re.search(r"(?im)^expires:\s*(\d{4}-\d{2}-\d{2})", r.body)
        ok = bool(m) and (day(m.group(1)) or dt.date.min) > today
        F.append(Finding("web.securitytxt", "web", "security", "low", "pass" if ok else "warn",
                         "security.txt published" if ok else "security.txt has no future Expires date", r.body[:160].strip()))
    for path, label in (("/robots.txt", "robots.txt"), ("/sitemap.xml", "sitemap.xml")):
        r = fetch(urllib.parse.urljoin(base, path), limit=50000)
        status = "unknown" if r.error or r.challenged else "pass" if r.status == 200 else "warn" if r.status in (404, 410) else "unknown"
        F.append(Finding(f"seo.{label}", "hygiene", "webmaster", "low", status, f"{label}: {'found' if status == 'pass' else status}", f"HTTP {r.status}"))
    return F


# ---------------------------------------------------------------- privacy notice

PRIVACY = {
    "contact": ("Contact for data protection requests", r"data protection officer|\bdpo\b|privacy@|dpo@|encarregado d[ae] prote|proteção de dados.{0,80}@|data protection.{0,120}@"),
    "purposes": ("Purposes of processing", r"purpose|finalidade"),
    "basis": ("Legal basis", r"legal basis|lawful basis|legitimate interest|art(icle|\.)\s*6|fundamento (legal|jurídico)|base legal|interesse legítimo"),
    "recipients": ("Recipients or processors", r"recipient|processor|third[ -]part|destinatári|subcontratante|terceiros"),
    "retention": ("Retention period or criteria", r"retain|retention|conserva(ção|mos|dos)|prazo"),
    "rights": ("Rights of the data subject", r"rectif|erasure|portability|retifica|apagamento|portabilidade"),
    "complaint": ("Right to complain to the supervisory authority", r"\bcnpd\b|supervisory authority|lodge a complaint|autoridade de controlo"),
}


def check_privacy(cfg: dict, today: dt.date, resp: Response | None = None) -> list[Finding]:
    url = cfg["url"]
    F: list[Finding] = []

    def add(i, sev, status, title, ev="", fix=""):
        F.append(Finding(i, "privacy", "legal", sev, status, title, ev, fix))

    r = resp or fetch(url)
    text = re.sub(r"\s+", " ", " ".join(parse(r.body).text)) if r.usable else ""
    if len(text) < 300:
        add("privacy.page", "high", "unknown", "Privacy notice could not be read", r.error or f"HTTP {r.status}",
            "Check the URL, bot protection, or whether the text is rendered only by JavaScript.")
        return F
    low = text.lower()
    for key, name in (("legal_entity", "Controller's legal name"), ("registration_number", "Controller's registration number")):
        if cfg.get(key):
            ok = cfg[key].lower() in low
            add(f"privacy.{key}", "high" if key == "legal_entity" else "low", "pass" if ok else "fail",
                f"{name} {'appears' if ok else 'is missing'}", cfg[key], "" if ok else f"Name the controller: {cfg[key]}.")
    for key, (name, rx) in PRIVACY.items():
        m = re.search(rx, low)
        add(f"privacy.{key}", "medium", "pass" if m else "warn", f"{name}: {'mentioned' if m else 'not found'}",
            "…" + text[max(0, m.start() - 40):m.end() + 60] + "…" if m else "",
            "" if m else "Keyword check only. Legal should read the notice against GDPR Article 13.")
    if re.search(r"continued use.{0,80}(accept|consent)|utiliza(ção|r) continu.{0,80}(aceit|consent)", low):
        add("privacy.implied", "high", "warn", "Continued use is presented as acceptance", "",
            "Legal review: consent needs a clear affirmative act.")
    m = re.search(r"(?:effective(?: as of| date)?|last updated|última atualização|em vigor)[^0-9]{0,20}(\d{1,2}\s+\w+\s+(20\d\d)|(20\d\d)-\d\d-\d\d|\w+ \d{1,2},? (20\d\d))", low)
    if m:
        year = int(next(g for g in m.groups()[1:] if g))
        old = today.year - year >= 2
        add("privacy.age", "low", "warn" if old else "pass", f"Notice dated {m.group(1)}", "", "Review it and re-date it at least yearly." if old else "")
    else:
        add("privacy.age", "low", "warn", "Notice carries no visible date")
    return F


# ---------------------------------------------------------------- portfolio and funding

def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def site_state(url: str) -> str:
    """ok, no-website, missing (404/410), dns-failure, or unverified. None of these means a company has closed."""
    if not url:
        return "no-website"
    r = fetch(url if "://" in url else "https://" + url, timeout=15, limit=30000)
    if r.error:
        return "dns-failure" if re.search(r"gaierror|Name or service|No address|nodename", r.error) else "unverified"
    if r.status in (404, 410):
        return "missing"
    return "ok" if r.usable else "unverified"


def check_portfolio(path: Path, history: dict, workers: int, confirm_after: int) -> tuple[list[Finding], dict, dict]:
    rows = read_csv(path)
    with concurrent.futures.ThreadPoolExecutor(workers) as ex:
        states = list(ex.map(lambda x: site_state(x.get("website", "")), rows))
    streak, broken, counts = {}, [], {}
    for row, state in zip(rows, states):
        name = row.get("name", "?")
        counts[state] = counts.get(state, 0) + 1
        if state in ("missing", "dns-failure"):
            streak[name] = history.get(name, 0) + 1
            if streak[name] >= confirm_after:
                broken.append(f"{name} ({state})")
        elif state == "unverified" and name in history:
            streak[name] = history[name]
    n = len(rows) or 1
    F = []

    def add(i, sev, status, title, ev="", fix=""):
        F.append(Finding(i, "portfolio", "webmaster", sev, status, title, ev, fix))

    for field in ("website", "country", "status"):
        gap = sum(1 for x in rows if not x.get(field))
        add(f"portfolio.no_{field}", "medium" if field == "website" else "low", "warn" if gap else "pass",
            f"{gap} of {len(rows)} entries have no {field}", "", f"Ask companies to confirm their {field}." if gap else "")
    names = [x.get("name", "").lower() for x in rows]
    dup = sorted({x for x in names if x and names.count(x) > 1})
    add("portfolio.duplicates", "low", "warn" if dup else "pass", f"{len(dup)} duplicated names", ", ".join(dup[:10]))
    add("portfolio.links", "medium", "warn" if broken else "pass",
        f"{len(broken)} listed sites failed {confirm_after} runs in a row", "; ".join(broken[:40]),
        "Contact the company before changing its status. A dead link does not prove it closed." if broken else "")
    share = counts.get("unverified", 0) / n
    add("portfolio.coverage", "info", "unknown" if share > .25 else "pass",
        "Website checks: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), "Blocks, rate limits and timeouts are never counted as failures.")
    return F, streak, counts


def money(v: str) -> float | None:
    try:
        return float(v.replace(",", "").replace("€", "").replace(" ", ""))
    except ValueError:
        return None


def day(v: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(v)
    except ValueError:
        return None


def check_funding(rounds: Path, cfg: dict) -> tuple[list[Finding], dict]:
    """Finance ledger. Splits capital raised into before joining, after joining and undatable."""
    rows = read_csv(rounds)
    t = {"rounds": len(rows), "total": 0.0, "before_join": 0.0, "after_join": 0.0, "undated": 0.0, "unsourced": 0.0, "bad_amount": 0}
    for x in rows:
        amt = money(x.get("amount_eur", ""))
        if amt is None:
            t["bad_amount"] += 1
            continue
        t["total"] += amt
        when, joined = day(x.get("round_date", "")), day(x.get("joined_date", ""))
        t["undated" if not (when and joined) else "before_join" if when < joined else "after_join"] += amt
        if not x.get("source_url"):
            t["unsourced"] += amt
    F = []

    def add(i, sev, status, title, ev="", fix=""):
        F.append(Finding(i, "funding", "finance", sev, status, title, ev, fix))

    tot = t["total"]
    for key, label, fix in (("undated", "cannot be placed before or after joining", "Record round_date and joined_date for every round."),
                            ("unsourced", "has no source link", "Attach a public or signed source to every round."),
                            ("before_join", "was raised before the company joined", "Report it separately. Do not present it as programme impact.")):
        share = t[key] / tot if tot else 0
        add(f"funding.{key}", "high" if key != "before_join" else "medium", "warn" if share else "pass", f"€{t[key]:,.0f} ({share:.0%}) {label}", "", fix if share else "")
    if t["bad_amount"]:
        add("funding.amounts", "low", "warn", f"{t['bad_amount']} rows have an unreadable amount")
    claimed, public = cfg.get("claimed_total_eur"), cfg.get("public_support_eur")
    if claimed:
        ok = tot >= claimed * 0.95
        add("funding.claim", "high", "pass" if ok else "fail", f"Ledger supports €{tot:,.0f} of the €{claimed:,.0f} claimed", "",
            "" if ok else "Complete the ledger or restate the public claim.")
    if public:
        add("funding.ratio", "info", "pass", f"€{t['after_join'] / public:,.1f} raised after joining per €1 of public support",
            "Timing is not causation. Without a comparison group this is not the programme's effect.")
    return F, t


# ---------------------------------------------------------------- reporting

def score(findings: list[Finding]) -> tuple[int | None, int]:
    """(score over verified checks, percentage of weighted checks that could be verified)."""
    total = sum(WEIGHT[f.severity] for f in findings)
    known = [f for f in findings if f.status != "unknown"]
    kw = sum(WEIGHT[f.severity] for f in known)
    got = sum(WEIGHT[f.severity] * {"pass": 1, "warn": .5, "fail": 0}[f.status] for f in known)
    return (round(100 * got / kw) if kw else None), (round(100 * kw / total) if total else 0)


def diff(now: list[Finding], before: list[dict]) -> dict:
    old = {x["id"]: x["status"] for x in before}
    bad = ("warn", "fail")
    return {
        "new": [f.id for f in now if f.status in bad and old.get(f.id) not in bad + ("unknown",)],
        "fixed": [f.id for f in now if f.status == "pass" and old.get(f.id) in bad],
        "open": [f.id for f in now if f.status in bad and old.get(f.id) in bad],
    }


def markdown(rep: dict) -> str:
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ").replace("<", "&lt;")
    out = [f"# Audit of {rep['name']}", "",
           f"Run {rep['run_at']}. Score **{rep['score']}/100** over the checks that could be verified ({rep['coverage']}% coverage).",
           "", "Passive public checks. Not a penetration test and not legal advice.", ""]
    ch = rep["changes"]
    if ch is not None:
        out += [f"Since the last run: {len(ch['new'])} new, {len(ch['fixed'])} fixed, {len(ch['open'])} still open.", ""]
    order = {"fail": 0, "warn": 1, "unknown": 2, "pass": 3}
    for owner in ("security", "webmaster", "legal", "finance"):
        items = sorted((f for f in rep["findings"] if f["owner"] == owner), key=lambda f: (order[f["status"]], -WEIGHT[f["severity"]]))
        if not items:
            continue
        out += [f"## For {owner}", "", "| Status | Severity | Finding | What to do | Evidence |", "|---|---|---|---|---|"]
        for f in items:
            mark = f["status"].upper() + (" (new)" if ch and f["id"] in ch["new"] else "")
            out.append(f"| {mark} | {f['severity']} | {cell(f['title'])} | {cell(f['fix'])} | {cell(f['evidence'][:220])} |")
        out.append("")
    return "\n".join(out)


def as_html(md: str) -> str:
    body, table = [], False
    for line in md.splitlines():
        if line.startswith("|"):
            if set(line) <= set("|-"):
                continue
            cells = [c.strip().replace("\\|", "|").replace("&lt;", "<") for c in re.split(r"(?<!\\)\|", line)[1:-1]]
            tag = "td" if table else "th"
            if not table:
                body.append("<table>"); table = True
            body.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if table:
            body.append("</table>"); table = False
        esc = html.escape(line.replace("&lt;", "<").replace("**", ""))
        if line.startswith("## "): body.append(f"<h2>{esc[3:]}</h2>")
        elif line.startswith("# "): body.append(f"<h1>{esc[2:]}</h1>")
        elif line: body.append(f"<p>{esc}</p>")
    if table:
        body.append("</table>")
    css = "body{font:15px/1.5 system-ui,sans-serif;max-width:1100px;margin:32px auto;padding:0 16px;color:#1c1917}table{border-collapse:collapse;width:100%}td,th{border:1px solid #d9d2c8;padding:6px 8px;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#f7f4ef}"
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Audit report</title><style>{css}</style><body>{"".join(body)}</body></html>'


def run(cfg: dict, root: Path, out: Path, today: dt.date) -> dict:
    site = cfg.get("site", {})
    out.mkdir(parents=True, exist_ok=True)
    state_file = out / "latest.json"
    prev = None
    if state_file.exists():
        try:
            prev = json.loads(state_file.read_text(encoding="utf-8"))
            {x["id"]: x["status"] for x in prev["findings"]}
        except (ValueError, KeyError, TypeError):
            print("warning: previous report is unreadable, starting a new comparison", file=sys.stderr)
            prev = None
    F: list[Finding] = []
    if site.get("domain"):
        F += check_dns(site["domain"], site.get("dkim_selectors", ["google", "selector1", "selector2", "default", "k1", "s1"]))
    urls = [u if "://" in u else f"https://{u}" for u in site.get("urls", [])]
    for url in urls:
        F += check_web(url)
        F += check_tls(urllib.parse.urlsplit(url).hostname, today)
        time.sleep(1)
    if urls:
        F += check_wellknown(urls[0], today)
    if cfg.get("privacy", {}).get("url"):
        F += check_privacy(cfg["privacy"], today)
    streak, extra = (prev or {}).get("streak", {}), {}
    if p := cfg.get("portfolio", {}).get("csv"):
        got, streak, extra["portfolio"] = check_portfolio(root / p, streak, cfg["portfolio"].get("workers", 8),
                                                          cfg["portfolio"].get("confirm_after_runs", 2))
        F += got
    if p := cfg.get("funding", {}).get("rounds_csv"):
        got, extra["funding"] = check_funding(root / p, cfg["funding"])
        F += got
    s, cov = score(F)
    rep = {"tool": VERSION, "name": cfg.get("name", site.get("domain", "site")),
           "run_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "score": s, "coverage": cov,
           "changes": diff(F, prev["findings"]) if prev else None, "findings": [asdict(f) for f in F],
           "streak": streak, **extra}
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    data, md = json.dumps(rep, indent=2, ensure_ascii=False), markdown(rep)
    for name, text in ((f"{stamp}.json", data), ("latest.json", data), (f"{stamp}.md", md), ("latest.md", md), ("latest.html", as_html(md))):
        (out / name).write_text(text, encoding="utf-8")
    return rep


def exit_code(rep: dict, fail_on: str) -> int:
    """0 clean, 1 a failed check at or above the threshold, 3 too little could be verified."""
    if rep["coverage"] < 50:
        return 3
    if fail_on == "never":
        return 0
    bad = [f for f in rep["findings"] if f["status"] == "fail" and WEIGHT[f["severity"]] >= WEIGHT[fail_on]]
    if fail_on != "high" and rep["changes"]:
        bad += [f for f in rep["findings"] if f["id"] in rep["changes"]["new"] and f["status"] == "fail"]
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default="audit.toml", type=Path)
    ap.add_argument("--out", default="reports", type=Path)
    ap.add_argument("--fail-on", choices=["high", "medium", "low", "never"], default="high")
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args(argv)
    try:
        cfg = tomllib.loads(a.config.read_text(encoding="utf-8"))
        rep = run(cfg, a.config.resolve().parent, a.out, dt.date.today())
    except (OSError, tomllib.TOMLDecodeError, csv.Error, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    n = {k: sum(f["status"] == k for f in rep["findings"]) for k in ("fail", "warn", "unknown", "pass")}
    print(f"{rep['name']}: score {rep['score']}/100, coverage {rep['coverage']}%, "
          + ", ".join(f"{v} {k}" for k, v in n.items()) + f". Report: {a.out / 'latest.html'}")
    return exit_code(rep, a.fail_on)


if __name__ == "__main__":
    sys.exit(main())
