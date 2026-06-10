import logging


logger = logging.getLogger(__name__)


class ToolExecutor:

    def __init__(self, registry):
        self.registry = registry
        logger.info("[TOOL_EXECUTOR] Inicializado")

    def execute(self, tool_name: str, tool_input: dict):

        logger.info("[TOOL_EXECUTOR] Ejecutando tool: %s", tool_name)
        logger.info(
            "[TOOL_EXECUTOR] Input keys: %s",
            list(tool_input.keys()) if isinstance(tool_input, dict) else type(tool_input).__name__
        )

        tool = self.registry.get(tool_name)

        if tool is None:
            logger.error("[TOOL_EXECUTOR] Tool no encontrada: %s", tool_name)
            return {
                "tool": tool_name,
                "error": "tool_not_found",
                "result": None
            }

        try:
            logger.info("[TOOL_EXECUTOR] Llamando tool %s", tool_name)

            result = tool(**tool_input)

            logger.info(
                "[TOOL_EXECUTOR] Tool ejecutada correctamente: %s | result_type=%s",
                tool_name,
                type(result).__name__
            )

        except TypeError as e:
            logger.warning(
                "[TOOL_EXECUTOR] Fallback kwargs failed para %s: %s",
                tool_name,
                str(e)
            )

            result = tool(tool_input)

        except Exception as e:
            logger.exception(
                "[TOOL_EXECUTOR] Error ejecutando tool %s: %s",
                tool_name,
                str(e)
            )

            return {
                "tool": tool_name,
                "error": str(e),
                "result": None
            }

        return {
            "tool": tool_name,
            "result": result
        }