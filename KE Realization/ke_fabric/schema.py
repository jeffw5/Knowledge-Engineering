"""AgenticFabricHandoffPayload schema (spec section 2.1) and validation helpers."""
from __future__ import annotations

import copy
import uuid
from typing import Any

AGENTS = ("ROUTER_AGENT", "BUILDER_AGENT", "TESTER_AGENT", "MAINTENANCE_AGENT")
STATES = ("ROUTED", "IN_BUILD", "IN_TEST", "NEEDS_REVISION", "MAINTENANCE_TUNING", "APPROVED")
INTENTS = ("SYSTEM_BUILD", "SYSTEM_TEST", "PROMPT_OPTIMIZATION", "BUG_FIX", "DECOMPOSITION_NODE")
LOG_LEVELS = ("INFO", "WARN", "ERROR", "CRITICAL")

HANDOFF_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "AgenticFabricHandoffPayload",
    "type": "object",
    "required": [
        "task_id",
        "parent_task_id",
        "source_agent",
        "target_agent",
        "lifecycle_state",
        "intent_category",
        "original_user_prompt",
        "context_payload",
        "acceptance_criteria",
        "feedback_logs",
    ],
    "properties": {
        "task_id": {"type": "string", "format": "uuid"},
        "parent_task_id": {"type": ["string", "null"]},
        "source_agent": {"type": "string", "enum": [*AGENTS, "USER"]},
        "target_agent": {"type": "string", "enum": list(AGENTS)},
        "lifecycle_state": {"type": "string", "enum": list(STATES)},
        "intent_category": {"type": "string", "enum": list(INTENTS)},
        "original_user_prompt": {"type": "string"},
        "context_payload": {
            "type": "object",
            "required": ["artifacts", "working_directory", "dependencies", "state_variables"],
            "properties": {
                "artifacts": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["file_path", "content", "language"],
                        "properties": {
                            "file_path": {"type": "string"},
                            "content": {"type": "string"},
                            "language": {"type": "string"},
                        },
                    },
                },
                "working_directory": {"type": "string"},
                "dependencies": {"type": "object"},
                "state_variables": {"type": "object"},
            },
        },
        "acceptance_criteria": {"type": "array", "items": {"type": "string"}},
        "feedback_logs": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["timestamp", "reporter_agent", "log_level", "message", "stack_trace"],
                "properties": {
                    "timestamp": {"type": "string", "format": "date-time"},
                    "reporter_agent": {"type": "string"},
                    "log_level": {"type": "string", "enum": list(LOG_LEVELS)},
                    "message": {"type": "string"},
                    "stack_trace": {"type": ["string", "null"]},
                },
            },
        },
    },
}


class PayloadValidationError(ValueError):
    """Raised when a payload does not conform to the handoff schema."""


def _validator():
    import jsonschema

    cls = jsonschema.validators.validator_for(HANDOFF_SCHEMA)
    cls.check_schema(HANDOFF_SCHEMA)
    return cls(HANDOFF_SCHEMA, format_checker=cls.FORMAT_CHECKER)


def validate_payload(payload: Any) -> None:
    """Validate against the handoff schema; raise PayloadValidationError listing every problem."""
    if not isinstance(payload, dict):
        raise PayloadValidationError(f"payload must be a JSON object, got {type(payload).__name__}")
    errors = sorted(_validator().iter_errors(payload), key=lambda e: list(e.absolute_path))
    if errors:
        lines = []
        for err in errors[:20]:
            where = "/".join(str(p) for p in err.absolute_path) or "<root>"
            lines.append(f"{where}: {err.message}")
        raise PayloadValidationError("; ".join(lines))


def new_payload(user_prompt: str, working_directory: str = "/workspace",
                artifacts: list[dict] | None = None) -> dict:
    """Initial payload from spec section 7.1, step 2."""
    return {
        "task_id": str(uuid.uuid4()),
        "parent_task_id": None,
        "source_agent": "USER",
        "target_agent": "ROUTER_AGENT",
        "lifecycle_state": "ROUTED",
        "intent_category": "SYSTEM_BUILD",
        "original_user_prompt": user_prompt,
        "context_payload": {
            "artifacts": copy.deepcopy(artifacts or []),
            "working_directory": working_directory,
            "dependencies": {},
            "state_variables": {},
        },
        "acceptance_criteria": [],
        "feedback_logs": [],
    }
