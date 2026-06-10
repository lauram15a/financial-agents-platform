from datetime import datetime
from pathlib import Path


class RuntimeContext:
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        self.base_dir = Path("output") / f"output_{self.timestamp}"
        self.log_dir = self.base_dir / "log"
        self.log_file = self.log_dir / "app.log"

        self.log_dir.mkdir(parents=True, exist_ok=True)


_runtime: RuntimeContext | None = None


def get_runtime() -> RuntimeContext:
    global _runtime
    if _runtime is None:
        _runtime = RuntimeContext()
    return _runtime