import numpy as np

class WakeWordDetector:
    """
    Simple energy-based wake word detector.
    Porcupine access_key nahi hai toh ye use karo.
    Jab bhi mic input loud hoga tab trigger karega.
    """

    def __init__(self, keyword="porcupine", sensitivity=0.6):
        self.frame_length = 512
        self._buffer = np.array([], dtype=np.float32)
        self._trigger_count = 0
        self._cooldown = 0
        print("[WakeWord] Using energy-based detector (no API key needed)")

    def process(self, audio_chunk: np.ndarray) -> bool:
        self._buffer = np.concatenate([self._buffer, audio_chunk])
        triggered = False

        if self._cooldown > 0:
            self._cooldown -= 1
            return False

        while len(self._buffer) >= self.frame_length:
            frame = self._buffer[:self.frame_length]
            self._buffer = self._buffer[self.frame_length:]
            energy = np.sqrt(np.mean(frame ** 2))

            if energy > 0.15:
                self._trigger_count += 1
                if self._trigger_count >= 3:
                    triggered = True
                    self._trigger_count = 0
                    self._cooldown = 30
            else:
                self._trigger_count = max(0, self._trigger_count - 1)

        return triggered

    def cleanup(self):
        print("[WakeWord] Cleanup done")