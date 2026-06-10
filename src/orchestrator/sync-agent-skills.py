#!/usr/bin/env python3
"""
Sync agent skills from source-of-truth agent definitions.

In this architecture, each agent defines its skills under:
    src/agents/<agent>/skills/<skill>/

This script ensures consistency across environments and can later be
extended to support packaging, deployment, or registry sync.
"""

import shutil
import sys
import logging
from pathlib import Path


logger = logging.getLogger(__name__)


ROOT = Path(__file__).resolve().parents[2]  # repo root
AGENTS_DIR = ROOT / "src" / "agents"


# -----------------------------
# 1. Build skill registry
# -----------------------------
logger.info("[SYNC-SKILLS] Inicio de sincronización de skills")
logger.info(f"[SYNC-SKILLS] Directorio raíz: {ROOT}")
logger.info(f"[SYNC-SKILLS] Directorio de agentes: {AGENTS_DIR}")


# skill_name -> canonical source path
skill_registry: dict[str, Path] = {}

logger.info("[SKILL-REGISTRY] Construyendo registro de skills canónicos")

for agent_dir in AGENTS_DIR.iterdir():
    skills_dir = agent_dir / "skills"

    logger.info(f"[SKILL-REGISTRY] Explorando agente: {agent_dir.name}")

    if not skills_dir.exists():
        logger.info(f"[SKILL-REGISTRY] Agente sin skills: {agent_dir.name}")
        continue

    for skill in skills_dir.rglob("*"):
        if skill.is_dir() and skill.name != "skills":
            skill_registry[skill.name] = skill
            logger.info(f"[SKILL-REGISTRY] Skill registrada: {skill.name} -> {skill}")


# -----------------------------
# 2. Sync logic
# -----------------------------
synced = 0
missing = []

logger.info("[SYNC] Inicio de sincronización de skills entre agentes")

for agent_dir in AGENTS_DIR.iterdir():
    skills_dir = agent_dir / "skills"

    if not skills_dir.exists():
        logger.info(f"[SYNC] Agente sin directorio skills: {agent_dir.name}")
        continue

    logger.info(f"[SYNC] Procesando agente: {agent_dir.name}")

    for bundled_skill in skills_dir.rglob("*"):
        if not bundled_skill.is_dir() or bundled_skill.name == "skills":
            continue

        logger.info(f"[SYNC] Evaluando skill: {bundled_skill.name}")

        src = skill_registry.get(bundled_skill.name)

        if not src:
            logger.warning(f"[SYNC] Skill sin fuente canónica: {bundled_skill}")
            missing.append(str(bundled_skill.relative_to(ROOT)))
            continue

        # Skip if already same path (avoid self-copy)
        if bundled_skill.resolve() == src.resolve():
            logger.info(f"[SYNC] Skill ya sincronizada (skip): {bundled_skill.name}")
            continue

        logger.info(
            f"[SYNC] Sincronizando skill {bundled_skill.name} desde {src} -> {bundled_skill}"
        )

        shutil.rmtree(bundled_skill, ignore_errors=True)
        shutil.copytree(src, bundled_skill)

        synced += 1
        logger.info(f"[SYNC] Skill sincronizada correctamente: {bundled_skill.name}")


# -----------------------------
# 3. Output
# -----------------------------
logger.info(f"[SYNC] Sincronización finalizada. Skills actualizadas: {synced}")

print(f"synced {synced} skill directory(ies) from src/agents/")

if missing:
    logger.warning("[SYNC] Skills sin fuente canónica detectadas")

    print("\nWARN: no canonical source found for:", file=sys.stderr)
    for m in missing:
        logger.warning(f"[SYNC] Missing skill source: {m}")
        print(f"  - {m}", file=sys.stderr)

    sys.exit(1)

logger.info("[SYNC] Proceso completado sin errores")