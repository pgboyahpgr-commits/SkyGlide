# SkyGlide and Skydive

SkyGlide is an independent MIT-licensed Windows assistant and Android companion, not a port of Skydive. The goal is to keep the parts that make the interaction useful: talk or type, see what will happen, correct it while it is pending, and stop. It does not promise the same model, speed, or app coverage.

## What each platform does

| Capability | [OpenAI Skydive](https://openai.com/index/meet-skydive/) | SkyGlide Windows | SkyGlide Android |
| --- | --- | --- | --- |
| Voice and text | OpenAI documents switching between speech and typing during a session, with live audio and desktop video. | Bundled Whisper on supported x64 PCs or Windows speech. Built-in navigation uses a fixed command set. Optional local conversation is separate from app control. | On-device or phone-provided speech is selected explicitly; the new Focus flow has its own on-device-only English speech option. |
| Seeing and explaining | Live desktop video plus an overlay for instructions and drawings. | Local UI Automation, a visible overlay and a scoped Live Guide. The optional image path shares approved, masked snapshots with the selected provider. It is not a continuous desktop video feed. | The separate Voice guide can highlight accessible controls with permission. Focus needs neither Accessibility nor a screen capture. |
| Acting and steering | OpenAI describes navigating apps, visibly carrying out requests, taking guidance mid-task and stopping on demand. | The source adds two to four reviewed navigation steps, with the remaining plan visible. Revising a pending step replaces its approval. Stop cancels pending work, not an action already sent. | The source adds an editable in-memory Focus card and a separate handoff to Android's Calendar editor. The user saves or discards in Calendar; SkyGlide cannot confirm the outcome. |

The reviewed plan and Focus card are source changes, not features of the existing RC3 downloads. Windows does not offer unrestricted model-driven clicks, shell execution, or a guarantee that every app exposes usable controls. Android's calendar handoff does not create an event in the background or operate another app's private fields.

## Architecture

- **Windows:** Switchable speech recognition or typed text feeds the plan parser in `ui/engine.js`. The controller in `ui/app.js` shows each step, clears stale approvals on revision, and sends only reviewed navigation through the Windows host. The launch and placement paths check the resulting window or layout; scroll and zoom can report dispatch, not what the app did with it. [Microsoft UI Automation control patterns](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-control-patterns-overview) explain why supported actions depend on what each control exposes.
- **Android:** `FocusPlan.java` handles the bounded plan and revision; `FocusActivity.kt` handles review, optional speech and the editable calendar handoff. No model or permission is needed for the typed plan. Voice uses [Android on-device recognition](https://developer.android.com/reference/android/speech/SpeechRecognizer#createOnDeviceSpeechRecognizer(android.content.Context)) when supported, without falling back to network dictation. The handoff uses the [calendar insert intent](https://developer.android.com/guide/components/intents-common#AddEvent), not direct calendar writes.

## Sources and reuse

- [Mobilerun Portal](https://github.com/droidrun/mobilerun-portal) is an Android Accessibility service with visible highlights. The upstream [license](https://github.com/droidrun/mobilerun-portal/blob/main/LICENSE) is AGPL-3.0-or-later. The feedback pattern is a reference; this change does not bundle its code, remote-control servers or permissions.
- [Freefall (walidboulanouar)](https://github.com/walidboulanouar/freefall) lists an unsigned Windows preview; [Glide (kendrekaran/freefall)](https://github.com/kendrekaran/freefall) and [OpenDive](https://github.com/zicojiao/opendive) document macOS interaction. Their respective MIT licenses allow source reuse with notices; the comparison does not imply a dependency. OpenDive's visible pointer, captions and takeover controls are useful design references, not a Windows implementation.
- [DeskDive](https://github.com/lymvista/DeskDive) offers a Windows build under MIT or Apache-2.0. Its linked demo timings describe its own Linux X11 setup, not Windows or end-to-end voice latency. Audit third-party notices separately before incorporating any source or assets.

## Device acceptance

- **Windows:** With the mic muted, type “Walk me through opening Notepad then snapping it right.” Verify both steps appear before anything runs. Approve Notepad, change the pending step to “Snap left,” approve it, and verify placement. Repeat with speech and try the old approval phrase. Try switching apps, a failed launch, and Stop before the second step; none should advance the plan.
- **Android:** Type “Focus on database revision for 25 minutes,” revise the duration, then keep the card. Check Calendar's prefilled title and times and verify that discarding produces no event. Test missing calendar and speech services, microphone denial, and leaving the screen during recognition on real hardware.
- **Measurements:** SkyGlide's earlier [hosted Windows recording](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49960515712) reported a 15 ms median across nine scripted navigation commands, from the working state to the next state. That excludes voice recognition and screen presentation and is not a measurement of these new flows. An automated source, emulator or hosted desktop test cannot establish physical mic latency, acoustics, Bluetooth reliability or usability across Windows apps. Record those separately following [Device checks](DEVICE-CHECKS.md); don't infer them from Skydive or the alternatives.
