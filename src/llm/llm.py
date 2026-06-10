from __future__ import annotations

import logging
from typing import Optional
from .clients import Clients

logger = logging.getLogger(__name__)

if not logger.handlers:
    import sys
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    )
    logger.addHandler(handler)

logger.setLevel(logging.INFO)
logger.propagate = False

_client: Optional[Clients] = None


def _get_client() -> Clients:
    global _client

    if _client is None:
        logger.info("[CLIENT] Inicializando Clients desde entorno")
        _client = Clients.from_env()
        logger.info("[CLIENT] Cliente Azure inicializado correctamente")

    return _client


def call_llm(prompt: str) -> str:
    prompt = (prompt or "").strip()

    if not prompt:
        logger.warning("[LLM] Prompt vacío recibido")
        return ""

    logger.info("[LLM] Solicitud recibida para Azure OpenAI")
    logger.info("[LLM] Longitud del prompt: %s caracteres", len(prompt))

    clients = _get_client()

    logger.info("[AZURE-OPENAI] Obteniendo cliente chat/completions")
    client = clients.get_oai_client()

    deployment = clients.get_gpt_deployment()
    logger.info("[AZURE-OPENAI] Usando deployment: %s", deployment)

    try:
        logger.info("[LLM] Enviando request a modelo")

        resp = client.chat.completions.create(
            model=deployment,
            messages=[
                {
                    "role": "system",
                    "content": "Eres un motor de análisis. Devuelve SOLO el resultado final.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )

        output = (resp.choices[0].message.content or "").strip()

        logger.info("[LLM] Respuesta recibida correctamente")
        logger.info("[LLM] Longitud de respuesta: %s caracteres", len(output))

        return output

    except Exception as e:
        logger.error("[LLM] Error durante la llamada a Azure OpenAI: %s", str(e))
        raise