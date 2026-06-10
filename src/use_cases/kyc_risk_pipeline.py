class KYCRiskPipeline:

    def __init__(self, runtime, agent_loader):
        self.runtime = runtime
        self.agent_loader = agent_loader

    def run(self, entity_id: str):

        # 1. Load agents
        kyc_agent = self.agent_loader.load(
            "src/agents/kyc-screener/kyc-screener.md"
        )

        market_agent = self.agent_loader.load(
            "src/agents/market-researcher/market-researcher.md"
        )

        # 2. Run agents
        kyc_result = self.runtime.session.run(kyc_agent, entity_id)

        market_result = self.runtime.session.run(market_agent, entity_id)

        # 3. Synthesis (no agent, orchestrator logic)
        return {
            "entity_id": entity_id,
            "kyc": kyc_result,
            "market": market_result,
            "risk_view": self._synthesize(kyc_result, market_result)
        }

    def _synthesize(self, kyc, market):
        return {
            "risk_level": "medium",
            "signals": {
                "kyc_flags": kyc,
                "market_signals": market
            }
        }