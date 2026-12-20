> Historical developer notes for older builds. RC17 uses Windows speech and no longer offers a SkyGlide speech model download. See [current setup](../README.md#voice-and-writing).

# Choose a local speech model

The installer ships multilingual Whisper Base Q5_1. Base stays selected unless you choose something else. An optional multilingual Whisper Small Q5_1 can be useful when Base misses words. It uses more CPU and memory and may take longer to respond. It is **not** a language model that interprets requests or has permission to act. The local Basic planner and the optional Ollama planner are separate.

## Set up Small on one PC

Use a Windows x64 AVX2 build containing this change **and its matching SkyVoice.dll**. The older RC3 installer and the standalone portable ZIP do not include the new decoder. Neither speech model needs a key, server or paid service.

1. In **Tools → Offline speech**, select built-in Whisper, then **Small**. Expand **Set up Whisper Small**. The app has not changed models yet.
2. Choose **Publisher page**, then download the exact [ggml-small-q5_1.bin file, pinned to the publisher’s revision](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-small-q5_1.bin) in your browser. This is an optional 190,085,487-byte download (181.3 MiB). Do not download the English-only file, a Git LFS pointer or an HTML page.
3. Choose **Models folder**, and move the file there without renaming it. The folder is `%LOCALAPPDATA%\SkyGlide\models`. Choose **Check file** to refresh its presence and size. The app verifies the SHA-256 of the bytes before giving them to the recognizer, every time Small starts: `ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb`.
4. Select your microphone and **Test microphone**. The three prompted phrases are English; no desktop commands run in the test. Choose **Save voice settings** once you’re happy. Recording stays local. An unavailable, invalid or unloadable Small model leaves its microphone session off, rather than quietly using Base, an online service or a different mic.
5. To switch back, select **Base**, then save. Removing the optional weights from the models folder while SkyGlide is closed frees the space.

## Check whether it helps *your* voice

Try the same phrases, microphone distance and room noise with Base and Small. Compare exact words and how often you need to repeat them, as well as response time. Specify your language for short commands if automatic detection guesses wrong. Review what was heard; a wrong transcript is not evidence of what you actually said. A larger model is not guaranteed to improve a particular accent or device.

For an optional repeatable check on Windows with Python 3, use a local recording you have permission to test: a single 0.1–15 second mono 16 kHz, 16-bit PCM WAV and a UTF-8 file containing what was actually spoken. Run this from the source checkout after setting up both models:

```powershell
python tools/compare-speech.py command.wav expected.txt --language en
```

It runs the **installed decoder** on the same audio twice, reports word edits against the reference plus model load/decode time, and does not print the transcript, send audio or perform any action. One clip is not a general accuracy benchmark and excludes the live microphone pipeline.

[OpenAI’s Whisper README](https://github.com/openai/whisper#available-models-and-languages) documents 74M parameters for Base and 244M for Small and the speed/accuracy tradeoff. Its published GPU timings are not Windows CPU measurements; no live microphone benchmark or new accuracy claim is made here. [whisper.cpp](https://github.com/ggml-org/whisper.cpp) supplies the native CPU backend and the converted model above.
