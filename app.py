import logging
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify


# -----------------------------
# 1. Runtime de ejecución (UNA SOLA VEZ)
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
# 2. Logging global
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(RUNTIME["log_file"], encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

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

    # Placeholder (aquí luego conectas orchestrator real)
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