import logging
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify


# -----------------------------
# 1. Runtime (UNA sola vez por ejecución)
# -----------------------------
def crear_runtime():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

    base_dir = Path("output") / f"output_{timestamp}"
    log_dir = base_dir / "log"
    log_dir.mkdir(parents=True, exist_ok=True)

    return {
        "timestamp": timestamp,
        "base_dir": base_dir,
        "log_dir": log_dir,
        "log_file": log_dir / "app.log",
    }


RUNTIME = crear_runtime()


# -----------------------------
# 2. Logging global (SIN timestamps)
# -----------------------------
LOG_FORMAT = "%(levelname)s | %(message)s"
formatter = logging.Formatter(LOG_FORMAT)

file_handler = logging.FileHandler(RUNTIME["log_file"], encoding="utf-8")
file_handler.setFormatter(formatter)

console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# 🔥 limpiar handlers previos (IMPORTANTE)
root = logging.getLogger()
if root.handlers:
    root.handlers.clear()

root.setLevel(logging.INFO)
root.addHandler(file_handler)
root.addHandler(console_handler)

logger = logging.getLogger(__name__)


logger.info("[BOOT] Inicializando aplicación Flask")
logger.info("[BOOT] Directorio de ejecución: %s", RUNTIME["base_dir"])
logger.info("[BOOT] Log file: %s", RUNTIME["log_file"])


# -----------------------------
# 3. Flask app
# -----------------------------
app = Flask(__name__)

logger.info("[FLASK] Aplicación inicializada correctamente")


# -----------------------------
# 4. Endpoints
# -----------------------------
@app.route("/health", methods=["GET"])
def health():
    logger.info("[FLASK] Endpoint /health ejecutado")
    return jsonify({"status": "ok"})


@app.route("/run", methods=["POST"])
def run():
    logger.info("[FLASK] Endpoint /run ejecutado")

    data = request.get_json(force=True)
    logger.info("[FLASK] Payload recibido: %s", data)

    user_input = data.get("input", "")
    logger.info("[FLASK] Input usuario: %s", user_input)

    logger.info("[ORCHESTRATOR] Enviando input al sistema de agentes")

    # Placeholder (luego conectarás KYCRiskPipeline)
    result = {
        "input": user_input,
        "status": "procesado",
        "output_dir": str(RUNTIME["base_dir"]),
    }

    logger.info("[ORCHESTRATOR] Respuesta generada correctamente")
    logger.info("[FLASK] Respuesta final lista")

    return jsonify(result)


# -----------------------------
# 5. Main
# -----------------------------
if __name__ == "__main__":
    logger.info("[FLASK] Iniciando servidor en puerto 5000")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
    )

    logger.info("[FLASK] Servidor detenido")