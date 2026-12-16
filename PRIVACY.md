# SkyGlide 0.4 for Windows

The app starts muted. Use **Windows controls** for built-in navigation without a vision provider. Say **Stop listening** or press **Esc twice** to stop and mute. Closing a browser settings tab leaves the native bar running. Quit from the tray menu to end the process.

## What leaves the app

| Feature | Destination | User control |
| --- | --- | --- |
| Built-in commands | Windows speech and desktop APIs | Turn the microphone on or off. Opening apps or web searches can make their own connections. |
| OpenAI vision | The approved image, request and previous actions for that task go to api.openai.com | Each preview expires in 30 seconds. Share once or discard. |
| Ollama vision | The same inputs go directly to the local Ollama service on port 11434 | Use a local model and check how your server handles data. There is no per-image prompt for Ollama. |
| Optional Marin speech | Spoken reply text goes to OpenAI separately | Turn off Marin in Voice & control for Windows speech output. |
| Connection test | The configured model name and, for OpenAI, the API key | No image or chat prompt is needed for the model lookup. |
| Web search | The approved query opens in Google through your browser | Review the query before approving. |

Capture uses the visible desktop rectangle, so overlapping windows, notifications and readable titles can be included. A screenshot is created in memory **before** the cloud preview. Hiding an unrelated window name from request metadata does not hide it in pixels. Clear private content first. If you do not want any image capture for vision, choose Windows controls.

## Settings and review

The local settings service uses a random loopback port, an expiring link, a session token, and host and origin checks. Keep the link private. The page has no desktop-input route. Saved preferences stay in the Windows user profile under the original GlideCue registry key. Saving an API key is optional. Windows DPAPI protects the saved data for that user. A process running as that same user may still access it.

**Disconnect OpenAI** switches to Windows controls and removes the configured key. Quitting clears session-only keys. Locking clears recent commands and pauses work but does not disconnect the provider or erase a remembered key. Direct dictation is masked in session history. The active request and review can still show text.

The app checks the active window and reviews model-generated actions individually. Review cannot reliably determine whether a button, link, field or web page is trustworthy. A nearby person or speaker may issue commands or read a visible approval code. Use the typed composer with the mic muted in shared spaces. Do not use desktop automation for passwords, payments, sensitive documents or irreversible changes. Stopping cannot retract an action or network request that has already been sent.

## Checks for this build

The [Windows walkthrough](https://github.com/sivasaiboggu/GlideCue/actions/runs/49756207047) exercised the native bar, window placement, numbered controls, approval, rejection of an incorrect origin or token, malformed settings, dummy key storage and removal, and the session-lock handler via a simulated Windows notification. [Automated checks](https://github.com/sivasaiboggu/GlideCue/actions/runs/49756207035) covered provider payloads, preview rejection, a changed target, manual image approval, wake filtering and command search with simulated providers.

This is an unsigned alpha. The review did not include an independent audit, a physical lock cycle, live microphone accuracy, a live provider account or a full range of Windows display configurations.
