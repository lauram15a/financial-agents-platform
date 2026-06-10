#!/usr/bin/env python3
"""
Lint all agent + managed-agent manifests and verify cross-file references.
"""

import json
import subprocess
import sys
import logging
from pathlib import Path

import filecmp
import re


logger = logging.getLogger(__name__)


# -----------------------------
# ROOT / PATHS (ACTUALIZADO A TU ARQUITECTURA REAL)
# -----------------------------
ROOT = Path(__file__).resolve().parents[1]

AGENTS_DIR = ROOT / "src" / "agents"
MANAGED = ROOT / "managed-agent-cookbooks"

errors: list[str] = []
checked = 0


logger.info("[CHECK] Iniciando validación del sistema")
logger.info(f"[CHECK] ROOT: {ROOT}")
logger.info(f"[CHECK] AGENTS_DIR: {AGENTS_DIR}")
logger.info(f"[CHECK] MANAGED: {MANAGED}")


# -----------------------------
# Git hooks
# -----------------------------
def ensure_hooks_installed() -> None:
    logger.info("[CHECK] Verificando hooks de Git")

    want = ".githooks"
    try:
        cur = subprocess.run(
            ["git", "-C", str(ROOT), "config", "--get", "core.hooksPath"],
            capture_output=True,
            text=True,
        ).stdout.strip()

        if cur != want:
            subprocess.run(
                ["git", "-C", str(ROOT), "config", "core.hooksPath", want],
                check=True,
                capture_output=True,
            )
            logger.info(f"[CHECK] Hooks instalados -> {want}")

    except (subprocess.SubprocessError, OSError):
        logger.warning("[CHECK] Git no disponible o no es repo, ignorando hooks")


ensure_hooks_installed()


# -----------------------------
# YAML dependency
# -----------------------------
try:
    import yaml
