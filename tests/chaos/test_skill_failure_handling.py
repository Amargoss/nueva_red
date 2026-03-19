from assistant.main import build_assistant
from assistant.governance.authz import AccessContext


def test_orchestrator_denies_forbidden_skill_scope():
    orch = build_assistant()
    limited = AccessContext(user_id="u1", tenant_id="default", roles=["viewer"])
    try:
        orch.run("send an email update", access=limited)
        assert False
    except PermissionError:
        assert True
