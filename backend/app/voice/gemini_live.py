import asyncio
import numpy as np

class GeminiLiveSession:
    def __init__(self, on_transcript):
        self.on_transcript = on_transcript

    async def connect(self):
        print("[GeminiLive] Ready")

    async def send_audio(self, audio_chunk: np.ndarray):
        pass

    async def receive_loop(self):
        while True:
            await asyncio.sleep(1)

    async def close(self):
        pass