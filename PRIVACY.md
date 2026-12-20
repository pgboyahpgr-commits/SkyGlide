# SkyGlide privacy

## Current preview on main

**Microphone.** The welcome animation is a demonstration. Audio starts only when you request a test or voice input. Windows uses its speech recognizer and the default input unless you choose another device in Settings. The selected microphone name and index stay on the PC. Android can use on-device recognition or, with your choice, a phone speech service which may send audio off the phone. A microphone check does not submit a ChatGPT task. Typed input is available without a mic. Continuous listening is enabled by default after tapping the mic. It can submit multiple recognized requests until stopped. Turn it off in Settings for one request at a time. Android Home stops when paused. Windows keeps listening during processing and pauses during read-aloud. Review accepts only a spoken Stop. Temporary desktop labels are visible to observers and screen sharing software.

**Audio diagnostics.** The six-second level tests read microphone input or default speaker playback in memory. They do not transcribe, save or upload those samples. Recognized requests can still go to your selected ChatGPT model.

**Updates.** Automatic checks send a public release request to GitHub at startup and every six hours while running. They do not include ChatGPT credentials, voice data or transcripts. Both apps offer an off switch. New Windows installs automatically stage a checksum-verified update unless you turn off downloads. Installation requires user action.

**ChatGPT.** Browser sign-in uses OpenAI authorization with a local callback and PKCE. Credentials are stored on the device with Windows DPAPI or Android Keystore protection. Select an eligible model to send requests with your plan. Text, including recognized speech, and short action instructions go to OpenAI. The client requests streaming replies with storage disabled. Provider data policies and workspace controls still apply. Sign out in the app to remove local access. Review the connection in ChatGPT settings if revocation fails.

**Windows.** The bar can inspect the focused app locally to validate actions. If you allow control sharing, up to 60 control names, each limited to 72 characters, may accompany a request. Names can reveal private information. Leave this off for sensitive windows. The command flow sends no screenshots or screen video. Quick navigation runs supported local shortcuts immediately. You can disable it. Model suggestions, typing and clicks require approval. The preview expires after 30 seconds. Check the app, target, and action before approving.

**Android.** Home can send text or a transcript to ChatGPT after a model is selected. The phone command flow does not attach screenshots or screen labels. Phone tools and signed-out shortcuts use built-in rules. With Quick navigation on, common app launches and settings shortcuts run immediately. Android may hand a search, destination or timer to another app. The separate Accessibility guide can inspect screen content and perform user-directed gestures when enabled. Disable it in Android Settings at any time. Microphone and Accessibility permissions are separate.

**Stopping.** Stopping a request dismisses the local preview and prevents a late reply from running. It cannot recall data already sent or reverse completed actions. Never put passwords, payment details or private codes into a request.

[Privacy information for the previous RC11 release](https://github.com/sivasaiboggu/SkyGlide/blob/v0.12.0-rc.11/PRIVACY.md) · [Report a concern without personal data](https://github.com/sivasaiboggu/SkyGlide/issues)
