# Audit kit: repeat the public audit on a schedule

Part of the [Unicorn Factory Lisboa audit](../README.md), version 3.0. One file (`audit.py`), Python 3.11 or newer, nothing to install.

It is written for the organisation being audited. Run it on your own sites, or on sites you are authorised to check.

```mermaid
flowchart LR
  C[audit.toml] --> A[audit.py]
  P[companies.csv<br/>rounds.csv<br/>private] --> A
  A --> D[Public DNS]
  A --> W[Public pages]
  A --> R[reports/<br/>HTML, Markdown, JSON]
  R -->|compared with next run| A
  R --> S[Security] & M[Webmaster] & L[Legal] & F[Finance]
```

## Quick start

```bash
cd audit-kit
python3 audit.py --config audit.toml
python3 audit.py --config examples/demo.toml   # portfolio and finance demo, invented data
python3 -m unittest discover -s tests          # offline tests
```

Open `reports/latest.html`. A sample report built from invented data is in [examples/sample-report.md](examples/sample-report.md).

## What it checks

| Area | Checks | Owner |
|---|---|---|
| Email and DNS | SPF, DKIM, DMARC, MTA-STS, TLS-RPT | Security |
| DNS hardening | DNSSEC, CAA | Webmaster |
| Web | HTTPS redirect, HSTS, CSP, framing, cookies, CORS, version disclosure, script integrity, security.txt | Security |
| Availability and basics | Certificate expiry, robots, sitemap, title, description, language, image alt text | Webmaster |
| Privacy notice | Legal name, registration number, data protection contact, purposes, legal basis, recipients, retention, rights, right to complain, implied consent wording, age | Legal |
| Portfolio | Missing website, country or status, duplicates, links that keep failing | Webmaster |
| Funding | Unsourced, undatable and pre-joining money, published total against the ledger, ratio to public support | Finance |

## Configure

Edit `audit.toml`. Each block is optional: remove it to skip it.

- `[site]`: `domain`, `urls`, and `dkim_selectors` if your mail provider uses its own.
- `[privacy]`: notice `url`, plus the registered `legal_entity` and `registration_number`. Confirm both with your legal team.
- `[portfolio]`: `csv` with columns `name,website,country,status`.
- `[funding]`: `rounds_csv` with `company,round,amount_eur,round_date,joined_date,source_url` (dates as YYYY-MM-DD, amounts in euros). Optional `claimed_total_eur` and `public_support_eur`.

## Schedule it

**cron.** See [crontab.example](crontab.example). Weekly for the site, monthly for the archive:

```cron
MAILTO=webmaster@example.org
0 7 * * 1  cd /opt/audit-kit && out=$(/usr/bin/python3 audit.py 2>&1) || echo "$out"
```

cron only sends mail if the server has a working mail transport. Test it once.

**GitHub Actions.** Copy [github-actions.example.yml](github-actions.example.yml) to `.github/workflows/` in a private repository. Commit the CSV files there only if your data protection rules allow it.

| Exit code | Meaning |
|---|---|
| 0 | No failed check at or above the threshold |
| 1 | A check failed. Set the threshold with `--fail-on high\|medium\|low\|never` |
| 2 | Configuration or input error |
| 3 | Less than half of the checks could be verified |

## Read the results

- **pass, warn, fail** are verified observations. **unknown** means the tool could not tell.
- The score covers verified checks only. Always read it together with the coverage figure.
- From the second run, the report counts new, fixed and still open items.
- A listed website is reported only after returning "not found" or failing DNS on consecutive runs. That never proves a company has closed.

## Who does what

| Team | Each week | Each quarter |
|---|---|---|
| Security | Triage new failures | Review DMARC reports, tighten policies |
| Webmaster | Fix broken links and headers | Allow the audit through the bot wall, review DNS |
| Legal | Check flagged changes to the notice | Read the whole notice against GDPR Article 13 |
| Finance | Add new rounds with sources | Reconcile published totals with the ledger |

## Limits

- Passive only: no port scans, logins, form submissions, fuzzing or exploitation. It is not a penetration test.
- Privacy checks search for wording in English and Portuguese. They do not judge whether the notice is lawful.
- Bot protection, including on cloud CI runners, can block page checks. Run from your own network or allow the user agent `public-audit-kit`.
- Behind a TLS-inspecting proxy, certificate results describe the proxy.
- The funding ratio compares timing, not cause and effect.
- Page checks read only the URLs you list, without running JavaScript.

## Licence

[MIT](../LICENSE).
