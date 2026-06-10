import logging


class KYCRiskPipeline:

    def __init__(self, runtime, agent_loader):
        self.runtime = runtime
        self.agent_loader = agent_loader

        self.logger = logging.getLogger(__name__)
        self.logger.info("[KYC-RISK-PIPELINE] Inicialización del pipeline KYC Risk")

    def run(self, entity_id: str):

        self.logger.info(f"[KYC-RISK-PIPELINE] Inicio de ejecución para entity_id={entity_id}")

        # 1. Carga de agentes
        self.logger.info("[KYC-RISK-PIPELINE] Cargando agentes del sistema")

        kyc_agent = self.agent_loader.load(
            "src/agents/kyc-screener/kyc-screener.md"
        )
        self.logger.info("[KYC-RISK-PIPELINE] Agente KYC-SCREENER cargado")

        market_agent = self.agent_loader.load(
            "src/agents/market-researcher/market-researcher.md"
        )
        self.logger.info("[KYC-RISK-PIPELINE] Agente MARKET-RESEARCHER cargado")

        model_agent = self.agent_loader.load(
            "src/agents/model-builder/model-builder.md"
        )
        self.logger.info("[KYC-RISK-PIPELINE] Agente MODEL-BUILDER cargado")

        valuation_agent = self.agent_loader.load(
            "src/agents/valuation-reviewer/valuation-reviewer.md"
        )
        self.logger.info("[KYC-RISK-PIPELINE] Agente VALUATION-REVIEWER cargado")

        # 2. Ejecución de agentes
        self.logger.info("[KYC-RISK-PIPELINE] Ejecutando agente KYC-SCREENER")
        kyc_result = self.runtime.session.run(kyc_agent, entity_id)
        self.logger.info("[KYC-SCREENER] Ejecución completada")

        self.logger.info("[KYC-RISK-PIPELINE] Ejecutando agente MARKET-RESEARCHER")
        market_result = self.runtime.session.run(market_agent, entity_id)
        self.logger.info("[MARKET-RESEARCHER] Ejecución completada")

        self.logger.info("[KYC-RISK-PIPELINE] Ejecutando agente MODEL-BUILDER")
        model_result = self.runtime.session.run(model_agent, entity_id)
        self.logger.info("[MODEL-BUILDER] Ejecución completada")

        self.logger.info("[KYC-RISK-PIPELINE] Ejecutando agente VALUATION-REVIEWER")
        valuation_result = self.runtime.session.run(valuation_agent, entity_id)
        self.logger.info("[VALUATION-REVIEWER] Ejecución completada")

        # 3. Síntesis
        self.logger.info("[KYC-RISK-PIPELINE] Iniciando síntesis de riesgo")

        risk_view = self._synthesize(
            kyc_result,
            market_result,
            model_result,
            valuation_result
        )

        self.logger.info(f"[KYC-RISK-PIPELINE] Síntesis completada: {risk_view}")

        # 4. Resultado final
        result = {
            "entity_id": entity_id,
            "kyc": kyc_result,
            "market": market_result,
            "model": model_result,
            "valuation": valuation_result,
            "risk_view": risk_view
        }

        self.logger.info("[KYC-RISK-PIPELINE] Pipeline finalizado correctamente")

        return result

    def _synthesize(self, kyc, market, model, valuation):

        self.logger.info("[KYC-RISK-PIPELINE] Calculando nivel de riesgo agregado")

        return {
            "risk_level": "medium",
            "signals": {
                "kyc_flags": kyc,
                "market_signals": market,
                "financial_model": model,
                "valuation_review": valuation
            }
        }