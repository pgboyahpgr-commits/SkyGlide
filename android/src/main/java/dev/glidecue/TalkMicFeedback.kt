package dev.glidecue

import android.speech.SpeechRecognizer

/** One recognition turn: ready is meaningful only before audio ends. */
internal enum class TalkMicStage(val message: String) {
    STARTING("Starting the local microphone…"),
    LISTENING("Listening locally · say “Stop” to end"),
    TRANSCRIBING("Finishing the local transcript…");

    fun ready() = if (this == STARTING) LISTENING else this
    fun speechEnded() = TRANSCRIBING
}

internal fun talkMicFailure(error: Int): String = when (error) {
    SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS ->
        "Microphone permission is off. Check Voice setup or type your question."
    SpeechRecognizer.ERROR_AUDIO ->
        "Android could not read the microphone. Check Android’s microphone access and close other voice apps."
    SpeechRecognizer.ERROR_RECOGNIZER_BUSY ->
        "The recognizer is busy. Close other voice apps, then start again or type your question."
    SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED, SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE ->
        "This speech language isn’t available. Check the installed language pack or choose another language."
    SpeechRecognizer.ERROR_SPEECH_TIMEOUT ->
        "No speech detected. Start again, wait for Listening, or type your question."
    SpeechRecognizer.ERROR_NO_MATCH ->
        "No words recognized. Try again in a quieter place or type your question."
    SpeechRecognizer.ERROR_NETWORK, SpeechRecognizer.ERROR_NETWORK_TIMEOUT ->
        "Local recognition didn’t finish. Check the installed language pack. SkyGlide didn’t switch to a network recognizer."
    else ->
        "On-device recognition stopped. Check Voice setup, try again, or type your question."
}
