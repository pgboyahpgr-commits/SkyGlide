"""Exercise the installer speech library on a recorded sample and silence."""
import ctypes as c
from pathlib import Path
import sys
import time
import wave

folder, sample, fixtures = map(Path, sys.argv[1:])
engine = c.CDLL(str(folder.resolve() / 'SkyVoice.dll'))
engine.sky_open.argtypes = [c.c_wchar_p]
engine.sky_open.restype = c.c_void_p
engine.sky_close.argtypes = [c.c_void_p]
engine.sky_close.restype = None
engine.sky_decode.argtypes = [c.c_void_p, c.c_char_p, c.c_int, c.c_char_p,
                              c.c_char_p, c.c_int, c.c_void_p, c.c_void_p]
ctx = engine.sky_open(str(folder / 'ggml-base-q5_1.bin'))
assert ctx
try:
    with wave.open(str(sample)) as audio:
        assert (audio.getnchannels(), audio.getframerate(), audio.getsampwidth()) == (1, 16000, 2)
        pcm = audio.readframes(audio.getnframes())
    result = c.create_string_buffer(4096)
    start = time.monotonic()
    status = engine.sky_decode(ctx, pcm, len(pcm)//2, b'en', result, len(result), None, None)
    print('Voice check', status, result.value, 'decode seconds', round(time.monotonic() - start, 3))
    assert status in (1, 2) and b'country' in result.value.lower()
    # A short clip takes the same reduced context path as desktop commands.
    start = time.monotonic()
    short = pcm[:16000*2*5]
    status = engine.sky_decode(ctx, short, len(short)//2, b'en', result, len(result), None, None)
    print('Voice check short', status, result.value, 'decode seconds', round(time.monotonic() - start, 3))
    assert status in (1, 2) and b'american' in result.value.lower()
    assert engine.sky_decode(ctx, bytes(32000), 16000, b'en', result, len(result), None, None) == 0
    assert not result.value
    passed = 0
    clips = list(fixtures.glob('*.wav'))
    for path in clips:
        with wave.open(str(path)) as audio:
            assert (audio.getnchannels(), audio.getframerate(), audio.getsampwidth()) == (1, 16000, 2)
            pcm = bytes(6400) + audio.readframes(audio.getnframes()) + bytes(13440)
        start = time.monotonic()
        status = engine.sky_decode(ctx, pcm, len(pcm)//2, b'en', result, len(result), None, None)
        matched = status == 2 and result.value.decode().lower().strip().rstrip('.!?') == path.stem
        # Wake and cancellation fixtures must not mask a navigation regression.
        passed += matched and path.stem in ('open pictures', 'scroll down', 'show grid')
        print('Voice check synthetic', path.stem, status, result.value, round(time.monotonic()-start, 3))
    if clips:
        assert passed >= 1, 'No synthetic navigation commands matched confidently'
finally:
    engine.sky_close(ctx)
