# Measuring SkyGlide

Choose the metric for the question you want to answer. Record device, power mode, OS, build, language, input and model with each result.

## Local command routing

Run `node tools/benchmark-commands.js` from the repo root. It warms up the Windows text router with 2,000 calls, then times 20,000 parses of ten known inputs and checks the action type. It reports median, p95 and p99 in milliseconds. No action runs. The numbers exclude microphone input, speech decoding, model inference, drawing and operating system calls.

## Windows desktop response

In the [RC11 build](https://github.com/sivasaiboggu/SkyGlide/actions/runs/50620312646), the scripted desktop test measured a median of **14 ms** and a p95 of **82 ms** over nine actions on the hosted Windows runner. These values cover the interval between Working and Listening or Next step. They exclude recognition and rendering. With nine observations the p95 reflects the slowest action. The desktop-capture artifact contains timings.json and timeline.log.

## Real devices

- On Windows, run the [microphone check](WINDOWS-VOICE-CHECK.md) with an internal mic and a headset. Track phrase matches, end of speech to final text, and the time to stop capture. Compare cold and warm starts separately.
- On Android, check [device behavior](../DEVICE-CHECKS.md) and report cold launch, mic readiness and final text separately. Repeat after a permission denial and an audio route change.
- Run the same tasks on each build. Report the sample count, failed or missing results and the median and p95 of successful trials. Never average local and remote model timings together. Keep transcripts and account identifiers out of public reports.
