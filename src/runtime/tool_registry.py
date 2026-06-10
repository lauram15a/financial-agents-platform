import logging


logger = logging.getLogger(__name__)


class ToolRegistry:

    def __init__(self):
        self._tools = {}
        logger.info("[TOOL_REGISTRY] Inicializado vacío")

    def register(self, tool):
        name = getattr(tool, "name", None)

        if not name:
            logger.error("[TOOL_REGISTRY] Tool sin nombre no puede registrarse")
            raise ValueError("Tool must have a name attribute")

        self._tools[name] = tool

        logger.info("[TOOL_REGISTRY] Tool registrada: %s", name)
        logger.info("[TOOL_REGISTRY] Total tools: %s", len(self._tools))

    def get(self, name: str):
        logger.info("[TOOL_REGISTRY] Lookup tool: %s", name)

        if name not in self._tools:
            logger.error("[TOOL_REGISTRY] Tool no encontrada: %s", name)
            raise ValueError(f"Tool not found: {name}")

        logger.info("[TOOL_REGISTRY] Tool encontrada: %s", name)
        return self._tools[name]

    def list(self):
        tools = list(self._tools.keys())
        logger.info("[TOOL_REGISTRY] Listado tools (%s): %s", len(tools), tools)
        return tools