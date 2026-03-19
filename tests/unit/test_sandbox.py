from assistant.executor.sandbox import SkillSandbox
from assistant.security.permissions import PermissionManager
from assistant.security.sandbox_policy import SandboxPolicy
from assistant.security.policy_engine import PolicyEngine


def test_sandbox_blocks_permission_not_in_policy():
    sandbox = SkillSandbox(PermissionManager({"network:read"}), SandboxPolicy(), PolicyEngine())
    policy = sandbox.policy_engine.get_policy("default", "user")

    def fn(**kwargs):
        return True

    try:
        sandbox.run(fn, ["admin:write"], execution_policy=policy, skill_name="web_search")
        assert False
    except PermissionError:
        assert True
