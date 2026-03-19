from assistant.main import build_assistant


def test_orchestrator_returns_request_and_plan_history():
    orch = build_assistant()
    result = orch.run("send an email update")
    assert result["request_id"]
    assert isinstance(result["plan_history"], list)
    assert result["outputs"]
