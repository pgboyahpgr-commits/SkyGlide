package dev.glidecue

import android.content.ActivityNotFoundException
import android.content.Intent
import android.os.Bundle
import android.provider.Settings
import android.speech.RecognizerIntent
import android.view.WindowManager
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp

private val colors = darkColorScheme(
    primary = Color(0xff92efd5), secondary = Color(0xffaccaff),
    background = Color(0xff101620), surface = Color(0xff1c2736)
)

@Composable
internal fun Screen(heading: String, content: @Composable ColumnScope.() -> Unit) {
    MaterialTheme(colorScheme = colors) {
        Surface(Modifier.fillMaxSize(), color = colors.background) {
            Column(
                Modifier.safeDrawingPadding().imePadding().verticalScroll(rememberScrollState()).padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                Image(painterResource(R.drawable.icon), null, Modifier.size(56.dp))
                Text(heading, style = MaterialTheme.typography.headlineLarge)
                content()
            }
        }
    }
}

class Main : ComponentActivity() {
    private var connected by mutableStateOf(false)
    override fun onResume() {
        super.onResume()
        connected = Cue.active != null
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            Screen("SkyGlide") {
                Text(if (connected) "Voice button active" else "Set up voice control", color = colors.primary)
                FilledTonalButton({ startActivity(Intent(this@Main, CompanionActivity::class.java)) }, Modifier.fillMaxWidth()) {
                    Text("Send a draft to Windows")
                }
                ElevatedCard {
                    Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                        Text("Try your first command", style = MaterialTheme.typography.titleLarge)
                        Text("1   Enable SkyGlide in Accessibility, then open another app.")
                        Text("2   Tap the floating plane. Type or speak “Find Search” to highlight the control.")
                        Text("3   Try “Tap Search” when you are ready. Check the app and approve once.")
                    }
                }
                Text("SkyGlide reads visible accessibility labels in the selected app to find controls and perform approved actions. It does not save screens or commands. Your speech provider may send audio online.")
                Text("Long-press the plane to disable the service.", color = colors.secondary)
                Button(onClick = { startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)) }, modifier = Modifier.fillMaxWidth()) {
                    Text("Open accessibility settings")
                }
            }
        }
    }
}

class Request : ComponentActivity() {
    private var command by mutableStateOf("")
    private val recognize = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        if (it.resultCode == RESULT_OK) {
            command = it.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull().orEmpty()
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        window.decorView.filterTouchesWhenObscured = true
        val session = intent.getLongExtra("session", -1)
        val app = intent.getStringExtra("package") ?: return finish()
        setContent {
            var language by remember { mutableStateOf("en-IN") }
            val action = parseCommand(command)
            Screen("Review command") {
                Text(app, color = colors.primary)
                OutlinedTextField(command, { if (it.length <= 120) command = it },
                    label = { Text("Command") }, placeholder = { Text("Find Search") },
                    singleLine = true, modifier = Modifier.fillMaxWidth())
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    for ((code, label) in listOf("en-IN" to "English", "hi-IN" to "हिन्दी", "te-IN" to "తెలుగు")) {
                        FilterChip(language == code, { language = code }, { Text(label) })
                    }
                }
                OutlinedButton(onClick = {
                    command = ""
                    try {
                        recognize.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                            putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
                            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                        })
                    } catch (_: ActivityNotFoundException) {
                        Toast.makeText(this@Request, "Speech unavailable. Type a command.", Toast.LENGTH_SHORT).show()
                    }
                }, modifier = Modifier.fillMaxWidth()) { Text("Speak a command") }
                Text("Quick commands", style = MaterialTheme.typography.titleMedium)
                for (pair in listOf(listOf("Scroll up","Scroll down"),listOf("Go back","Go home"))) {
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        for (phrase in pair) {
                            FilledTonalButton({ command = phrase }, Modifier.weight(1f)) { Text(phrase) }
                        }
                    }
                }
                Text(when (action?.verb) {
                    null -> "Use an exact visible label, such as “Find Search” or “Tap Search”."
                    "find" -> "Highlight “" + action.label + "” without tapping."
                    "tap" -> "Tap “" + action.label + "” once. Check the label carefully."
                    else -> command
                })
                Button({
                    val service = Cue.active
                    if (service != null && action != null) service.allow(session, action)
                    else Toast.makeText(this@Request, "Service unavailable", Toast.LENGTH_SHORT).show()
                    finish()
                }, Modifier.fillMaxWidth(), enabled = action != null) { Text("Allow once") }
                TextButton({ finish() }, Modifier.fillMaxWidth()) { Text("Cancel") }
            }
        }
    }
}
