# SkyGlide development status

The current source is a development preview. The version numbers below describe goals. A Windows build, debug APK or successful automated test does not establish production readiness.

| Milestone | Available for testing | Next acceptance check |
| --- | --- | --- |
| 0.6 · Conversation | Windows command grammar, uncertain transcript review, speech hypotheses, silence endpointing, interruption and replacement, local navigation aliases, streamed text replies and reviewed follow-ups, optional OpenAI speech | Test with real microphones, speakers and code-switching. Add a multilingual local recognizer and a low-latency duplex provider with echo cancellation. |
| 0.7 · Vision | Read-only Live Guide with OpenAI, Gemini or Ollama, time-limited window observation via UI Automation, control changes in nine areas, error hints, pointer labels, redacted image review with hand-drawn masks | Add opt-in window-only pixel capture with reliable occlusion handling and verified postconditions for more actions. |
| 0.8 · Guidance | Hovering paper plane, click ripples, up to five temporary local or model-guided notes, underlines, arrows, circles, rectangular highlights, tour, edge docking, speed and panel theme | Test mixed-DPI displays, annotation placement on dense layouts, pen input, optional sounds and low-power rendering. |
| 0.9 · Memory and routines | Up to eight encrypted custom routines, a project folder, built-in layouts, Downloads preview, window placement checks between steps and layout undo | Add meeting preparation with reviewed calendar access. Build reversible file operations, cited research, PDF-to-slide export and an approved code-diff workflow with tests. |
| 1.0 · Release | Direct preview downloads, per-user installer, checksum and install checks, certificate-based signing and verification scripts | Independent security review, trusted production signing, verified update delivery, rollback and device coverage. |
| 1.1 · Android | Compose app, four draggable avatars, speech alternatives, local accessibility commands, highlighting and one Bluetooth draft at a time | Test actual phones and Windows Bluetooth adapters. Design explicit, expiring grants before adding remote approvals, audio streaming, conversation handoff or file transfer. |

## Measuring a build

Use a clean non-sensitive Windows session. Note the CPU, OS build, display scale, speech pack, microphone, model and number of samples. Keep the hosted walkthrough's command-only results separate from live tests. For a physical voice test, use an external recording of the audible command and visible app result. Report median and 95th percentile across repeated trials and include failed or cancelled trials separately.

| Proposed target | Measurement boundary |
| --- | --- |
| Mic feedback under 30 ms | Physical audio onset to the first painted change in the meter |
| First partial under 250 ms | Speech onset to the first readable hypothesis |
| Capture under 15 ms | Frame acquisition alone, with redaction and encoding timed separately |
| Command under 50 ms | Final local instruction to native dispatch |
| Takeover under 50 ms | Physical input to cancellation of pending work |
| Simple voice action under 500 ms | End of speech to visible app response |
| 60 FPS | Delivered frames while the overlay animates |
| Idle CPU below 1% | Muted, watch off, no active task for five minutes, including WebView processes |

## Demo checklist

1. Use a disposable project with no private files. Save its folder in Tools.
2. Say “Open my project in VS Code”. Check the path and allow once.
3. Snap left, open Chrome and snap right. Open the documentation yourself.
4. With a test error in view, request an explanation and inspect the image before sharing it.
5. Interrupt with “Wait”. Confirm the previous task has stopped. Request a circle or arrow and check that the physical pointer stays put.
6. Test the emergency shortcut while a step is pending. Confirm that the microphone turns off and no later step runs.

Automated patch application and a live microphone recording are still outstanding. Label scripted transcripts clearly in public demos.
