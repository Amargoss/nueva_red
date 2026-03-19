"""Application settings and environment configuration."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import os


ROOT_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT_DIR / ".env"


def _load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env(ENV_PATH)


@dataclass
class LLMProviderConfig:
    name: str
    model: str
    api_key: str | None
    base_url: str | None = None


@dataclass
class AppSettings:
    app_name: str = "AVI08 Modular Assistant"
    environment: str = field(default_factory=lambda: os.getenv("APP_ENV", "development"))
    debug: bool = field(default_factory=lambda: os.getenv("DEBUG", "true").lower() == "true")
    max_simulations: int = field(default_factory=lambda: int(os.getenv("MAX_SIMULATIONS", "3")))

    mistral: LLMProviderConfig = field(
        default_factory=lambda: LLMProviderConfig(
            name="mistral",
            model=os.getenv("MISTRAL_MODEL", "mistral-large-latest"),
            api_key=os.getenv("MISTRAL_API_KEY"),
            base_url=os.getenv("MISTRAL_BASE_URL"),
        )
    )
    cerebras: LLMProviderConfig = field(
        default_factory=lambda: LLMProviderConfig(
            name="cerebras",
            model=os.getenv("CEREBRAS_MODEL", "llama-3.1-70b"),
            api_key=os.getenv("CEREBRAS_API_KEY"),
            base_url=os.getenv("CEREBRAS_BASE_URL"),
        )
    )
    groq: LLMProviderConfig = field(
        default_factory=lambda: LLMProviderConfig(
            name="groq",
            model=os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile"),
            api_key=os.getenv("GROQ_API_KEY"),
            base_url=os.getenv("GROQ_BASE_URL"),
        )
    )
    openrouter: LLMProviderConfig = field(
        default_factory=lambda: LLMProviderConfig(
            name="openrouter",
            model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        )
    )

    deepgram_api_key: str | None = field(default_factory=lambda: os.getenv("DEEPGRAM_API_KEY"))
    google_tts_api_key: str | None = field(default_factory=lambda: os.getenv("GOOGLE_TTS_API_KEY"))
    google_vision_api_key: str | None = field(default_factory=lambda: os.getenv("GOOGLE_VISION_API_KEY"))

    chroma_path: str = field(default_factory=lambda: os.getenv("CHROMA_PATH", str(ROOT_DIR / ".chroma")))
    neo4j_uri: str | None = field(default_factory=lambda: os.getenv("NEO4J_URI"))
    neo4j_user: str | None = field(default_factory=lambda: os.getenv("NEO4J_USER"))
    neo4j_password: str | None = field(default_factory=lambda: os.getenv("NEO4J_PASSWORD"))


settings = AppSettings()
