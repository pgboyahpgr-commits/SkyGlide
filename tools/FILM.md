# SkyGlide product tour

> Historical reference through RC11. See the [current setup and supported commands](../README.md) for the ChatGPT plan flow and smaller builds.

[Watch the film](https://raw.githubusercontent.com/sivasaiboggu/SkyGlide/main/website/SkyGlide.mp4) · [Widescreen MP4](../website/SkyGlide.mp4) · [Vertical MP4](../media/SkyGlide-vertical.mp4)

The 18 scenes move from phone shortcuts to Windows onboarding, local models and optional text questions. The phone images are actual Android 15 emulator captures from RC9. The Windows welcome and account screens are rendered from the RC9 panel with a simulated host. The enlarged callouts, pointer, Windows desktop and audio meters are illustrations. The film uses the SkyGlide glider, DM Sans, Fraunces, a locally synthesized Kokoro voice (af_heart) and an original piano and pad score. Both edits have open captions. The site includes a transcript and chapter buttons.

## Files

| Path under tools/film | Purpose |
| --- | --- |
| script.json | Scene names, headings and narration |
| voice.py | Synthesize two lines per scene and calculate caption times |
| timeline.json | Frame-accurate timing of the shipped narration |
| mix.py | Compose the stereo music bed, align the speech and normalize the mix |
| Tour.jsx | Remotion compositions with separate layouts for landscape and portrait |
| render.mjs | Render proof frames or finished H.264 videos with AAC sound |

## Render both formats

Use Node 22 or newer, Python 3.12, FFmpeg and a Chromium installation. Review [Remotion’s license](https://www.remotion.dev/license) before rendering. These tools are separate from the MIT-licensed app. The project does not bundle model weights. Download [kokoro-v1.0.onnx and voices-v1.0.bin](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) outside the repository.

From the repository root on Linux or macOS, run the following in a Python virtual environment. Set CHROME to your Chromium executable or let Remotion download its rendering browser.

```sh
cd tools/film
npm ci
python -m pip install -r requirements.txt
python voice.py /path/to/kokoro-v1.0.onnx /path/to/voices-v1.0.bin
python mix.py
PROOF=1 node render.mjs SkyGlide Vertical
node render.mjs SkyGlide Vertical
```

Review the frames in `out/`. Verify both exports play through the last caption and the audio stays in sync. The current edit has 3,496 frames at 24 fps. A change in voice, speed or text can move chapter times. Update the transcript and chapter positions in the site when editing the script.

Keep one copy of each finished video in Git. Use `website/SkyGlide.mp4` for the player and horizontal social posts, and `media/SkyGlide-vertical.mp4` for vertical posts. Keep the full-resolution WAVs, silent renders, model files and dependency directories out of commits. The earlier 26-second version is preserved in the RC7 tag.

To produce smaller copies for the site and GitHub, encode the two masters again. The open captions are part of the image. Keep the masters for social uploads.

```sh
ffmpeg -i out/SkyGlide.mp4 -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -c:a aac -b:a 104k -movflags +faststart ../../website/SkyGlide.mp4
ffmpeg -i out/Vertical.mp4 -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -c:a aac -b:a 104k -movflags +faststart ../../media/SkyGlide-vertical.mp4
```

The repository includes the RC9 captures under `tools/film/stills` and `tools/film/panels` to make the film reproducible even when the website gallery changes.
