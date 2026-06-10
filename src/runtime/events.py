import logging
from dataclasses import dataclass
from typing import Any, Dict


logger = logging.getLogger(__name__)


# -----------------------------
# Base event
# -----------------------------
@dataclass
class Event:
    type: str
    payload: Dict[str, Any]


# -----------------------------
# Tool events
# -----------------------------
@dataclass
class ToolCallEvent(Event):
    tool_name: str
    tool_input: Dict[str, Any]


@dataclass
class ToolResultEvent(Event):
    tool_name: str
    result: Any


# -----------------------------
# Agent events
# -----------------------------
@dataclass
class AgentMessageEvent(Event):
    content: str


@dataclass
class FinalAnswerEvent(Event):
    content: str


# -----------------------------
# Factory functions (with logs)
# -----------------------------
def create_tool_call(tool_name: str, tool_input: dict):
    logger.info("[EVENT] TOOL_CALL -> %s | input_keys=%s",
                tool_name, list(tool_input.keys()))

    return ToolCallEvent(
        type="tool_call",
        tool_name=tool_name,
        tool_input=tool_input,
        payload={"tool_name": tool_name, "input": tool_input},
    )


def create_tool_result(tool_name: str, result: any):
    logger.info("[EVENT] TOOL_RESULT -> %s | type=%s",
                tool_name, type(result).__name__)

    return ToolResultEvent(
        type="tool_result",
        tool_name=tool_name,
        result=result,
        payload={"tool_name": tool_name, "result": result},
    )


def create_agent_message(content: str):
    logger.info("[EVENT] AGENT_MESSAGE | length=%s", len(content))

    return AgentMessageEvent(
        type="agent_message",
        content=content,
        payload={"content": content},
    )


def create_final_answer(content: str):
    logger.info("[EVENT] FINAL_ANSWER | length=%s", len(content))

    return FinalAnswerEvent(
        type="final",
        content=content,
        payload={"content": content},
    )