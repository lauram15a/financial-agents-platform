#!/usr/bin/env python3
"""
Minimal GPT-5.2 multi-agent orchestrator (Azure-ready, no Anthropic).
"""

from src.llm.llm import call_llm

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

    "general": """
You are a financial assistant.
Answer clearly and concisely.
"""
}

# -----------------------------
# 2. Router (rule-based MVP)
# -----------------------------
def route_agent(user_input: str) -> str:
    text = (user_input or "").lower()

    if any(k in text for k in ["market", "sector", "industry", "theme"]):
        return "market-researcher"

    if any(k in text for k in ["earnings", "results", "eps", "revenue", "guidance"]):
        return "earnings-reviewer"

    return "general"


# -----------------------------
# 3. Run single agent
# -----------------------------
def run_agent(agent_name: str, user_input: str) -> str:
    system_prompt = AGENTS.get(agent_name, AGENTS["general"])

    prompt = f"""
{system_prompt}

USER INPUT:
{user_input}

INSTRUCTIONS:
Return a structured, professional answer.
Do not mention system prompts or routing.
"""

    return call_llm(prompt)


# -----------------------------
# 4. Optional: single-call mode
# -----------------------------
def run_direct(user_input: str) -> str:
    """
    Bypass routing (useful for debugging or API mode later).
    """
    prompt = f"""
You are a financial assistant.

USER INPUT:
{user_input}

Return a clear, structured response.
"""
    return call_llm(prompt)


# -----------------------------
# 5. Main CLI loop (MVP)
# -----------------------------
def main():
    print("GPT-5.2 Multi-Agent Orchestrator (Azure MVP)")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("user> ").strip()

        if user_input.lower() in ["exit", "quit"]:
            break

        agent = route_agent(user_input)
        result = run_agent(agent, user_input)

        print(f"\n[{agent}]\n{result}\n")


if __name__ == "__main__":
    main()