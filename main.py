#!/usr/bin/env python3

from dotenv import load_dotenv
load_dotenv()

import logging
from src.runtime.bootstrap import get_runtime
from src.orchestrator.orchestrate import route_agent, run_agent


# -----------------------------
# Logging setup (consistente con app.py)
# -----------------------------
def setup_logging(log_file):
    log_file.parent.mkdir(parents=True, exist_ok=True)

    LOG_FORMAT = "%(levelname)s | %(message)s"
    formatter = logging.Formatter(LOG_FORMAT)

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    root = logging.getLogger()
    if root.handlers:
        root.handlers.clear()

    root.setLevel(logging.INFO)
    root.addHandler(file_handler)
    root.addHandler(console_handler)

    logging.info("[BOOT] Sistema iniciado correctamente")


def main():
    runtime = get_runtime()
    setup_logging(runtime.log_file)

    print("GPT-5.2 Azure Orchestrator")
    print("Type 'exit' to quit\n")

    logging.info("[MAIN] Runtime inicializado en: %s", runtime.base_dir)

    while True:
        user_input = input("user> ").strip()

        if user_input.lower() in ["exit", "quit"]:
            logging.info("[MAIN] Shutdown solicitado por usuario")
            break

        logging.info("[ROUTER] Iniciando enrutamiento del input")

        agent = route_agent(user_input)
        logging.info("[ROUTER] Agente seleccionado: [%s]", agent)

        logging.info("[ORCHESTRATOR] Ejecutando agente: %s", agent)

        result = run_agent(agent, user_input)

        logging.info("[AGENT:%s] Ejecución completada", agent)
        logging.info("[AGENT:%s] Respuesta generada", agent)

        print(f"\n[{agent}]\n{result}\n")


if __name__ == "__main__":
    main()