package dev.glidecue

import android.Manifest
import android.annotation.SuppressLint
import android.app.KeyguardManager
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothServerSocket
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.speech.RecognizerIntent
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import java.util.UUID
import android.bluetooth.BluetoothSocket
import android.os.Handler
import android.os.Looper
import java.io.DataInputStream
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

@Composable
private fun SingleChoiceLanguage(current: String, enabled: Boolean, choose: (String) -> Unit) {
    androidx.compose.foundation.layout.Row {
        for ((code, label) in listOf("en-IN" to "English", "te-IN" to "తెలుగు", "hi-IN" to "हिन्दी")) {
            FilterChip(current == code, { choose(code) }, label = { Text(label) }, enabled = enabled)
        }
    }
}

class CompanionActivity : ComponentActivity() {
    private val adapter get() = getSystemService(BluetoothManager::class.java)?.adapter
    private var devices by mutableStateOf<List<Pair<String, String>>>(emptyList())
    private var draft by mutableStateOf("")
    private var status by mutableStateOf("Pair your PC in Bluetooth settings first.")
    private var waiting by mutableStateOf(false)
    private var received by mutableStateOf("")
    private var language by mutableStateOf("en-IN")
    private var review by mutableStateOf<Pair<String, ArrayBlockingQueue<Boolean>>?>(null)
    @Volatile private var peer: BluetoothSocket? = null
    private val version = AtomicInteger()
    @Volatile private var server: BluetoothServerSocket? = null
    private val permission = registerForActivityResult(ActivityResultContracts.RequestPermission()) {
        if (it) loadDevices() else status = "Nearby devices permission is needed to use Bluetooth."
    }
    private val speech = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        if (it.resultCode == RESULT_OK)
            draft = it.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull().orEmpty()
    }
    private fun permitted() = Build.VERSION.SDK_INT < 31 ||
        checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED

    @SuppressLint("MissingPermission")
    private fun loadDevices() {
        if (!permitted()) {
            permission.launch(Manifest.permission.BLUETOOTH_CONNECT)
            return
        }
        devices = runCatching {
            adapter?.bondedDevices.orEmpty().map { it.address to ((it.name ?: "Device") + " · " + it.address.takeLast(5)) }
        }.getOrDefault(emptyList())
        status = if (devices.isEmpty()) "No paired devices. Check Bluetooth." else "Choose the paired PC to receive this text."
    }

    @SuppressLint("MissingPermission")
    private fun offer(address: String, approval: Boolean, handoff: Boolean = false) {
        val frame = if (approval || handoff) null else (draftFrame(draft) ?: return)
        if (!permitted() || waiting) return
        val id = version.incrementAndGet()
        waiting = true
        status = if (handoff) "Use Send last chat reply on your PC within 45 seconds."
            else if (approval) "On your PC choose Review on phone within 45 seconds. Check the target on your PC."
            else "On Windows choose Tools → Paired devices → Receive once within 45 seconds."
        thread {
            val sent = runCatching {
                val radio = checkNotNull(adapter)
                val uuid = UUID.fromString(if (handoff) "fd398a79-b984-4edd-8e81-318361da5903" else if (approval) "fd398a78-b984-4edd-8e81-318361da5903" else "fd398a77-b984-4edd-8e81-318361da5903")
                radio.listenUsingRfcommWithServiceRecord("SkyGlide", uuid).use { listener ->
                    server = listener
                    check(id == version.get())
                    listener.accept(45000).use { socket ->
                        check(socket.remoteDevice.address == address && socket.remoteDevice.bondState == BluetoothDevice.BOND_BONDED)
                        check(!getSystemService(KeyguardManager::class.java).isDeviceLocked && id == version.get())
                        peer = socket
                        check(id == version.get())
                        val payload = frame ?: run read@{
                            // Limit both the frame read and the human decision.
                            Handler(Looper.getMainLooper()).postDelayed({ runCatching { socket.close() } }, 25000)
                            val input = DataInputStream(socket.inputStream)
                            val length = input.readUnsignedShort()
                            require(if (handoff) length in 1..2400 else length in 39..43)
                            val bytes = ByteArray(length)
                            input.readFully(bytes)
                            if (handoff) {
                                val text = bytes.decodeToString(throwOnInvalidSequence = true)
                                require(draftFrame(text) != null)
                                check(!getSystemService(KeyguardManager::class.java).isDeviceLocked && id == version.get())
                                runOnUiThread { if (id == version.get()) received = text }
                                return@read checkNotNull(draftFrame("received"))
                            }
                            val proposal = checkNotNull(placement(bytes.toString(Charsets.UTF_8)))
                            val decision = ArrayBlockingQueue<Boolean>(1)
                            runOnUiThread {
                                if (id == version.get()) {
                                    status = "Check the window on your PC before approving."
                                    review = proposal.move to decision
                                }
                            }
                            val allow = decision.poll(20, TimeUnit.SECONDS) == true
                            check(!getSystemService(KeyguardManager::class.java).isDeviceLocked && id == version.get())
                            checkNotNull(draftFrame(if (allow) proposal.nonce else "deny"))
                        }
                        check(id == version.get())
                        socket.outputStream.write(payload)
                        socket.outputStream.flush()
                    }
                }
            }.isSuccess
            runOnUiThread {
                if (id == version.get()) {
                    waiting = false
                    server = null
                    peer = null
                    review = null
                    status = if (sent && handoff) "Reply received." else if (sent && approval) "Decision sent. Check your PC." else if (sent) "Draft sent. Check it on your PC." else "Transfer failed or expired. Check the device and try again."
                }
            }
        }
    }

    private fun cancel() {
        version.incrementAndGet()
        review?.second?.offer(false)
        review = null
        runCatching { peer?.close() }
        peer = null
        runCatching { server?.close() }
        server = null
        if (waiting) status = "Offer cancelled."
        waiting = false
    }
    override fun onStop() {
        cancel()
        received = ""
        super.onStop()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        window.decorView.filterTouchesWhenObscured = true
        setContent {
            Screen("Connect to Windows") {
                review?.let { (move, decision) ->
                    Text("Allow $move once?", style = MaterialTheme.typography.headlineSmall)
                    Text("Check the active window on your PC. Expires in 20 seconds.")
                    Button({ decision.offer(false); review = null }) { Text("Decline") }
                    OutlinedButton({ decision.offer(true); review = null }) { Text("Allow this move") }
                    return@Screen
                }
                if (received.isNotBlank()) {
                    Text("Reply from your PC", style = MaterialTheme.typography.titleLarge)
                    Text(received)
                    OutlinedButton({ received = "" }) { Text("Dismiss reply") }
                }
                Text("Only this text is offered. Your PC reviews the command before it runs. Your speech provider may process audio online.")
                OutlinedTextField(draft, { if (it.length <= 800) draft = it },
                    label = { Text("Speak or paste a request") }, singleLine = true, enabled = !waiting,
                    modifier = Modifier.fillMaxWidth())
                SingleChoiceLanguage(language, !waiting) { language = it }
                OutlinedButton({
                    try {
                        speech.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                            putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
                        })
                    } catch (_: ActivityNotFoundException) { status = "Type a request instead." }
                }, enabled = !waiting) { Text("Use phone microphone") }
                Text(status)
                if (waiting) {
                    Button({ cancel() }) { Text("Cancel transfer") }
                } else {
                    Button({ loadDevices() }) { Text("Paired devices") }
                    devices.forEach { (address, name) ->
                        FilledTonalButton({ offer(address, false) }, Modifier.fillMaxWidth(), enabled = draftFrame(draft) != null) {
                            Text("Offer draft to $name")
                        }
                        OutlinedButton({ offer(address, false, true) }, Modifier.fillMaxWidth()) { Text("Receive reply from $name") }
                        OutlinedButton({ offer(address, true) }, Modifier.fillMaxWidth()) { Text("Review a window move from $name") }
                    }
                }
            }
        }
    }
}
