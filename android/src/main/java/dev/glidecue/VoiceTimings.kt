package dev.glidecue

// All callers run on the UI thread. Keep durations only, never speech,
// accessibility labels, timestamps, window identities or model output.
internal class Durations {
    private val samples = ArrayDeque<Long>()
    fun add(ms: Long) {
        if (ms < 0) return
        if (samples.size == 64) samples.removeFirst()
        samples.addLast(ms)
    }
    fun clear() = samples.clear()
    fun summary(label: String): String? {
        val sorted = samples.sorted()
        val n = sorted.size
        if (n == 0) return null
        val median = (sorted[(n - 1) / 2] + sorted[n / 2]) / 2.0
        val p95 = sorted[(n * 95 + 99) / 100 - 1]
        return "$label · $n samples\nMedian $median ms · p95 $p95 ms"
    }
}

internal object VoiceTimings {
    val firstPartial = Durations()
    val finalResult = Durations()
    val action = Durations()
    fun report() = listOfNotNull(
        firstPartial.summary("Speech event to first words"),
        finalResult.summary("Speech end to recognition result"),
        action.summary("Final words to local action request")
    )
    fun clear() {
        firstPartial.clear()
        finalResult.clear()
        action.clear()
    }
}
