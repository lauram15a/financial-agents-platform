from __future__ import annotations

from typing import Optional
from .clients import Clients

_client: Optional[Clients] = None


def _get_client() -> Clients:
    global _client
    if _client is None:
        _client = Clients.from_env()
    return _client


def call_llm(prompt: str) -> str:
    prompt = (prompt or "").strip()
    if not prompt:
        return ""

    clients = _get_client()
    client = clients.get_oai_client()
    deployment = clients.get_gpt_deployment()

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

    return (resp.choices[0].message.content or "").strip()