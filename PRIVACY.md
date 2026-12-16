# SkyGlide 0.6.2 preview

The app starts muted. Use **Windows controls** for built-in navigation without a vision provider. Say **Stop listening** or press **Esc twice** to stop and mute. Closing a browser settings tab leaves the native bar running. Quit from the tray menu to end the process.

## What leaves the app

| Feature | Destination | User control |
| --- | --- | --- |
| Built-in commands | Windows speech and desktop APIs | Turn the microphone on or off. Opening apps or web searches can make their own connections. |
| OpenAI vision | The approved image, request and previous actions for that task go to api.openai.com | Outside Live Guide, share once or discard within 30 seconds. |
| Ollama vision | The same inputs go directly to the local Ollama service on port 11434 | Use a local model and check how your server handles data. Individual review applies outside Live Guide. |
| Gemini | Approved image and task context or reviewed text go to generativelanguage.googleapis.com | Use a dedicated Gemini key. No OpenAI voice requests use this key. |
| Live Guide | During the grant, a screen request can send the current masked image and task to the selected provider without another image review | Opt in for one window for up to five minutes. This session is read-only. |
| Ask and Follow up | Only the text in the review and a fixed assistant instruction go to the selected model | Each turn requires a click. Follow up can include up to three completed exchanges from the last five minutes. No screenshot or desktop action is attached. |
| Watch window | Local UI Automation queries on one foreground window, with names and positions summarized by region | Start explicitly in Tools. Stop at any time. No periodic screenshot or model request. |
| Screen ink | Built-in drawing reads window geometry, the pointer and any requested control labels locally. Model-generated marks use the vision flow above. | Drawings accept no clicks and send no keystrokes. The note is visible on screen and in screen recordings. Use “Clear annotations” to remove it. |
| Downloads preview | Local filenames only | Up to 100 ordinary file names are categorized in memory. No file content is read and nothing is moved. |
| Optional Marin speech | Spoken reply text goes to OpenAI separately | Turn off Marin in Voice & control for Windows speech output. |
| Connection test | The configured model name and, for OpenAI or Gemini, the selected provider’s key | No image or chat prompt is needed for the model lookup. |
| Web search | The approved query opens in Google through your browser | Review the query before approving. |

Capture uses the visible desktop rectangle. SkyGlide attempts to cover Windows password fields, overlapping windows and your chosen fixed region before JPEG encoding. These checks depend on the app and Windows accessibility metadata. New notifications, custom controls and readable titles can still appear. Drag on a preview to add opaque masks before sharing. The preview and outgoing image use the same JPEG. Manual masks apply to that frame only and limit the reply to guidance. A screenshot is created in memory **before** a provider preview. Hiding an unrelated window name from request metadata does not hide it in pixels. Clear private content first. If you do not want any image capture for vision, choose Windows controls.

Live Guide uses the same capture and automatic masks. It skips manual preview, so hand-drawn masks are unavailable. Avoid sensitive windows and background speech. All tabs in the selected window are included. The LIVE indicator on the compact overlay ends sharing when clicked. When in doubt, press Escape twice. A call already sent cannot be recalled. Provider terms and charges apply.

Watch lasts up to five minutes. Switching to another application, locking, expiry or stopping revokes the grant. A scan already in progress can finish, but a revoked result is discarded. The watch indicator summarizes changes and keyword matches. It is not a guarantee that the screen is safe. A new tab inside the same window remains in scope.

## Android and Bluetooth

The selected avatar and speech language stay in local Android preferences. Enabling the accessibility service permits inspection of visible controls in the selected app. It skips nodes marked as password fields. Android commands expire after one minute and are checked against the original package and window. Speech recognition uses the phone’s configured provider, which can send audio online.

The Bluetooth draft feature works without enabling Accessibility. Choose an already paired computer. Android advertises a temporary RFCOMM service for one draft and checks the connecting device against your selection. Windows requests Bluetooth authentication and encryption. Keep both devices under your control. Anyone who can use a paired device may be able to offer or receive a draft. Never send secrets. Leaving the Android activity cancels a pending offer. Transfer cannot recall delivered text. Incoming text is editable and cannot grant approval.

## Settings and review

The local settings service uses a random loopback port, an expiring link, a session token, and host and origin checks. Keep the link private. The page has no desktop-input route. Saved preferences stay in the Windows user profile under the original GlideCue registry key. Saving an API key is optional. Windows DPAPI protects the saved data for that user. A process running as that same user may still access it.

Tools stores the selected mask, wake phrase, pointer companion, panel appearance, project directory and reviewed routines separately under Personal using Windows DPAPI. **Forget choices** deletes those saved choices. History, timing samples, recent navigation and undo records are session data. A separate tour flag remembers dismissal. Removing the program does not remove user settings. Clear choices and disconnect before uninstalling if you want these removed.

**Disconnect OpenAI** or **Disconnect Gemini** switches to Windows controls and removes the configured key. Quitting clears session-only keys. Locking clears recent commands and pauses work but does not disconnect the provider or erase a remembered key. Direct dictation is masked in session history. The active request and review can still show text.

The app checks the active window and reviews model-generated actions individually. Review cannot reliably determine whether a button, link, field or web page is trustworthy. A nearby person or speaker may issue commands or read a visible approval code. Use the typed composer with the mic muted in shared spaces. Do not use desktop automation for passwords, payments, sensitive documents or irreversible changes. Stopping cannot retract an action or network request that has already been sent.

## Release checks

Windows CI creates unsigned preview binaries. APKs are development-signed. A checksum from the same download can detect corruption but does not establish publisher identity. Only trust signed releases from a publisher you can verify independently. The verification script refuses unsigned files.

The hosted desktop walkthrough uses synthetic content and a simulated lock notification. Tests do not replace an independent security assessment, real lock and unlock testing, microphone and Bluetooth trials, or a live provider account. See the [roadmap](ROADMAP.md) for outstanding validation.
