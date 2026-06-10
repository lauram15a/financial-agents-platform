class ToolExecutor:

    def __init__(self, registry):
        self.registry = registry

    def execute(self, tool_name: str, tool_input: dict):

        tool = self.registry.get(tool_name)

        try:
            result = tool(**tool_input)
        except TypeError:
            # fallback si tool no usa kwargs
            result = tool(tool_input)

        return {
            "tool": tool_name,
            "result": result
        }