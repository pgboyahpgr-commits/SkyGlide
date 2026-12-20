package dev.glidecue

import android.app.KeyguardManager
import android.content.Context
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.RecognitionListener
import android.speech.SpeechRecognizer
import androidx.compose.runtime.*

/** One foreground session. Identity checks drop late callbacks after cancellation. */
internal class HomeVoice(private val context: Context) {
    enum class Phase(val heading: String) {
        IDLE("Hi, I’m Glide."), STARTING("Starting voice…"),
        READY("I’m listening."), THINKING("Processing…"),
        RETRY("Trying again…"), BETWEEN("Next request…")
    }
    var phase by mutableStateOf(Phase.IDLE)
        private set
    var running by mutableStateOf(false)
        private set
    var caption by mutableStateOf("")
        private set
    val meter = SpeechMeter(context)
    private val handler = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    private var misses = 0
    private val recovery = SpeechRecovery()
    private var route = GuideSpeech.LOCAL
    private var session = 0
    private fun unlocked() = context.getSystemService(KeyguardManager::class.java)?.isDeviceLocked == false

    fun start(source: GuideSpeech, onCommand: (String) -> Unit) {
        if (running || !unlocked()) return
        route = source
        running = true
        val ticket = ++session
        fun checkLock() {
            if (!running || ticket != session) return
            if (!unlocked()) return stop()
            handler.postDelayed({ checkLock() }, 500)
        }
        checkLock()
        listen(ticket, onCommand)
    }

    private fun listen(ticket: Int, onCommand: (String) -> Unit) {
        if (!running || session != ticket) return
        if (!unlocked()) return stop()
        phase = Phase.STARTING
        caption = "Starting · ${route.description}"
        try {
            val local = route.create(context)
            recognizer = local
            fun current() = running && session == ticket && recognizer === local && unlocked()
            var stage = TalkMicStage.STARTING
            var timeoutMessage = ""
            lateinit var timeout: Runnable
            fun recover(detail: String) {
                if (!current()) return
                val delay = recovery.retryDelay() ?: return stop(detail)
                handler.removeCallbacks(timeout)
                release()
                phase = Phase.RETRY
                caption = "Reconnecting to speech…"
                handler.postDelayed({ listen(ticket, onCommand) }, delay)
            }
            timeout = Runnable { recover(timeoutMessage) }
            fun arm(ms: Long, message: String) {
                handler.removeCallbacks(timeout)
                timeoutMessage = message
                handler.postDelayed(timeout, ms)
            }
            fun awaitSpeech() = arm(30_000, "Speech stopped responding. Tap the mic to retry.")
            fun next(words: String) {
                if (!current()) return
                handler.removeCallbacks(timeout)
                release()
                recovery.progress()
                if (endConversation(words)) { onCommand(words); return stop() }
                if (words.isNotBlank()) {
                    misses = 0
                    onCommand(words)
                } else misses++
                if (!running) return
                phase = Phase.BETWEEN
                caption = "Waiting for speech…"
                handler.postDelayed({ listen(ticket, onCommand) }, silenceDelay(misses))
            }
            local.setRecognitionListener(object : RecognitionListener {
                override fun onReadyForSpeech(params: Bundle?) {
                    if (!current() || stage != TalkMicStage.STARTING) return
                    stage = stage.ready()
                    awaitSpeech()
                    phase = Phase.READY
                    caption = "Listening · say “Stop” to end"
                }
                override fun onRmsChanged(rmsdB: Float) {
                    if (current() && stage == TalkMicStage.LISTENING) meter.level(rmsdB)
                }
                override fun onBeginningOfSpeech() {
                    if (!current() || stage == TalkMicStage.TRANSCRIBING) return
                    stage = stage.ready()
                    phase = Phase.READY
                    caption = "Listening · ${route.description}"
                    awaitSpeech()
                }
                override fun onEndOfSpeech() {
                    if (!current() || stage == TalkMicStage.TRANSCRIBING) return
                    stage = stage.speechEnded()
                    meter.reset()
                    phase = Phase.THINKING
                    caption = "Processing · ${route.description}"
                    arm(8000, "No result from the speech service. Tap the mic to retry.")
                }
                override fun onBufferReceived(buffer: ByteArray?) = Unit
                override fun onEvent(eventType: Int, params: Bundle?) = Unit
                override fun onError(error: Int) {
                    if (!current()) return
                    val detail = if (route == GuideSpeech.SYSTEM) speechFailure(error) else talkMicFailure(error)
                    when (error) {
                        SpeechRecognizer.ERROR_AUDIO,
                        SpeechRecognizer.ERROR_RECOGNIZER_BUSY,
                        SpeechRecognizer.ERROR_SERVER_DISCONNECTED -> recover(detail)
                        SpeechRecognizer.ERROR_NO_MATCH, SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> next("")
                        else -> stop(detail)
                    }
                }
                override fun onPartialResults(results: Bundle?) {
                    if (!current()) return
                    if (phase != Phase.READY) return
                    val words = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull() ?: return
                    if (endConversation(words)) { onCommand(words); stop() } else if (words.isNotBlank()) caption = words.take(70)
                }
                override fun onResults(results: Bundle?) {
                    if (!current()) return
                    val words = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty().trim()
                    val confidence = results?.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES)?.firstOrNull()
                    if (!endConversation(words) && words.isNotBlank() && needsRepeat(confidence)) {
                        stop("Unclear speech. Move closer to the microphone or check your language and try again.")
                        return
                    }
                    next(words)
                }
            })
            arm(8000, "Speech did not start. Check your language pack in Voice setup.")
            local.startListening(localSpeechRequest(context.getSharedPreferences("appearance", Context.MODE_PRIVATE)
                .getString("language", "").orEmpty(), true).apply {
                if (route == GuideSpeech.SYSTEM) removeExtra(android.speech.RecognizerIntent.EXTRA_PREFER_OFFLINE)
            })
        } catch (_: RuntimeException) { stop("Speech unavailable. Type a request or check voice settings.") }
    }

    private fun release() {
        val previous = recognizer
        recognizer = null
        runCatching { previous?.cancel() }
        runCatching { previous?.destroy() }
        meter.reset()
    }

    fun stop(detail: String = "") {
        phase = Phase.IDLE
        running = false
        session++
        handler.removeCallbacksAndMessages(null)
        release()
        caption = detail
        recovery.progress()
        misses = 0
    }
}
