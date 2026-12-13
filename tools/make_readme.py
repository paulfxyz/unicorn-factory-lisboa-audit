import json, collections
F = json.load(open("tools/findings.json"))["en"]
C = json.load(open("assets/credits.json"))
PIL = {"1_design_branding": "Design", "2_compatibility": "Compatibility", "3_accessibility": "Accessibility", "4_security_passive": "Security", "5_seo_geo": "SEO / GEO", "6_content": "Content"}
SEV = {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low"}
sev = collections.Counter(f["sev"] for f in F)
order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
def md(s): return s.replace("|", "\\|")
rows = "\n".join(f"| {f['id']} | {SEV[f['sev']]} | {PIL[f['pillar']]} | {md(f['finding'])} | {md(f['fix'])} |" for f in sorted(F, key=lambda f: (order[f['sev']], f['id'])))
crit = "\n".join(f"{i+1}. **{f['id']}** {md(f['finding'])}" for i, f in enumerate([f for f in F if f["sev"] == "critical"]))
used = [c for c in C]
cred = "\n".join(f"| `{c['file'].split('/')[-1]}` | [{md(c['title'])[:70]}]({c['page']}) | {c.get('creator') or 'Unknown'} | [{c['license']}]({c.get('licenseUrl') or c['page']}) |" for c in used)
R = open("tools/readme_template.md").read()
R = R.replace("{{ROWS}}", rows).replace("{{CRIT}}", crit).replace("{{CREDITS}}", cred)
for k in sev: R = R.replace("{{" + k + "}}", str(sev[k]))
R = R.replace("{{N}}", str(len(F)))
open("README.md", "w").write(R)
print(len(R))
