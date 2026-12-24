from __future__ import annotations

import argparse
import asyncio
import tempfile
import wave
from pathlib import Path

from tts.adapters.indic_tiny import IndicTinyTTSAdapter


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run a real Telugu TTS inference smoke test")
    parser.add_argument("--text", default="నమస్కారం! ఈ రోజు వాతావరణం చాలా బాగుంది.")
    parser.add_argument("--voice", choices=["female", "male"], default="female")
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    adapter = IndicTinyTTSAdapter()
    payload = await adapter.synthesize(
        arguments.text,
        None,
        {"voice": arguments.voice, "speed": arguments.speed},
    )
    output = arguments.output or Path(tempfile.gettempdir()) / "teluguvoice-x-tts-smoke.wav"
    output.write_bytes(payload)
    with wave.open(str(output), "rb") as handle:
        frames = handle.getnframes()
        sample_rate = handle.getframerate()
        print(
            f"model={adapter.model} voice={arguments.voice} sample_rate={sample_rate} "
            f"channels={handle.getnchannels()} frames={frames} duration={frames / sample_rate:.3f}s "
            f"bytes={len(payload)} output={output}"
        )


if __name__ == "__main__":
    asyncio.run(main())
