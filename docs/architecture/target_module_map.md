# AVI Target Module Map

## Canonical target architecture

The project must converge toward the following stable module map.

```text
assistant/
├── supervisor/
│   ├── supervisor_agent.py
│   ├── request_normalizer.py
│   ├── mission_classifier.py
│   ├── execution_policy.py
│   ├── planning_gate.py
│   ├── task_delegator.py
│   ├── tool_control.py
│   ├── reflection_gate.py
│   ├── memory_policy.py
│   └── response_assembly.py
│
├── orchestration/
│   ├── execution_context.py
│   ├── workflow_state.py
│   ├── task_models.py
│   └── event_bus.py
│
├── authorization/
│   ├── permission_models.py
│   ├── role_models.py
│   ├── operation_guard.py
│   ├── approval_request_builder.py
│   ├── approval_registry.py
│   └── rollback_manager.py
│
├── agents/
│   ├── contracts.py
│   ├── research_agent.py
│   ├── coding_agent.py
│   ├── analysis_agent.py
│   ├── writer_agent.py
│   ├── reflection_agent.py
│   └── skill_builder_agent.py
│
├── tools/
│   ├── registry.py
│   ├── executor.py
│   ├── contracts.py
│   ├── web_tool.py
│   ├── python_tool.py
│   ├── file_tool.py
│   ├── db_tool.py
│   └── api_tool.py
│
├── memory/
│   ├── conversation_memory.py
│   ├── episodic_memory.py
│   ├── vector_memory.py
│   ├── graph_memory.py
│   ├── strategic_memory.py
│   └── memory_manager.py
│
├── response/
│   ├── response_builder.py
│   ├── formatter.py
│   └── safety_filter.py
│
├── skill_builder/
│   ├── skill_spec_generator.py
│   ├── skill_template_generator.py
│   ├── skill_validator.py
│   ├── skill_installer.py
│   └── skill_registry.py
│
├── api/
│   ├── app.py
│   ├── schemas.py
│   ├── dependencies.py
│   └── routes/
│
├── providers/
│   ├── llm/
│   ├── stt/
│   ├── tts/
│   └── embeddings/
│
├── adapters/
│   ├── voice/
│   ├── cli/
│   ├── api/
│   └── text/
│
├── skills/
│   ├── builtin/
│   └── generated/
│
└── config/
