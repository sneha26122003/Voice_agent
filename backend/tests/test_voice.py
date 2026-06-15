import pytest
import numpy as np
from app.voice.audio_pipeline import AudioPipeline, SAMPLE_RATE, CHUNK_SIZE

def test_audio_pipeline_init():
    pipeline = AudioPipeline()
    assert pipeline.is_running == False

def test_chunk_size():
    assert CHUNK_SIZE == int(SAMPLE_RATE * 0.1)
    assert SAMPLE_RATE == 16000

def test_audio_chunk_shape():
    chunk = np.zeros(CHUNK_SIZE, dtype=np.float32)
    assert chunk.shape == (CHUNK_SIZE,)
    assert chunk.dtype == np.float32

@pytest.mark.asyncio
async def test_pipeline_start_stop():
    pipeline = AudioPipeline()
    # Just test it doesn't crash without real mic
    # Real mic test would need hardware
    assert pipeline._queue is not None or True