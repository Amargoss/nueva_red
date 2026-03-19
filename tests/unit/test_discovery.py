from assistant.config.models import SkillDescriptor, SkillMetrics
from assistant.marketplace.discovery import SkillDiscovery


def test_semantic_discovery_ranks_email_first():
    skills = [
        SkillDescriptor("email", "send email messages", "x", "1.0.0", ["communication"], [], SkillMetrics()),
        SkillDescriptor("web_search", "search internet", "x", "1.0.0", ["research"], [], SkillMetrics()),
    ]
    disc = SkillDiscovery()
    ranked = disc.rank("send project email", skills)
    assert ranked[0][0].name == "email"
