<img src="windows/skyglide.svg" width="68" alt="SkyGlide">

# SkyGlide

Ask by voice or keyboard, review the proposed step, then decide whether to run it. SkyGlide connects an eligible ChatGPT plan to a small set of Windows and Android controls. Your device performs the action.

[Website](https://skyglide.pages.dev/) · [Build checks](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml) · [Privacy](PRIVACY.md) · [Report a problem](https://github.com/sivasaiboggu/SkyGlide/issues)

## Download SkyGlide

**RC12** introduces the compact Windows bar, microphone checks and ChatGPT plan commands. [See the release build](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50630751999).

| Platform | Preview | Requirements |
| --- | --- | --- |
| Windows | [Download the unsigned installer · 4.76 MB](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.12/SkyGlide-Setup-x64-unsigned.exe) | Windows 10 or 11 x64 with WebView2 |
| Android | [Download the development APK · 1.83 MB](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.12/SkyGlide-rc.apk) | Android 8 or newer |

[SHA-256 checksums](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.12/SHA256SUMS.txt) · [Release notes](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.12)

These are test builds. Check the file hash before installing. A temporary Android signing key can prevent an in-place upgrade. Use a separate test device or profile to avoid losing existing app data.

## Windows

![SkyGlide command bar](website/windows/bar.png)

<img src="website/windows/welcome.png" width="550" alt="SkyGlide welcome with an animated listening example">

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

The gear beside the microphone opens account, model, input, voice output and control sharing settings. The logo is a drag handle. SkyGlide marks targets with a glider without replacing your Windows pointer. Clicking a named button requires an exact control name and a compatible Windows UI Automation target. Avoid sensitive apps and check every preview. A stop cannot undo input that has already reached another app.

**If the mic stays silent**, choose **Input** to check the default recording device and **Access** to allow desktop microphone access. Check that a compatible Windows speech language is installed. Test again or type. If sign-in succeeds but the model list is empty, check plan access and reconnect. No API key, language model download or local model server is required for the new build.

## Android

Open **Settings → ChatGPT**, continue in the browser on the same phone, then select a model and tap **Use … on Home**. Return to Home and try “Timer for 5 minutes” or “Open Wi-Fi”. Review the proposed destination before confirming. For an app launch, select the actual app from the chooser. Supported commands hand off to installed apps. The destination app may require another tap.

Use **Settings → Voice setup and speech test** to check recognition. Allow the mic when prompted. If on-device recognition is unavailable, you can type or opt in to the phone speech service. The latter may send audio to its provider. Home works without Accessibility. Enable **Screen access** only if you want the separate floating guide.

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

The portable Windows archive is in dist. For the installer use Inno Setup 6 and windows/installer.ps1 with -UnsignedPreview on Windows. For Android signing and emulator tests see the [build workflow](.github/workflows/build.yml). The WebView test simulates account and microphone events. Verify a real account, microphone and final action on each device before relying on the preview.

[Hardware test checklist](DEVICE-CHECKS.md)

## Credits

SkyGlide is [MIT licensed](LICENSE). The plan connection and one-step proposal flow draw on [Freedive](https://github.com/sivasaiboggu/freedive). See [third-party notices](NOTICE.txt) for dependencies. SkyGlide is an independent project.
