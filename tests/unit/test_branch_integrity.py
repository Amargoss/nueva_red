from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess

from assistant.config.models import ExecutionPlan, PlanStep, SkillDescriptor, SkillMetrics
from assistant.economy.cost_model import CostModel
from assistant.economy.economy_engine import EconomyEngine
from assistant.executor.executor import SkillExecutor
from assistant.governance.authz import AccessContext
from assistant.marketplace.registry import SkillRegistry
from assistant.orchestrator.graph import CognitiveGraphOrchestrator
from assistant.simulation.simulator import SimulationEngine


class _FakeSandbox:
    def run(self, fn, permissions, execution_policy, skill_name, **kwargs):
        return fn(**kwargs)


class _DummySkill:
    def run(self, fail: bool = False, **kwargs):
        if fail:
            raise RuntimeError("forced failure")
        return {"ok": True}


def test_no_merge_conflict_markers_present():
    root = Path(__file__).resolve().parents[2]
    conflict_markers = ["<" * 7, "=" * 7, ">" * 7]
    allowed_suffixes = {".py", ".md", ".json", ".yml", ".yaml", ".sh", ".service", ".ini", ".js"}
    scoped_prefixes = (
        "assistant/",
        "tests/",
        "desktop/windows/",
        "docs/",
        "scripts/",
        "deploy/",
        ".github/workflows/",
    )
    scoped_exact = {"main.py", "policies.json", "pytest.ini"}

    listed = subprocess.run(
        ["git", "ls-files"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    checked = 0

    for rel in listed.stdout.splitlines():
        if rel in scoped_exact or rel.startswith(scoped_prefixes):
            path = root / rel
            if path.suffix and path.suffix.lower() not in allowed_suffixes:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            checked += 1
            assert all(marker not in text for marker in conflict_markers), f"Conflict marker found in {path}"

    assert checked > 0


def test_conversation_router_graph_confidence_chain(monkeypatch):
    registry = SkillRegistry()
    descriptor = SkillDescriptor(
        name="email",
        description="",
        entrypoint="x",
        version="1.0.0",
        metrics=SkillMetrics(),
    )
    registry.register(descriptor, _DummySkill())

    orchestrator = CognitiveGraphOrchestrator(
        registry=registry,
        executor=SkillExecutor(registry, _FakeSandbox()),
        simulator=SimulationEngine(),
        economy=EconomyEngine(),
    )

    monkeypatch.setattr(
        orchestrator.conversation_agent,
        "interpret",
        lambda q: {"intent": "email", "confidence": 0.42, "entities": {"raw": q}},
    )

    observed = {}

    def _route(intent: str, confidence: float = 0.0):
        observed["intent"] = intent
        observed["confidence"] = confidence
        return "email"

    monkeypatch.setattr(orchestrator.router, "route", _route)

    result = orchestrator.run(
        "send an email",
        access=AccessContext(user_id="u1", tenant_id="default", roles=["admin"]),
    )
    assert observed == {"intent": "email", "confidence": 0.42}
    assert result["outputs"][0]["skill"] == "email"


def test_executor_registry_cost_model_metrics_flow():
    registry = SkillRegistry()
    metrics = SkillMetrics(
        latency_ms=100,
        token_cost=0.001,
        compute_cost=0.001,
        success_rate=0.9,
    )
    descriptor = SkillDescriptor(
        name="email",
        description="",
        entrypoint="x",
        version="1.0.0",
        metrics=metrics,
    )
    registry.register(descriptor, _DummySkill())

    executor = SkillExecutor(registry, _FakeSandbox())
    access = AccessContext(user_id="u1", tenant_id="default", roles=["admin"])

    ok_step = PlanStep(action="send", skill_name="email", objective="ok", params={})
    executor.execute_step(ok_step, access=access, request_id="r1")

    fail_step = PlanStep(
        action="send",
        skill_name="email",
        objective="fail",
        params={"fail": True},
    )
    try:
        executor.execute_step(fail_step, access=access, request_id="r2")
    except RuntimeError:
        pass

    updated = registry.get_descriptor("email").metrics
    assert updated.usage_count == 2
    assert updated.latency_ms >= 0

    total_cost = CostModel().total_cost(registry.get_descriptor("email"))
    assert total_cost > 0


def test_skill_signatures_match_current_hashes():
    checks = {
        "assistant/skills/email/manifest.json": "assistant/skills/email/skill.py",
        "assistant/skills/pdf_reader/manifest.json": "assistant/skills/pdf_reader/skill.py",
        "assistant/skills/web_search/manifest.json": "assistant/skills/web_search/skill.py",
    }
    for manifest_path, skill_path in checks.items():
        manifest = json.loads(Path(manifest_path).read_text())
        actual = sha256(Path(skill_path).read_bytes()).hexdigest()
        assert manifest["signature"] == actual


def test_simulation_environment_registry_and_unknown_skills():
    registry = SkillRegistry()
    registry.register(
        SkillDescriptor(
            name="email",
            description="",
            entrypoint="x",
            version="1.0.0",
            metrics=SkillMetrics(),
        ),
        _DummySkill(),
    )
    simulator = SimulationEngine()
    simulator.environment.registry = registry

    known = ExecutionPlan(
        query="q",
        steps=[PlanStep(action="a", skill_name="email", objective="o")],
        rationale="r",
    )
    unknown = ExecutionPlan(
        query="q",
        steps=[PlanStep(action="a", skill_name="missing", objective="o")],
        rationale="r",
    )

    known_metrics = simulator.environment.evaluate_plan(known)
    unknown_metrics = simulator.environment.evaluate_plan(unknown)

    assert known_metrics["latency_ms"] >= 0
    assert unknown_metrics["latency_ms"] >= 0

    best = simulator.choose_best_plan([known, unknown])
    assert best is known or best is unknown