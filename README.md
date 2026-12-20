<img src="windows/skyglide.svg" width="68" alt="SkyGlide">

# SkyGlide

Ask by voice or keyboard, review the proposed step, then decide whether to run it. SkyGlide connects an eligible ChatGPT plan to a small set of Windows and Android controls. Your device performs the action.

[Website](https://skyglide.pages.dev/) · [Build checks](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml) · [Privacy](PRIVACY.md) · [Report a problem](https://github.com/sivasaiboggu/SkyGlide/issues)

## Download SkyGlide

**RC15** adds independent microphone and playback meters, optional offline speech and automatic release checks. [See the release build](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50645637091).

| Platform | Preview | Requirements |
| --- | --- | --- |
| Windows | [Download the unsigned installer · 5.38 MB](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.15/SkyGlide-Setup-x64-unsigned.exe) | Windows 10 or 11 x64 with WebView2 |
| Android | [Download the development APK · 1.85 MB](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.15/SkyGlide-rc.apk) | Android 8 or newer |

[SHA-256 checksums](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.15/SHA256SUMS.txt) · [Release notes](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.15)

These are test builds. Check the file hash before installing. A temporary Android signing key can prevent an in-place upgrade. Use a separate test device or profile to avoid losing existing app data.

## Updates

Install RC15 manually once if you have an earlier build. Both apps check the public GitHub releases at startup and every six hours while running. They compare version numbers, including release candidates. A commit alone does not trigger an update. The maintainer must publish a newer version with a matching package.

- **Windows** marks the gear when a newer installer is available. In Settings, use **Check now** or enable **Download new installers automatically**. SkyGlide verifies the file against the GitHub asset digest and saves it in `%LOCALAPPDATA%\SkyGlide\Updates`. Choose **Show download** to review and install it yourself. A checksum does not establish publisher identity.
- **Android** displays a release link on Home. Use **Settings → App updates** to check manually or disable automatic checks. Android controls installation. Keep existing data safe if a temporary key prevents an upgrade.

## Windows

![SkyGlide command bar](website/windows/bar.png)

![Compact listening bar with input level, Stop and Settings](website/windows/listening.png)

<img src="website/windows/welcome.png" width="550" alt="SkyGlide welcome with an animated listening example">

Drag the top strip to move any setup step or Settings. Drag the lower right corner to resize. The minus button hides setup while you sign in. Press **Ctrl + Shift + Space** to return. The command bar stays above other windows and moves by its logo.

1. Run the installer and leave **Open SkyGlide** selected on the last page.
2. Choose **Get started** and **Connect ChatGPT**. Finish sign-in in your browser on this PC. Choose an available model. Availability and usage limits depend on your account and workspace.
3. Optionally allow sharing control names for help finding buttons. Choose **Test mic** and say a short phrase. This check only displays what Windows heard.
4. Select **Open SkyGlide**. Try “Open Calculator”, “Snap left” or “Scroll down”. Review the command and app, then approve or cancel.

| Shortcut | Action |
| --- | --- |
| Ctrl + Shift + Space | Show the floating bar |
| Ctrl + Shift + D | Toggle the microphone on the bar |
| Ctrl + Shift + , | Open settings from the bar |
| Ctrl + Shift + . or double Esc | Stop a pending request |

### Voice and writing

Tap the mic once. **Continuous listening** is on by default after you start. The app pauses during processing, read-aloud and review, then listens again after a reply or successful approval. Say **Stop** while listening or press **Esc twice** at any time. Turn Continuous listening off for single requests. Short spoken navigation requests can go directly to review without waiting for the plan. Other requests use your selected ChatGPT model.

| Try saying | What happens |
| --- | --- |
| Draw a line from Start to Stop | Two labels appear with a connecting line. |
| Write Thank you on my desktop | A centered label appears below the line. |
| Clear labels | Removes the overlay. |
| Type Thank you | Proposes typing in the active app for review. |

Labels are local and click-through. They disappear after 30 seconds or on Stop. Keep private details off shared screens. Long labels may be shortened.

The gear beside the microphone opens account, model, input, voice output and control sharing settings. The logo is a drag handle. SkyGlide uses its logo to mark targets. Your normal Windows pointer stays available. Clicking a named button requires an exact control name and a compatible Windows UI Automation target. Avoid sensitive apps and check every preview. A stop cannot undo input that has already reached another app.

**Automatic input** follows the Windows preferred recording device. If Windows selects a connected headset, SkyGlide restarts the active input. Repeat any interrupted sentence. A manually selected device stays pinned and may need reselection after hardware changes. Recognition depends on Windows speech support and the installed language.

### If Windows speech fails

1. Open **Settings → Microphone**. Select **Automatic** or the exact headset. Press **Test input level** and speak for six seconds. This checks audio without starting recognition. If the meter stays flat, check the physical mute switch, **Input** and **Access**.
2. If the level moves but **Test** cannot recognize words, choose **Speech** to check Windows language support. Keep the error code when reporting problems.
3. On an AVX2 PC using the installer, choose **Download offline speech**. This optional Whisper Base download is about 60 MB. SkyGlide verifies its SHA-256 hash and selects Offline speech. Choose English, Hindi, Telugu or automatic language detection. Press **Test** and say “Open Calculator”. Tests never execute commands.
4. **Automatic** speech tries Windows first and can use an installed pack if Windows recognition fails to initialize or offers only shortcuts. Choose **Offline speech** directly for poor dictation. Recognition quality varies with noise, language and hardware. **Test system audio** measures the default playback device for six seconds. It never turns speaker audio into commands.

**If you can sign in but commands fail**, check that a model is selected, try “Open Calculator” by typing, then review the proposed action. Incomplete or conflicting replies cannot authorize an action. If sign-in succeeds but the model list is empty, check plan access and reconnect. No API key, language model download or local model server is required for the new build.

## Android

Open **Settings → ChatGPT**, continue in the browser on the same phone, then tap a model and choose **Back to Home**. Tapping a model saves it immediately and enables sending Home requests to ChatGPT. Check its name on Home. Return to Home and try “Timer for 5 minutes” or “Open Wi-Fi”. Review the proposed destination before confirming. A unique app match goes straight to review. If several match, pick the app first. Supported commands hand off to installed apps. The destination app may require another tap.

On Home, tap the microphone once for repeated turns. A newer spoken request replaces a pending model reply. Review, Stop or leaving Home ends capture. Change **Settings → Continuous listening** for single turns. Android manages headset routing. Unclear results with low reported confidence ask you to retry. Spoken timers, basic calculations and common settings shortcuts can use local rules.

Use **Settings → Voice setup and speech test** to check recognition. Allow the mic when prompted. New installs follow the device’s speech language. Switch to a specific language in Settings if needed. If on-device recognition is unavailable, you can type or opt in to the phone speech service. The latter may send audio to its provider. Home works without Accessibility. Enable **Screen access** only if you want the separate floating guide.

Phone tools and signed-out shortcuts still work without a model. ChatGPT gets Home text or transcripts only after you select a model. It cannot run arbitrary code or operate every screen. Reconnect if plan access expires.

## Build and verify

Use Python 3.12, Go, Node.js and Zig 0.13. Android uses JDK 21, SDK 35, build tools 35.0.0 and Gradle 8.11.1.

~~~sh
python -m pip install ziglang==0.13.0 playwright
python -m playwright install chromium
node --test tests/*.test.js
(cd windows/account && go test ./...)
python tests/glide_panel.py
python windows/build.py
python tests/windows_icon.py
gradle -p android testDebugUnitTest testReleaseUnitTest assembleRelease lintDebug lintRelease
python tests/site_tour.py
~~~

The portable Windows archive is in dist. For the installer, follow the installer job in .github/workflows/build.yml. It builds the pinned whisper.cpp decoder with windows/voice/build.ps1, runs recorded audio fixtures and packages the decoder with Inno Setup 6. The portable ZIP uses Windows speech only. For Android signing and emulator tests see the [build workflow](.github/workflows/build.yml). The WebView test simulates account and microphone events. Verify a real account, microphone and final action on each device before relying on the preview.

[Hardware test checklist](DEVICE-CHECKS.md)

## Credits

SkyGlide is [MIT licensed](LICENSE). The plan connection and one-step proposal flow draw on [Freedive](https://github.com/sivasaiboggu/freedive). See [third-party notices](NOTICE.txt) for dependencies. SkyGlide is an independent project.
