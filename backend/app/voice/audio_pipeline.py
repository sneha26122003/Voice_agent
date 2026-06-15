import sounddevice as sd
import numpy as np
import asyncio
from typing import AsyncGenerator

SAMPLE_RATE = 16000
CHUNK_DURATION = 0.1  # 100ms chunks
CHUNK_SIZE = int(SAMPLE_RATE * CHUNK_DURATION)

class AudioPipeline:
    def __init__(self):
        self.is_running = False
        self._queue: asyncio.Queue = asyncio.Queue()

    def _audio_callback(self, indata, frames, time, status):
        if status:
            print(f"Audio status: {status}")
        audio_chunk = indata[:, 0].copy()  # mono
        self._queue.put_nowait(audio_chunk)

    async def start(self):
        self.is_running = True
        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype=np.float32,
            blocksize=CHUNK_SIZE,
            callback=self._audio_callback,
        )
        self._stream.start()

    async def stop(self):
        self.is_running = False
        if hasattr(self, "_stream"):
            self._stream.stop()
            self._stream.close()

    async def get_chunks(self) -> AsyncGenerator[np.ndarray, None]:
        while self.is_running:
            try:
                chunk = await asyncio.wait_for(self._queue.get(), timeout=1.0)
                yield chunk
            except asyncio.TimeoutError:
                continue