# Contributing to SkyGlide

Start with a small change you can demonstrate on Android, Windows or the static site. Describe the behavior you observed and what you expected. For speech issues, include the operating system, language, recognizer, and whether the input was built in, wired or Bluetooth. Please leave personal audio, account details, private screenshots and credentials out of public issues.

## Run the relevant checks

- **Commands and routing**. Run `node --test tests/*.test.js` with Node 22 or later. Include a test for ambiguous input or cancellation if you change an action.
- **Android**. Use JDK 21, Gradle 8.11.1 and Android SDK 35. Run `gradle -p android testDebugUnitTest assembleDebug`. Run instrumentation on a disposable emulator with `gradle -p android connectedDebugAndroidTest`. The release workflow also runs lint and checks initial permissions on Android 8 and 15.
- **Windows**. See [Build and verify](README.md#build-and-verify) for the native build. Run `python tests/glide_panel.py` with Python Playwright and Chromium installed. The browser test simulates the native bridge. Use [the device checklist](DEVICE-CHECKS.md) for a real mic and speaker.
- **Website and film**. Run `python tests/site_tour.py` with Playwright and Chromium. See [the film guide](tools/FILM.md) for narration, music, captions and rendering.

## Send a change

Keep unrelated edits separate. Explain how you tested the change and mention any device checks you could not run. Include before and after visuals for interface changes. Keep the microphone off by default and preserve confirmation before sensitive actions. Never switch from a local recognizer to a cloud service on failure.

SkyGlide uses the [MIT license](LICENSE). Keep third-party notices with the code and assets they cover. Model and production-tool licenses are separate. Exclude signing keys, build caches, downloaded weights and raw recordings from commits.
