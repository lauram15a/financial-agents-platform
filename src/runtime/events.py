from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class Event:
    type: str
    payload: Dict[str, Any]


@dataclass
class ToolCallEvent(Event):
    tool_name: str
    tool_input: Dict[str, Any]


@dataclass
class ToolResultEvent(Event):
    tool_name: str
    result: Any


@dataclass
class AgentMessageEvent(Event):
    content: str


@dataclass
class FinalAnswerEvent(Event):
    content: str


def create_tool_call(tool_name: str, tool_input: dict):
    return ToolCallEvent(
        type="tool_call",
        tool_name=tool_name,
        tool_input=tool_input,
        payload={"tool_name": tool_name, "input": tool_input}
    )


def create_tool_result(tool_name: str, result: any):
    return ToolResultEvent(
        type="tool_result",
        tool_name=tool_name,
        result=result,
        payload={"tool_name": tool_name, "result": result}
    )


def create_final_answer(content: str):
    return FinalAnswerEvent(
        type="final",
        content=content,
        payload={"content": content}
    )