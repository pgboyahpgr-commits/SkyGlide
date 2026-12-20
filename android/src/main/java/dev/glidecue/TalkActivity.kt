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

class TalkActivity : ComponentActivity() {
    private val handler = Handler(Looper.getMainLooper())
    private val language by lazy { getSharedPreferences("appearance", MODE_PRIVATE).getString("language","en-IN") ?: "en-IN" }
    private var localVoiceInput by mutableStateOf(LocalVoiceInput.from(Build.VERSION.SDK_INT, false, false))
    private var checkingSpeech by mutableStateOf(false)
    private var speechCheckDetail by mutableStateOf("")
    private val speechCheck by lazy {
        LocalSpeechCheck(this, handler) { running, detail ->
            checkingSpeech = running
            speechCheckDetail = detail
        }
    }

    private val permission = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        updateSpeechSetup()
        speechCheckDetail = if (granted) "Ready to test." else "Enable microphone access in app permissions."
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        setContent {
            Screen("Voice setup") {
                VoiceSetupCard(localVoiceInput, checkingSpeech, speechCheckDetail, {
                    permission.launch(Manifest.permission.RECORD_AUDIO)
                }, ::openAppPermissions, ::startSpeechCheck, { speechCheck.stop("Test stopped.") })
                OutlinedButton({ finish() }) { Text("Back to SkyGlide") }
            }
        }
    }

    override fun onStop() {
        speechCheck.stop()
        super.onStop()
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
        if (checkingSpeech || localVoiceInput != LocalVoiceInput.CAN_TEST) return
        speechCheck.start(language)
    }

}
