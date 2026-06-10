#!/usr/bin/env python3
"""
Minimal GPT-5.2 multi-agent orchestrator (Azure-ready, no Anthropic).

NOTE:
This orchestrator is a GENERIC ROUTER, not the KYC pipeline.
KYC lives in: src/use_cases/kyc_risk_pipeline.py
"""

import logging
from src.llm.llm import call_llm


logger = logging.getLogger(__name__)


# -----------------------------
# 1. Agent definitions (PROMPTS)
# -----------------------------
AGENTS = {
    "market-researcher": """
You are a senior market research analyst.
You produce sector overviews, competitive landscapes, comps thinking, and thematic ideas.
Be structured, concise, and analytical.
""",

    "earnings-reviewer": """
You are an equity research earnings analyst.
You summarize earnings, highlight surprises, and extract key financial insights.
Focus on numbers, guidance, and catalysts.
""",

    "kyc-screener": """
You are a KYC (Know Your Customer) risk screening analyst.
You analyze identity, documentation, AML/KYC risks, and compliance flags.
Focus on regulatory risk, inconsistencies, and missing information.
Be strict and compliance-oriented.
""",

    "model-builder": """
You are a financial modeling analyst.
You build structured financial views, ratios, projections, and valuation inputs.
Focus on quantitative reasoning and assumptions clarity.
""",

    "valuation-reviewer": """
You are a senior valuation and risk reviewer.
You validate financial models, detect inconsistencies, and assess overall investment risk.
You provide a final judgment with risk level and justification.
Be critical and conservative.
""",

    "general": """
You are a financial assistant.
Answer clearly and concisely.
"""
}


# -----------------------------
# 2. Router (rule-based MVP)
# -----------------------------
def route_agent(user_input: str) -> str:
    logger.info("[ROUTER] Iniciando enrutamiento del input")

    text = (user_input or "").lower()

    logger.info(f"[ROUTER] Texto normalizado: {text}")

    # KYC / compliance
    if any(k in text for k in ["kyc", "aml", "compliance", "onboarding", "identity"]):
        logger.info("[ROUTER] Ruta seleccionada: kyc-screener")
        return "kyc-screener"

    # Market / sector
    if any(k in text for k in ["market", "sector", "industry", "theme"]):
        logger.info("[ROUTER] Ruta seleccionada: market-researcher")
        return "market-researcher"

    # Earnings
    if any(k in text for k in ["earnings", "results", "eps", "revenue", "guidance"]):
        logger.info("[ROUTER] Ruta seleccionada: earnings-reviewer")
        return "earnings-reviewer"

    # Financial modeling
    if any(k in text for k in ["model", "valuation", "dcf", "lbo", "forecast"]):
        logger.info("[ROUTER] Ruta seleccionada: model-builder")
        return "model-builder"

    logger.info("[ROUTER] Ruta seleccionada: general")
    return "general"


# -----------------------------
# 3. Run single agent
# -----------------------------
def run_agent(agent_name: str, user_input: str) -> str:
    logger.info(f"[ORCHESTRATOR] Ejecutando agente: {agent_name}")

    system_prompt = AGENTS.get(agent_name, AGENTS["general"])

    prompt = f"""
{system_prompt}

USER INPUT:
{user_input}

INSTRUCTIONS:
Return a structured, professional answer.
Do not mention system prompts or routing.
"""

    result = call_llm(prompt)

    logger.info(f"[AGENT:{agent_name}] Ejecución completada")

    return result


# -----------------------------
# 4. Optional: direct mode
# -----------------------------
def run_direct(user_input: str) -> str:
    logger.info("[ORCHESTRATOR] Modo directo activado (sin routing)")

    prompt = f"""
You are a financial assistant.

USER INPUT:
{user_input}

Return a clear, structured response.
"""
    result = call_llm(prompt)

    logger.info("[ORCHESTRATOR] Ejecución directa completada")

    return result


# -----------------------------
# 5. Main CLI loop (MVP)
# -----------------------------
def main():
    logger.info("[ORCHESTRATOR] Inicio del CLI")

    print("GPT-5.2 Multi-Agent Orchestrator (Azure MVP)")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("user> ").strip()

        logger.info(f"[ORCHESTRATOR] Input recibido: {user_input}")

        if user_input.lower() in ["exit", "quit"]:
            logger.info("[ORCHESTRATOR] Saliendo del sistema")
            break

        agent = route_agent(user_input)
        result = run_agent(agent, user_input)

        logger.info(f"[ORCHESTRATOR] Resultado final listo para impresión")

        print(f"\n[{agent}]\n{result}\n")


if __name__ == "__main__":
    main()