# SkyGlide

**Control Windows with your voice.** Say “Open Pictures, then snap left.” To select a photograph, say “Show buttons”, “Point to button six” and “Click that”. Check the highlighted target before approving.

[Download for Windows x64](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.5.0-alpha.1/SkyGlide-0.5-Windows-x64.zip) · [Watch the 23-second demo](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.5.0-alpha.1/SkyGlide-X.mp4) · [Privacy and security](PRIVACY.md) · [Android preview](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.1.0-alpha.1)

[![SkyGlide arranging windows, highlighting a photograph and opening it after approval](desktop.gif)](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.5.0-alpha.1)

This accelerated clip uses [a real Windows test session](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49764324892) with scripted transcripts. The social edit adds synthetic voice clips, captions, music and zooms. The Windows download uses the microphone through Windows speech recognition.

## New in 0.5

- **Faster navigation.** Window placement, switching apps, media controls and eligible launches respond sooner. Say “Put this window on the right side of my screen” or “Send it over to the left”.
- **Smoother transitions.** The native microphone meter rises quickly and settles gradually. The panel opens with a short reveal. Reduce motion also disables the animated pointer ring and meter.
- **More reliable sequences.** When Explorer opens a known folder, SkyGlide checks the foreground window and waits for the requested English folder title before continuing. A mismatch stops the sequence. Localized or custom titles may need separate commands.
- **Interruptions.** Say “Hey Glide, cancel” during a launch to discard the remaining steps. A second spoken command during the input countdown or launch wait is ignored unless it is a stop or pause request.

The repository and Windows app are now named SkyGlide. Your saved preferences and “Hey Glide” wake phrase still work. Close older copies before launching SkyGlide.exe in a fresh folder. The Android preview keeps its original name.

<details>
<summary>Windows test timings</summary>

The median was **78 ms** (range 47–219 ms) in [one 0.5 run](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49764324892), compared with **125 ms** in [one 0.4 run](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49756207047). These are separate disposable Windows sessions. Your PC and foreground apps can affect the results.

The walkthrough measures from “Working” to “Listening” or “Next step” for nine scripted commands. It excludes speech recognition, model calls, approval time and app rendering. For Open Pictures, timing ends when the launch request returns. The test separately checks that Explorer reached the left side and that the selected photo opened.

| Command | Processing time |
| --- | ---: |
| Snap right | 62 ms |
| Open Pictures | 156 ms |
| Large icons | 219 ms |
| Switch to Atlas | 63 ms |
| Maximize | 78 ms |
| Scroll down | 219 ms |
| Show desktop | 47 ms |
| Restore windows | 79 ms |
| Center this window | 47 ms |

</details>

