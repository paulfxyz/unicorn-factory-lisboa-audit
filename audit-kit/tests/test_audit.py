import datetime as dt, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit

TODAY = dt.date(2026, 12, 30)


def ans(t, *data):
    return {"Status": 0, "Answer": [{"type": t, "data": d} for d in data]}


class DNS(unittest.TestCase):
    def check(self, spf, dmarc):
        def fake(name, rtype):
            if rtype == "TXT" and name == "x.pt": return ans(16, f'"{spf}"')
            if name.startswith("_dmarc"): return ans(16, f'"{dmarc}"')
            return ans(0)
        with mock.patch.object(audit, "dns", fake):
            return {f.id: f.status for f in audit.check_dns("x.pt", [])}

    def test_policies(self):
        self.assertEqual(self.check("v=spf1 -all", "v=DMARC1; p=reject; rua=mailto:a@x.pt")["email.dmarc"], "pass")
        weak = self.check("v=spf1 +all", "v=DMARC1; p=none")
        self.assertEqual((weak["email.spf"], weak["email.dmarc"]), ("fail", "fail"))

    def test_failed_lookup_is_unknown(self):
        with mock.patch.object(audit, "dns", lambda *a: None):
            self.assertEqual(audit.check_dns("x.pt", [])[0].status, "unknown")


class Web(unittest.TestCase):
    def test_bot_wall_is_never_judged(self):
        r = audit.Response("https://x.pt/", 200, {}, [], "<title>One moment, please...</title>")
        self.assertEqual([f.status for f in audit.check_web("https://x.pt/", r)], ["unknown"])

    def test_blocked_is_not_missing(self):
        blocked = audit.Response("u", 403, {}, [], "Forbidden")
        with mock.patch.object(audit, "fetch", lambda *a, **k: blocked):
            self.assertEqual({f.status for f in audit.check_wellknown("https://x.pt/", TODAY)}, {"unknown"})

    def test_privacy(self):
        body = "<p>Effective as of 24 November 2022. Your continued use of our website is acceptance. " + "We value you. " * 40 + "</p>"
        r = audit.Response("u", 200, {}, [], body)
        got = {f.id: f.status for f in audit.check_privacy({"url": "u", "legal_entity": "AIEL Example"}, TODAY, r)}
        self.assertEqual((got["privacy.legal_entity"], got["privacy.implied"], got["privacy.age"]), ("fail", "warn", "warn"))


class Safety(unittest.TestCase):
    def test_internal_and_non_web_targets_are_refused(self):
        for url in ("http://127.0.0.1/", "http://169.254.169.254/latest", "http://10.0.0.1", "file:///etc/passwd"):
            self.assertTrue(audit.fetch(url).error, url)


class Data(unittest.TestCase):
    def test_site_needs_repeated_failure_and_blocks_do_not_count(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.csv"
            p.write_text("name,website,country,status\nA,a.pt,PT,active\nB,b.pt,PT,active\n")
            with mock.patch.object(audit, "site_state", lambda u: "missing" if u == "a.pt" else "unverified"):
                first, streak, _ = audit.check_portfolio(p, {}, 2, 2)
                second, _, _ = audit.check_portfolio(p, streak, 2, 2)
            links = lambda fs: next(f for f in fs if f.id == "portfolio.links")
            self.assertEqual(links(first).status, "pass")
            self.assertIn("A (missing)", links(second).evidence)
            self.assertNotIn("B", links(second).evidence)

    def test_funding_split(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "rounds.csv"
        _, t = audit.check_funding(path, {})
        self.assertEqual((t["after_join"], t["before_join"], t["undated"], t["unsourced"]), (500000, 4000000, 150000, 150000))


class Report(unittest.TestCase):
    def test_score_ignores_unknown_and_diff_tracks_changes(self):
        f = lambda i, s: audit.Finding(i, "web", "security", "high", s, i)
        self.assertEqual(audit.score([f("a", "pass"), f("b", "unknown")]), (100, 50))
        d = audit.diff([f("a", "pass"), f("b", "fail")], [{"id": "a", "status": "fail"}])
        self.assertEqual((d["fixed"], d["new"]), (["a"], ["b"]))

    def test_html_escapes_remote_text(self):
        self.assertNotIn("<script>", audit.as_html("| a |\n|---|\n| &lt;script>x |"))


if __name__ == "__main__":
    unittest.main()
