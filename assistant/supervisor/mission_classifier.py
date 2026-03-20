from __future__ import annotations

import re

from assistant.orchestration.execution_context import (
    ExecutionContext,
    MissionClassificationResult,
    MissionType,
)


class MissionClassifier:
    """
    Simple rule-based mission classifier.
    Later versions may use ML/LLM classifiers.
    """

    def classify(self, context: ExecutionContext) -> None:
        text = context.request.normalized_text.lower()
        reasoning_trace: list[str] = []
        entities = self._extract_linux_entities(context.request.normalized_text)
        risk_level = 1

        if entities.get("tool_name") == "process_signal":
            mission = MissionType.SYSTEM_MODIFICATION
            risk_level = 3
            reasoning_trace.append("matched_linux_process_signal")
        elif entities.get("tool_name") is not None:
            mission = MissionType.TOOL_USE
            risk_level = 2 if entities["tool_name"] == "service_inspect" else 1
            reasoning_trace.append(f"matched_linux_tool:{entities['tool_name']}")
        elif any(word in text for word in ["buscar", "investigar", "research"]):
            mission = MissionType.RESEARCH
            reasoning_trace.append("matched_research_keywords")
        elif any(word in text for word in ["programa", "codigo", "code"]):
            mission = MissionType.CODING
            reasoning_trace.append("matched_coding_keywords")
        elif any(word in text for word in ["analiza", "análisis", "analyze"]):
            mission = MissionType.ANALYSIS
            reasoning_trace.append("matched_analysis_keywords")
        elif any(word in text for word in ["recuerda", "memoria"]):
            mission = MissionType.MEMORY_QUERY
            reasoning_trace.append("matched_memory_keywords")
        else:
            mission = MissionType.CHAT
            reasoning_trace.append("default_chat_fallback")

        classification = MissionClassificationResult(
            mission_type=mission,
            confidence=0.8,
            entities=entities,
            risk_level=risk_level,
            reasoning_trace=reasoning_trace,
        )

        context.classification = classification
        context.add_audit(
            "mission.classified",
            mission_type=mission.value,
            confidence=classification.confidence,
        )

    def _extract_linux_entities(self, raw_text: str) -> dict[str, object]:
        text = raw_text.lower()
        path_match = re.search(r"(/[^\s]+)", raw_text)
        classification_text = text
        host_match = re.search(r"host\s+([\w.-]+)|resolver\s+([\w.-]+)|dns\s+([\w.-]+)", text)
        pid_match = re.search(r"pid\s+(\d+)", text)
        signal_match = re.search(r"signal\s+(\d+)", text)
        service_match = re.search(r"servicio\s+([\w@.-]+)|service\s+([\w@.-]+)", text)

        entities: dict[str, object] = {"max_bytes": 4096, "limit": 10, "dry_run": True}
        if path_match:
            entities["path"] = path_match.group(1)
            classification_text = text.replace(path_match.group(1).lower(), " ")

        if any(word in classification_text for word in ["sistema", "hostname", "kernel", "loadavg"]):
            entities["tool_name"] = "linux_system_inspect"
        elif "log" in classification_text and "path" in entities:
            entities["tool_name"] = "linux_log_read"
        elif any(word in classification_text for word in ["archivo", "documento", "lee", "read"]) and "path" in entities:
            entities["tool_name"] = "document_read"
        elif any(word in classification_text for word in ["procesos", "processes", "ps ", "listar procesos"]):
            entities["tool_name"] = "process_list"
        elif any(word in classification_text for word in ["servicio", "service"]) and service_match:
            entities["tool_name"] = "service_inspect"
            entities["service_name"] = service_match.group(1) or service_match.group(2)
        elif any(word in classification_text for word in ["host", "resolver", "dns"]):
            entities["tool_name"] = "network_host_inspect"
            entities["host"] = next(group for group in host_match.groups() if group) if host_match else "localhost"
        elif any(word in classification_text for word in ["señal", "signal", "termina pid", "kill pid"]) and pid_match:
            entities["tool_name"] = "process_signal"
            entities["pid"] = int(pid_match.group(1))
            entities["signal"] = int(signal_match.group(1)) if signal_match else 15
        elif "path" in entities:
            entities["tool_name"] = "filesystem_read"

        return entities
