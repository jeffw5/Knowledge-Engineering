"""Agent personas and the isolated execution function (spec section 7.1, step 1).

Each call is stateless: an agent sees only the system prompt and the payload JSON it is
handed, so the Tester never shares generation context with the Builder (spec 1.2).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from importlib import resources
from typing import Callable, Protocol

from .schema import AGENTS

PROMPT_FILES = {
    "ROUTER_AGENT": "router.md",
    "BUILDER_AGENT": "builder.md",
    "TESTER_AGENT": "tester.md",
    "MAINTENANCE_AGENT": "maintenance.md",
}

DEFAULT_MODEL = os.environ.get("KE_FABRIC_MODEL", "claude-sonnet-5-5")
DEFAULT_MAX_TOKENS = int(os.environ.get("KE_FABRIC_MAX_TOKENS", "32000"))


class AgentOutputError(ValueError):
    """The agent's reply could not be turned into a JSON object."""


def load_prompt(name: str) -> str:
    return resources.files("ke_fabric.prompts").joinpath(name).read_text(encoding="utf-8").strip()


def default_system_prompts(include_runtime_contract: bool = True) -> dict[str, str]:
    contract = load_prompt("runtime_contract.md") if include_runtime_contract else ""
    prompts = {}
    for agent, fname in PROMPT_FILES.items():
        base = load_prompt(fname)
        prompts[agent] = f"{base}\n\n{contract}" if contract else base
    return prompts


def extract_json(text: str) -> dict:
    """Parse the agent's reply. Tolerates stray markdown fences or prose around one JSON object."""
    stripped = text.strip()
    try:
        obj = json.loads(stripped)
    except json.JSONDecodeError:
        start, end = stripped.find("{"), stripped.rfind("}")
        if start == -1 or end <= start:
            raise AgentOutputError("reply contains no JSON object") from None
        try:
            obj = json.loads(stripped[start : end + 1])
        except json.JSONDecodeError as exc:
            raise AgentOutputError(f"reply is not valid JSON: {exc}") from None
    if not isinstance(obj, dict):
        raise AgentOutputError("reply JSON is not an object")
    return obj


class AgentRunner(Protocol):
    def __call__(self, agent: str, system_prompt: str, payload: dict) -> dict: ...


@dataclass
class ClaudeAgentRunner:
    """Runs one agent turn on the Anthropic Messages API.

    Streaming is used so large artifact payloads do not hit non-streaming request limits.
    `models` lets each persona run on a different model (e.g. a cheaper router).
    """

    model: str = DEFAULT_MODEL
    max_tokens: int = DEFAULT_MAX_TOKENS
    models: dict[str, str] = field(default_factory=dict)
    client: object | None = None
    on_usage: Callable[[str, object], None] | None = None

    def __post_init__(self) -> None:
        if self.client is None:
            import anthropic  # imported lazily so tests and dry runs need no SDK

            self.client = anthropic.Anthropic()

    def __call__(self, agent: str, system_prompt: str, payload: dict) -> dict:
        if agent not in AGENTS:
            raise ValueError(f"unknown agent {agent}")
        with self.client.messages.stream(
            model=self.models.get(agent, self.model),
            max_tokens=self.max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
        ) as stream:
            message = stream.get_final_message()
        if self.on_usage is not None:
            self.on_usage(agent, getattr(message, "usage", None))
        if message.stop_reason == "max_tokens":
            raise AgentOutputError(
                f"{agent} reply was truncated at max_tokens={self.max_tokens}; "
                "split the task or raise KE_FABRIC_MAX_TOKENS"
            )
        text = "".join(block.text for block in message.content if getattr(block, "type", "") == "text")
        return extract_json(text)
