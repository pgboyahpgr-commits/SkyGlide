package dev.glidecue

import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.Context
import androidx.compose.foundation.selection.selectable
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.semantics.Role
import android.os.Bundle
import android.provider.Settings
import android.speech.RecognizerIntent
import android.view.WindowManager
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.edit
import androidx.compose.foundation.Image
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp

internal val colors = darkColorScheme(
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

internal enum class Avatar(val title: String, val drawable: Int) {
    SKY("Sky", R.drawable.sky), PLANE("Glide", R.drawable.icon), FOX("Ember", R.drawable.fox),
    SPROUT("Pip", R.drawable.sprout), MOON("Luna", R.drawable.moon),
    ROBOT("Bolt", R.drawable.robot), CAT("Iris", R.drawable.cat),
    ASTRONAUT("Astro", R.drawable.astronaut), ORB("Halo", R.drawable.orb)
}

internal fun Context.avatar(): Avatar {
    val name = getSharedPreferences("appearance", Context.MODE_PRIVATE).getString("avatar", null)
    return Avatar.entries.firstOrNull { it.name == name } ?: Avatar.PLANE
}

@Composable
internal fun AvatarPicker(selected: Avatar, choose: (Avatar) -> Unit) {
    Text("Floating companion", style = MaterialTheme.typography.titleMedium)
    val palette = MaterialTheme.colorScheme
    for (row in Avatar.entries.chunked(3)) Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        for (item in row) {
            val active = item == selected
            Surface(
                modifier = Modifier.weight(1f).selectable(active, role = Role.RadioButton) { choose(item) },
                color = if (active) palette.primaryContainer else palette.surfaceVariant,
                contentColor = if (active) palette.onPrimaryContainer else palette.onSurfaceVariant,
                border = if (active) androidx.compose.foundation.BorderStroke(2.dp, palette.primary) else null,
                shape = MaterialTheme.shapes.large
            ) {
                Column(Modifier.padding(vertical = 12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                    val icon = Modifier.size(46.dp)
                    Image(painterResource(item.drawable), null,
                        if (item == Avatar.SKY) icon.clip(CircleShape).scale(1.6f) else icon)
                    Text(item.title, style = MaterialTheme.typography.labelMedium)
                }
            }
        }
    }
}

class Main : ComponentActivity() {
    internal var timings by mutableStateOf(emptyList<String>())
    internal var connected by mutableStateOf(false)
    override fun onResume() {
        super.onResume()
        connected = Cue.active != null
        timings = VoiceTimings.report()
    }

    internal val voice by lazy { HomeVoice(this) }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        window.decorView.filterTouchesWhenObscured = true
        setContent { Home(this) }
    }
    override fun onStop() {
        voice.stop()
        super.onStop()
    }
}

@Composable
private fun ReviewSheet(onClose: () -> Unit, content: @Composable ColumnScope.() -> Unit) {
    MaterialTheme(colorScheme = colors) {
        Box(Modifier.fillMaxSize().safeDrawingPadding().imePadding(), contentAlignment = Alignment.BottomCenter) {
            Surface(Modifier.widthIn(max = 600.dp).fillMaxWidth().fillMaxHeight(.85f),
                shape = androidx.compose.foundation.shape.RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp),
                color = colors.background) {
                Column(Modifier.verticalScroll(rememberScrollState()).padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        Image(painterResource(R.drawable.icon), null, Modifier.size(40.dp))
                        Text("Ask SkyGlide", Modifier.weight(1f), style = MaterialTheme.typography.headlineSmall)
                        TextButton(onClose) { Text("Close") }
                    }
                    content()
                }
            }
        }
    }
}

