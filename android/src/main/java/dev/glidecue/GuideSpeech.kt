package dev.glidecue

import android.content.Context
import android.os.Build
import android.speech.SpeechRecognizer

// The selected route belongs to one visible permission request. A missing
// local recognizer must never silently switch the microphone to a provider.
internal enum class GuideSpeech(val duration: Long, val description: String) {
    LOCAL(60_000L, "On device"),
    CONTINUOUS(0L, "Continuous on device"),
    SYSTEM(30_000L, "Phone speech service");

    fun available(context: Context) = when (this) {
        LOCAL, CONTINUOUS -> Build.VERSION.SDK_INT >= 31 && SpeechRecognizer.isOnDeviceRecognitionAvailable(context)
        SYSTEM -> SpeechRecognizer.isRecognitionAvailable(context)
    }

    fun create(context: Context): SpeechRecognizer {
        check(available(context))
        return when (this) {
            LOCAL, CONTINUOUS -> if (Build.VERSION.SDK_INT >= 31) SpeechRecognizer.createOnDeviceSpeechRecognizer(context)
                else error("On-device speech is unavailable")
            SYSTEM -> SpeechRecognizer.createSpeechRecognizer(context)
        }
    }
}

internal fun speechFailure(error: Int) = when (error) {
    SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "Check your microphone permission."
    SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "The microphone is busy. Close other voice apps and try again."
    SpeechRecognizer.ERROR_NETWORK, SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "The phone speech service needs a connection."
    SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED, SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE ->
        "Check the installed language pack or choose another language."
    else -> "Speech ended. Check the selected recognizer and microphone."
}
