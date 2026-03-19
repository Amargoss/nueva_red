from assistant.security.policy_engine import PolicyEngine


def test_policy_engine_default_user_allows_expected_skill():
    engine = PolicyEngine()
    policy = engine.get_policy("default", "user")
    assert engine.allows_skill(policy, "email")
    assert not engine.allows_permission(policy, "admin:write")