class Request : ComponentActivity() {
    private val ticket get() = intent.getLongExtra("session", -1)
    private var requested: GuideSpeech? = null
    private val mic = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val route = requested
        requested = null
        if (granted && route != null) launchVoice(route)
        else Toast.makeText(this, "Listening did not start. Choose a microphone option again.", Toast.LENGTH_SHORT).show()
    }

    private fun requestVoice(route: GuideSpeech) {
        if (requested != null) return
        requested = route
        mic.launch(android.Manifest.permission.RECORD_AUDIO)
    }

    private fun launchVoice(route: GuideSpeech) {
        try {
            if (!route.available(this) || Cue.active == null) {
                Toast.makeText(this, "Speech or Accessibility unavailable. Check your phone settings.", Toast.LENGTH_LONG).show()
                return
            }
            startForegroundService(Intent(this, WindowVoice::class.java).setAction("listen")
                .putExtra("session", ticket).putExtra("route", route.name))
            finish()
        } catch (_: RuntimeException) {
            Toast.makeText(this, "Could not start the voice guide.", Toast.LENGTH_SHORT).show()
        }
    }

    private var command by mutableStateOf("")
    private var alternatives by mutableStateOf(emptyList<String>())
    private val recognize = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        if (it.resultCode == RESULT_OK) {
            val results = it.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS).orEmpty()
                .filter { it.isNotBlank() && it.length <= 120 }.distinct().take(3)
            command = results.firstOrNull().orEmpty()
            alternatives = results.drop(1)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        window.decorView.filterTouchesWhenObscured = true
        val session = intent.getLongExtra("session", -1)
        val app = intent.getStringExtra("package") ?: return finish()
        setContent {
            val prefs = remember { getSharedPreferences("appearance", MODE_PRIVATE) }
            var language by remember { mutableStateOf(prefs.getString("language", "").orEmpty()) }
            val action = Natural().resolve(command, 0L)
            ReviewSheet(onClose = { finish() }) {
                Text(app, color = colors.primary)
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    for ((code, label) in listOf("" to "Device", "en-IN" to "English", "hi-IN" to "हिन्दी", "te-IN" to "తెలుగు")) {
                        FilterChip(language == code, { language = code; prefs.edit { putString("language", code) } }, { Text(label) })
                    }
                }
                val local = remember { GuideSpeech.LOCAL.available(this@Request) }
                val system = remember { GuideSpeech.SYSTEM.available(this@Request) }
                VoiceChoice(local, system, ::requestVoice)
                Text("One request", style = MaterialTheme.typography.titleMedium)
                OutlinedTextField(command, { if (it.length <= 120) command = it },
                    label = { Text("Command") }, placeholder = { Text("Find Search") },
                    singleLine = true, modifier = Modifier.fillMaxWidth())
                for (alternative in alternatives) {
                    TextButton({ command = alternative; alternatives = emptyList() }) { Text(alternative) }
                }
                OutlinedButton(onClick = {
                    command = ""
                    alternatives = emptyList()
                    try {
                        recognize.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                            if (language.isNotBlank()) putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
                            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3)
                            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                        })
                    } catch (_: ActivityNotFoundException) {
                        Toast.makeText(this@Request, "Speech unavailable. Type a command.", Toast.LENGTH_SHORT).show()
                    }
                }, modifier = Modifier.fillMaxWidth()) { Text("Speak a command") }
                Text("Quick commands", style = MaterialTheme.typography.titleMedium)
                for (pair in listOf(listOf("Scroll up","Scroll down"),listOf("Go back","Go home"),listOf("Show headings","Follow headings"))) {
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        for (phrase in pair) {
                            FilledTonalButton({ command = phrase }, Modifier.weight(1f)) { Text(phrase) }
                        }
                    }
                }
                if (action?.verb == "note") {
                    action.label.split(';').forEachIndexed { index, line ->
                        Surface(shape = MaterialTheme.shapes.medium, color = colors.secondaryContainer,
                            modifier = Modifier.fillMaxWidth()) {
                            Column(Modifier.padding(14.dp)) {
                                Text("NOTE ${index + 1}", style = MaterialTheme.typography.labelMedium)
                                Text(line, style = MaterialTheme.typography.bodyLarge)
                            }
                        }
                    }
                }
                Text(when (action?.verb) {
                    null -> "Use an exact visible label, such as “Find Search” or “Tap Search”."
                    "note" -> "Show temporary notes here for 20 seconds. No text will be typed."
                    "follow" -> "For 60 seconds, read up to three visible headings after scrolling in this window. Tap the companion to stop. Android 9 or newer."
                    "headings" -> "Read up to three visible accessibility headings and display them locally for 20 seconds. Requires Android 9 or newer."
                    "circle", "underline", "find" -> "Highlight “" + action.label + "” without tapping."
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

@Composable
internal fun VoiceChoice(local: Boolean, system: Boolean, requestVoice: (GuideSpeech) -> Unit) {
    var reviewSystem by remember { mutableStateOf(false) }
    if (reviewSystem) {
        AlertDialog(
            onDismissRequest = { reviewSystem = false },
            title = { Text("Use the phone’s speech service?") },
            text = { Text("Your speech provider may send audio online, even when offline recognition is preferred. Allow up to 30 seconds for this app only. Say “Stop” or tap the meter to end.") },
            confirmButton = {
                TextButton({
                    reviewSystem = false
                    requestVoice(GuideSpeech.SYSTEM)
                }) { Text("Allow this session") }
            },
            dismissButton = { TextButton({ reviewSystem = false }) { Text("Cancel") } }
        )
    }
    ElevatedCard {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Hands-free", style = MaterialTheme.typography.titleLarge)
            Text("Scroll, show notes or highlight a label. Say “Stop” or tap the meter to end. Taps still require review.")
            if (local) {
                Text("Stays in this window. Locking, changing windows or focusing a password stops listening.")
                Button({ requestVoice(GuideSpeech.CONTINUOUS) }, Modifier.fillMaxWidth()) {
                    Text("Listen on device until I stop")
                }
            }
            if (local) FilledTonalButton({ requestVoice(GuideSpeech.LOCAL) }, Modifier.fillMaxWidth()) {
                Text("Listen on device · 1 min")
            }
            if (system) OutlinedButton({ reviewSystem = true }, Modifier.fillMaxWidth()) {
                Text("Phone speech service · 30 sec")
            }
            if (!local && !system) Text("No speech service found. Install a recognizer or type a request.")
        }
    }
}
