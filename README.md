<img src="windows/skyglide.svg" width="64" height="64" alt="">

# SkyGlide

**Voice control for Android and Windows.**

SkyGlide is an [MIT-licensed](LICENSE) voice assistant. On Android, calculate offline, start timers and review shortcuts. On Windows, speak from a floating microphone to arrange apps, find controls or draw on a window while you explain something. Built-in commands work without an API key. The microphone starts muted by default.

[Website](https://skyglide.pages.dev/) · [Contribute](CONTRIBUTING.md) · [Current builds](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/build.yml?query=branch%3Amain) · [Privacy](PRIVACY.md) · [Android](#android) · [Build from source](#build-and-verify) · [Roadmap](ROADMAP.md) · [Skydive comparison](SKYDIVE-COMPARISON.md)

## Download SkyGlide

[Watch the 2:26 tour](https://raw.githubusercontent.com/sivasaiboggu/SkyGlide/main/website/SkyGlide.mp4) · [Try the browser demos](https://skyglide.pages.dev/#demo) · [RC11 release notes](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.11)

| Platform | Direct RC11 download | Before installing |
| --- | --- | --- |
| Windows 10/11 x64 | [SkyGlide-Setup-x64-unsigned.exe](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.11/SkyGlide-Setup-x64-unsigned.exe) (539 MB) | **Unsigned preview.** Quit the older tray app first. Bundled Whisper Base and Qwen2.5 need AVX2. |
| Android 8+ | [SkyGlide-rc.apk](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.11/SkyGlide-rc.apk) (9.9 MB) | **Temporary development key.** Use a test profile. An existing install may have a conflicting key. Uninstalling erases local app data. |

[SHA256SUMS.txt](https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-rc.11/SHA256SUMS.txt) · [GitHub build and verification](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50620312646) · [Privacy and permissions](PRIVACY.md)

### Watch SkyGlide in action

[![SkyGlide product tour. Two devices. One voice.](website/flight-poster.jpg)](https://raw.githubusercontent.com/sivasaiboggu/SkyGlide/main/website/SkyGlide.mp4)

[Widescreen MP4](https://raw.githubusercontent.com/sivasaiboggu/SkyGlide/main/website/SkyGlide.mp4) · [Vertical MP4](https://raw.githubusercontent.com/sivasaiboggu/SkyGlide/main/media/SkyGlide-vertical.mp4) · [Remotion source and rendering guide](tools/FILM.md)

The 18 scenes combine Android emulator screens, Windows panel previews and illustrated walkthroughs with synthetic English narration, captions and original music. [Jump to a chapter or read the transcript](https://skyglide.pages.dev/#film).

### What changed in RC11

You can use the Home microphone even when Android restricts Accessibility. It retries a stalled speech service and offers an optional phone recognizer on devices without local speech. You can also connect a model running on the phone. Android keeps the sign-in listener active while the browser is open. Both apps let you renew ChatGPT access from the account screen.

### When setup gets stuck

| What you see | What to do |
| --- | --- |
| Android says a setting is restricted | Stay on Home. Type a request or use the mic. Only the floating guide needs Accessibility. Settings → Screen access explains what it reads and links to App info. Respect work or school device policies. |
| No on-device recognizer | Check your language pack, then try **Settings → Home voice**. The phone service may send audio to its provider. Typing always works without the mic. |
| The browser times out | Start again and complete sign-in in the browser on the same device. Return to SkyGlide. Never share the callback address or a login code. |
| Plan access is off | Choose **Request plan access** and review the permissions in the browser. If your account cannot grant access, stay in local mode. |
| A previously working account stops responding | Choose **Reconnect**. After approval, list models again. Check your usage if a limit appears. |
| No subscription | Use the built-in commands on either device. For questions, use Gemini Nano on supported phones or a compatible local server. Windows includes a navigation planner. |

### Getting started

- **Android** puts Glide, a single command box, Phone tools and ChatGPT on the home screen. Find voice setup and Quick navigation in Settings. Auto checks offline commands first. Gemini Nano can handle questions on supported phones.
- **Windows** opens with a choice of local mode or ChatGPT. Press **Ctrl + Shift + Space** to reopen the bar and **Ctrl + Shift + D** to toggle the mic. The x64 installer includes Whisper Base and a Qwen2.5 navigation planner.
- **Optional ChatGPT** opens your browser for sign-in with an eligible account. If you grant plan access, list the models, choose one and send a typed question. Answers stay in chat and cannot execute commands. Plan limits apply. Android requests Internet permission for this feature. Tests used simulated responses. Live account sign-in, physical microphones and Bluetooth still need device checks.

[Performance measurements](docs/PERFORMANCE.md) · [Account and device checks](DEVICE-CHECKS.md) · [Source for the website](website/README.md)

### Windows setup

| Welcome | Access | Shortcut | Optional sign-in |
| --- | --- | --- | --- |
| ![Choose local mode](website/windows/welcome.png) | ![Review screen access](website/windows/access.png) | ![Open SkyGlide](website/windows/shortcut.png) | ![ChatGPT account](website/windows/account.png) |

These previews render the Windows interface with a simulated host. [Watch the 15-second desktop test](https://raw.githubusercontent.com/sivasaiboggu/SkyGlide/main/website/windows-pointer.mp4) to see the guide pointer and grid on a sample gallery. It uses scripted input.

### Android in four screens

These are [RC11](https://github.com/sivasaiboggu/SkyGlide/releases/tag/v0.12.0-rc.11) captures from the Android 15 emulator. Tap an image for a closer look. The downloads above are pinned to this release. Later changes on `main` require a new build.

| Home | Review | Phone tools | Settings |
| --- | --- | --- | --- |
| ![Type or speak a request](website/android/home.png) | ![Review before opening Camera](website/android/review.png) | ![Timer, places and practice](website/android/tools.png) | ![Model, permissions and voice](website/android/settings.png) |

### Try a command

Type **5 miles to km** on either platform. No key or screen access is needed. On Android, use **Settings** for Talk and open **Phone tools** for shortcuts, [focus sessions](android/FOCUS.md) and Windows pairing. The animated glider is the default companion. Other avatars remain in Settings.

On Windows, run the [microphone check](docs/WINDOWS-VOICE-CHECK.md#quick-microphone-check-after-installing), then say **Snap this window left**. Use **Stop listening** to mute. Physical microphone and Bluetooth behavior can vary. [Cloud Live voice](#optional-gpt-live-voice-windows-preview) is a separate, optional paid mode.

### Check a download before opening it

If Edge reports an uncommon download, leave SmartScreen enabled. These are previews. For a trusted publisher or managed deployment, wait for a production-signed release. Renaming an executable or unblocking the file does not establish trust.

Check the [GitHub attestations](https://github.com/sivasaiboggu/SkyGlide/attestations) or run the following from the download directory with an authenticated GitHub CLI. Use the APK filename to check Android. Compare the source commit with the release tag.

```powershell
gh attestation verify .\SkyGlide-Setup-x64-unsigned.exe --repo sivasaiboggu/SkyGlide --signer-workflow sivasaiboggu/SkyGlide/.github/workflows/build.yml --source-ref refs/heads/main
```

This checks which workflow built the exact bytes. It cannot certify the code as safe, verify a Windows publisher or guarantee a warning-free download. [Microsoft explains how reputation works](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation).

## Check the microphone before your first request

1. Quit the old copy from its tray menu before installing. Open SkyGlide again. Look for the blue glider in the tray.
2. In **Tools → Offline speech**, choose **Whisper · built into this PC** on an AVX2-capable x64 PC. It runs locally with the installed app and needs no account, API key or server. Start with English for English commands. For Telugu, Hindi or mixed speech, try the corresponding language or automatic detection.
3. Select the microphone you speak into. Use **Test microphone** before saving. This check waits for the first audio packets before timing three English phrases. It measures the level and runs no actions. External server users test the Windows recognizer instead. **Save voice settings** keeps your input and language on this PC.
4. Focus an app, tap the microphone control once or press **Ctrl + Shift + D**, then say **Scroll down**. Try **The other way**. Say **Stop listening** to mute. SkyGlide asks for review before clicks and typing.

After three missed phrases, **Check input and language** takes you directly to the microphone settings. For a flat level meter, check the hardware mute switch and desktop microphone permission in Windows. If the selected device disconnects, reconnect it or explicitly choose another. For Windows speech, set the default device in Windows Sound settings and install a compatible speech pack. Existing Windows speech selections are preserved on upgrade.

For Android, choose the [speech service](#android) that fits your phone and privacy needs. Compare timings separately for each provider.

## Speak naturally

Start with one of these examples while listening. The follow-up uses the last successful action in the same window. Leaving the window, stopping or waiting more than 20 seconds clears the reference. On Windows, label references expire after 16 seconds. SkyGlide looks up the label again before highlighting it.

| Ask | Follow up | Where |
| --- | --- | --- |
| “Where can I find the Search button?” | “Circle it.” | Windows and Android |
| “Show me more.” | “A little further.” Then “The other way.” | Windows Hands-free and Android Voice guide |
| “Could you put this on the left half of my screen?” | “The other side.” | Windows Hands-free |
| “Make the text bigger.” | “Again.” | Windows Hands-free |
| “How does gravity work?” | After voice review, “Why is it different on the moon?” | Windows with Ollama or LM Studio |

General questions can open a local conversation after spoken review. SkyGlide sends the first question as text after you confirm. The conversation cannot issue desktop actions. The navigation vocabulary is bounded. An open-ended request may still require a model or clarification. Clicks, typing and other sensitive steps keep their existing approval rules.

### Walk through a task, one reviewed step at a time

Speak or type **Walk me through opening Notepad then snapping it right**. You see both steps before the first one runs. Choose **Allow once** for each step, or, with the mic on, say the fresh three-colour phrase shown for that step. Simply saying “approve” does not approve a plan. The voice prompt is an accidental-input safeguard, not speaker authentication.

Changed your mind? Before approving, select **Change this step**, or say **Change this step to snap left**. The old approval is discarded, Windows is checked again, and the remaining steps stay visible. Approve the replacement only if the plan and active window are correct. To shorten the plan without changing the current action, choose or say **Drop last step**. Only a later, unstarted step is removed. Check the shorter list and approve the current step again; its previous approval phrase no longer works. **Stop** cancels everything not yet sent; it cannot undo a completed step.

Plans contain two to four local actions: open Notepad, Calculator, Pictures, Downloads or Documents; snap, center, maximize or restore a window; scroll or zoom. They do not take screenshots, contact a model, read text, type into forms or run scripts. After a launch SkyGlide checks that the intended window appeared, and it checks placement after a layout step. For scroll and zoom, “sent” means the input was dispatched, not that every app accepted it. Mic capture and the optional speech-provider settings still apply.

### Control Windows without a keyboard shortcut

1. Optionally select **Open SkyGlide when I sign in to Windows** in the installer. The microphone still defaults to off.
2. In **Tools → Offline speech**, select built-in Whisper or Windows speech. Check the microphone first. Set **When SkyGlide opens** to **Voice standby · hands-free navigation** and choose **Save and listen**.
3. Wait for **STANDBY**. Say **Hey SkyGlide, scroll down** or **Hey Glide**, pause for **LISTENING**, then say **Scroll down**. Try **The other way** within 15 seconds of waking. If you require a wake phrase for every request, keep using it each time. A saved custom phrase replaces both names.
4. Say **Go to sleep** to return to standby with the mic on. Say **Stop listening** to mute. A true mute or Windows lock needs a manual microphone start to resume in this session. To keep the mic off on future launches, choose **Microphone off** and save.

Standby filters speech locally and allows nearby voices to wake the app. A confident wake gives you 15 seconds to follow up. Built-in Whisper can also accept a less confident **Hey SkyGlide** by itself and listen for a confident follow-up for up to five seconds. That shorter window closes if you switch windows or press Stop. Combined wake-and-command requests still need a confident result. Existing review rules still apply. The external Whisper server requires a manual start.

### Start in read-only mode

Open **Tools → Offline speech**, choose **Listen for read-only help** and choose **Save voice settings**. This starts a read-only microphone session on the next launch with built-in or Windows speech. By default the mic stays muted. In a shared room use the wake phrase and a headset.

Once listening, try one of these commands. To start a session, read the three colors and “Glide” prefix exactly as shown within 15 seconds. Use the wake phrase on the request if enabled. The displayed reply is the complete confirmation. Say **Stop** to cancel, or **Stop listening** to mute. Restarting after a mute requires an explicit microphone action.

| Say | What happens |
| --- | --- |
| Start hands free | Allows simple local navigation. Try “Open Pictures” or “Snap right”. Consequential actions still need review. |
| Start local conversation | Opens five minutes of questions and spoken answers with Ollama or LM Studio. App commands are disabled during conversation. |
| Follow visible text | Follows accessible excerpts in this window while you scroll. No vision model needed. |
| Watch this window | Tracks changes to controls locally. Try “Circle Save”. |
| Explain as I scroll | With a local vision model, watches the approved window for five minutes and presents short side notes. Up to three automatic masked images, at least 15 seconds apart, plus images you request. Use a public sample document. |
| Scroll Atlas down in background | With watching off, review one page up or down in a restored window by title. Say the displayed phrase. SkyGlide checks the same accessible pane and the direction of movement. No mouse fallback, retry or undo for scrolling. |

A voice review is a safeguard against misrecognition. Anyone who can see the phrase and speak into the microphone can respond. Image support depends on your model and only covers visible content. Some PDF readers expose no usable text or scroll pane.

Whisper capture requests Windows communications processing on the selected recording endpoint. The driver decides which effects are available. Only the default input can fall back to legacy capture. Windows speech in Talk uses its own audio path. Test echo on your own device before using speakers.

[![Two notes appear beside the gallery while the photos remain visible](desktop-notes.gif)](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49860244437)

The cards above come from the [scripted 0.8 Windows desktop recording](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49860244437). The command supplied the text. No AI provider was involved.

[![SkyGlide's paper plane follows the pointer, labels two photos and draws an underline in the gallery](desktop-ink.gif)](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49796745626)

This [Windows recording](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49796745626) shows the native overlay on a test gallery. The walkthrough supplies a scripted command and moves the pointer to test hovering. The plane draws without moving the mouse. [Try it on your PC](#draw-over-a-window) or [watch the earlier window-management demo](desktop.gif).

## Windows sessions

### Make a local navigation draft without an API key

With voice standby enabled, say **“Hey SkyGlide, draft a plan to open my calculator then put it on the left.”** The overlay lists the proposed steps. Review or change each step and use the current confirmation phrase, or say **“Stop.”** The bundled English intent model uses original phrase examples, not downloaded weights, for 15 common navigation actions. Unfamiliar wording can be declined. Clear direct voice commands still work as before.

The full x64 installer includes a Qwen2.5 0.5B language model (491 MB) for unfamiliar phrasing within the same reviewed navigation actions. There is no separate download or key. The portable ZIP and PCs without AVX2 use the built-in rules and examples. If you already run Ollama, the compact or expanded [local planner](docs/LOCAL-PLAN.md) is still optional.

### Talk with a local model

Choose a running Ollama or LM Studio model in Settings. Use **Windows** under **Tools → Offline speech**. Then open **Tools → Talk with a local model**. Choose **Talk for 5 minutes** or **Talk until I stop**. The latter is a one-session opt-in. Spoken requests still start the timed mode. Say **Stop listening** or click Stop to end the session.

Ask a question, interrupt the reply and ask a follow-up. Windows recognition stays active while the Windows voice speaks each complete sentence from the stream. Up to three recent question and answer pairs provide context across apps. Use headphones. Matching snippets of the reply are suppressed, but room echo can still interrupt playback. This mode accepts speech for conversation only. It cannot click, type, share an image or run commands.

Tap **TALK**, mute or say **Stop listening** to end the session. The voice uses installed Windows language support. Only start this mode with a trusted local server and a local model. A server can log text or forward requests.

### Follow a document

Focus a public document and choose **Tools → Follow visible text → Follow this window**. Scroll a page and wait for the next one-second scan. SkyGlide displays up to three visible, short text excerpts from Windows accessibility controls. **READ** ends the grant. Access also expires after five minutes or when the app or title changes. The cards are verbatim excerpts, so the first lines may include navigation or repeated headers. Scanned PDFs and canvas content may expose no text. Use a reviewed image or the separate Live Guide option for model-based interpretation.

### Arrange another window without switching apps

With observation off, try **Move Atlas to the left in background**. Replace Atlas with a unique part of another window’s title. You can also ask for the right side or center. Check the title and approve manually. SkyGlide moves a visible, restored window and verifies its final bounds. It can retry the same placement once if the old bounds are unchanged. No click or keystroke is retried.

**Undo background move** restores the last verified placement after another review. The app checks its identity, title and geometry again. Up to twelve moves are held in memory. If you resize the window yourself, the old undo request is rejected. Background control is limited to these placements. Ordinary button activation still requires the foreground app.

### Write on the desktop

Say **Write on screen: Check these dates** to place a temporary note over the active window. The note does not type into the app, move the pointer, capture an image or contact a model. Say **Clear screen writing** to erase it. You can also say **Snap left** or **Snap right** in [voice standby](#control-windows-without-a-keyboard-shortcut), and use the pill's **STOP** button or say **Stop listening** to mute.

For actual text entry, focus the body of a supported **Windows Notepad** document with no text selected. Say **Dictate in Notepad: Check these dates.** SkyGlide displays the exact line and a fresh one-time approval phrase. Read the phrase aloud, or say **Stop** to discard the draft. This is separate from generic manual dictation. The Windows bridge sends only to the reviewed editor control and checks its caret and text length, not the contents. If the document, caret or editor changes, or Notepad does not expose a compatible native editor, check the window and start over; the app never falls back to sending global keystrokes. Nothing is saved, submitted or uploaded.


Open a non-sensitive window and leave some space beside it. Try these commands from the floating companion.

| Say or type | What happens |
| --- | --- |
| **Note Check the dates next note Confirm the route** | Two cards appear in sequence beside the window. When typing, you can separate notes with a semicolon. This works locally without a screenshot or API key. |
| **What should I prioritize?** or **Summarize this window** | With a vision model selected, review one masked image or use an active Live Guide grant. A compatible model can write up to three short summaries on screen. Check any dates or amounts against the original. |
| **Clear notes** | Dismiss the cards immediately. They also expire after 45 seconds. |
| **Circle number 23** | A stable partial Windows speech result can preview a grid target while you speak in compact mode. A revised phrase cancels the preview. No input or image sharing starts from this preview. |
| **Circle Details** | In **Tools → Watch window**, enable local observation and return to compact listening. A unique visible button or link can light up as you speak. Changing the words or taking control cancels the preview. |
| **Activate button Details** | Review the exact button, then approve once. SkyGlide invokes a supported Windows UI Automation button without moving the mouse. Missing, changed or ambiguous targets stop the action. |

Each card holds one line of input up to 180 UTF-16 units, wrapped for display. If there is no room beside the window, the cards use an inside edge. They let clicks pass through. Changing the target, title or window bounds clears the notes. Text already on the screen can be visible to other people or recording tools.

The button command only works in the current target app. It needs a manual decision even in hands-free mode. Ordinary clicks still use your mouse. Window switches now check the foreground app, and layouts check the final placement before reporting completion.

## More ways to use SkyGlide

- **Speak locally.** Use the default Windows recognizer or connect whisper.cpp for English, Telugu, Hindi or automatic language detection. Opt in to wake-prefixed offline navigation. Piper can speak replies.
- **Teach by example.** Choose **Tools → Teach a routine**, run navigation commands, then select **Review teaching** to edit the steps. The recorder collects successful SkyGlide commands only. It never records raw mouse or keyboard input.
- **Draw while you explain.** Pick a companion in Tools. Use the whiteboard for freehand strokes, equations and undo. Try “Underline Save” on an accessible control.
- **Watch one window.** Live Guide can explain visible changes automatically under a separate image budget. Windows checks for moved privacy masks before releasing a capture.
- **Connect your phone.** Transfer a draft, review an individual window move or receive one recent text reply over Bluetooth. Each transfer starts on both devices.

## Try it

| Say or type | What happens |
| --- | --- |
| “Wait, snap right” | An interim interruption can cancel pending work. The final replacement gets a new review. |
| “Open Chrome and search for laptops” then “Only gaming laptops under ₹70,000” | Review each query. Refinements use the last approved search for up to 90 seconds. |
| “Circle number 23”, “Highlight Save” or “Draw an arrow to Help” | Glide travels to the target. The physical pointer stays put during guidance. |
| “What am I pointing at?” | Read the accessible name under the pointer locally. |
| “Start coding mode” | Review opening VS Code, snapping it left, opening Chrome, snapping it right and opening Terminal. Save an optional local project folder under Tools. |
| “Undo what you just did” | Review restoring a recorded layout for the same window. Use “Undo” for an app's own Ctrl+Z. |
| “Organize my downloads” | Preview suggested folders for up to 100 visible files. No files are moved. |
| “Ask how TCP works” then “Follow up with an example” | Review a text-only request to your model. See the reply as it arrives. Only an explicit follow-up includes up to three completed exchanges from the last five minutes. Start fresh with “Ask”. |
| “Explain this error” | Use Live Guide or review a masked snapshot. Explanation requests can return answers, pointers and annotations. |

### Draw over a window

With the compact mic listening, move the mouse over the active window. The blue glider is the default companion. You can also choose a robot, fox, cat, astronaut or orb. The pointed guide remains for precise drawing. The other faces can blink, rest and react as work starts and finishes. You can switch it off in **Tools** or enable reduced motion in settings.

1. Open a non-sensitive app and say **“Write Check units here”** with your pointer over a value. Glide traces an arrow and reveals a numbered note. **Write** leaves the document untouched. Use **Type** and review the action to enter text in an app.
2. Say **“Show grid”** to see the 60 numbered cells. Try **“Write Warm sky at number 23 and write Cool shadows at number 28 and underline number 45”**. Named controls also work when Windows reports a unique label, for example **“Underline Save”**.
3. Say **“Clear annotations”** to erase the marks. A new command replaces the drawing. It also disappears after 20 seconds, on Escape twice or when the target loses focus, changes title or moves.

Built-in drawing works locally without an image or key. To ask a vision model to choose the targets, try **“Annotate this chart”** with Live Guide. A model can suggest up to five marks with short labels. Verify the result visually. Named underlines and named marks in a multi-mark scene can follow visible Windows accessibility elements after the drawing finishes. Losing a tracked element clears the scene. Grid, pointer and model coordinates refer to one view and can become stale after scrolling.

### Tools

Expand the bar and choose **Tools**. Select **Watch window** to check one window’s accessible controls once a second for up to five minutes. The indicator reports changed areas and possible error labels. Switching apps, a protected field detected during a scan, locking, stopping or expiry ends observation. There is no background video upload. One-off image requests are separate.

**Live Guide** is a separate, read-only option in Tools. Choose a vision provider, focus a non-sensitive app, then check the window and provider displayed in Tools. Select **Allow Live Guide** for five minutes. Ask “Explain this chart” or “Show me where to start”. SkyGlide checks accessible controls locally and can mark a possible error. For screen questions the selected provider receives the current masked view and request without asking you to approve each image. Every tab in the selected window is in scope. Click **Stop watching**, click **LIVE** on the overlay or press Escape twice to end access. Outside that session, every model image needs individual approval.

**Explain visible changes automatically** is off by default. Select it before starting Live Guide. The first scan establishes a baseline. Later changes to visible control names, positions or sustained changes in the brightness of a region can trigger up to three extra masked images, at least 15 seconds apart. This Tools option pauses while listening, typing or working. The separate local “Explain as I scroll” session allows listening and waits for a pause in speech. An observed title change ends that grant. The same title can represent different content, so keep private tabs out of that window. Cloud charges may apply. Automatic explanations are read-only and silent.

Choose a light or dark panel, cursor speed, a mask, a VS Code project directory or a custom wake phrase. Enable wake mode in **Voice & control**. With no override, “Hey Glide” and “Hey SkyGlide” both work. Hindi and Telugu navigation aliases include “नीचे स्क्रॉल करो”, “గ్రిడ్ చూపించు” and “Chrome kholo”. Actual transcription depends on the installed speech engine and language.

**My routines** stores up to eight shortcuts. Choose **New routine** to add one or select a name to edit it. Use **Remove** and **Save locally** to delete only that routine. Enter a name, then select **Use recent navigation** or enter up to eight supported steps. Review the list before saving. Say “Start” followed by the name. Each step needs manual approval. Typing, clicks, searches and arbitrary programs are excluded. **Forget choices** removes these preferences. Replay the first-use tour from **?**.

**Share a routine** exports a draft as plain JSON. Paste a shared routine and select **Review import** to inspect the list before saving it. Imports cannot add code, new tools or permissions. Here is a complete example.

~~~json
{"format":"skyglide/1","name":"College routine","steps":["Open Notepad","Snap left","Open Chrome","Snap right"]}
~~~

### Offline speech and models

1. The installer includes multilingual Whisper. The portable archive uses Windows speech unless the local decoder and model are installed beside the app. To use your own whisper.cpp server on loopback port 8080 with the /inference endpoint, choose the external server under **Tools → Offline speech**.
   To try a larger recognizer without an API key, use the [optional Whisper Small setup and comparison](docs/speech-models.md). It does not change the default or install a model automatically.
2. **Embedded Whisper or Windows speech:** a recognized final utterance can request a supported action. A draft or uncertain transcript cannot approve anything. In the reviewed plan and guarded Notepad flows, speak the fresh confirmation phrase shown for that specific step. A generic “approve” is not enough. Recognition depends on the microphone and language.
   **External whisper.cpp server:** transcripts are drafts. With the extra navigation checkbox enabled, a wake-prefixed layout, scrolling or grid command can run; external server transcripts cannot approve a pending action. A custom wake phrase replaces the default.
3. For local replies, run a Piper server supporting POST /synthesize on 127.0.0.1 port 5000. Select Piper and enable spoken replies. Unavailable synthesis falls back to Windows speech.
4. For local vision, start Ollama and open the settings page. The download button requests qwen2.5vl:3b or qwen2.5vl:7b from the local Ollama service based on installed RAM. The download needs network access and several GB of storage. The recommendation does not measure GPU memory. Alternatively, load an image-capable model in LM Studio and enter its model ID.

### How fast is it?

For physical measurements, see [device checks](DEVICE-CHECKS.md). Timings in Tools start with software events. They do not measure acoustic onset or the time it takes a display to present a frame.

The [first 0.9 walkthrough with background undo](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49960515712) recorded **15 ms median** and **187 ms p95** for the same scripted commands. With only nine timings, the p95 is the slowest example. This run predates the removal of an extra navigation timer. Results vary by runner.

The [0.8 Windows walkthrough](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49858255893) measured **18 ms median** and **210 ms p95** on the same nine scripted commands. This times the interval from Working to Listening or Next step, excluding voice recognition and final rendering. The run also checked two notes outside a Chrome gallery, a partial speech preview, visual change guards and a button activation with a stationary mouse. The transcript was scripted. Try a physical microphone before relying on interruption timing.

A [0.7 Windows walkthrough](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49826687773) recorded **17 ms median** and **184 ms p95** across nine scripted command types. Each was sampled once, so nearest-rank p95 equals the maximum. The test uses the Windows performance counter rounded to milliseconds. Earlier versions used a coarser clock. This small sample measures workflow processing from Working to Listening or Next step, excluding recognition and rendering. It is not an end-to-end voice benchmark.

| Action | ms | Action | ms | Action | ms |
| --- | ---: | --- | ---: | --- | ---: |
| Snap right | 15 | Open Pictures | 72 | Large icons | 125 |
| Switch to Atlas | 31 | Maximize | 10 | Scroll down | 184 |
| Show desktop | 12 | Restore windows | 17 | Center window | 13 |

A [0.6.1 development run](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49788474106) measured **31 ms median** over nine scripted commands on a hosted Windows desktop. The range was 15–188 ms. The [0.5 run](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49764324892) measured 78 ms. These are individual runs on different machines. Both measure command processing and exclude live recognition, approval, model response and rendering.

Tools shows session-only medians and p95 values for up to 64 samples per metric. It collects timings from the recognizer’s sound-start event to level feedback, first partial and automatic input, plus transcript-to-input, snapshot, first reply text and complete reply times. These events exclude audio hardware delay and final display latency. No timing data is sent to a server.

<details>
<summary>Earlier 0.5 Windows test timings</summary>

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

SkyGlide is an independent Windows controller with a separate Android accessibility app. Its design was inspired by [Skydive](https://openai.com/index/meet-skydive/), [OpenDive](https://github.com/zicojiao/opendive) and [Freefall](https://github.com/walidboulanouar/freefall). The local control path and PC checks also draw on [DeskDive](https://github.com/lymvista/DeskDive). The Joy cursor and voice meter adapt [Joyride](https://github.com/fundotinc/joyride) under its MIT license. See [credits](NOTICE.txt). SkyGlide has no affiliation with those projects.

## Desktop controls

SkyGlide starts as an always-on-top Win32 bar above your real Windows apps. The microphone, live level meter, watch indicator and stop control are drawn with GDI+. The expanded composer uses an embedded WebView2 window. The only browser page is for settings. Close it whenever you like.

- Say **Show buttons** to number up to 60 visible Windows controls in mint. Say **Point to button two**, then **Click that**. Check the label before approving. Each number expires after 16 seconds. If the window, label or location changes, ask for a fresh map. If the app exposes few controls, **Show grid** works by position.
- Named controls use local Windows UI Automation first, including when a model is connected. A missing label can fall back to your chosen vision provider. Ambiguous matches pause for clarification. Numbered buttons always stay local.
- Open **Settings → PC check** to see audio device availability, speech output, UI Automation, the native bar and shortcut registrations. This does not record audio or test speech recognition.
- Click the face on the floating bar or tap the microphone in the expanded panel to start voice navigation. An orange face with open eyes indicates listening; gray resting eyes indicate the mic is off. Hover for hints without taking focus. Choose **Stop** to stop and mute, or **Open** while idle to see the panel.
- Drag the middle of the bar to move it. Right-click it or the system tray icon to open settings. To move SkyGlide to another display, right-click its tray icon on that display and select **Move to this monitor**.
- Press **Ctrl + Shift + comma** for the private settings page. Opening settings from the app pauses listening. Choose **Windows controls**, **Ollama**, **LM Studio**, **Claude**, **OpenAI** or **Gemini**, then **Test connection** and **Save changes**. A model lookup checks access without sending a screenshot or a prompt. It cannot prove that a model accepts images. Click the microphone again when ready.
- Configure the wake phrase, spoken approvals and voice under **Voice & control**. Choose **Appearance** to reduce motion. If a page expires or is refreshed, reopen it from the bar.

### Privacy and storage

The local settings service starts on demand at a random port on 127.0.0.1. Each private link expires after 15 minutes or when you request another. Keep this link private. The page has no desktop control or capture endpoint. The app checks the local host, origin and a session token on settings requests. Close the settings page before using vision. Avoid entering API keys on a shared machine.

Settings persist in the current Windows account under `HKCU\Software\GlideCue`. Saving the active provider key is optional. The app uses Windows DPAPI for saved preferences. With **Remember key** off the key stays in memory until exit and Windows controls are selected on the next launch. Use the selected provider’s **Disconnect** button to switch back to Windows controls and remove the stored key. The settings page can replace a key but never reads it back. A program already running as you may access your data.

## Start on Windows

1. Run the preview installer from the download link above as a standard user. Start SkyGlide from the Start menu. This x64 preview is unsigned. It needs Windows 10 or 11 and [Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
2. Start Chrome or another app. Click the floating Glide icon once. Wait for the listening indicator, then say **Snap right**. The compact bar stays above your work. Its meter follows the volume of your microphone.
3. Say **Open Pictures, then snap left**. Try **Switch to Chrome**, **Maximize**, **Scroll down**, **Show desktop** and **Restore windows**. Use **List windows** if a name is unclear.
4. Say **Show grid** and **Point to number 35**. You can also ask **Where is File?** to locate a visible control. **Click that** proposes the last point for up to 16 seconds. Check the ring before you approve. Click a numbered cell only if its center is over your target.
5. Say **Show controls**, **Compact mode**, **Cancel** or **Stop listening**. Drag the logo or waveform to move the panel. The speaker button enables replies. Use headphones to reduce feedback.

A single microphone starts continuous voice navigation. Low-confidence transcripts cannot approve actions. Tap the microphone again to mute, or type a request in the expanded panel.

### What can run by voice?

| Scope | Examples | Behavior |
| --- | --- | --- |
| Arrange windows | Snap left, center, maximize, minimize, restore, switch to Paint, show desktop, restore windows, task view | Direct in hands-free mode. Restore windows applies to the last group minimized by SkyGlide. |
| Open apps and folders | Open Calculator, Paint, Notepad, Explorer, Downloads, Pictures, Documents, Music, Videos, display settings or sound settings | Predefined destinations only. Installed handlers vary by PC. |
| Navigate | Next tab, previous tab, page down, scroll up, zoom in, reset zoom, next desktop, large icons | Uses the active app. Shortcuts can behave differently outside the intended app. |
| Media | Volume up, volume down, toggle mute, play pause, next track | Sent to Windows. |
| Interact | Click File, double click number 24, type Hello, press Enter, search for sunset photos | Requires review. Approved web searches send the query to Google in your browser. |

Eligible hands-free launches, switches, window changes, media controls, key navigation and scrolling yield to the host and recheck native input before dispatch. The extra 100 ms timer for automatic key navigation and scrolling has been removed. Reviewed actions keep a 380 ms cancellation delay. Speech recognition, app startup and processing add time.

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

| Interaction | SkyGlide 0.12 previews | Current boundary |
| --- | --- | --- |
| Speak or type in one session | Compact microphone overlay, Windows speech recognition and an editable composer | Grid and locally watched button previews can start on a partial result. Desktop input requires a final command |
| Work across apps | Switch windows, arrange a reviewed background window, undo its placement and navigate using local commands | Fixed launch list and up to four navigation steps per spoken instruction |
| Show where to click | Named controls, a grid, a hovering companion, arrows, circles, highlights, underlines and numbered notes | Up to five marks with 48 UTF-16 units per label. Freehand input stays on the whiteboard |
| Respond to screen changes | Local control changes, coarse visual change detection, Live Guide and one-time image review | Active window snapshots, up to six steps, no continuous video feed |
| Interrupt or redirect | Say Cancel to interrupt a sequence. Double Escape cancels and mutes. | Already delivered input cannot be undone by stopping |

## Choose how it sees

Use the sliders icon for settings. For chat and screen help without a paid API, install [Ollama](https://ollama.com/download/windows) and download local weights with `ollama pull qwen2.5vl:7b`. Choose Ollama and test the connection. The model runs on your hardware and needs sufficient disk space and memory. Only enable a vision provider if you are comfortable with the data it receives.

| Mode | What you can try | Data sent |
| --- | --- | --- |
| Windows controls | Open Notepad, Calculator, Settings, Paint, browser or Explorer. Find a label, click, double click, type, scroll, press Tab, use arrows, undo, find or copy. | Uses local UI Automation and Windows speech. No model or API key needed. |
| Ollama | Ask about an error, locate a control on a canvas, or request a short sequence of actions. | Sends images and text to the local Ollama server at 127.0.0.1 port 11434. Install a vision-capable model first, e.g. run `ollama pull qwen2.5vl:7b`. Use local weights for offline processing. |
| LM Studio | Load a local model and select its identifier. | The local OpenAI-compatible server on 127.0.0.1 port 1234 receives the request. The connection check confirms server availability only. |
| Claude | Choose an Anthropic model and enter its key. | Reviewed text or vision requests go to api.anthropic.com. API charges may apply. |
| Gemini | Select Gemini and provide a Gemini API key. Choose an image-capable Gemini model. | Requests go to generativelanguage.googleapis.com. API charges may apply. Use Windows speech output. |
| OpenAI | Ask **What is wrong with this formula?** or **Open the formatting menu and show me the font options.** | A paid API key and image-capable Chat Completions model are needed. Requests go to api.openai.com. Optional Marin speech also sends reply text and may incur charges. The voice is AI-generated. |

Vision sends the visible rectangle of the active window, the request and steps from the same task. Overlapping windows, titles and notifications can appear in the image. Choose **Discard** if you see anything private. All providers require approval for each image outside Live Guide. Drag on the preview to cover details, or use **Undo mask**. A hand-masked image is limited to guidance. Check the exact preview, since custom controls and rapidly changing content can defeat masking. The optional cloud voice sends response text separately. See [Privacy and security](PRIVACY.md) before enabling either feature.

A request to point or explain stays read-only. A request to act proposes one input at a time. Hands-free runs eligible spoken navigation directly. A model task has a six-step limit. Reviews expire after 30 seconds. Pointer movement during model thinking or the short approval countdown cancels the action. The controller checks the target window, visible point or focused element again before input. It cannot guarantee a control is safe. Always inspect the preview. Avoid payments, account changes, credentials, terminal prompts and destructive operations.

The optional **Hey Glide** phrase filters recognized English dictation. It is not speaker verification. Simple launch, scroll and some key commands support **Glide approve**. Hands-free mode or the optional spoken-code setting lets a nearby speaker approve additional steps using two displayed colors. Leave this off around other people. Screen-vision proposals require manual approval. Text-only local plan drafts instead use the reviewed navigation flow: approve each allowed step with the current on-screen control or fresh spoken phrase. Live Guide permits model images for the selected window but cannot act. Always review the target, especially when using the grid.

## Android

The home screen accepts typed commands without setup. Try “5 miles to km” or “Open camera”. Use **Phone tools** for a timer, a map lookup, a calendar draft, launcher app search or the Tide and Reef practice cards. Confirm external requests. A local preference can skip review for typed Camera, Wi-Fi and Settings shortcuts only. Auto tries local commands first. On supported phones with Gemini Nano available, unrecognized typed requests open in Talk as drafts for review.

Tap the **Home microphone** to start repeated recognition turns. Say “Stop” or tap **Stop listening**. Leaving Home, locking the phone, reaching a review or persistent speech errors end the session. There can be gaps between turns and sustained use consumes battery. On-device speech needs Android 12+ and a compatible recognizer. If unavailable, you can opt into your phone’s speech service. Change this choice under **Settings → Home voice**.

**Local model on Android** works with a server you install and run on this phone. Open the model selector, choose **Local server**, select port 11434, 1234 or 8080 and tap **Find models**. Your server must expose OpenAI-compatible `/v1/models` and `/v1/chat/completions` on `127.0.0.1` without a key. Choose a model you trust to run offline. A server can log or forward text.

Choose **Ask** for a text reply or **Draft command** to suggest one supported action, such as opening Wi-Fi settings. Read the preview and tap **Review on Home**. Local drafts require confirmation even with Quick navigation enabled. The model has no direct control over apps. For built-in commands, skip server setup entirely.

**Voice guide** starts from the floating companion. Enable Accessibility, open the app you want help with, tap the companion and choose a language. Select an available listening option and grant microphone access.

| Option | Availability | What happens to speech |
| --- | --- | --- |
| Listen on device until I stop | Android 12+ with a local speech pack | Resumes after silence while the approved window stays safe. |
| Listen on device · 1 min | Android 12+ with an on-device recognizer | Uses the on-device recognizer. If it fails, listening stops. |
| Phone speech service · 30 sec | Android 8+ with a compatible provider | Requests offline recognition. The provider may send audio online. Review the warning and choose **Allow this session** each time. |
| Type a request | Android 8+ | No microphone required. |

Ask to find or mark a visible label, scroll, show headings or display notes in that window. Try “Where is Search?” followed by “Underline it.” Voice guide works without Gemini. The separate **Talk on this phone** feature still needs compatible hardware.

Say **Stop**, tap the meter or companion, or tap the foreground notification. Two consecutive empty turns end the timed modes. Android may stop listening sooner. Switching windows, locking or entering a password field revokes access. Use **One request** to review taps, global actions and other unsupported requests. The main screen shows recent software timings after use.

The speech meter adapts the [Joyride animation](https://github.com/fundotinc/joyride/blob/690d633d5e1e47be00dffb5ea840c455a1f53e9d/kernel/service/src/inc/fun/joyride/skydive/VoiceBars.kt) to recent recognition levels on Android and a single level on Windows. It uses elapsed frame time and rests when silent. See [NOTICE.txt](NOTICE.txt) for the MIT license.


**Settings → Voice setup and speech test** shows whether Android supports on-device recognition and whether the microphone is allowed. On Android 12+ with a compatible local recognizer, **Test local speech** listens for up to 12 seconds in the selected language and reports whether it heard words. Tap **Stop speech check** or leave the screen to stop it. It needs neither Gemini Nano nor Accessibility, never switches to a network recognizer, and does not display or save the test words. It checks recognition, not text-to-speech voices or Gemini Nano. The separate setup idea was inspired by the [Freedive Android guide](https://github.com/LarryWg/freedive/blob/main/docs/ANDROID.md#voice); this implementation is independent.

**Talk on this phone** uses Gemini Nano through Android AICore on [supported devices](https://developers.google.com/ml-kit/genai/prompt/android). Download the model when offered. Ask a typed question, or start a voice conversation with an installed offline recognizer and local voice. Choose English, Hindi or Telugu. Language availability and answer quality depend on the installed components. On-device speech needs Android 12 or later. After starting or resuming a voice turn, wait for **Listening locally**: SkyGlide shows it only after Android reports that the recognizer is ready. The microphone pauses for a reply and resumes automatically. If it can’t start, use the specific recovery message, **Voice setup**, or the typed question field. Say **Stop** when listening, tap **End conversation** or leave the screen. The app keeps up to three recent exchanges in memory during a voice session. Typed-only sessions expire after five minutes. This mode cannot control apps or send messages to a PC.


**Follow headings** on Android 9+ tracks up to three visible headings in the approved app window. Tap the companion, say the command, review it and choose **Allow once**. The ring around your companion shows the session is active. Scrolling clears stale headings and asks Android for fresh ones after a short pause. Tap the companion to stop. The grant lasts one minute. Apps must expose headings to Accessibility.


The Kotlin and Jetpack Compose app runs on Android 8 or newer. Its package ID remains `dev.glidecue` for compatibility. Use a test device. Use a clean device if the old app has a different signing key.

- **On the phone** — Read the disclosure before enabling SkyGlide in Accessibility. Choose Sky, Joy, Ember, Pip, Luna, Bolt, Iris, Astro or Halo. Drag your companion away from controls. Open another app and tap the companion. Speak or type “Find Search” to highlight an exact label or “Tap Search” to activate it. Choose English, Hindi or Telugu for speech. If the recognizer provides alternatives, tap a transcript to correct it. Verify the app and command, then choose **Allow once** within a minute. The service checks the original package and window before acting. Long-press the companion to disable it.
- **Notes on the phone** — Try “Note Check the dates”, “Circle Search” or “Underline Help”. On Android 9 or newer, “Show headings” displays up to three visible headings that the app exposes to Accessibility. Say “Note Check dates next note Confirm venue” to review two cards. Hindi “अगला नोट” and Telugu “తర్వాతి నోట్” also separate notes. Try “Search circle karo” or “Save underline cheyi”. Review the command before allowing it. The temporary overlay clears after 20 seconds or when you scroll away. These commands do not send a screenshot to a model.
- **To Windows** — Pair the devices in system Bluetooth settings. In SkyGlide on Android choose **Connect to Windows**, speak or paste text and select the paired PC. Within 45 seconds, use **Tools → Paired devices → Receive once** on the PC. The text lands in the composer. The PC retains final control. This feature works independently of the accessibility service and requires Bluetooth Classic on both devices.

- **One placement approval** — On the PC choose **Tools → Paired devices**, pick your phone and enable phone review for this session. On the phone select **Review a window move**. Type “Snap left”, “Snap right”, “Maximize” or “Center” on the PC, then choose **Review on phone**. Check the actual target on Windows before deciding on the phone. A changed target, input on the PC or a late approval cancels the move.
- **One text reply** — After a text-only chat, select **Receive reply** on the phone. On the PC choose **Paired devices** again, check the target and open **Send last chat reply**. Review the text and select **Send once**. Only the latest reply up to 800 characters and under five minutes old is eligible. The phone displays it as text. A fresh phone draft can start a follow-up on the PC.

The phone’s speech provider may use a network even when offline recognition is requested. The app requests Internet for optional ChatGPT access and connections to a local model server. Local commands work offline. [Manina](https://github.com/Manina-AI/manina) inspired the separation between locating and acting. SkyGlide uses Android accessibility labels and does not call Manina’s API.

## Review a code change

The optional [source review tool](tools/review_change.py) runs from the root of a trusted Git project with Python 3.10+ and Git. Ask for a JSON object with only two strings, **before** and **after**. Save that response as proposal.json. You choose the tracked source file and the test command independently.

~~~sh
python path/to/SkyGlide/tools/review_change.py sample.py proposal.json --test python -m unittest
~~~

Inspect the diff and test command before typing APPLY. The original block must match exactly once. Failed tests restore the file if nothing else changed it. Tests execute with your account permissions. Only test code you trust. The tool cannot undo other side effects of a test command. No voice or model response can launch this tool through the assistant.

## Build and verify

For Windows, use Python 3.12, Node 22 and a Linux x64 or Windows build host.

```sh
python -m pip install ziglang==0.13.0 playwright
python -m playwright install chromium
node --test tests/engine.test.js
python -m unittest discover -s tests -p test_change.py
python tests/panel.py
python tests/studio.py
python windows/build.py
```

Extract the entire `dist/SkyGlide-Windows-x64.zip`. The Windows build checks the WebviewPy wheel digest. Keep `webview.dll` beside the executable. See [NOTICE.txt](NOTICE.txt).

On Windows with Inno Setup 6, run `./windows/installer.ps1 -UnsignedPreview` after building. For a signed installer, use `-Thumbprint` with a trusted code-signing certificate in the current user's personal store. Verify a signed download with `./windows/verify.ps1 -Path <installer> -Thumbprint <independently-trusted-thumbprint>`. CI checks rejection of an unsigned file and compares installed files with the build. No private certificate is stored in the repository. The optional installed update script checks the newest stable release. Supply an independently verified publisher fingerprint. It checks version, SHA-256, Authenticode and signed product version before installation.

~~~powershell
./windows/update.ps1 -Thumbprint <trusted-publisher-thumbprint>
~~~

Add **-Install** to install a verified update when SkyGlide is closed. There is no background schedule. The updater accepts only stable downloads. A candidate can upgrade to its matching stable version, with the same signature and digest checks used for newer versions. The public preview has no production signing certificate.

For Android, install JDK 21, Gradle 8.11.1, the Android 35 platform and build tools 35.0.0.

```sh
gradle -p android testDebugUnitTest assembleDebug
gradle -p android lintDebug
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose android/build/outputs/apk/debug/SkyGlide-debug.apk
```

The [desktop walkthrough](https://github.com/sivasaiboggu/SkyGlide/actions/workflows/desktop.yml) runs on a disposable Windows runner. It injects transcripts into a throwaway build, drives actual Windows applications and records a synthetic gallery. It checks that the plane follows the pointer, a three-mark scene appears in stages, the pointer stays still during the drawing and the marks disappear on request. The runner also checks immediate drawing with reduced motion. The distributed package contains no test hooks. Browser tests substitute the host and model providers. Hardware speech, Bluetooth, Android accessibility, display scaling and live cloud behavior still need on-device testing.

### Prepare a Store submission

Reserve the application in Partner Center. After building Windows, supply the exact assigned package identity and publisher values on a Windows SDK machine.

```powershell
./windows/store.ps1 -IdentityName $identity -Publisher $publisher -PublisherDisplayName $displayName
```

Submit `dist/SkyGlide-Store-x64.msix` through Partner Center for review. This package is unsigned and intended for submission. CI tests MakeAppx with a disposable fixture identity and deletes that package. There is no public Store listing yet.

### Android release signing

On a trusted signing machine run `gradle -p android testReleaseUnitTest assembleRelease`. Supply your existing keystore outside the checkout. Set `SKY_STORE_PASS` and `SKY_KEY_PASS` through a protected environment. Use a certificate SHA-256 fingerprint from your own records, written as 64 hex characters without separators.

```sh
python android/sign.py android/build/outputs/apk/release/SkyGlide-release-unsigned.apk \
  --store "$KEYSTORE" --alias "$KEY_ALIAS" --fingerprint "$CERT_SHA256" \
  --out SkyGlide-release.apk
```

The script requires Android SDK `apksigner` and `aapt` on PATH or in the same build tools directory supplied via `--tool` pointing to `apksigner`. It checks the signer before moving the file into place. CI checks rejection and successful signing with a disposable key on an unsigned release build. It publishes only the development APK and unsigned installer. Keep production credentials off pull request runners.

### Stage a stable release

Start from a fresh, reviewed checkout on a trusted Windows machine. Build the two packages above before exposing signing credentials. Set `ANDROID_HOME` and provide the signing variables through the protected environment. Supply both certificate fingerprints independently of the build.

~~~powershell
./tools/package-release.ps1 -Thumbprint $windowsPin -Store $keystore -KeyAlias $alias -AndroidPin $androidPin
~~~

The script checks the APK version, application ID, debug flag, Internet permission and signer. It rejects known test identities, signs and verifies the Windows app and installer, and stages the installer, APK and SHA-256 manifest together in a new `dist/0.12.0` folder. It clears the Android password variables after the signing attempt. It never publishes. Review the signer identities and run [physical device checks](DEVICE-CHECKS.md) before promoting a build.


### Mark a visible price (Windows, no key)

With a shopping comparison open in Chrome, Edge or Firefox, say **“Hey SkyGlide, mark down the lowest price.”** Or type **“Mark the lowest price.”** To open the default browser first, say **“Hey SkyGlide, open the browser.”** Opening it doesn't pick a shopping site.

Try it locally: open [the sample comparison page](docs/price-guide-demo.html) from your source checkout in your browser. The Pebble clip lamp should be marked at INR 1,290.

SkyGlide compares **visible, explicitly labeled current prices**, not every number on the page. For example, it can underline `Price: INR 499` beside `Price: INR 899`. An orange SkyGlide pointer points at the winning price and the guide writes the amount on a temporary overlay. The pointer is not your Windows mouse: the guide does not edit the page, move your mouse, click, or buy anything. Screenshots and page text are not sent to a model. No extra service, API key or model download is needed.

Labels must be accessible static text in one foreground browser document; amounts must be unambiguous, in the same currency (INR, USD, EUR or GBP), and use a supported number format. Bare dollar signs, decimal commas, malformed labels, mixed currencies and tied minima cause a refusal. Standalone amounts, explicitly labeled shipping fees, coupons, crossed-out prices, other tabs and off-screen results are **not compared**. If the browser doesn't expose whether a price is crossed out, the guide leaves the page unmarked. This is not a lowest-price search, a quote, or a total including tax or delivery. Stop, physical input, or a moved/changed target clears the mark; it also expires after about five seconds.

### Optional GPT-Live voice (Windows preview)

Offline SkyGlide still needs no API key. To try cloud conversation in this Windows preview, select OpenAI in Settings and save a project key with GPT-Live access. From **Tools → Optional cloud voice → Open Live voice**, choose **Start paid voice only**, or preview one application window and separately approve sharing it. Use **Stop sharing** for video only or **Stop** to end the call. This is a metered API session, not a ChatGPT subscription feature or a fallback for failed local speech. It cannot control your desktop. See [privacy, limitations and validation](PRIVACY.md#optional-gpt-live-voice-and-one-window-guidance-windows-preview).
