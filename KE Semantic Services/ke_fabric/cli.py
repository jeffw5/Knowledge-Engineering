"""Command line entry point: python -m ke_fabric "<request>" [options]."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agents import DEFAULT_MAX_TOKENS, DEFAULT_MODEL, PROMPT_FILES, ClaudeAgentRunner, default_system_prompts, load_prompt
from .runtime import Fabric, FabricError
from .schema import HANDOFF_SCHEMA
from .workspace import load_artifacts

VERIFICATION_PROMPT = (
    "Construct a robust Python rate-limiter module using the Token Bucket algorithm. It must support "
    "high-concurrency environments, thread-safe token consumption, and configurable refill rates. "
    "Include complete units tests."
)


def _load_prompts(prompt_dir: Path | None, with_contract: bool) -> dict[str, str]:
    prompts = default_system_prompts(include_runtime_contract=with_contract)
    if prompt_dir:
        contract = load_prompt("runtime_contract.md") if with_contract else ""
        for agent, fname in PROMPT_FILES.items():
            f = prompt_dir / fname
            if f.exists():
                base = f.read_text(encoding="utf-8").strip()
                prompts[agent] = f"{base}\n\n{contract}" if contract else base
    return prompts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ke_fabric", description="KE Virtual Engineering Team (hub-and-spoke agentic fabric)")
    ap.add_argument("request", nargs="?", help="the request to hand to the Router Agent")
    ap.add_argument("--request-file", type=Path, help="read the request from a file")
    ap.add_argument("--verify", action="store_true", help="run the spec's first virtual training loop (7.2)")
    ap.add_argument("--context-dir", type=Path, help="load existing files (ontologies, code, specs) as starting artifacts")
    ap.add_argument("--working-directory", default="/workspace")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--router-model", help="cheaper/faster model for the Router only")
    ap.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    ap.add_argument("--max-steps", type=int, default=40)
    ap.add_argument("--max-retries", type=int, default=2, help="re-asks per agent after a rejected handoff")
    ap.add_argument("--execute-tests", action="store_true",
                    help="run the Builder's pytest files for real before the Tester rules (executes generated code)")
    ap.add_argument("--prompt-dir", type=Path, help="directory of reviewed prompt overrides (router.md, builder.md, ...)")
    ap.add_argument("--no-runtime-contract", action="store_true", help="use the spec prompts with nothing appended")
    ap.add_argument("--runs-dir", type=Path, default=Path("runs"))
    ap.add_argument("--registry", type=Path, default=Path("registry"),
                    help="agent registry kept by the web interface; its active prompts are used when present")
    ap.add_argument("--print-schema", action="store_true", help="print the handoff JSON schema and exit")
    args = ap.parse_args(argv)

    if args.print_schema:
        print(json.dumps(HANDOFF_SCHEMA, indent=2))
        return 0

    request = VERIFICATION_PROMPT if args.verify else (
        args.request_file.read_text(encoding="utf-8") if args.request_file else args.request)
    if not request:
        ap.error("give a request, --request-file or --verify")

    artifacts = load_artifacts(args.context_dir) if args.context_dir else []
    models = {"ROUTER_AGENT": args.router_model} if args.router_model else {}
    meta = {"launched_from": "cli", "purpose": "build"}
    registry_file = args.registry / "agents.json"
    if args.prompt_dir is None and registry_file.exists():
        from .registry import AgentRegistry

        reg = AgentRegistry(args.registry)
        prompts = reg.system_prompts(include_runtime_contract=not args.no_runtime_contract)
        models = {**reg.models(), **models}
        meta["prompt_versions"] = reg.active_versions()
        print(f"[FABRIC] using active prompt versions from {args.registry}: {meta['prompt_versions']}")
    else:
        prompts = _load_prompts(args.prompt_dir, not args.no_runtime_contract)
    runner = ClaudeAgentRunner(model=args.model, max_tokens=args.max_tokens, models=models)
    fabric = Fabric(
        runner,
        prompts,
        max_steps=args.max_steps,
        max_retries=args.max_retries,
        execute_tests=args.execute_tests,
        run_root=args.runs_dir,
    )
    try:
        result = fabric.run(request, artifacts, args.working_directory, meta=meta)
    except FabricError as exc:
        print(f"[FABRIC FAILED] {exc}", file=sys.stderr)
        return 2
    print(f"[FABRIC COMPLETE] verified and APPROVED in {result.steps} steps")
    if result.run_dir:
        print(f"  artifacts:  {result.run_dir / 'workspace'}")
        print(f"  transcript: {result.run_dir / 'transcript.jsonl'}")
        if result.prompt_patches:
            print(f"  prompt patches for review: {result.run_dir / 'prompt_patches'}")
    return 0
