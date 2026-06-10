import logging


logger = logging.getLogger(__name__)


class Session:

    def __init__(self, llm, tool_registry, tool_executor):

        logger.info("[SESSION] Inicializando sesión")

        self.llm = llm
        self.tool_registry = tool_registry
        self.tool_executor = tool_executor

    def run(self, agent_spec, user_input):

        logger.info("[SESSION] Ejecutando agente: %s", agent_spec.name)
        logger.info("[SESSION] Tools disponibles: %s", agent_spec.tools)
        logger.info("[SESSION] Input usuario recibido (len=%s)", len(user_input))

        tools = [
            self.tool_registry.get(t)
            for t in agent_spec.tools
        ]

        messages = [
            {"role": "system", "content": agent_spec.prompt},
            {"role": "user", "content": user_input}
        ]

        step = 0

        while True:
            step += 1

            logger.info("[SESSION] Iteración %s - llamando LLM", step)

            response = self.llm.chat(
                messages=messages,
                tools=tools
            )

            logger.info("[SESSION] Respuesta LLM tipo: %s", response.get("type"))

            # FINAL ANSWER
            if response["type"] == "final":
                logger.info("[SESSION] FINAL ANSWER recibido (len=%s)", len(response.get("content", "")))
                logger.info("[SESSION] Ejecución completada")
                return response["content"]

            # TOOL CALL
            tool_call = response["tool_call"]

            logger.info(
                "[SESSION] TOOL CALL -> %s | input_keys=%s",
                tool_call["name"],
                list(tool_call["input"].keys()) if isinstance(tool_call["input"], dict) else []
            )

            result = self.tool_executor.execute(
                tool_call["name"],
                tool_call["input"]
            )

            logger.info(
                "[SESSION] TOOL RESULT <- %s | type=%s",
                tool_call["name"],
                type(result).__name__
            )

            messages.append({
                "role": "tool",
                "name": tool_call["name"],
                "content": str(result)
            })