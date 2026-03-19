from assistant.core.request_context import RequestContext


class AudioToOrchestratorAdapter:

    def __init__(self, orchestrator):
        self.orchestrator = orchestrator

    def handle_transcript(self, transcript: str, context: RequestContext):

        request = {
            "text": transcript,
            "context": context,
        }

        return self.orchestrator.handle_request(request)
