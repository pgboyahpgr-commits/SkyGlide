<img src="windows/skyglide.svg" width="68" alt="SkyGlide">

# SkyGlide

SkyGlide is an open-source voice and keyboard assistant for Windows and Android. Try **“Open Notepad then snap right then type Hello”** on Windows, or **“Timer for five minutes”** on Android. Built-in shortcuts run locally. Connect an eligible ChatGPT plan for questions and help turning a request into supported actions.

[Website](https://skyglide.pages.dev/) · [Build checks](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml) · [Privacy](PRIVACY.md) · [Report a problem](https://github.com/sivasaiboggu/SkyGlide/issues)

## Download SkyGlide

**[RC23 preview](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.23)** · [Windows and Android checks](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50720667220)

| Platform | Preview | Requirements |
| --- | --- | --- |
| Windows | [Download the unsigned installer](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.23/SkyGlide-Setup-x64-unsigned.exe) | Windows 10 or 11 x64 with WebView2 |
| Android | [Download the development APK](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.23/SkyGlide-rc.apk) | Android 8 or newer |

[SHA-256 checksums](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.23/SHA256SUMS.txt) · [Release notes](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.23)

These are test builds. Check the file hash before installing. A temporary Android signing key can prevent an in-place upgrade. Use a separate test device or profile to avoid losing existing app data.

## Windows

**New in RC23** — The microphone filters low-frequency noise and adjusts for quieter inputs. SkyGlide can match small spelling differences and spoken app names against your installed Windows apps. Your Start menu list stays on your PC.


![SkyGlide command bar](website/windows/bar.png)

1. Run the installer and open SkyGlide. The seven setup screens also appear after an interactive reinstall. Use **Settings → Replay setup** to start again.
2. Sign in through your browser and choose an available ChatGPT model, or choose **Continue with local commands**. Your plan and workspace determine which models are available.
3. In **Check your microphone**, leave the input on Automatic or pick your headset. Select **Allow & test mic** and say “Open Calculator”. Setup displays what it heard without executing it. If Windows blocks recording, use **Access** to allow microphone access for desktop apps. You can skip voice and type instead.
4. In **Screen sharing**, decide whether to share control names or allow previews. Leave both off for private windows. “Share window, explain this chart” shows you the image first. Only **Share once** sends it. The image response is read-only.
5. Open the bar with **Ctrl + Shift + Space**. Tap the microphone once to keep listening across commands. Say “Stop” or tap the square to end the session.

### Try a task

| Say or type | What happens |
| --- | --- |
| Open What’s App | Matches WhatsApp Desktop when installed. If it is missing, the bar offers WhatsApp Web. |
| Open You Tube | Opens YouTube in your default browser. Other supported sites include Gmail, Google Maps, GitHub and ChatGPT. |
| Open Studio | If several apps match, choose a suggestion or say “Second one”. |
| Click first Search | Selects the first matching Search control in reading order. |
| Open Calculator then snap left then open Notepad then snap right | SkyGlide verifies each window before arranging it. |
| Switch to Calculator | Activates a uniquely matching open window. |
| Circle Search | Shows a guide over the named control and leaves the mouse alone. |
| Click Search | Prefers Windows UI Automation. A few navigation buttons support a checked pointer fallback. |
| Type London | Can fill a recognized empty City or Search field or a blank supported Notepad document. Other fields can require review. |
| Create a folder called Sketches in Documents | Creates one new folder in Documents or Downloads. Existing items stay intact. |
| Write Hello on my screen | Displays click-through text for 30 seconds. Try “Change the background color to blue”, “Text color yellow” or “Clear labels”. |
| Open Chrome then new tab then zoom in | Checks that the browser is active before using shortcuts. |

**Take over at any time.** Click Stop, press Esc twice, or press Ctrl + Shift + Space during the task. Manual mouse and keyboard activity cancels queued Windows actions. Completed actions cannot be undone by Stop. The gear beside the microphone opens **Action speed & instructions**. Deliberate pauses before actions, Balanced spaces out successive steps and Fast skips the added delay. Custom instructions accompany ChatGPT planning requests. Keep personal information and secrets out of them.

**Review matters.** Routine navigation runs immediately. Sending messages, payments, deletion, permissions, ambiguous controls and some typing require review or are blocked. A changed target cancels the step. Never enter passwords, card details or verification codes in the bar. Always check the destination before approving.

### Voice and troubleshooting

The installer includes Whisper Base for local recognition on AVX2 PCs. The default follows the Windows input device. A selected headset stays pinned. The separate Windows speech profiles and **Commands only** remain available for compatibility. The portable build can require a Windows speech language.

- **The bar shows a transcript** — Select **Use this** to submit it or **Edit** to switch to typing. Two matching uncertain final utterances within ten seconds can confirm a supported low-risk shortcut. Sensitive actions and text entry still use their own checks.
- **No signal** — Check hardware mute and Windows input volume. In Settings choose **Test input level** and speak. **Test system audio** only measures speaker playback.
- **Signal but wrong words** — Try **On device · English**, Hindi or Telugu if available. Check the language and reconnect a missing headset. Switch off **Commands only** for dictation.
- **Recognition works but no task runs** — Try “Open Calculator”. Try “Open You Tube” or a shorter app name. If several apps match, choose by number. For routine clicks, a small typo can still match a unique navigation control. For a question, check ChatGPT sign-in, model and usage. A new foreground window can invalidate a pending action.
- **Shortcuts** — Ctrl + Shift + D toggles the mic, Ctrl + Shift + comma opens Settings, and Ctrl + Shift + period stops a task.

### Optional Realtime voice for Windows

The regular microphone works without an API key. **Realtime is a separate, billable OpenAI API preview**. It streams live audio, including pauses and background sounds, to OpenAI until stopped. It requires a temporary client secret. A ChatGPT subscription alone does not pay for this mode. The current tests simulate the connection.

<details>
<summary>Connect a single Realtime session</summary>

Use a trusted environment with your own OpenAI API billing and `OPENAI_API_KEY` already configured. Create a [short-lived client secret](https://developers.openai.com/api/reference/resources/realtime/subresources/client_secrets/methods/create) in PowerShell. Never paste a permanent API key into SkyGlide.

~~~powershell
$session = Invoke-RestMethod -Method Post `
  -Uri 'https://api.openai.com/v1/realtime/client_secrets' `
  -Headers @{ Authorization = "Bearer $env:OPENAI_API_KEY" } `
  -ContentType 'application/json' `
  -Body '{"session":{"type":"realtime","model":"gpt-realtime-2.1"}}'
$session.value
~~~

Paste only the temporary `ek_` value in **Settings → Realtime voice**, then close Settings and tap the mic. Clear the clipboard. The app sends 40 ms mono PCM chunks at 24 kHz. New speech interrupts pending work. A complete model command must match the transcript before it reaches local checks. No action runs on partial speech. Read-aloud is disabled in this mode. Stop closes the session. Use a fresh secret to reconnect.

</details>

## Android

<img src="website/android/home.png" width="236" alt="Glide on Home"> <img src="website/android/bar.png" width="236" alt="Floating command bar"> <img src="website/android/options.png" width="236" alt="Glide bar options">

1. Tap the microphone on Home and allow recording when Android asks. You can grant access in **Settings → Microphone** or type instead. Choose **Settings → Voice setup and speech test** to check recognition.
2. Tap **Choose a model** or **Settings → ChatGPT** to connect an eligible plan. If ChatGPT reports a usage limit, try again later. Built-in shortcuts keep working.
3. With **Quick navigation** on, try “Timer for five minutes”, “Open Chrome” or “Open Wi-Fi settings”. Camera, unfamiliar apps and private destinations still need review.
4. To work over other apps, choose **Set up Glide** and review the Accessibility permission. Home works without it. Tap the floating logo over another app to type or speak. Open the sliders to change models, enable ChatGPT for unmatched requests, hide the logo or choose **Draw**.
5. Try “Scroll down”, “Tap Search” or “Write on screen Buy milk”. **Type** into an empty field requires review. A note appears over the screen without editing the app.

**Continuous listening** waits for your next command until you say “Stop” or tap Stop. Wait for a pending reply before speaking again. Home capture ends when you leave. A spoken navigation command from the bar can continue in the original window with a visible Stop control. Changing windows, locking the phone or focusing a password ends that session. Your phone manages the audio input. If on-device recognition is unavailable, you can opt in to a phone speech service that may send audio to its provider.

## Updates

Both apps can check GitHub on launch and every six hours. Use the Windows gear or Android **Settings → App updates** to change that preference. Windows can stage a verified installer in `%LOCALAPPDATA%\SkyGlide\Updates` for manual installation. Choose **Show download** to locate it. A matching checksum does not establish publisher identity.

## Build and verify

Use Python 3.12, Go, Node.js and Zig 0.13. Android uses JDK 21, SDK 35, build tools 35.0.0 and Gradle 8.11.1.

~~~sh
python -m pip install ziglang==0.13.0 playwright
python -m playwright install chromium
node --test tests/*.test.js
node tools/benchmark-commands.js
(cd windows/account && go test ./...)
python tests/glide_panel.py
python tests/voice_dispatch.py
python windows/build.py
python tests/windows_icon.py
gradle -p android testDebugUnitTest testReleaseUnitTest assembleRelease lintDebug lintRelease
python tests/site_tour.py
~~~

The portable Windows archive is in dist. For the installer, follow the installer job in .github/workflows/build.yml. It builds the pinned whisper.cpp recognizer with MSVC, verifies the model and packages the app with Inno Setup 6. For a new release, bump the candidate tag in the workflow, installer, Settings and both update clients. Increment the Android version code. For Android signing and emulator tests see the [build workflow](.github/workflows/build.yml). The WebView test simulates account and microphone events. Verify a real account, microphone and final action on each device before relying on the preview.

[Hardware test checklist](DEVICE-CHECKS.md) · [How to contribute](CONTRIBUTING.md)

The [Windows speech replay](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50720667220) checks synthetic speech and a low-volume pass with a simulated microphone offset. This does not measure a physical microphone or a live Realtime service.

The benchmark times 20,000 local command parses. It excludes microphone capture, recognition, network time and Windows input delivery. Use the dispatch measurements in Settings and the device checklist for those separate checks.

## Credits

SkyGlide is [MIT licensed](LICENSE). The plan connection and one-step proposal flow draw on [Freedive](https://github.com/sivasaiboggu/freedive). See [third-party notices](NOTICE.txt) for dependencies. The Windows voice design also draws on a review of [Open Skydive](https://github.com/Valen-Team/open-skydive) and [DeskDive](https://github.com/lymvista/DeskDive). SkyGlide is an independent project.
