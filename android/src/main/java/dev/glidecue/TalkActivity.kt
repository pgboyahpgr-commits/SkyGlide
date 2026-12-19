package dev.glidecue

import android.Manifest
import android.app.KeyguardManager
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.provider.Settings
import android.speech.RecognitionListener
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.lifecycleScope
import com.google.mlkit.genai.common.FeatureStatus
import com.google.mlkit.genai.prompt.Generation
import java.util.Locale
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

class TalkActivity : ComponentActivity() {
    private val model by lazy { Generation.getClient() }
    private val context = Conversation()
    private val meter by lazy { SpeechMeter(this) }
    private val handler = Handler(Looper.getMainLooper())
    private var job: Job? = null
    private var thinking by mutableStateOf(false)
    private var recognizer: SpeechRecognizer? = null
    private var speech: TextToSpeech? = null
    private var voiceReady = false
    private var started = false
    private var version = 0
    private var deadline = 0L
    private var active by mutableStateOf(false)
    private var language by mutableStateOf("en-IN")
    private var question by mutableStateOf("")
    private var answer by mutableStateOf("")
    private var status by mutableStateOf("Checking this phone…")
    private var ready by mutableStateOf(false)
    private var downloadable by mutableStateOf(false)

    private var localVoiceInput by mutableStateOf(LocalVoiceInput.from(Build.VERSION.SDK_INT, false, false))
    private var checkingSpeech by mutableStateOf(false)
    private var speechCheckDetail by mutableStateOf("")
    private var startAfterGrant = false
    private val speechCheck by lazy {
        LocalSpeechCheck(this, handler) { running, detail ->
            checkingSpeech = running
            speechCheckDetail = detail
        }
    }

