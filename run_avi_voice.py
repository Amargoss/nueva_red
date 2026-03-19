from __future__ import annotations

import os

from assistant.audio.audio_io import AudioIO
from assistant.audio.microphone_stream import MicrophoneStream
from assistant.audio.providers import create_stt_provider, create_tts_provider
from assistant.core.dialogue_manager import DialogueManager
from assistant.core.pipeline_service import PipelineService
from assistant.core.turn_manager import TurnManager
from assistant.home.command_dispatcher import HomeCommandDispatcher
from assistant.home.device_registry import DeviceRegistry
from assistant.home.home_action_service import HomeActionService
from assistant.home.home_skill_bridge import HomeSkillBridge
from assistant.memory.conversation_memory import ConversationMemory
from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner
from assistant.reflection.mock_reflection_provider import MockReflectionEngine
from assistant.runtime.conversation_runtime import ConversationRuntime


EXIT_WORDS = {"salir", "exit", "quit", "terminar", "adios", "adiós", "chau"}
WAKE_WORDS = {"avi"}


def normalize_text(text: str) -> str:
    return text.strip().lower()


def should_exit(text: str) -> bool:
    normalized = normalize_text(text)
    return normalized in EXIT_WORDS


def should_process(text: str) -> bool:
    normalized = normalize_text(text)
    if not normalized:
        return False

    if should_exit(normalized):
        return True

    return any(wake_word in normalized for wake_word in WAKE_WORDS)


def build_runtime() -> ConversationRuntime:
    memory = ConversationMemory()
    dialogue_manager = DialogueManager(memory)
    turn_manager = TurnManager()

    registry = DeviceRegistry()
    dispatcher = HomeCommandDispatcher(registry)
    bridge = HomeSkillBridge(dispatcher)

    action_service = HomeActionService(
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        home_skill_bridge=bridge,
    )

    pipeline = PipelineService(
        stt_provider=create_stt_provider(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        action_service=action_service,
        reflection_engine=MockReflectionEngine(),
        tts_provider=create_tts_provider(),
    )

    microphone_stream = MicrophoneStream()

    return ConversationRuntime(
        microphone_stream=microphone_stream,
        pipeline=pipeline,
        dialogue_manager=dialogue_manager,
        turn_manager=turn_manager,
    )


def print_runtime_banner() -> None:
    stt_provider = os.getenv("AVI_STT_PROVIDER", "mock")
    tts_provider = os.getenv("AVI_TTS_PROVIDER", "mock")

    print("AVI listo. Habla por el micrófono.")
    print("Incluye 'AVI' en la frase para activarlo. Di 'salir' o 'terminar' para cerrar.")
    print(f"STT provider: {stt_provider}")
    print(f"TTS provider: {tts_provider}")


def main() -> None:
    runtime = build_runtime()
    print_runtime_banner()

    while True:
        try:
            result = runtime.run_once()
        except KeyboardInterrupt:
            print("\nAVI detenido por teclado.")
            break
        except Exception as exc:
            print(f"Error en runtime de voz: {exc}")
            continue

        if result is None:
            continue

        user_text = result["text"]

        if not should_process(user_text):
            continue

        avi_text = result["response_text"]

        print("Usuario:", user_text)
        print("AVI:", avi_text)

        audio_response = result.get("audio_response", b"")
        if audio_response:
            wav_path = AudioIO.play_wav_bytes(audio_response)
            print(f"Audio generado en: {wav_path}")

        if should_exit(user_text):
            print("AVI finalizando conversación.")
            break


if __name__ == "__main__":
    main()
