from assistant.tools.tool_registry import ToolRegistry
from assistant.tools.tool_executor import ToolExecutor
from assistant.authorization.role_models import UserRole
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.execution_policy import ExecutionPolicyResolver


def dummy_tool(text: str):
    return f"processed {text}"


def test_tool_execution():

    registry = ToolRegistry()
    registry.register("web_search", dummy_tool)

    executor = ToolExecutor(registry)

    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)

    executor.execute(context)

    assert context.output_envelope is not None
