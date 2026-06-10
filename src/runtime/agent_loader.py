import re

class AgentSpec:

    def __init__(self, name, tools, prompt):
        self.name = name
        self.tools = tools
        self.prompt = prompt


class AgentLoader:

    def load(self, path: str):

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        header, body = self._split_frontmatter(content)

        name = self._extract_field(header, "name")
        tools = self._extract_tools(header)

        return AgentSpec(
            name=name,
            tools=tools,
            prompt=body.strip()
        )

    def _split_frontmatter(self, text):
        parts = text.split("---")
        return parts[1], parts[2]

    def _extract_field(self, header, field):
        match = re.search(rf"{field}:\s*(.*)", header)
        return match.group(1).strip() if match else None

    def _extract_tools(self, header):
        match = re.search(r"tools:\s*(.*)", header)
        if not match:
            return []
        return [t.strip() for t in match.group(1).split(",")]