except ImportError:
    logger.error("[CHECK] Falta dependencia pyyaml")
    print("ERROR: requires pyyaml (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)


def err(msg: str) -> None:
    errors.append(msg)
    logger.error(f"[CHECK][ERROR] {msg}")


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# -----------------------------
# 1. YAML validation
# -----------------------------
logger.info("[YAML] Validando archivos YAML")

for yml in sorted(MANAGED.rglob("*.yaml")):
    checked += 1
    logger.info(f"[YAML] Parsing {rel(yml)}")

    try:
        yaml.safe_load(yml.read_text())
    except yaml.YAMLError as e:
        err(f"YAML parse: {rel(yml)}: {e}")


# -----------------------------
# 2. JSON validation
# -----------------------------
logger.info("[JSON] Validando archivos JSON")

json_globs = [
    ".claude-plugin/marketplace.json",
    "managed-agent-cookbooks/*/steering-examples.json",
]

for pat in json_globs:
    for jf in sorted(ROOT.glob(pat)):
        checked += 1
        logger.info(f"[JSON] Parsing {rel(jf)}")

        try:
            json.loads(jf.read_text())
        except json.JSONDecodeError as e:
            err(f"JSON parse: {rel(jf)}: {e}")


# -----------------------------
# 3. Agent frontmatter validation
# -----------------------------
logger.info("[AGENTS] Validando frontmatter de agentes")

for md in sorted(AGENTS_DIR.glob("*/agents/*.md")):
    checked += 1
    logger.info(f"[AGENTS] Revisando {rel(md)}")

    text = md.read_text()

    if not text.startswith("---"):
        err(f"frontmatter: {rel(md)}: missing leading ---")
        continue

    try:
        _, fm, _ = text.split("---", 2)
        meta = yaml.safe_load(fm)

        for k in ("name", "description"):
            if k not in meta:
                err(f"frontmatter: {rel(md)}: missing '{k}'")

    except (ValueError, yaml.YAMLError) as e:
        err(f"frontmatter: {rel(md)}: {e}")


# -----------------------------
# 4. Reference resolution
# -----------------------------
logger.info("[REFS] Validando referencias entre archivos")


def check_refs(yml: Path) -> None:
    try:
        data = yaml.safe_load(yml.read_text()) or {}
    except yaml.YAMLError:
        return

    base = yml.parent

    sys_spec = data.get("system")
    if isinstance(sys_spec, dict) and "file" in sys_spec:
        p = (base / sys_spec["file"]).resolve()
        if not p.is_file():
            err(f"system.file -> {sys_spec['file']} (not found) in {rel(yml)}")

    for s in data.get("skills") or []:
        if isinstance(s, dict) and "path" in s:
            p = (base / s["path"]).resolve()
            if not p.exists():
                err(f"skills.path -> {s['path']} (not found) in {rel(yml)}")

        if isinstance(s, dict) and "from_plugin" in s:
            p = (base / s["from_plugin"]).resolve()
            if not (p / "skills").is_dir():
                err(f"skills.from_plugin -> {s['from_plugin']} (invalid) in {rel(yml)}")

    for c in data.get("callable_agents") or []:
        if isinstance(c, dict) and "manifest" in c:
            p = (base / c["manifest"]).resolve()
            if not p.is_file():
                err(f"callable_agents.manifest -> {c['manifest']} (not found)")


for yml in sorted(MANAGED.rglob("*.yaml")):
    check_refs(yml)


# -----------------------------
# 5. Skills drift check
# -----------------------------
logger.info("[SKILLS] Verificando consistencia de skills")

src_by_name = {
    p.name: p
    for p in AGENTS_DIR.glob("*/skills/*")
    if p.is_dir()
}

for bundled in sorted(AGENTS_DIR.glob("*/skills/*")):
    if not bundled.is_dir():
        continue

    src = src_by_name.get(bundled.name)

    if not src:
        err(f"skill sin fuente canónica: {rel(bundled)}")
        continue

    cmp = filecmp.dircmp(src, bundled)

    if cmp.diff_files or cmp.left_only or cmp.right_only:
        err(f"drift en skill: {rel(bundled)} vs {rel(src)}")


# -----------------------------
# 6. Agent skill references
# -----------------------------
logger.info("[AGENTS] Validando referencias de skills en agentes")

for md in sorted(AGENTS_DIR.glob("*/agents/*.md")):
    slug = md.parents[1].name
    sk_dir = AGENTS_DIR / slug / "skills"

    bundle = {
        p.name for p in sk_dir.iterdir()
        if p.is_dir()
    } if sk_dir.exists() else set()

    for ref in set(re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", md.read_text())):
        if ref in src_by_name and ref not in bundle:
            err(f"skill no bundleada en agente {slug}: {ref}")


# -----------------------------
# 7. Marketplace validation
# -----------------------------
logger.info("[MARKETPLACE] Validando marketplace")

mp = ROOT / ".claude-plugin" / "marketplace.json"

if mp.exists():
    for p in json.loads(mp.read_text()).get("plugins", []):
        src = (ROOT / p["source"]).resolve()

        if not (src / ".claude-plugin" / "plugin.json").is_file():
            err(f"marketplace inválido: {p['name']} -> {p['source']}")


# -----------------------------
# 8. Managed agents required files
# -----------------------------
logger.info("[MANAGED] Validando estructura de managed agents")

for d in sorted(MANAGED.iterdir()):
    if not d.is_dir():
        continue

    for req in ("agent.yaml", "README.md", "steering-examples.json"):
        if not (d / req).is_file():
            err(f"missing file: {rel(d)}/{req}")


# -----------------------------
# REPORT
# -----------------------------
logger.info(f"[CHECK] Archivos procesados: {checked}")

if errors:
    logger.error(f"[CHECK] Fallos detectados: {len(errors)}")

    print(f"FAIL — {len(errors)} issue(s) across {checked} file(s):\n", file=sys.stderr)

    for e in errors:
        print(f"  ✗ {e}", file=sys.stderr)

    sys.exit(1)

logger.info("[CHECK] Validación completada sin errores")
print(f"OK — {checked} file(s) checked, 0 issues.")