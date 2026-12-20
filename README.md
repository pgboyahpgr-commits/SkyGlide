<img src="windows/skyglide.svg" width="68" alt="SkyGlide">

# SkyGlide

Use your voice or keyboard to open apps, arrange windows or write labels on the desktop. Common shortcuts run on your device. Connect an eligible ChatGPT plan for questions and suggested actions. You approve model suggestions, typing, clicks and private destinations.

[Website](https://skyglide.pages.dev/) · [Build checks](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml) · [Privacy](PRIVACY.md) · [Report a problem](https://github.com/sivasaiboggu/SkyGlide/issues)

## Download SkyGlide

**RC16** adds microphone setup, recovery after a device change, quick navigation and animated screen labels. SkyGlide uses Windows speech without a separate model download. See [build checks](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml) and [all previews](https://github.com/sivasaiboggu/SkyGlide/releases) for newer versions.

**Published downloads below are RC15.** Get RC16 build artifacts from [Build and check](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml). The setup and voice instructions below describe the RC16 source.

| Platform | Preview | Requirements |
| --- | --- | --- |
| Windows | [Download the unsigned installer](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.15/SkyGlide-Setup-x64-unsigned.exe) | Windows 10 or 11 x64 with WebView2 |
| Android | [Download the development APK](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.15/SkyGlide-rc.apk) | Android 8 or newer |

[SHA-256 checksums](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.15/SHA256SUMS.txt) · [Release notes](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.15)

These are test builds. Check the file hash before installing. A temporary Android signing key can prevent an in-place upgrade. Use a separate test device or profile to avoid losing existing app data.

## Updates

Both apps check GitHub at startup and every six hours while running. The apps detect published versions with matching packages. A source push alone does not update an installed copy. Maintainers can publish the numbered candidate by running **Build and check** manually on main. The release job checks both packages, emulator tests and attestations before publishing. Failed builds do not replace working downloads. See [Releases](https://github.com/sivasaiboggu/SkyGlide/releases) for the newest available installer.

- **Windows** marks the gear when a newer installer is available. In Settings, use **Check now** or change **Download new installers automatically**. New installations enable it by default. Existing preferences are preserved. SkyGlide verifies the file against the GitHub asset digest and saves it in `%LOCALAPPDATA%\SkyGlide\Updates`. Choose **Show download** to review and install it yourself. A checksum does not establish publisher identity.
- **Android** displays a release link on Home. Use **Settings → App updates** to check manually or disable automatic checks. Android controls installation. Keep existing data safe if a temporary key prevents an upgrade.

## Windows

![SkyGlide command bar](website/windows/bar.png)

![Compact listening bar with input level, Stop and Settings](website/windows/listening.png)

<img src="website/windows/welcome.png" width="550" alt="SkyGlide welcome with an animated listening example">

Drag the top strip to move any setup step or Settings. Drag the lower right corner to resize. The minus button hides setup while you sign in. Press **Ctrl + Shift + Space** to return. The command bar stays above other windows and moves by its logo.

1. Run the installer and leave **Open SkyGlide** selected on the last page.
2. Choose **Connect ChatGPT** and select a model, or choose **Continue with local commands**. A workspace policy can block plan access. This does not prevent local speech or app launches.
3. On **Check your microphone**, open **Microphone access**. Enable microphone access and let desktop apps use it. Choose **Automatic** or a specific input. Press **Test mic** and say “Open Calculator”. The meter should move and the words should appear. Tests never execute actions.
4. Select **Open SkyGlide**. Try “Open Calculator”, “Open Microsoft Edge” or “Snap left”. Turn **Quick navigation** off in Settings if you prefer to review shortcuts. Additional apps can be opened by their exact Windows Start name after review. Duplicate and missing matches fail safely.

| Shortcut | Action |
| --- | --- |
| Ctrl + Shift + Space | Show the floating bar |
| Ctrl + Shift + D | Toggle the microphone on the bar |
| Ctrl + Shift + , | Open settings from the bar |
| Ctrl + Shift + . or double Esc | Stop a pending request |

### Voice and writing

Tap the mic once to begin. The bar shows the input level and live transcript. Continuous listening stays on through quiet periods and while a request is processing. A newer final request can replace a pending reply. During review only Stop is accepted by voice. Read-aloud temporarily pauses recognition to prevent feedback. Use **Stop**, double Esc or **Ctrl + Shift + .** to end the session. Locking Windows also stops capture. You can disable continuous listening in Settings.

| Try saying | What happens |
| --- | --- |
| Open Calculator and Notepad | Starts both apps. Name up to four common apps together. Private or unknown destinations need separate requests. |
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
3. If a headset connects, Automatic follows the Windows input default. Use **Sound** to change the default if Windows keeps the laptop mic. A pinned input stays pinned. **Test system audio** measures playback only and never treats speaker output as a command.
4. If Windows only recognizes short commands, install the matching Windows speech language. If your plan is unavailable, test a local action before reconnecting in Settings. SkyGlide cannot change workspace policies.

## Android

Choose **Allow microphone** on Home, then tap the mic when you want to listen. You can also type without a grant. To use your plan, open **Settings → ChatGPT**, finish sign-in on the same phone and select an available model.

**Quick navigation** opens Wi-Fi, Settings and a limited set of uniquely matched apps directly. Camera, timers, searches, unfamiliar packages and ChatGPT proposals require review. Try “Open Chrome” or “Timer for 5 minutes”. If several apps match, choose the destination.

On Home, a new spoken request can replace a pending reply. An unclear result prompts another turn. The active session reconnects when Android reports an input change. Android controls headset routing. Say “Stop” or tap Stop. Leaving Home, opening another app or locking the phone ends Home capture. The floating guide is a separate, explicitly started session bound to one window.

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

The portable Windows archive is in dist. For the installer, follow the installer job in .github/workflows/build.yml. It packages Windows speech with Inno Setup 6. For a new release, bump the candidate tag in the workflow, installer, Settings and both update clients. Increment the Android version code. For Android signing and emulator tests see the [build workflow](.github/workflows/build.yml). The WebView test simulates account and microphone events. Verify a real account, microphone and final action on each device before relying on the preview.

[Hardware test checklist](DEVICE-CHECKS.md)

## Credits

SkyGlide is [MIT licensed](LICENSE). The plan connection and one-step proposal flow draw on [Freedive](https://github.com/sivasaiboggu/freedive). See [third-party notices](NOTICE.txt) for dependencies. SkyGlide is an independent project.
