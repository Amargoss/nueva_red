from __future__ import annotations

import uuid

from assistant.agents.conversation_agent import ConversationAgent
from assistant.agents.planner_agent import PlannerAgent
from assistant.agents.reflection_agent import ReflectionAgent
from assistant.config.models import ExecutionPlan
from assistant.economy.economy_engine import EconomyEngine
from assistant.executor.executor import SkillExecutor
from assistant.governance.authz import AccessContext, AuthorizationService
from assistant.marketplace.discovery import SkillDiscovery
from assistant.marketplace.registry import SkillRegistry
from assistant.memory.episodic_memory import EpisodicMemory
from assistant.memory.strategic_memory import StrategicMemory
from assistant.orchestrator.router import SkillRouter
from assistant.orchestrator.state import OrchestratorState
from assistant.scalability.rate_limit import SlidingWindowRateLimiter
from assistant.simulation.simulator import SimulationEngine
from assistant.telemetry.logger import get_logger, log_event, span
from assistant.telemetry.metrics import metrics
from assistant.world_model.world_model import WorldModel


class CognitiveGraphOrchestrator:
    def __init__(
        self,
        registry: SkillRegistry,
        executor: SkillExecutor,
        simulator: SimulationEngine,
        economy: EconomyEngine,
    ) -> None:
        self.registry = registry
        self.executor = executor
        self.simulator = simulator
        self.economy = economy
        self.state = OrchestratorState()
        self.conversation_agent = ConversationAgent()
        self.router = SkillRouter()
        self.planner = PlannerAgent()
        self.reflection_agent = ReflectionAgent()
        self.discovery = SkillDiscovery()
        self.world_model = WorldModel()
        self.episodic = EpisodicMemory()
        self.strategic = StrategicMemory()
        self.logger = get_logger("assistant.orchestrator")
        self.authz = AuthorizationService()
        self.rate_limiter = SlidingWindowRateLimiter(per_minute=120)
        # plug runtime registry into simulation environment for data-driven scoring
        self.simulator.environment.registry = registry

    def run(self, user_query: str, access: AccessContext | None = None) -> dict:
        access = access or AccessContext(user_id="local-user", tenant_id="default", roles=["admin"])
        request_id = str(uuid.uuid4())
        if not self.rate_limiter.allow(f"{access.tenant_id}:{access.user_id}"):
            raise RuntimeError("Rate limit exceeded")
        if not self.authz.is_allowed(access, "assistant:query", {"tenant_id": access.tenant_id}):
            raise PermissionError("Not allowed to query assistant")

        with metrics.timer("orchestrator.run.ms"):
            with span(self.logger, "orchestrator.run", query=user_query, request_id=request_id):
                metrics.inc("orchestrator.requests_total")
                perception = self.conversation_agent.interpret(user_query)
                routed = self.router.route(perception["intent"], perception.get("confidence", 0.0))
                strategic_hint = self.strategic.best_for(user_query)

                with span(self.logger, "skill.discovery", routed=routed):
                    candidates = self.discovery.search(routed, self.registry.list_descriptors())
                    if not candidates:
                        candidates = self.registry.list_descriptors()

                best_skill = self.economy.choose_best(candidates)
                chosen_skill = best_skill.name if best_skill else routed
                if not self.authz.is_allowed(access, f"skill:execute:{chosen_skill}", {"tenant_id": access.tenant_id}):
                    raise PermissionError(f"Not allowed to execute skill: {chosen_skill}")
                log_event(self.logger, "skill.selected", chosen_skill=chosen_skill, candidate_count=len(candidates))

                plan_primary = self.planner.make_plan(user_query, chosen_skill)
                alternatives: list[ExecutionPlan] = [plan_primary]

                with span(self.logger, "plan.simulation", alternatives=len(alternatives)):
                    best_plan = self.simulator.choose_best_plan(alternatives)

                with span(self.logger, "plan.execution", step_count=len(best_plan.steps)):
                    outputs = [self.executor.execute_step(step, access=access, request_id=request_id) for step in best_plan.steps]

                world_update = self.world_model.apply_action(best_plan.steps[0].skill_name)
                reflection = self.reflection_agent.run(user_query, {"outputs": outputs})
                plan_record = {
                    "query": user_query,
                    "skill": best_plan.steps[0].skill_name,
                    "plan_steps": [s.action for s in best_plan.steps],
                    "estimated_cost": best_plan.estimated_cost,
                    "success_probability": best_plan.success_probability,
                }
                self.strategic.save_strategy(plan_record)

                try:
                    plan_history = self.strategic.history(limit=10)
                except Exception:
                    plan_history = []

                result = {
                    "request_id": request_id,
                    "tenant_id": access.tenant_id,
                    "query": user_query,
                    "plan": best_plan,
                    "outputs": outputs,
                    "world": world_update,
                    "reflection": reflection,
                    "strategic_hint": strategic_hint,
                    "plan_history": plan_history,
                    "telemetry": metrics.snapshot(),
                }
                self.state.last_result = result
                self.state.history.append(result)
                self.episodic.add_episode(result)
                metrics.set_gauge("orchestrator.history_size", float(len(self.state.history)))
                metrics.inc("orchestrator.success_total")
                return result
