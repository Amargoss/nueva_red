from __future__ import annotations


class ToolBuilderAgent:
    def generate_skill_stub(self, name: str, description: str) -> dict:
        return {
            "name": name,
            "description": description,
            "entrypoint": f"assistant.skills.{name}.skill:{name.title().replace('_', '')}Skill",
        }
