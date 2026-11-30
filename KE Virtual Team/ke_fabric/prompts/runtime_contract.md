RUNTIME CONTRACT (appended by the fabric runtime; does not override the role definition above):
- Your reply is parsed by a program. Reply with exactly one JSON object and nothing else.
- Keep `task_id`, `parent_task_id` and `original_user_prompt` exactly as received.
- Keep every artifact you were given unless your role is to replace it; artifact `file_path` values are relative paths inside `working_directory`.
- Shared conventions inside `context_payload.state_variables`:
  - `pending_nodes`: ordered list of not-yet-started sub-tasks, each {"node_id": str, "intent_category": str, "instruction": str, "depends_on": [node_id]}. Only ROUTER_AGENT adds or removes entries.
  - `current_node`: the sub-task object now being worked on, or null for a single-intent request.
  - `completed_nodes`: list of node_id values already APPROVED (maintained by the runtime).
  - `prompt_patches`: object keyed by agent name (e.g. "BUILDER_AGENT") holding a full replacement system prompt. Only MAINTENANCE_AGENT writes this key.
- Entries with `reporter_agent` "FABRIC_RUNTIME" in `feedback_logs` are facts recorded by the runtime (for example real test-execution output or rejected transitions). Treat them as authoritative evidence.
