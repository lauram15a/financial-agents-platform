import logging
from datetime import datetime
from pathlib import Path


logger = logging.getLogger(__name__)


class RuntimeContext:
    def __init__(self):
        logger.info("[BOOT] Inicializando RuntimeContext")

        self.timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

        self.base_dir = Path("output") / f"output_{self.timestamp}"
        self.log_dir = self.base_dir / "log"
        self.log_file = self.log_dir / "app.log"

        self.log_dir.mkdir(parents=True, exist_ok=True)

        logger.info("[BOOT] Runtime creado")
        logger.info("[BOOT] Base dir: %s", self.base_dir)
        logger.info("[BOOT] Log file: %s", self.log_file)


_runtime: RuntimeContext | None = None


def get_runtime() -> RuntimeContext:
    global _runtime

    if _runtime is None:
        logger.info("[BOOT] Creando singleton RuntimeContext")
        _runtime = RuntimeContext()
    else:
        logger.info("[BOOT] Reutilizando RuntimeContext existente")

    return _runtime