# GlideCue

A small, floating voice controller for Windows, plus a separate Android accessibility app. This is an independent, experimental implementation inspired by [Skydive](https://openai.com/index/meet-skydive/), [OpenDive](https://github.com/zicojiao/opendive) and [Freefall](https://github.com/walidboulanouar/freefall). It has no affiliation with those projects.

## Start on Windows

1. Extract the entire Windows ZIP to a writable folder. Keep webview.dll beside GlideCue.exe. Run GlideCue.exe as a standard user. This x64 preview is unsigned. It needs Windows 10 or 11 and [Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
2. Open Notepad with a blank document. Return to the floating panel. Try **Type Hello from GlideCue** and choose **Allow once**. Type only into an ordinary text field. A successful input report means Windows accepted the input.
3. Select **Guide** and ask **Where is File?** A blue ring marks the matching control. In **Assist**, try **Click File**. Inspect the location before approving.
4. Tap the microphone once for continuous listening. Use **Open calculator** and say **Glide approve**. Say **Stop listening** to mute. If recognition fails, check desktop microphone permission, your default input device and the installed English speech recognition pack. Typed requests remain available.
5. Drag the logo to move the panel. The down chevron switches to a compact bar. The speaker toggles replies. Use headphones to reduce feedback.

| Shortcut | Result |
| --- | --- |
| Ctrl + Shift + Space | Expand and focus the composer |
| Esc twice within 800 ms | Cancel the session and mute |
| Ctrl + Shift + period | Emergency stop and mute |

Hotkeys can conflict with other software. The stop button cancels the task and keeps the mic state. Stopping cannot reverse an action already sent or recall a provider request. A new instruction supersedes the last one.

## Choose how it sees

Use the sliders icon for Preferences. Changes and credentials last for the current process only.

| Mode | What you can try | Data sent |
| --- | --- | --- |
| Windows controls | Open Notepad, Calculator, Settings, Paint, browser or Explorer. Find a label, click, double click, type, scroll, press Tab, use arrows, undo, find or copy. | Uses local UI Automation and Windows speech. No model or API key needed. |
| Ollama | Ask about an error, locate a control on a canvas, or request a short sequence of actions. | Sends images and text to the local Ollama server at 127.0.0.1 port 11434. Install a vision-capable model first, e.g. run `ollama pull qwen2.5vl:7b`. Use local weights for offline processing. |
| OpenAI | Ask **What is wrong with this formula?** or **Open the formatting menu and show me the font options.** | A paid API key and image-capable Chat Completions model are needed. Requests go to api.openai.com. Optional Marin speech also sends reply text and may incur charges. The voice is AI-generated. |

Vision tasks include the visible rectangle of the active window, its title, visible labels, the current task, recent turns and previous steps. Overlapping windows inside that rectangle can be captured. A new image can be taken after each approved model step, including when an action opens a different app. Hide private windows first. A protected focus check cannot detect every secret in an image. Direct local commands bypass vision. Closing the app clears in-memory history. No screen or voice recording files are created by GlideCue.

Guide converts proposed actions into explanations or pointers. Assist proposes one input at a time. A model task has a six-step limit. Reviews expire after 30 seconds. Pointer movement during model thinking or the short approval countdown cancels the action. The controller checks the target window, visible point or focused element again before input. It cannot guarantee a control is safe. Always inspect the preview. Avoid payments, account changes, credentials, terminal prompts and destructive operations.

The optional **Hey Glide** phrase filters recognized English dictation. It is not speaker verification. Simple launch, scroll and some key commands support **Glide approve**. The optional spoken-code setting lets a nearby speaker approve additional steps using two displayed colors. Leave this off around other people. Some requests still require a button press.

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
python windows/build.py
python android/build.py
```

Build output goes into dist. Android uses native resources and Smali assembled through Apktool. The script verifies downloaded package hashes, signs with a local development key, and checks alignment and signatures. Keep dist/development.jks private. A different build key requires uninstalling the previous app. The Windows bridge uses Win32, UI Automation, SAPI, WinHTTP, GDI+ and a WebView2 panel. See NOTICE.txt. Run `python tests/preview.py` with FFmpeg to render the simulated UI walkthrough.

The browser test substitutes the native and provider boundaries. Native behavior still requires device testing. In a blank document, check dictation, consent, cursor takeover, double Escape and focus changes. Test multiple monitors and display scaling. On Android, test recognition cancellation, identical labels, app switches during review and service shutdown. Screens without accessible labels, elevated windows, protected content, custom canvases and changing pages can prevent successful actions. This preview does not provide unrestricted background control or streaming video understanding.

MIT license.
