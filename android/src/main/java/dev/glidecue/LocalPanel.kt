package dev.glidecue

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.*

@Composable
internal fun LocalPanel(initial: String, review: (PhoneResult.Preview) -> Unit) {
    val scope = rememberCoroutineScope()
    val ports = listOf(11434, 1234, 8080)
    var port by remember { mutableIntStateOf(ports.first()) }
    var text by remember { mutableStateOf(initial) }
    var models by remember { mutableStateOf(emptyList<String>()) }
    var model by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var reply by remember { mutableStateOf("") }
    var draft by remember { mutableStateOf<PhoneResult.Preview?>(null) }

    fun clear() { reply = ""; draft = null }
    fun runLocal(plan: Boolean? = null) {
        if (busy) return
        clear()
        busy = true
        val engine = LocalEngine(port)
        scope.launch {
            try {
                if (plan == null) {
                    models = withContext(Dispatchers.IO) { engine.models() }
                    if (models.isEmpty()) reply = "No installed models found."
                    else if (models.size == 1) model = models.first()
                } else {
                    val selected = model
                    val input = text.trim()
                    val result = withContext(Dispatchers.IO) { engine.ask(selected, input, plan) }
                    if (plan) {
                        draft = localDraft(result)
                        reply = draft?.description ?: "I couldn’t match that to one supported command."
                    } else reply = result
                }
            } catch (e: CancellationException) { throw e }
            catch (_: Exception) {
                reply = "Check the local server on port $port and make sure the model is loaded."
            } finally { busy = false }
        }
    }
    Text("Use a model you run on this phone. Only send text to a server you trust. No ChatGPT account required.")
    if (model.isEmpty()) {
        Text("Local server · 127.0.0.1", style = MaterialTheme.typography.titleSmall)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            ports.forEach { value ->
                FilterChip(value == port, {
                    port = value
                    models = emptyList()
                    clear()
                }, { Text(value.toString()) }, enabled = !busy)
            }
        }
        Button({ runLocal() }, enabled = !busy, modifier = Modifier.fillMaxWidth()) { Text("Find models") }
        LazyColumn(Modifier.heightIn(max = 178.dp)) {
            items(models) { id ->
                TextButton({ model = id; clear() }, enabled = !busy) { Text(id) }
            }
        }
    } else {
        TextButton({ model = ""; clear() }, enabled = !busy) { Text("$model  ·  Change") }
        OutlinedTextField(text, { text = it.take(2000); clear() }, enabled = !busy,
            label = { Text("Question or task") }, maxLines = 4, modifier = Modifier.fillMaxWidth())
        Row {
            Button({ runLocal(false) }, enabled = !busy && text.isNotBlank()) { Text("Ask") }
            TextButton({ runLocal(true) }, enabled = !busy && text.isNotBlank()) { Text("Draft command") }
        }
    }
    if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
    if (reply.isNotBlank()) Text(reply)
    draft?.let { task -> Button({ review(task) }) { Text("Review on Home") } }
}
