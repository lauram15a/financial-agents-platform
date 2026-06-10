#!/usr/bin/env python3
"""
Harness-side schema validation for managed-agent worker output.

Usage: validate.py <output.json> <schema.json|schema.yaml>
Exits 0 on valid, 1 on invalid (message to stderr).
"""

import json
import sys
import logging
from pathlib import Path
from datetime import datetime

import jsonschema


# -----------------------------
# 1. Output + logging setup
# -----------------------------
def create_output_dirs():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

    base_dir = Path("output") / f"output_{timestamp}"
    log_dir = base_dir / "log"
    log_dir.mkdir(parents=True, exist_ok=True)

    return base_dir, log_dir, timestamp


BASE_DIR, LOG_DIR, TIMESTAMP = create_output_dirs()
LOG_FILE = LOG_DIR / "app.log"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("validate")


logger.info("[VALIDATOR] Inicio del proceso de validación")
logger.info(f"[VALIDATOR] Directorio de salida: {BASE_DIR}")
logger.info(f"[VALIDATOR] Archivo de log: {LOG_FILE}")


# -----------------------------
# 2. Load helpers
# -----------------------------
def _load(path: Path):
    logger.info(f"[VALIDATOR] Cargando archivo: {path}")

    text = path.read_text()

    if path.suffix in (".yaml", ".yml"):
        import yaml
        logger.info("[VALIDATOR] Detectado YAML")
        return yaml.safe_load(text)

    logger.info("[VALIDATOR] Detectado JSON")
    return json.loads(text)


# -----------------------------
# 3. Main validation
# -----------------------------
def main() -> int:
    logger.info("[VALIDATOR] Entrada al proceso principal")

    if len(sys.argv) != 3:
        logger.error("[VALIDATOR] Argumentos inválidos. Se requieren 2 archivos")
        print(__doc__, file=sys.stderr)
        return 2

    output_file = Path(sys.argv[1])
    schema_file = Path(sys.argv[2])

    logger.info(f"[VALIDATOR] Output a validar: {output_file}")
    logger.info(f"[VALIDATOR] Schema: {schema_file}")

    instance = _load(output_file)
    schema = _load(schema_file)

    try:
        logger.info("[VALIDATOR] Ejecutando jsonschema.validate()")
        jsonschema.validate(instance=instance, schema=schema)

    except jsonschema.ValidationError as e:
        logger.error("[VALIDATOR] VALIDACIÓN FALLIDA")
        logger.error(f"[VALIDATOR] Mensaje: {e.message}")
        logger.error(f"[VALIDATOR] Ruta: {'/'.join(str(p) for p in e.absolute_path)}")

        print(
            f"INVALID: {e.message} at {'/'.join(str(p) for p in e.absolute_path)}",
            file=sys.stderr
        )
        return 1

    logger.info("[VALIDATOR] VALIDACIÓN EXITOSA")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())