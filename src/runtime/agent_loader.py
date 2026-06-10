import re
import logging


logger = logging.getLogger(__name__)


class AgentSpec:

    def __init__(self, name, tools, prompt):
        self.name = name
        self.tools = tools
        self.prompt = prompt


class AgentLoader:

    def load(self, path: str):

        logger.info("[LOADER] Cargando agente desde: %s", path)

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        header, body = self._split_frontmatter(content)

        name = self._extract_field(header, "name")
        tools = self._extract_tools(header)

        logger.info("[LOADER] Agente cargado: %s", name)
        logger.info("[LOADER] Tools detectadas: %s", tools)

        return AgentSpec(
            name=name,
            tools=tools,
            prompt=body.strip()
        )

    def _split_frontmatter(self, text):
        logger.info("[LOADER] Parsing frontmatter")

        parts = text.split("---")

        if len(parts) < 3:
            logger.warning("[LOADER] Frontmatter inválido")
            return "", text

        return parts[1], parts[2]

    def _extract_field(self, header, field):
        match = re.search(rf"{field}:\s*(.*)", header)

        value = match.group(1).strip() if match else None

        logger.info("[LOADER] Campo extraído [%s]: %s", field, value)

        return value

    def _extract_tools(self, header):
        match = re.search(r"tools:\s*(.*)", header)

        if not match:
            logger.info("[LOADER] No se encontraron tools")
            return []

        tools = [t.strip() for t in match.group(1).split(",")]

        logger.info("[LOADER] Tools parseadas: %s", tools)

        return tools