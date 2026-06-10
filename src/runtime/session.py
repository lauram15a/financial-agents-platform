class Session:

    def __init__(self, llm, tool_registry, tool_executor):

        self.llm = llm
        self.tool_registry = tool_registry
        self.tool_executor = tool_executor

    def run(self, agent_spec, user_input):

        tools = [
            self.tool_registry.get(t)
            for t in agent_spec.tools
        ]

        messages = [
            {"role": "system", "content": agent_spec.prompt},
            {"role": "user", "content": user_input}
        ]

        while True:

            response = self.llm.chat(
                messages=messages,
                tools=tools
            )

            # FINAL ANSWER
            if response["type"] == "final":
                return response["content"]

            # TOOL CALL
            tool_call = response["tool_call"]

            result = self.tool_executor.execute(
                tool_call["name"],
                tool_call["input"]
            )

            messages.append({
                "role": "tool",
                "name": tool_call["name"],
                "content": str(result)
            })