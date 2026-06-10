from src.skills.registry import SkillRegistry

from src.skills.kyc_docs import KYCDocumentsSkill
from src.skills.news import NewsSkill

from src.llm.client import MockLLM

from src.agents.kyc_screener import KYCScreenerAgent
from src.agents.market_researcher import MarketResearcherAgent
from src.agents.risk_intelligence import RiskIntelligenceAgent

from src.orchestrator.executor import UseCaseExecutor


def build_system():

    # 1. LLM (single instance)
    llm = MockLLM()

    # 2. Skills (REGISTER ONCE)
    SkillRegistry.register("kyc_docs", KYCDocumentsSkill())
    SkillRegistry.register("news", NewsSkill())

    # 3. Agents (inject skills from registry)
    agents = {
        "kyc": KYCScreenerAgent(
            llm=llm,
            skills=SkillRegistry._skills
        ),
        "market": MarketResearcherAgent(
            llm=llm,
            skills=SkillRegistry._skills
        ),
        "risk": RiskIntelligenceAgent(
            llm=llm,
            skills=SkillRegistry._skills
        )
    }

    # 4. Orchestrator
    executor = UseCaseExecutor(agents)

    return executor