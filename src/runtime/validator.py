import re

class ValidationError(Exception):
    pass


class Validator:

    def __init__(self, allowed_tools: list[str]):
        self.allowed_tools = set(allowed_tools)

    def validate_tool_call(self, tool_name: str, tool_input: dict):

        # 1. TOOL WHITELIST
        if tool_name not in self.allowed_tools:
            raise ValidationError(f"Tool not allowed: {tool_name}")

        # 2. BASIC INPUT SIZE PROTECTION
        if len(str(tool_input)) > 10_000:
            raise ValidationError("Tool input too large")

        # 3. INJECTION PATTERNS (basic banking safety)
        if self._has_prompt_injection(str(tool_input)):
            raise ValidationError("Potential prompt injection detected")

        return True

    def validate_output(self, output: str):

        if output is None:
            raise ValidationError("Empty output")

        if len(output) > 50_000:
            raise ValidationError("Output too large")

        return True

    def _has_prompt_injection(self, text: str):

        patterns = [
            r"ignore previous instructions",
            r"reveal system prompt",
            r"you are now",
            r"disregard above"
        ]

        text_lower = text.lower()

        return any(re.search(p, text_lower) for p in patterns)