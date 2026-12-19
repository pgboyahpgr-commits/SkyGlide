# SkyGlide launch film

The 26-second illustrated walkthrough uses original animation, open captions, synthetic English narration and a synthesized piano and pad score. It uses the website fonts, glider and sky. The separate Windows recording on the website uses scripted input.

## Rebuild

In a clean working directory next to the repository checkout, copy `SkyGlide.jsx`, `speak.mjs` and `score.mjs` from here. Use Node 22+, FFmpeg and the following commands. Adjust the public directory to match the checkout. The first run fetches Kokoro model weights from Hugging Face and Remotion's rendering browser. Speech synthesis runs locally with Kokoro's af_heart voice. Review Remotion's license for your use.

```sh
npm install --save-exact react@19.2.3 react-dom@19.2.3 remotion@4.0.550 @remotion/cli@4.0.550 kokoro-js@1.2.1
node speak.mjs
node score.mjs
npx remotion render SkyGlide.jsx SkyGlide master.mp4 --public-dir=../SkyGlide/website --crf=17
ffmpeg -i master.mp4 -i mix.m4a -c copy -movflags +faststart SkyGlide.mp4
ffmpeg -ss 3.83 -i master.mp4 -frames:v 1 -q:v 2 flight-poster.jpg
```

Verify each narration cue fits its caption before replacing the two files under `website/`. The video is 1280 × 720 at 24 fps with AAC stereo audio. The film and models do not ship inside the mobile or Windows app.
