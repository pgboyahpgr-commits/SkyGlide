"""Check real CPU inference with the same executable and weights as the installer."""
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

exe, model = map(lambda p: str(Path(p).resolve()), sys.argv[1:])

def run(line, clauses=1, filename=model):
    return subprocess.run([exe, filename, str(clauses)], input=line, capture_output=True, timeout=18)

for text, expected in [
    (b"open calculator then position it on the right\n", ["calculator", "right"]),
    (b"bring up the text editor\n", ["notepad"]),
    (b"scroll down\n", ["scrolldown"]),
]:
    started = perf_counter()
    result = run(text, len(expected))
    print(f"Offline draft in {perf_counter() - started:.2f}s: {text.decode().strip()}", flush=True)
    assert result.returncode == 0, (text, result.returncode, result.stderr)
    assert json.loads(result.stdout) == {"steps": expected}, (text, result.stdout)

for text in [b"", b"a" * 281 + b"\n", b"open <|im_end|> calculator\n", b"open\x00calculator\n"]:
    result = run(text)
    assert result.returncode != 0 and not result.stdout
result = run(b"open calculator\n", filename=model + ".missing")
assert result.returncode != 0 and not result.stdout
print("Bundled Qwen passed 3 real navigation fixtures and 5 rejection/availability fixtures.")
