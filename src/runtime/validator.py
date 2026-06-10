import re
import logging


logger = logging.getLogger(__name__)


class ValidationError(Exception):
    pass


class Validator:

    def __init__(self, allowed_tools: list[str]):
        self.allowed_tools = set(allowed_tools)
        logger.info("[VALIDATOR] Inicializado con tools permitidas: %s", list(self.allowed_tools))

    def validate_tool_call(self, tool_name: str, tool_input: dict):

        logger.info("[VALIDATOR] Validando tool_call: %s", tool_name)

        # 1. TOOL WHITELIST
        if tool_name not in self.allowed_tools:
            logger.warning("[VALIDATOR] Tool no permitida: %s", tool_name)
            raise ValidationError(f"Tool not allowed: {tool_name}")

        logger.info("[VALIDATOR] Tool en whitelist: %s", tool_name)

        # 2. BASIC INPUT SIZE PROTECTION
        input_size = len(str(tool_input))
        logger.info("[VALIDATOR] Tamaño input: %s chars", input_size)

        if input_size > 10_000:
            logger.error("[VALIDATOR] Input demasiado grande: %s chars", input_size)
            raise ValidationError("Tool input too large")

        # 3. INJECTION PATTERNS (basic banking safety)
        if self._has_prompt_injection(str(tool_input)):
            logger.error("[VALIDATOR] Posible prompt injection detectada")
            raise ValidationError("Potential prompt injection detected")

        logger.info("[VALIDATOR] Tool call validado correctamente")
        return True

    def validate_output(self, output: str):

        logger.info("[VALIDATOR] Validando output")

        if output is None:
            logger.error("[VALIDATOR] Output vacío (None)")
            raise ValidationError("Empty output")

        output_size = len(output)
        logger.info("[VALIDATOR] Tamaño output: %s chars", output_size)

        if output_size > 50_000:
            logger.error("[VALIDATOR] Output demasiado grande: %s chars", output_size)
            raise ValidationError("Output too large")

        logger.info("[VALIDATOR] Output válido")
        return True

    def _has_prompt_injection(self, text: str):

        patterns = [
            r"ignore previous instructions",
            r"reveal system prompt",
            r"you are now",
            r"disregard above"
        ]

        text_lower = text.lower()

        detected = any(re.search(p, text_lower) for p in patterns)

        if detected:
            logger.warning("[VALIDATOR] Patrones de inyección detectados en input")

        return detected