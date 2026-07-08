#!/usr/bin/env python3
"""Research-Powers repository consistency guard.

Checks (lenient by default; --strict turns warnings into errors):
  1. version single-source: plugin.json vs marketplace.json (+ README/docs if present)
  2. counts: skills == commands; documented counts match disk (if README present)
  3. SKILL.md frontmatter: name == dir, description <= 200 chars, starts with "Use when"
  4. ${CLAUDE_PLUGIN_ROOT} guard: plugin-file references in SKILL.md must be anchored
  5. domain pack schema: manifest.yaml + 3 required files, manifest fields valid
  6. evals coverage: evals/<skill>/evals.json for every skill, schema-valid
Run from repo root: python3 tools/check_consistency.py [--strict]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRICT = "--strict" in sys.argv
errors, warnings = [], []

def err(m): errors.append(m)
def warn(m): (errors if STRICT else warnings).append(m)

try:
    import yaml
    HAVE_YAML = True
except ImportError:
    HAVE_YAML = False
    warn("pyyaml not installed — YAML checks skipped (pip install pyyaml)")

def load_yaml(p):
    if not HAVE_YAML: return None
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception as e:
        err(f"invalid YAML {p.relative_to(ROOT)}: {e}"); return None

# ── 1. version ───────────────────────────────────────────────────────────────
plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
VERSION = plugin["version"]
mp = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
for v in [mp["metadata"]["version"]] + [p["version"] for p in mp["plugins"]]:
    if v != VERSION:
        err(f"marketplace.json version {v!r} != plugin.json {VERSION!r}")
VER_RE = re.compile(r"\bv(\d+\.\d+\.\d+)\b")
BARE_VER_RE = re.compile(r"\b(\d+\.\d+\.\d+)\b")
VERSION_CONTEXT_RE = re.compile(r"version|版本", re.I)
for doc in ["README.md", "README_CN.md", "install.sh", "docs/USER-MANUAL.md", "docs/architecture.md"]:
    p = ROOT / doc
    if not p.exists():
        warn(f"{doc} missing (required at release)"); continue
    strays = set()
    for line in p.read_text(encoding="utf-8").splitlines():
        strays |= {s for s in VER_RE.findall(line) if s != VERSION}
        if VERSION_CONTEXT_RE.search(line):
            strays |= {s for s in BARE_VER_RE.findall(line) if s != VERSION}
    if strays:
        err(f"{doc}: stray version(s) {sorted(strays)} != {VERSION}")

# ── 2 & 3. skills / commands / frontmatter ───────────────────────────────────
skill_dirs = sorted(d for d in (ROOT / "skills").iterdir()
                    if d.is_dir() and (d / "SKILL.md").exists())
commands = sorted((ROOT / "commands").glob("*.md"))
n_skills, n_commands = len(skill_dirs), len(commands)
if n_skills == 0 and n_commands == 0:
    warn("no skills yet")
elif n_skills != n_commands:
    err(f"skills ({n_skills}) != commands ({n_commands})")

FM = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
for d in skill_dirs:
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    m = FM.match(text)
    if not m:
        err(f"{d.name}/SKILL.md: missing frontmatter"); continue
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)", fm, re.M)
    desc = re.search(r"^description:\s*(.+)", fm, re.M)
    if not name or name.group(1) != d.name:
        err(f"{d.name}/SKILL.md: frontmatter name != directory name")
    if not desc:
        err(f"{d.name}/SKILL.md: missing description")
    else:
        dv = desc.group(1).strip()
        if len(dv) > 200: err(f"{d.name}: description {len(dv)} chars > 200")
        if not dv.startswith("Use when"): err(f"{d.name}: description must start with 'Use when'")
    # 4. plugin-root anchoring: any reference to plugin files must be anchored
    for i, line in enumerate(text.splitlines(), 1):
        line = re.sub(r"\$\{CLAUDE_PLUGIN_ROOT\}[^\s`'\")\]]*", "", line)
        if re.search(r"(?<![\w$/{])(scripts|references|domains|mcp-server)/[\w./-]+\.(py|yaml|yml|md|json|csv)", line):
            err(f"{d.name}/SKILL.md:{i}: plugin file referenced without ${{CLAUDE_PLUGIN_ROOT}}")

# ── counts documented vs disk ────────────────────────────────────────────────
readme = ROOT / "README.md"
if readme.exists() and n_skills:
    txt = readme.read_text(encoding="utf-8")
    m = re.search(r"(\d+)\s+skills", txt, re.I)
    if m and int(m.group(1)) != n_skills:
        err(f"README claims {m.group(1)} skills, disk has {n_skills}")

# ── 5. domain packs ──────────────────────────────────────────────────────────
domain_dirs = sorted(d for d in (ROOT / "domains").iterdir()
                     if d.is_dir() and not d.name.startswith("_"))
if not domain_dirs:
    warn("no domain packs yet")
REQUIRED = ["manifest.yaml", "reporting-standards/standards-index.yaml",
            "venue-templates.yaml", "ethics.yaml"]
VALID_SOURCES = {"pubmed", "arxiv", "crossref", "semanticscholar"}
for d in domain_dirs:
    for req in REQUIRED:
        if not (d / req).exists():
            err(f"domains/{d.name}: missing required {req}")
    man = load_yaml(d / "manifest.yaml") if (d / "manifest.yaml").exists() else None
    if man:
        if man.get("id") != d.name:
            err(f"domains/{d.name}/manifest.yaml: id != directory name")
        bad = set(man.get("literature_sources", [])) - VALID_SOURCES
        if bad: err(f"domains/{d.name}: unknown literature_sources {sorted(bad)}")
        if man.get("ethics_level") not in {"strict", "standard", "minimal"}:
            err(f"domains/{d.name}: ethics_level must be strict|standard|minimal")
    vt = load_yaml(d / "venue-templates.yaml") if (d / "venue-templates.yaml").exists() else None
    if vt is not None and not (isinstance(vt, dict) and isinstance(vt.get("templates"), list)):
        err(f"domains/{d.name}/venue-templates.yaml: must have top-level 'templates' list")
    si_p = d / "reporting-standards/standards-index.yaml"
    si = load_yaml(si_p) if si_p.exists() else None
    if si is not None and not (isinstance(si, dict) and isinstance(si.get("standards"), list)):
        err(f"domains/{d.name}: standards-index.yaml must have top-level 'standards' list")

# ── 6. evals ─────────────────────────────────────────────────────────────────
for d in skill_dirs:
    ep = ROOT / "evals" / d.name / "evals.json"
    if not ep.exists():
        warn(f"evals missing for skill {d.name}"); continue
    try:
        data = json.loads(ep.read_text(encoding="utf-8"))
        cases = data.get("cases", [])
        if not cases:
            raise ValueError("empty cases")
        for c in cases:
            for k in ("scenario", "input", "expected_behaviors", "forbidden_behaviors"):
                if k not in c:
                    raise ValueError(f"case missing key {k}")
    except Exception as e:
        err(f"evals/{d.name}/evals.json invalid: {e}")

# ── report ───────────────────────────────────────────────────────────────────
for w in warnings: print(f"⚠️  {w}")
if errors:
    print(f"❌ consistency FAILED ({len(errors)}):")
    for e in errors: print(f"   - {e}")
    sys.exit(1)
print(f"✅ consistency OK — v{VERSION}: {n_skills} skills, {n_commands} commands, "
      f"{len(domain_dirs)} domain packs{' [strict]' if STRICT else ''}")
