from assistant.adapters.audio_to_orchestrator import AudioToOrchestratorAdapter
from assistant.adapters.orchestrator_to_audio import OrchestratorToAudioAdapter
from assistant.core.request_context import RequestContext


class FakeOrchestrator:

    def handle_request(self, request):
        return {"text": "hello from orchestrator"}


def test_audio_to_orchestrator():

    orch = FakeOrchestrator()

    adapter = AudioToOrchestratorAdapter(orch)

    ctx = RequestContext(
        session_id="s1",
        node_id="mic1",
    )

    response = adapter.handle_transcript("test speech", ctx)

    assert response["text"] == "hello from orchestrator"


def test_orchestrator_to_audio():

    adapter = OrchestratorToAudioAdapter()

    text = adapter.to_text({"text": "hello"})

    assert text == "hello"
