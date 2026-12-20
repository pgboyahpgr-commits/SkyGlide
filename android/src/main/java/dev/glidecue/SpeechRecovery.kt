package dev.glidecue

/** A fresh session may recover a stuck provider. Never restart a cancelled session. */
internal class SpeechRecovery {
    private var attempts = 0
    fun progress() { attempts = 0 }
    fun retryDelay(): Long? = when (attempts++) {
        0 -> 550L
        1 -> 1350L
        else -> null
    }
}
