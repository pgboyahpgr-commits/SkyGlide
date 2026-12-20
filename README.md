<img src="windows/skyglide.svg" width="68" alt="SkyGlide">

# SkyGlide

SkyGlide is an open-source voice and keyboard assistant for Windows and Android. Try **“Open Notepad then snap right then type Hello”** on Windows, or **“Timer for five minutes”** on Android. Built-in shortcuts run locally. Connect an eligible ChatGPT plan for questions and help turning a request into supported actions.

[Website](https://skyglide.pages.dev/) · [Build checks](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml) · [Privacy](PRIVACY.md) · [Report a problem](https://github.com/sivasaiboggu/SkyGlide/issues)

## Download SkyGlide

**RC19** adds multi-step Windows tasks, a speech language picker and a commands-only mode for noisy rooms. Use the [Windows guide](#windows) to check your microphone or the [Android guide](#android) to set up the floating bar.

**[RC19 preview](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.19)** · [Windows and Android checks](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50671279608)

| Platform | Preview | Requirements |
| --- | --- | --- |
| Windows | [Download the unsigned installer (4.88 MB)](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.19/SkyGlide-Setup-x64-unsigned.exe) | Windows 10 or 11 x64 with WebView2 |
| Android | [Download the development APK (1.76 MB)](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.19/SkyGlide-rc.apk) | Android 8 or newer |

[SHA-256 checksums](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.19/SHA256SUMS.txt) · [Release notes](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.19)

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

1. Run the installer and leave **Open SkyGlide** selected on the last page. The seven setup screens appear again after an interactive reinstall. Use **Settings → Replay setup** anytime. Silent updates preserve completed setup.
2. Choose **Connect ChatGPT** and select a model, or choose **Continue with local commands**. A workspace policy can block plan access. This does not prevent local speech or app launches.
3. On **Check your microphone**, choose your headset and the installed speech profile closest to the language you speak. Choose **Allow & test mic** and say “Open Calculator”. Watch for the meter and transcript. This test runs no commands. If Windows blocks recording, open **Access** and allow desktop apps to use your microphone.
4. In **Screen sharing**, choose whether to send control names and whether to enable single-window previews. Both start off. Keep them off when working with private information.
5. Follow the keyboard shortcut, double-Esc stop lesson and parachute screen.
6. Select **Open SkyGlide**. Try “Open Calculator”, “Open Microsoft Edge” or “Snap left”. Routine steps run immediately. Additional apps can be opened by their exact Windows Start name after review. Duplicate and missing matches fail safely.

| Shortcut | Action |
| --- | --- |
| Ctrl + Shift + Space | Show the floating bar |
| Ctrl + Shift + D | Toggle the microphone on the bar |
| Ctrl + Shift + , | Open settings from the bar |
| Ctrl + Shift + . or double Esc | Stop a pending request |

### Multi-step tasks

Start with two disposable windows. Type the first example, then try it by voice. Say **Stop** or press **Esc twice** to cancel the remaining steps.

| Request | What to expect |
| --- | --- |
| Open Calculator then snap left then open Notepad then snap right | SkyGlide waits for each expected app before arranging it. |
| Open Notepad then type Pick up milk and tea | A verified, empty Microsoft Notepad editor can receive literal text directly. The text after “type” stays together. |
| Open Chrome then new tab then zoom in | Windows checks that the tab command targets a supported browser. |

The bar accepts **up to eight supported steps**. Simple sequences work locally. ChatGPT can translate other requests into a structured plan. SkyGlide validates the whole plan first, checks the target again as it goes and stops when it cannot verify a required window. “Dispatched” means Windows accepted the inputs. Check the result in the app. A cancelled or failed step leaves earlier changes in place.

**When review appears** · Private destinations, unfamiliar controls, typing outside the blank-editor shortcut and sharing a window image can expose or change data. Check the target before approving. Complete payments, account permissions and security prompts in the destination app. Password fields, protected windows and arbitrary scripts are outside the supported actions.

### Voice and writing

<img src="website/windows/sharing.png" width="480" alt="Two optional Windows screen sharing controls">

Focus the target app and press **Ctrl + Shift + Space**. The bar uses the active window for supported actions. It leaves protected windows alone. ChatGPT can propose a plan or answer a question. A written reply cannot trigger input.

Tap the mic once to begin. The bar shows the input level and live transcript. Continuous listening stays on through quiet periods and while a request is processing. While SkyGlide works, say “Stop” before starting another request. Unclear speech prompts a retry. Start open-ended requests with “Hey SkyGlide” to help separate them from background speech. This filter cannot tell speakers apart. During review only Stop is accepted by voice. Read-aloud temporarily pauses recognition to prevent feedback. Use **Stop**, double Esc or **Ctrl + Shift + .** to end the session. Locking Windows also stops capture. You can disable continuous listening in Settings.

| Try saying | What happens |
| --- | --- |
| Open Calculator and Notepad | Starts both apps. Name up to eight common apps together. Private or unknown destinations need separate requests. |
| Close this tab | Sends Ctrl+W to a supported, focused browser. Check for unsaved work first. |
| Reopen the last closed tab | Asks the browser to restore a tab. |
| Share window — explain this chart | Opens a private preview when enabled. Only **Share once** sends the image to ChatGPT. |
| Draw a line from Start to Stop | Two labels appear with a connecting line. |
| Write Thank you on my desktop | A centered label appears below the line. |
| Clear labels | Removes the overlay. |
| Type Thank you | Inserts text in a verified blank Notepad document. Other fields require review. |

Labels are local and click-through. They disappear after 30 seconds or on Stop. Keep private details off shared screens. Long labels may be shortened.

The gear beside the microphone opens account, model, input, voice output and control sharing settings. The logo is a drag handle. SkyGlide uses its logo to mark targets. Your normal Windows pointer stays available. Use an exact control name for a supported button, link, menu item, tab or list item. SkyGlide checks the target again before activating it. Settings shows median and p95 dispatch time for up to 50 successful actions in this session. Avoid sensitive apps and check every preview. A stop cannot undo input that has already reached another app.

**Automatic input** follows the Windows preferred recording device. If Windows selects a connected headset, SkyGlide restarts the active input. Repeat any interrupted sentence. A manually selected device stays pinned and may need reselection after hardware changes. Recognition depends on Windows speech support and the installed language.

### If Windows speech fails

1. If Windows mishears you, open **Settings → Microphone**. Select **Automatic** or the exact headset. Press **Test input level** and speak for six seconds. This checks audio without starting recognition. If the meter stays flat, check the physical mute switch, **Input** and **Access**.
2. If the meter moves but the words are wrong, change the speech profile below the device picker. Use **Speech** to check Windows language support. Say “Open Calculator” in **Test**. Uncertain results stay in the test and prompt another attempt.
3. Try **Commands only** to disable free dictation and focus on familiar shortcuts. Switch it off for open questions. For longer requests, stop the SkyGlide mic, put the caret in the command bar and press **Win + H**. Windows voice typing may use online speech. Check the transcript before pressing Enter.
4. If a headset connects, Automatic follows the Windows input default. Use **Sound** to change the default if Windows keeps the laptop mic. A pinned input stays pinned. **Test system audio** measures playback only and never treats speaker output as a command.
5. If Windows only recognizes short commands, check which speech languages are available on your PC. You can always type. If your plan is unavailable, test a local action before reconnecting in Settings. SkyGlide cannot change workspace policies.

## Android

<img src="website/android/home.png" width="236" alt="Glide on Home"> <img src="website/android/bar.png" width="236" alt="Floating command bar"> <img src="website/android/options.png" width="236" alt="Glide bar options">

1. Tap the microphone on Home and allow recording when Android asks. You can grant access in **Settings → Microphone** or type instead. Choose **Settings → Voice setup and speech test** to check recognition.
2. Tap **Choose a model** or **Settings → ChatGPT** to connect an eligible plan. If ChatGPT reports a usage limit, try again later. Built-in shortcuts keep working.
3. With **Quick navigation** on, try “Timer for five minutes”, “Open Chrome” or “Open Wi-Fi settings”. Camera, unfamiliar apps and private destinations still need review.
4. To work over other apps, choose **Set up Glide** and review the Accessibility permission. Home works without it. Tap the floating logo over another app to type or speak. Open the sliders to change models, enable ChatGPT for unmatched requests, hide the logo or choose **Draw**.
5. Try “Scroll down”, “Tap Search” or “Write on screen Buy milk”. **Type** into an empty field requires review. A note appears over the screen without editing the app.

**Continuous listening** waits for your next command until you say “Stop” or tap Stop. Wait for a pending reply before speaking again. Home capture ends when you leave. A spoken navigation command from the bar can continue in the original window with a visible Stop control. Changing windows, locking the phone or focusing a password ends that session. Your phone manages the audio input. If on-device recognition is unavailable, you can opt in to a phone speech service that may send audio to its provider.

## Build and verify

Use Python 3.12, Go, Node.js and Zig 0.13. Android uses JDK 21, SDK 35, build tools 35.0.0 and Gradle 8.11.1.

~~~sh
python -m pip install ziglang==0.13.0 playwright
python -m playwright install chromium
node --test tests/*.test.js
node tools/benchmark-commands.js
(cd windows/account && go test ./...)
python tests/glide_panel.py
python windows/build.py
python tests/windows_icon.py
gradle -p android testDebugUnitTest testReleaseUnitTest assembleRelease lintDebug lintRelease
python tests/site_tour.py
~~~

The portable Windows archive is in dist. For the installer, follow the installer job in .github/workflows/build.yml. It packages Windows speech with Inno Setup 6. For a new release, bump the candidate tag in the workflow, installer, Settings and both update clients. Increment the Android version code. For Android signing and emulator tests see the [build workflow](.github/workflows/build.yml). The WebView test simulates account and microphone events. Verify a real account, microphone and final action on each device before relying on the preview.

[Hardware test checklist](DEVICE-CHECKS.md) · [How to contribute](CONTRIBUTING.md)

The benchmark times 20,000 local command parses. It excludes microphone capture, recognition, network time and Windows input delivery. Use the dispatch measurements in Settings and the device checklist for those separate checks.

## Credits

SkyGlide is [MIT licensed](LICENSE). The plan connection and one-step proposal flow draw on [Freedive](https://github.com/sivasaiboggu/freedive). See [third-party notices](NOTICE.txt) for dependencies. SkyGlide is an independent project.
