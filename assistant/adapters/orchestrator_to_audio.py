class OrchestratorToAudioAdapter:

    def to_text(self, response):

        if isinstance(response, str):
            return response

        if isinstance(response, dict) and "text" in response:
            return response["text"]

        return str(response)