SkyGlide is an independent Windows controller with a separate Android accessibility app. Its design was inspired by [Skydive](https://openai.com/index/meet-skydive/), [OpenDive](https://github.com/zicojiao/opendive) and [Freefall](https://github.com/walidboulanouar/freefall). The local control path and PC checks also draw on [DeskDive](https://github.com/lymvista/DeskDive). SkyGlide has no affiliation with those projects.

## Desktop controls

SkyGlide starts as an always-on-top Win32 bar above your real Windows apps. The compact microphone, live meter, action count and stop button are drawn with GDI+. The expanded composer uses an embedded WebView2 window. The only browser page is for settings. Close it whenever you like.

- Say **Show buttons** to number up to 60 visible Windows controls in mint. Say **Point to button two**, then **Click that**. Check the label before approving. Each number expires after 16 seconds. If the window, label or location changes, ask for a fresh map. If the app exposes few controls, **Show grid** works by position.
- Named controls use local Windows UI Automation first, including when a model is connected. A missing label can fall back to your chosen vision provider. Ambiguous matches pause for clarification. Numbered buttons always stay local.
- Open **Settings → PC check** to see audio device availability, speech output, UI Automation, the native bar and shortcut registrations. This does not record audio or test speech recognition.
- Click the microphone on the compact bar to enter Hands-free. The mic starts muted at each launch. Use the arrow to type, review actions or open history.
- Drag the middle of the bar to move it. Right-click it or the system tray icon to open settings. To move SkyGlide to another display, right-click its tray icon on that display and select **Move to this monitor**.
- Press **Ctrl + Shift + comma** for the private settings page. Opening settings from the app pauses listening. Choose **Windows controls**, **Ollama** or **OpenAI**, then **Test connection** and **Save changes**. A model lookup checks access without sending a screenshot or a prompt. It cannot prove that a model accepts images. Click the microphone again when ready.
- Configure the wake phrase, spoken approvals and voice under **Voice & control**. Choose **Appearance** to reduce motion. If a page expires or is refreshed, reopen it from the bar.

### Privacy and storage

The local settings service starts on demand at a random port on 127.0.0.1. Each private link expires after 15 minutes or when you request another. Keep this link private. The page has no desktop control or capture endpoint. The app checks the local host, origin and a session token on settings requests. Close the settings page before using vision. Avoid entering API keys on a shared machine.

Settings persist in the current Windows account under `HKCU\Software\GlideCue`. Saving the OpenAI key is optional. The app uses Windows DPAPI for saved preferences. With **Remember key** off the key stays in memory until exit and Windows controls are selected on the next launch. Use **Disconnect OpenAI** to switch back to Windows controls and remove the stored key. The settings page can replace a key but never reads it back. A program already running as you may access your data.

## Start on Windows

1. Extract the entire Windows ZIP to a writable folder. Keep webview.dll beside SkyGlide.exe. Run SkyGlide.exe as a standard user. This x64 preview is unsigned. It needs Windows 10 or 11 and [Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
2. Start Chrome or another app. Click the compact microphone once. Wait for the listening indicator, then say **Snap right**. The compact bar stays above your work. Its meter follows the volume of your microphone.
3. Say **Open Pictures, then snap left**. Try **Switch to Chrome**, **Maximize**, **Scroll down**, **Show desktop** and **Restore windows**. Use **List windows** if a name is unclear.
4. Say **Show grid** and **Point to number 35**. You can also ask **Where is File?** to locate a visible control. In Assist, **Click that** proposes the last point for up to 16 seconds. Check the ring before you approve. Click a numbered cell only if its center is over your target.
5. Say **Show controls**, **Compact mode**, **Cancel** or **Stop listening**. Drag the logo or compact text to move the panel. The speaker button enables replies. Use headphones to reduce feedback.

For hands-free mode, allow desktop microphone access and install the English speech recognition pack. If the microphone is unavailable, type a single request in the panel. A tap on the expanded panel microphone enables continuous speech with action reviews. Hands-free is a separate opt-in mode.

### What can run by voice?

| Scope | Examples | Behavior |
| --- | --- | --- |
| Arrange windows | Snap left, center, maximize, minimize, restore, switch to Paint, show desktop, restore windows, task view | Direct in hands-free mode. Restore windows applies to the last group minimized by SkyGlide. |
| Open apps and folders | Open Calculator, Paint, Notepad, Explorer, Downloads, Pictures, Documents, Music, Videos, display settings or sound settings | Predefined destinations only. Installed handlers vary by PC. |
| Navigate | Next tab, previous tab, page down, scroll up, zoom in, reset zoom, next desktop, large icons | Uses the active app. Shortcuts can behave differently outside the intended app. |
| Media | Volume up, volume down, toggle mute, play pause, next track | Sent to Windows. |
| Interact | Click File, double click number 24, type Hello, press Enter, search for sunset photos | Requires review. Approved web searches send the query to Google in your browser. |

Hands-free mode waits 45 ms before eligible window, launch, switch and media actions, and 100 ms before automatic keyboard or scroll actions. Reviewed actions keep a 380 ms cancellation delay. Speech recognition, app startup and processing add time.

Chain up to four supported navigation commands with **then**. After an app launch, the sequence pauses until a new foreground target appears. Keep other apps from stealing focus. Check the target if the result looks unexpected. Say **Cancel** to interrupt. Commands from people nearby or from speakers can be misheard. Turn off listening when you step away.

| Shortcut | Result |
| --- | --- |
| Ctrl + Shift + D | Toggle the microphone |
| Ctrl + Shift + Space | Expand and focus the composer |
| Esc twice within 800 ms | Cancel the session and mute |
| Ctrl + Shift + period | Emergency stop and mute |

Hotkeys can conflict with other software. The square button on the native bar stops the task and mutes the microphone. Say “Cancel” to stop a task and keep listening. Stopping cannot reverse an action already sent or recall a provider request. Wait for Listening before giving the next command.

## How the Windows version compares with Skydive

This project implements behavior described in [OpenAI’s public walkthrough](https://openai.com/index/meet-skydive/). It uses Windows APIs and its own interaction design. It has no access to Skydive’s internal controller, models or latency optimizations.

| Interaction | SkyGlide 0.5 | Current boundary |
| --- | --- | --- |
| Speak or type in one session | Live transcription in a draggable bar, plus a text composer | Waits for a final transcript before starting a command |
| Work across apps | Switch windows, arrange them and navigate using local commands | Fixed launch list and up to four navigation steps per spoken instruction |
| Show where to click | Named controls, a numbered grid and a pulsing marker | No freehand drawing or arbitrary overlay graphics |
| Respond to screen changes | A fresh image can be captured after each step. OpenAI images need approval | Active window snapshots, up to six steps, no continuous video feed |
| Interrupt or redirect | Say Cancel to interrupt a sequence. Double Escape cancels and mutes. | Already delivered input cannot be undone by stopping |

## Choose how it sees

Use the sliders icon for settings. Only enable a vision provider if you are comfortable with the data it receives.

| Mode | What you can try | Data sent |
| --- | --- | --- |
| Windows controls | Open Notepad, Calculator, Settings, Paint, browser or Explorer. Find a label, click, double click, type, scroll, press Tab, use arrows, undo, find or copy. | Uses local UI Automation and Windows speech. No model or API key needed. |
| Ollama | Ask about an error, locate a control on a canvas, or request a short sequence of actions. | Sends images and text to the local Ollama server at 127.0.0.1 port 11434. Install a vision-capable model first, e.g. run `ollama pull qwen2.5vl:7b`. Use local weights for offline processing. |
| OpenAI | Ask **What is wrong with this formula?** or **Open the formatting menu and show me the font options.** | A paid API key and image-capable Chat Completions model are needed. Requests go to api.openai.com. Optional Marin speech also sends reply text and may incur charges. The voice is AI-generated. |

Vision sends the visible rectangle of the active window, the request and steps from the same task. Overlapping windows, titles and notifications can appear in the image. Choose **Discard** if you see anything private. The Ollama path sends directly to your local server. The OpenAI path shows a preview and requires a click each time. The optional cloud voice sends response text separately. See [Privacy and security](PRIVACY.md) before enabling either feature.

Guide converts proposed actions into explanations or pointers. Standard Assist proposes one input at a time. Hands-free runs eligible spoken navigation directly. A model task has a six-step limit. Reviews expire after 30 seconds. Pointer movement during model thinking or the short approval countdown cancels the action. The controller checks the target window, visible point or focused element again before input. It cannot guarantee a control is safe. Always inspect the preview. Avoid payments, account changes, credentials, terminal prompts and destructive operations.

The optional **Hey Glide** phrase filters recognized English dictation. It is not speaker verification. Simple launch, scroll and some key commands support **Glide approve**. Hands-free mode or the optional spoken-code setting lets a nearby speaker approve additional steps using two displayed colors. Leave this off around other people. Model-proposed inputs and cloud images require manual approval. Always review the target, especially when using the grid.

## Android

This development-signed APK targets Android 8+ phones. It operates the phone directly. Install only on a test device you control. Read the disclosure first. The optional accessibility service can examine the active window and perform actions. Enable **GlideCue voice controls** in Accessibility only if you accept that access. If Android or your administrator restricts the service, leave it disabled.

Open another app and tap the floating arrow at the right. Speak or type a command. Verify the text and choose **Allow once**. Try **Tap Search**, **Scroll down**, **Scroll up**, **Go back**, **Go home**, **Recent apps** or **Notifications**. Taps require an exact accessible label. Ambiguous targets are declined. Turn the service off in Accessibility to remove the button. Android uses the phone’s speech provider, which may process audio online. GlideCue requests no network permission. This version has no model-driven planning or continuous wake listening on Android.

## Build and verify

Linux x86-64 build host. Use Python 3.12, Node 22+, npm and a full JDK 21 including keytool.

```sh
python -m pip install ziglang==0.13.0 playwright
node --test tests/engine.test.js
python -m playwright install chromium
python tests/panel.py
python tests/studio.py
python windows/build.py
python android/build.py
```

The Windows build produces dist/SkyGlide-Windows-x64.zip. The signed development APK is in dist/GlideCue-Android.apk. Android uses native resources and Smali assembled through Apktool. The script verifies downloaded package hashes, signs with a local development key, and checks alignment and signatures. Keep dist/development.jks private. A different build key requires uninstalling the previous app. The Windows bridge uses Win32, UI Automation, SAPI, WinHTTP, GDI+ and a WebView2 panel. See NOTICE.txt. Run `python tests/preview.py` with FFmpeg to render the simulated UI walkthrough.

The Windows desktop walkthrough workflow uses a disposable GitHub-hosted Windows session and a synthetic photo collection. It injects scripted transcript and level events in a test-only build, drives the native controller and captures the actual display. It does not validate microphone accuracy. The release build contains no test harness. The browser test substitutes the native and provider boundaries. Native behavior still requires device testing. In a blank document, check dictation, consent, cursor takeover, double Escape and focus changes. Test multiple monitors and display scaling. On Android, test recognition cancellation, identical labels, app switches during review and service shutdown. Screens without accessible labels, elevated windows, protected content, custom canvases and changing pages can prevent successful actions. This preview does not provide unrestricted background control or streaming video understanding.

MIT license.