    private val permission = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val resumeConversation = startAfterGrant
        startAfterGrant = false
        updateSpeechSetup()
        if (granted && resumeConversation && started) {
            startTalk()
        } else if (!granted && resumeConversation) {
            status = "Microphone unavailable. Type a question instead."
        } else if (!granted) {
            speechCheckDetail = "Microphone permission was not granted. You can change it in app permissions."
        } else {
            speechCheckDetail = "Microphone permission granted. Tap Test local speech when you’re ready."
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        question = intent.getStringExtra("draft").orEmpty().take(400)
        setContent {
            Screen("Talk on this phone") {
                Text("Gemini Nano · on device", style = MaterialTheme.typography.titleMedium)
                Text("Keep talking until you say “Stop” or end the session. Speech uses installed recognition and voices. The conversation clears when you leave. No desktop or accessibility actions.")
                Text(status, Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                    color = MaterialTheme.colorScheme.primary)
                if (downloadable) Button({ checkModel(true) }) { Text("Download model with Android") }
                if (!ready && !downloadable) OutlinedButton({ checkModel(false) }) { Text("Check again") }
                Row {
                    for ((code, label) in listOf("en-IN" to "English", "hi-IN" to "हिन्दी", "te-IN" to "తెలుగు")) {
                        FilterChip(language == code, { language = code; speechCheckDetail = "" }, { Text(label) },
                            enabled = !active && !thinking && !checkingSpeech)
                    }
                }
                if (!active && !thinking) {
                    VoiceSetupCard(localVoiceInput, checkingSpeech, speechCheckDetail, {
                        startAfterGrant = false
                        permission.launch(Manifest.permission.RECORD_AUDIO)
                    }, ::openAppPermissions, ::startSpeechCheck, {
                        speechCheck.stop("Speech check stopped. No words were saved.")
                    })
                }
                if (active) {
                    androidx.compose.ui.viewinterop.AndroidView({ meter }, Modifier.size(70.dp, 32.dp))
                    Button({ stopTalk() }, Modifier.fillMaxWidth()) { Text("End conversation") }
                    if (question.isNotEmpty()) Text(question)
                } else if (ready) {
                    Button({ startTalk() }, Modifier.fillMaxWidth(), enabled = !thinking && !checkingSpeech) { Text("Start voice conversation") }
                    OutlinedTextField(question, { if (it.length <= 400) question = it },
                        enabled = !thinking && !checkingSpeech, label = { Text("Type a question") }, modifier = Modifier.fillMaxWidth())
                    FilledTonalButton({ ask(question, version) }, enabled = question.isNotBlank() && !thinking && !checkingSpeech) { Text("Ask") }
                }
                if (!active && (answer.isNotBlank() || thinking)) TextButton({ stopTalk() }) { Text("Clear conversation") }
                if (answer.isNotBlank()) Text(answer, style = MaterialTheme.typography.bodyLarge)
            }
        }
        speech = TextToSpeech(this) { voiceReady = it == TextToSpeech.SUCCESS }
        speech?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(id: String?) = Unit
            override fun onDone(id: String?) { handler.postDelayed({ id?.toIntOrNull()?.let { listen(it) } }, 350) }
            @Deprecated("Use the error-code overload")
            override fun onError(id: String?) { handler.post { if (id == version.toString()) stopTalk("Speech unavailable.") } }
        })
    }

    override fun onStart() {
        super.onStart()
        started = true
        checkModel(false)
    }

    override fun onResume() {
        super.onResume()
        updateSpeechSetup()
    }

    private fun updateSpeechSetup() {
        localVoiceInput = LocalVoiceInput.from(Build.VERSION.SDK_INT, GuideSpeech.LOCAL.available(this),
            checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED)
    }

    private fun openAppPermissions() {
        try {
            startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", packageName, null)))
        } catch (_: ActivityNotFoundException) {
            speechCheckDetail = "Open Android Settings → Apps → SkyGlide → Permissions."
        }
    }

    private fun startSpeechCheck() {
        updateSpeechSetup()
        if (!started || active || thinking || checkingSpeech || localVoiceInput != LocalVoiceInput.CAN_TEST) return
        speechCheck.start(language)
    }

    private fun checkModel(download: Boolean) {
        if (job?.isActive == true) return
        ready = false
        downloadable = false
        status = if (download) "Downloading Gemini Nano…" else "Checking for Gemini Nano…"
        job = lifecycleScope.launch {
            try {
                if (download) model.download().collect { }
                val state = model.checkStatus()
                downloadable = state == FeatureStatus.DOWNLOADABLE
                ready = state == FeatureStatus.AVAILABLE
                status = when {
                    ready -> "Ready for a question."
                    downloadable -> "Android needs to download the model. Use Wi-Fi."
                    state == FeatureStatus.DOWNLOADING -> "Model download in progress. Check again shortly."
                    else -> "Gemini Nano is unavailable here. The regular voice commands still work."
                }
            } catch (e: CancellationException) { throw e }
            catch (_: Exception) { status = "Android could not load the model. Check AICore and device support." }
        }
    }

    private fun startTalk() {
        if (!started || active || !ready || checkingSpeech || job?.isActive == true) return
        if (Build.VERSION.SDK_INT < 31 || !SpeechRecognizer.isOnDeviceRecognitionAvailable(this)) {
            status = "On-device speech recognition is unavailable. You can still type."
            return
        }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            startAfterGrant = true
            permission.launch(Manifest.permission.RECORD_AUDIO)
            return
        }
        val locale = Locale.forLanguageTag(language)
        val voice = if (voiceReady) speech?.voices?.filter {
            !it.isNetworkConnectionRequired && it.locale.language == locale.language &&
                "notInstalled" !in it.features.orEmpty()
        }?.maxByOrNull { if (it.locale == locale) 1 else 0 } else null
        if (voice == null || speech?.setVoice(voice) != TextToSpeech.SUCCESS) {
            status = "Install a local speech voice for this language, or type a question."
            return
        }
        stopTalk()
        active = true
        val token = ++version
        deadline = Long.MAX_VALUE
        fun guard() {
            if (version != token || !active) return
            if (!current(token)) return stopTalk()
            handler.postDelayed({ guard() }, 500)
        }
        guard()
        listen(token)
    }

    private fun current(token: Int): Boolean = started && active && token == version &&
        SystemClock.elapsedRealtime() < deadline && getSystemService(KeyguardManager::class.java)?.isDeviceLocked == false

    private fun listen(token: Int, misses: Int = 0) {
        if (Build.VERSION.SDK_INT < 31 || !current(token)) return
        var stage = TalkMicStage.STARTING
        status = stage.message
        question = ""
        try {
            val listener = SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
            recognizer = listener
            fun ownsTurn() = current(token) && recognizer === listener
            val startupTimeout = Runnable {
                if (ownsTurn() && stage == TalkMicStage.STARTING) {
                    stopTalk("Android didn’t get the microphone ready. Try Voice setup or type your question.")
                }
            }
            listener.setRecognitionListener(object : RecognitionListener {
                override fun onReadyForSpeech(params: Bundle?) {
                    if (!ownsTurn()) return
                    handler.removeCallbacks(startupTimeout)
                    stage = stage.ready()
                    status = stage.message
                }
                override fun onBeginningOfSpeech() = Unit
                override fun onRmsChanged(rmsdB: Float) {
                    if (recognizer === listener && stage == TalkMicStage.LISTENING) meter.level(rmsdB)
                }
                override fun onBufferReceived(buffer: ByteArray?) = Unit
                override fun onEndOfSpeech() {
                    if (!ownsTurn()) return
                    handler.removeCallbacks(startupTimeout)
                    stage = stage.speechEnded()
                    meter.reset()
                    status = stage.message
                }
                override fun onEvent(eventType: Int, params: Bundle?) = Unit
                override fun onError(error: Int) {
                    if (!ownsTurn()) return
                    if (error != SpeechRecognizer.ERROR_NO_MATCH && error != SpeechRecognizer.ERROR_SPEECH_TIMEOUT)
                        return stopTalk(talkMicFailure(error))
                    handler.removeCallbacks(startupTimeout)
                    recognizer = null
                    listener.destroy()
                    meter.reset()
                    status = "Waiting for speech…"
                    handler.postDelayed({ listen(token, misses + 1) }, silenceDelay(misses + 1))
                }
                override fun onPartialResults(results: Bundle?) {
                    if (ownsTurn() && stage != TalkMicStage.STARTING) {
                        question = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty().take(400)
                        if (endConversation(question)) stopTalk()
                    }
                }
                override fun onResults(results: Bundle?) {
                    if (!ownsTurn()) return
                    handler.removeCallbacks(startupTimeout)
                    recognizer = null
                    listener.destroy()
                    val text = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty().trim()
                    when {
                        text.isEmpty() -> handler.postDelayed({ listen(token, misses + 1) }, silenceDelay(misses + 1))
                        endConversation(text) -> stopTalk()
                        else -> ask(text.take(400), token)
                    }
                }
            })
            handler.postDelayed(startupTimeout, 8_000L)
            listener.startListening(localSpeechRequest(language, true))
        } catch (_: SecurityException) { stopTalk(talkMicFailure(SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS)) }
        catch (_: RuntimeException) { stopTalk("Android couldn’t start local recognition. Check Voice setup or type your question.") }
    }

    private fun ask(text: String, token: Int) {
        if (!started || text.isBlank() || checkingSpeech || job?.isActive == true) return
        if (!active && deadline == 0L) {
            deadline = SystemClock.elapsedRealtime() + 300_000
            handler.postDelayed({ if (token == version) stopTalk() }, 300_000)
        }
        thinking = true
        question = text
        status = "Thinking on this phone…"
        answer = ""
        job = lifecycleScope.launch {
            try {
                val reply = model.generateContent(context.prompt(text, language)).candidates.first().text.trim()
                if (!started || token != version || (active && !current(token))) return@launch
                thinking = false
                check(reply.isNotEmpty())
                answer = reply.take(1600)
                context.remember(text, answer)
                if (active) {
                    status = "Speaking · listening resumes after this reply"
                    if (speech?.speak(answer, TextToSpeech.QUEUE_FLUSH, null, token.toString()) != TextToSpeech.SUCCESS)
                        stopTalk("Voice output unavailable.")
                } else {
                    status = "Ask a follow-up."
                    question = ""
                }
            } catch (e: CancellationException) { throw e }
            catch (_: Exception) { stopTalk("No local reply. Check model availability and try again.") }
        }
    }

    private fun stopTalk(message: String = "Conversation ended.") {
        if (checkingSpeech) speechCheck.stop("Speech check stopped. No words were saved.")
        ++version
        if (active) meter.reset()
        active = false
        deadline = 0L
        thinking = false
        handler.removeCallbacksAndMessages(null)
        recognizer?.destroy()
        recognizer = null
        job?.cancel()
        job = null
        speech?.stop()
        context.clear()
        question = ""
        answer = ""
        status = message
    }

    override fun onStop() {
        started = false
        speechCheck.stop()
        stopTalk()
        super.onStop()
    }

    override fun onDestroy() {
        speech?.shutdown()
        super.onDestroy()
    }
}
