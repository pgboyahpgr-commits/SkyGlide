# Focus sessions

Open **SkyGlide → Plan a focus session**. Try “Focus on database revision for 25 minutes.” Typing and the sample work without a model, Accessibility service, microphone, or calendar permission. On Android 12+ with English on-device recognition, **Speak** captures one instruction locally for up to 15 seconds. If Android asks for the microphone, explicitly tap **Speak** again after granting it. There is no fallback to network dictation.

1. Review the title, duration (1–120 minutes), and steps. Before or after keeping the card, try “Make it fifteen minutes” or “Change topic to physics.” A revision requires a new review.
2. **Keep focus card** starts a temporary in-memory card and records its start time. This is not a timer and creates no calendar event.
3. **Open Calendar draft** explicitly hands the title and times to Android’s calendar editor. Choose your calendar and save or discard there. If no editor is available, the card remains. SkyGlide cannot tell if an event was saved.

Local English confirmation speech is optional and off by default. **Stop mic** or leaving the screen interrupts dictation. **Stop and clear** discards the instruction and card; it cannot undo a change you saved inside Calendar. No transcripts or focus cards are logged or persisted by this feature. The card does not survive activity recreation, including rotation.

## Verify

The existing Android Gradle and emulator jobs compile the app and run tests. On an equipped machine use:

    gradle -p android testDebugUnitTest assembleDebug
    gradle -p android connectedDebugAndroidTest

Portable planning checks (JDK 17+; from the repository root):

    tmp="$(mktemp -d)"
    javac -d "$tmp" android/src/main/java/dev/glidecue/FocusPlan.java android/src/test/java/dev/glidecue/FocusPlanChecks.java
    java -cp "$tmp" dev.glidecue.FocusPlanChecks

On a physical phone, test the local English speech pack, denial of the microphone, leaving while listening, and saving versus discarding the calendar draft in your preferred provider. The feature does not interact with other apps’ private fields.

Android references: [calendar insert intent](https://developer.android.com/guide/components/intents-common#AddEvent), [on-device speech recognition](https://developer.android.com/reference/android/speech/SpeechRecognizer#createOnDeviceSpeechRecognizer(android.content.Context)).
