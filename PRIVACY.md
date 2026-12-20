# SkyGlide privacy and permissions

## Optional ChatGPT account on Android and Windows

RC9 adds Internet permission on Android. Local commands still work offline. Open **ChatGPT** to choose whether to sign in. SkyGlide opens the system browser for OpenAI authorization using a random loopback port, PKCE, state and a nonce. OpenAI receives account information and a randomly generated installation identifier during registration. The client validates the signed identity before using a plan. The Android app stores its session encrypted with a key in Android Keystore. The Windows helper uses current-user DPAPI. Credentials stay out of the interface.

Starting in RC10, a connected account can be signed in without permission to use a plan. Both apps check for the granted `chatgpt.tokens.use.direct` scope before listing models or asking a question, and again after token refresh. If plan access is off, sign out and reconnect to review permissions. You can always return to local mode. Use [ChatGPT usage settings](https://chatgpt.com/settings/usage) to review limits.

Choose **List available models** to retrieve your account’s catalog from OpenAI. Sending a question uses your selected model, typed text and account authorization. Each request is independent and sets `store: false`. OpenAI’s service terms, processing and usage limits still apply. This feature sends no audio, desktop titles, screen content, local command history or Bluetooth data. Answers display as plain text and cannot execute commands. Cloud Live voice and third-party vision settings are separate.

**Sign out** requests revocation and clears the local tokens. If the service cannot confirm revocation, review connected apps in ChatGPT Settings. SkyGlide retains the client registration and an account identifier for reconnecting. **Use another account** after sign-out forgets those locally. The random host ID remains. Closing the panel does not sign you out.


The app starts muted by default. In Tools you can opt into read-only listening or voice standby on launch. Choose Microphone off and save to return to muted startup. The independent Windows installer option adds a per-user Startup shortcut. You can disable it in Windows Startup Apps or deselect it on reinstall.

**Voice standby** leaves the mic on and uses local speech recognition even before the wake phrase. Speech can be processed in memory while the bar displays STANDBY. Unaddressed standby transcripts do not go to chat, history or a model provider. A recognized wake phrase enables hands-free navigation for 15 seconds, including speech from other people or a playback device. The stricter per-request wake setting still applies when enabled. Reviews, conversations and window sessions have separate deadlines. Say **Go to sleep** to return to standby from navigation, or **Stop listening** to mute for this session. The launch preference persists. Use **Windows controls** for built-in navigation without a vision provider. Say **Stop listening** or press **Esc twice** to stop and mute. Closing a browser settings tab leaves the native bar running. Quit from the tray menu to end the process.

## What leaves the app

| Feature | Destination | User control |
| --- | --- | --- |
| Built-in commands | Built-in Whisper or Windows speech and desktop APIs | Turn the microphone on or off. Opening apps or web searches can make their own connections. |
| OpenAI vision | The approved image, request and previous actions for that task go to api.openai.com | Outside Live Guide, share once or discard within 30 seconds. |
| Navigation drafts | The bundled intent model runs in the app. An optional text-only Qwen fallback sends just an explicitly prefixed request to Ollama on 127.0.0.1:11434. No images, history or keys. | Opt in separately for the session. A local server can log or forward text. Each supported step needs approval; Stop discards pending work. |
| Ollama vision | The same inputs go directly to the local Ollama service on port 11434 | Use a local model and check how your server handles data. Individual review applies outside Live Guide. |
| whisper.cpp and Piper | Microphone clips of up to 15 seconds go to 127.0.0.1 port 8080. Spoken text goes to port 5000 if Piper is selected. | These services are optional. Use trusted processes on your PC. Check their logging and network settings. |
| LM Studio | Reviewed requests go to 127.0.0.1 port 1234 | Use a trusted local model server. |
| Claude | Approved requests and the Anthropic key go to api.anthropic.com | Review each chat turn and approve images individually outside Live Guide. |
| Local model download | The app sends the recommended model name to Ollama. Ollama fetches the weights. | Click Download explicitly. The RAM check runs locally. |
| Gemini | Approved image and task context or reviewed text go to generativelanguage.googleapis.com | Use a dedicated Gemini key. No OpenAI voice requests use this key. |
| Live Guide | During the grant, a screen request can send the current masked image and task to the selected provider without another image review | Opt in for one window for up to five minutes. This session is read-only. |
| Ask and Follow up | Only the text in the review and a fixed assistant instruction go to the selected model | Each turn requires a click. Follow up can include up to three completed exchanges from the last five minutes. No screenshot or desktop action is attached. |
| Watch window | Local UI Automation queries on one foreground window, with names and positions summarized by region | Start explicitly in Tools or use a voice review. Stop at any time. No periodic screenshot or model request. |
| Screen ink | Built-in drawing reads window geometry, the pointer and any requested control labels locally. Model-generated marks use the vision flow above. | Drawings accept no clicks and send no keystrokes. The note is visible on screen and in screen recordings. Use “Clear annotations” to remove it. |
| Downloads preview | Local filenames only | Up to 100 ordinary file names are categorized in memory. No file content is read and nothing is moved. |
| Optional Marin speech | Spoken reply text goes to OpenAI separately | Turn off Marin in Voice & control for Windows speech output. |
| Connection test | The configured model name and, for OpenAI, Claude or Gemini, the selected provider’s key | No image or chat prompt is needed for the model lookup. |
| Web search | The approved query opens in Google through your browser | Review the query before approving. |

Capture uses the visible desktop rectangle. SkyGlide attempts to cover Windows password fields, overlapping windows and your chosen fixed region before JPEG encoding. These checks depend on the app and Windows accessibility metadata. New notifications, custom controls and readable titles can still appear. Drag on a preview to add opaque masks before sharing. The preview and outgoing image use the same JPEG. Manual masks apply to that frame only and limit the reply to guidance. A screenshot is created in memory **before** a provider preview. Hiding an unrelated window name from request metadata does not hide it in pixels. Clear private content first. If you do not want any image capture for vision, choose Windows controls.

Local side notes display plain text on the desktop. They need no image. A request to summarize a window uses the selected vision provider and the image permissions described above. The cards are click-through and may appear in recordings. Partial speech previews only point. During local Watch, SkyGlide reuses the current scan’s button and link positions with hashed labels to preview exact matches. Only hints from the last 1.35 seconds are eligible. They are discarded on revocation and never authorize input. This feature makes no extra image or provider requests. The separate button activation command requires manual approval and rechecks the accessible element before invoking it.

The voice command **Explain as I scroll** needs a fresh on-screen phrase. It allows automatic images while listening only with Ollama or LM Studio. Only use trusted local models and servers. Stopping the microphone ends that grant. The Tools version pauses automatic images while listening. Neither version records continuous video.

The optional automatic mode uses changes to visible Windows controls and sustained changes in regional brightness to trigger at most three additional masked images per grant. The first scan sends nothing. Only with this additional permission, the app also samples the visible window rectangle at 48 × 36 pixels locally. It excludes the selected privacy strip, skips the sample when additional masks are needed and clears the pixel buffer after computing 108 coarse brightness values. The baseline lasts for the grant. This is a change detector, so small text changes may be missed and unrelated motion may trigger an update. Updates are at least 15 seconds apart. Title changes observed during the grant end access. A tab with the same title can still be in scope. Read-only explanations do not authorize input.

SkyGlide excludes several common password managers and Windows credential apps by executable name and rejects unknown process identities in the capture and input paths. This list cannot cover every sensitive app, browser tab or custom password field.

Live Guide uses the same capture and automatic masks. It skips manual preview, so hand-drawn masks are unavailable. Avoid sensitive windows and background speech. All tabs in the selected window are included. The LIVE indicator on the compact overlay ends sharing when clicked. When in doubt, press Escape twice. A call already sent cannot be recalled. Provider terms and charges apply.

Watch lasts up to five minutes. Switching to another application, locking, expiry or stopping revokes the grant. A scan already in progress can finish, but a revoked result is discarded. The watch indicator summarizes changes and keyword matches. It is not a guarantee that the screen is safe. A new tab inside the same window remains in scope.

## Local voice input

The installer bundles a multilingual whisper.cpp model. Built-in recognition processes short clips on the PC. A provisional transcript can cancel work or preview a target. Only a final recognition can request an action. Choosing a specific microphone stores its endpoint ID in your local encrypted preferences. Its name and ID are never attached to a provider request. The selected device must be available to start that built-in session. A session cannot silently change to another microphone. The Windows and external recognition options use their own default inputs.

## Conversation, reading and background windows

Natural Windows follow-ups reuse only recent local navigation or a label in the same window. With a local server selected, a general question can offer TALK. The first question is sent only after voice confirmation and uses no screen image.

**Test microphone** uses the selected built-in or Windows recognizer in English for three phrases or 30 seconds. Test results are isolated from command execution and model requests. SkyGlide keeps only the match count and software event timings in memory after the check. Locking the session clears them.

**TALK** starts a five-minute microphone session by default. **Talk until I stop** explicitly extends local conversation for this session only. Stop listening, locking, a settings change or a microphone error ends it. Recognized questions and up to three recent conversation pairs go to the configured local service on port 11434 or 1234 without individual send prompts. Built-in Whisper or Windows speech handles recognition. Windows speech provides playback. The local service can log or forward requests. Audio pickup from speakers and nearby people is possible. Talk mode does not request screenshots, run desktop actions or add turns to the regular chat history. Ending it clears the session context and stops the microphone. Requests already delivered to the server cannot be recalled.

**READ** is a separate five-minute permission. Short UI Automation text excerpts appear directly over the desktop. SkyGlide skips edit and password elements and suppresses the cards if the password or overlap check fails. Excerpts stay in native memory and can be visible to others. There is no semantic secret detector. Use only public material. Stop by tapping READ before opening confidential content.

A reviewed background scroll uses the pane identity and scroll percentage only. SkyGlide never reads its document text for this operation. Background window placement stores the last twelve verified window titles, identities and rectangles in memory for undo. Locking Windows clears them. The operation can reposition a window without activating it, and the newly exposed area may be visible to others.

## Android and Bluetooth

**Home and Phone tools** handle commands locally. Only the app chooser reads launcher names and package identities, to let you select an app. Another app can receive a map or search query, timer or calendar draft after confirmation and may use the network. Quick navigation skips confirmation only for typed or shortcut requests for Camera, Wi-Fi or Settings. Android stores this switch locally. The home mic uses repeated on-device recognition turns until Stop, leaving the activity, locking or a recognizer failure. Nearby speech can be recognized. No microphone starts on launch.

**Voice guide** starts a microphone foreground service from a visible review screen. On supported Android 12+ devices, **Listen on device** uses only the local recognizer for up to 60 seconds. The separate **Listen on device until I stop** option repeats local turns through silence within the approved window. **Phone speech service** is a separate choice on Android 8+ for up to 30 seconds. Each session requires an extra confirmation. SkyGlide requests offline recognition, but the provider can transmit audio for processing under its own privacy policy. SkyGlide does not switch providers automatically or save the choice. The meter can show partial words over your app. Other people nearby can see the words and give requests. Partial speech can stop listening but cannot trigger a desktop or app action. Final speech is limited to scrolling, locating and marking labels, headings and temporary notes. Switching apps, loss of the selected window, password focus or locking stops the session. The microphone notification and companion also provide stop controls. No background startup is configured.

The guide retains the last successful local direction or named control for up to 20 seconds within a session. It stores up to 64 durations per provider and timing metric in process memory. The timing history contains no recordings, text or window identifiers. Clear the timings in SkyGlide or stop the app process.

**Talk on this phone** uses on-device recognition and offline speech voices. The system may download Gemini Nano after you request it. The app sends bounded text context to the device model. This mode uses neither Bluetooth nor accessibility commands. Voice sessions resume after silence and replies. Leaving, clearing or ending the conversation clears the buffer. Typed-only sessions also clear after five minutes. The separate Android command recognizer may use a network.

Follow headings grants up to one minute of local access to headings exposed by the approved window after scrolling. A ring identifies the active session. Switching apps, focusing a password field, locking or tapping the companion ends it.

The selected avatar and speech language stay in local Android preferences. Enabling the accessibility service permits inspection of visible controls in the selected app. It skips nodes marked as password fields. Notes and visible heading excerpts stay in a temporary overlay on the phone. Never display sensitive text in an overlay. Android commands expire after one minute and are checked against the original package and window. For individual reviewed requests, the phone’s speech provider can send audio online.

The Bluetooth draft feature works without enabling Accessibility. Choose an already paired computer. Android advertises a temporary RFCOMM service for one draft and checks the connecting device against your selection. Windows requests Bluetooth authentication and encryption. Keep both devices under your control. Anyone who can use a paired device may be able to offer or receive a draft. Never send secrets. Leaving the Android activity cancels a pending offer. Transfer cannot recall delivered text. Incoming text is editable and cannot grant approval.

Window placement approvals and reply handoff use separate temporary Bluetooth services. Approval transmits a placement name and random single-use challenge, without an app title or image. A phone decision expires within 20 seconds of the prompt and is tied to one pending move. Only the PC can arm input. A reply handoff transmits the single previewed text to the selected phone, where it clears when the activity stops. Check the paired device identifier on both screens.

## Settings and review

The local settings service uses a random loopback port, an expiring link, a session token, and host and origin checks. Keep the link private. The page has no desktop-input route. Saved preferences stay in the Windows user profile under the original GlideCue registry key. Saving an API key is optional. Windows DPAPI protects the saved data for that user. A process running as that same user may still access it.

The full Windows installer includes a CPU-only Qwen navigation model. It receives one short navigation request through a local process pipe, without audio, images, account credentials or history. It does not open a network connection and cannot run a command. Stop cancels a pending draft. The explicit Ollama option uses your separate local server under its own settings.

Whiteboard content is held in memory and clears on lock or history deletion. Exported routine JSON is plain text and can reveal app choices. Inspect shared steps before saving. Tools stores offline voice options, the selected mask, wake phrase, pointer companion, panel appearance, project directory and reviewed routines separately under Personal using Windows DPAPI. **Forget choices** deletes those saved choices. History, timing samples, recent navigation and undo records are session data. A separate tour flag remembers dismissal. Removing the program does not remove user settings. Clear choices and disconnect before uninstalling if you want these removed.

The provider’s **Disconnect** button switches to Windows controls and removes the configured key. Quitting clears session-only keys. Locking clears recent commands and pauses work but does not disconnect the provider or erase a remembered key. Direct dictation is masked in session history. The active request and review can still show text.

The app checks the active window and reviews model-generated actions individually. Review cannot reliably determine whether a button, link, field or web page is trustworthy. A nearby person or speaker may issue commands or read a visible approval code. Use the typed composer with the mic muted in shared spaces. Do not use desktop automation for passwords, payments, sensitive documents or irreversible changes. Stopping cannot retract an action or network request that has already been sent.

## Release checks

GitHub build attestations since 0.10 verify workflow origin. Windows CI creates unsigned preview binaries. APKs are development-signed. A checksum from the same download can detect corruption but does not establish publisher identity. Only trust signed releases from a publisher you can verify independently. The verification script refuses unsigned files. Running the optional update script contacts GitHub for stable release metadata and downloads. It requires a publisher fingerprint from a separate trusted source and rejects prereleases.

The hosted desktop walkthrough uses synthetic content and a simulated lock notification. Tests do not replace an independent security assessment, real lock and unlock testing, microphone and Bluetooth trials, or a live provider account. See the [roadmap](ROADMAP.md) for outstanding validation.

### Optional GPT-Live voice and one-window guidance (Windows preview)

Offline recognition is unchanged: it never switches to GPT-Live when a microphone or model fails. In **Tools → Optional cloud voice**, opening the local browser page does not capture audio, share a window, or call OpenAI. It pauses SkyGlide’s local capture and command execution. Configure an OpenAI project key in Settings only if you want this mode; there is no subscription or API key requirement for offline use.

**Start paid voice only** permits the browser microphone and creates one metered GPT-Live 1.2 session. For visual help, **Preview one window** opens the browser picker; the preview stays on your PC. Review all visible content, including private information: unlike the separate masked snapshot feature, this live window is **not redacted**. Only **Start paid voice and share this window** sends the selected window and microphone. The preview rejects entire monitors, tabs, camera and system audio. **Stop sharing** drops only video. **Stop**, closing or hiding the tab, the two-minute call limit or the global SkyGlide stop ends local capture. Keep the voice tab visible beside the selected window. A system lock, native stop or loss of the SkyGlide process revokes the page via its local heartbeat; detection is not instantaneous. Previewing an unshared window times out after 45 seconds.

The native broker listens only on a random loopback port, checks the exact host, origin and expiring invitation, and accepts one offer per opening. Windows keeps the project key out of the browser and sends it only to the fixed OpenAI session endpoint over HTTPS, without redirects. The peer connection carries media; there are no cloud desktop actions, backend tools, camera inputs or automatic reconnections. SkyGlide has no local recording or transcript log for this mode. OpenAI receives any shared media and applies its API data policies; the session requests `store: false`. Opening a connection may incur initialization charges even if it fails to finish. Check your project's billing and access first.

Protocol references: [WebRTC](https://developers.openai.com/api/docs/guides/voice-webrtc?api=live), [Live session API](https://developers.openai.com/api/reference/resources/live/methods/create/). Automated local-media tests use two browser peers and no provider key. A paid account and physical Windows hardware are not covered by those tests.
