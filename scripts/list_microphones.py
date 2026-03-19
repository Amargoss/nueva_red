from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from assistant.audio.microphone_stream import MicrophoneStream


def main() -> None:
    stream = MicrophoneStream()
    microphones = stream.list_microphones()

    if not microphones:
        print("No se detectaron micrófonos.")
        return

    print("Micrófonos detectados:")
    for mic in microphones:
        print(mic)


if __name__ == "__main__":
    main()
