"""Offline A/B check for one consented clip. Never opens a mic or executes the transcript."""
import argparse
import ctypes as c
import os
from pathlib import Path
import sys
import time
import unicodedata
import wave


def words(text):
    # Ignore case and punctuation while preserving combining marks (including Indic vowels).
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return "".join(ch if ch == "'" or unicodedata.category(ch)[0] in "LMN" else " " for ch in text).split()


def word_errors(reference, heard):
    previous = list(range(len(heard) + 1))
    for i, expected in enumerate(reference, 1):
        current = [i]
        for j, actual in enumerate(heard, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1,
                               previous[j - 1] + int(actual != expected)))
        previous = current
    return previous[-1]


def pcm16(path):
    with wave.open(str(path), "rb") as wav:
        if (wav.getcomptype(), wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != ("NONE", 16000, 1, 2):
            raise ValueError("Use an uncompressed 16 kHz, mono, 16-bit PCM WAV.")
        count = wav.getnframes()
        if not 1600 <= count <= 240000:
            raise ValueError("Use one utterance between 0.1 and 15 seconds.")
        pcm = wav.readframes(count)
        if len(pcm) != count * 2:
            raise ValueError("WAV ended before its declared frame count.")
        return pcm


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    parser.add_argument("reference_file", type=Path, help="UTF-8 text containing the words actually spoken")
    parser.add_argument("--install-dir", type=Path)
    parser.add_argument("--language", default="en", choices=("en", "hi", "te", "auto"))
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Run on Windows with the matching x64 SkyGlide installer.")
    try:
        pcm = pcm16(args.wav)
        if args.reference_file.stat().st_size > 8192:
            raise ValueError("Use one short reference transcript (under 8 KiB).")
        reference = words(args.reference_file.read_text(encoding="utf-8-sig"))
        if not reference:
            raise ValueError("Reference contains no words.")
        appdata = Path(os.environ["LOCALAPPDATA"])
        install = (args.install_dir or appdata / "Programs" / "SkyGlide").resolve()
        small = appdata / "SkyGlide" / "models" / "ggml-small-q5_1.bin"
        if not small.is_file():
            raise ValueError("Install the optional Small weights first. This tool does not download them.")
        # Resolve only the chosen install directory and the Windows system DLLs.
        dll = c.CDLL(str(install / "SkyVoice.dll"), winmode=0x900)
        dll.sky_close.argtypes = [c.c_void_p]
        dll.sky_close.restype = None
        dll.sky_decode.argtypes = [c.c_void_p, c.c_char_p, c.c_int, c.c_char_p,
                                   c.c_char_p, c.c_int, c.c_void_p, c.c_void_p]
        dll.sky_decode.restype = c.c_int
        print(f"One prerecorded clip: {len(pcm)/32000:.2f} s, {len(reference)} reference words.")
        for label, opener, path in (("Base", dll.sky_open, install / "ggml-base-q5_1.bin"),
                                    ("Small", dll.sky_open_small, small)):
            opener.argtypes = [c.c_wchar_p]
            opener.restype = c.c_void_p
            start = time.perf_counter()
            ctx = opener(str(path))
            loaded = time.perf_counter()
            if not ctx:
                raise ValueError(f"{label} could not load. Check the installer, model and checksum.")
            try:
                result = c.create_string_buffer(4096)
                status = dll.sky_decode(ctx, pcm, len(pcm)//2, args.language.encode("ascii"),
                                        result, len(result), None, None)
                end = time.perf_counter()
                if status not in (0, 1, 2):
                    raise ValueError(f"{label} decode failed; no accuracy score for that run.")
                errors = word_errors(reference, words(result.value.decode("utf-8")))
                state = ["no words", "uncertain", "recognized"][status]
                print(f"{label}: {errors}/{len(reference)} word errors (WER {errors/len(reference):.1%}); "
                      f"{state}; load {loaded-start:.2f} s, decode {end-loaded:.2f} s.")
            finally:
                dll.sky_close(ctx)
        print("Does not measure microphone capture, wake-word handling or end-to-end action latency.")
    except (OSError, ValueError, AttributeError, wave.Error) as exc:
        sys.exit(f"Speech comparison stopped: {exc}")


if __name__ == "__main__":
    main()
