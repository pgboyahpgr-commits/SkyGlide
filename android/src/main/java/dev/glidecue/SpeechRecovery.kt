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

// Some recognizers omit confidence or use -1 for an unavailable score.
internal fun needsRepeat(score: Float?) = score != null && score != -1f && score !in .60f..1f
