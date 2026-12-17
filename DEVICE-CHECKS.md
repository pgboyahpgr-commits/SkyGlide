# Device checks for SkyGlide

Use test documents and a separate device profile. Record the build, hardware, OS, display refresh rate, recognizer, language, audio route and model. Repeat each interaction at least 30 times. Publish sample counts and failed attempts alongside median and p95. Keep cold starts separate.

## Windows

1. Start one instance with the microphone off, close Tools and end any observation or drawing. Wait one minute. Run `./windows/measure-idle.ps1` in PowerShell. It samples CPU times for the SkyGlide process tree, including WebView children, over five minutes. It rejects a changed process list and reports a percentage of total machine capacity. Short-lived processes between samples may be missed.
2. Turn on Windows speech and use a headset. In Talk, ask a question and interrupt midway. Try a correction in each installed language and with the wake phrase enabled. Repeat with speakers. Count false interruptions, missed words, accidental responses to the synthesized voice and the delay until playback actually stops. A spoken desktop instruction in Talk must never control an application.
3. Record audio and the display together with an external high-speed camera or synchronized capture. Compare audible onset with the first painted meter change and readable partial, and the end of speech with the first visible app response. Use Tools for software event timings. The first speech request is a queue event, not audible output.
4. With two visible windows, review a background move. Resize the target before approving. Check that the move is cancelled. Repeat without changing the window, then undo. Check the foreground window and mouse position throughout.
5. In READ, scroll through a public document. Test app switching, expiry, password focus, overlap, title changes and locking. Verify that cards disappear when access ends. Check that no model is required.

## Android

Use a dedicated test phone. Open SkyGlide and interact with its companion and command review screen. With Android platform tools and your authorized USB device, run `python android/measure.py` or add `--serial DEVICE_ID`. This reads only recent frame statistics for the app, skips flagged and incomplete frames and prints summary counts. The number of frames over 16.67 ms is a 60 Hz budget comparison, not a measured FPS value.

Try Follow headings in an app with accessible headings. Scroll rapidly, then pause. Confirm that tapping the companion stops reading, changing apps removes the overlay and a password field ends the grant. Separately test Bluetooth draft, approval timeout, wrong-device rejection and reply transfer with a paired Windows machine. Disable USB debugging when finished.

### Natural speech and interruption

1. On Windows in Hands-free or Android in Voice guide, ask “Where is Search?” then “Circle it.” Use a sample app with exactly one visible Search label. Confirm that neither request clicks it. Change windows and say “Circle it” again. No mark should be carried over.
2. In a long public document, try “Show me more”, “A little further”, then “The other way”. Each request should scroll once. Say “Stop” during a partial result. Try a protected field and a lock event. Check that audio capture ends when the session is revoked.
3. On Android, return to the launcher screen in SkyGlide and inspect **Voice timings**. Report the phone, recognition language, sample count, median and p95 separately for first partial and final-to-action. These events exclude audio hardware latency and rendering. A recognizer that emits no partial events produces no first-partial samples.
4. On Windows, compare the same nine scripted operations across builds, including Large icons and Scroll down. Repeat on the same device before drawing performance conclusions. Capture end-to-end microphone latency separately.
