from __future__ import annotations

import argparse
from pathlib import Path

from assistant.config.settings import settings
from assistant.economy.economy_engine import EconomyEngine
from assistant.executor.executor import SkillExecutor
from assistant.executor.sandbox import SkillSandbox
from assistant.interface.cli import AssistantCLI
from assistant.marketplace.registry import SkillRegistry
from assistant.orchestrator.graph import CognitiveGraphOrchestrator
from assistant.security.permissions import PermissionManager
from assistant.security.sandbox_policy import SandboxPolicy
from assistant.simulation.simulator import SimulationEngine
from assistant.skills.loader import SkillLoader
from assistant.telemetry.logger import get_logger


def build_assistant() -> CognitiveGraphOrchestrator:
    logger = get_logger("assistant.bootstrap")
    registry = SkillRegistry()
    loader = SkillLoader(Path(__file__).resolve().parent / "skills")

    for descriptor, instance in loader.discover():
        registry.register(descriptor, instance)

    permissions = PermissionManager({"network:read", "email:send", "filesystem:read"})
    sandbox = SkillSandbox(permissions, SandboxPolicy())
    executor = SkillExecutor(registry, sandbox)

    orchestrator = CognitiveGraphOrchestrator(
        registry=registry,
        executor=executor,
        simulator=SimulationEngine(),
        economy=EconomyEngine(),
    )
    logger.info(
        "Assistant initialized with %s skills in %s mode",
        len(registry.list_descriptors()),
        settings.environment,
    )
    return orchestrator


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AVI08 Modular Assistant")
    parser.add_argument("--mode", choices=["cli", "api"], default="cli", help="Execution mode")
    parser.add_argument("--query", help="Run a single query and exit (non-interactive)")
    parser.add_argument("--host", default="0.0.0.0", help="API host")
    parser.add_argument("--port", type=int, default=8000, help="API port")
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    orchestrator = build_assistant()

    if args.query:
        result = orchestrator.run(args.query)
        print(result["outputs"][0]["output"])
        return

    if args.mode == "api":
        try:
            import uvicorn
        except ImportError as exc:
            raise RuntimeError("API mode requires uvicorn. Install requirements first.") from exc

        from assistant.interface.api import build_api

        app = build_api(orchestrator.run)
        uvicorn.run(app, host=args.host, port=args.port)
        return

    cli = AssistantCLI(orchestrator.run)
    cli.start()


if __name__ == "__main__":
    main()
