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
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

class CompanionActivity : ComponentActivity() {
    private val adapter get() = getSystemService(BluetoothManager::class.java)?.adapter
    private var devices by mutableStateOf<List<Pair<String, String>>>(emptyList())
    private var draft by mutableStateOf("")
    private var status by mutableStateOf("Pair your PC in Bluetooth settings first.")
    private var waiting by mutableStateOf(false)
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
    private fun offer(address: String) {
        val frame = draftFrame(draft) ?: return
        if (!permitted() || waiting) return
        val id = version.incrementAndGet()
        waiting = true
        status = "In SkyGlide on Windows, select Tools → Paired devices → Receive once. Expires in 45 seconds."
        thread {
            val sent = runCatching {
                val radio = checkNotNull(adapter)
                val uuid = UUID.fromString("fd398a77-b984-4edd-8e81-318361da5903")
                radio.listenUsingRfcommWithServiceRecord("SkyGlide draft", uuid).use { listener ->
                    server = listener
                    check(id == version.get())
                    listener.accept(45000).use { socket ->
                        check(socket.remoteDevice.address == address && socket.remoteDevice.bondState == BluetoothDevice.BOND_BONDED)
                        check(!getSystemService(KeyguardManager::class.java).isDeviceLocked && id == version.get())
                        socket.outputStream.write(frame)
                        socket.outputStream.flush()
                    }
                }
            }.isSuccess
            runOnUiThread {
                if (id == version.get()) {
                    waiting = false
                    server = null
                    status = if (sent) "Draft sent. Check it on your PC." else "Transfer failed or expired. Check the device and try again."
                }
            }
        }
    }

    private fun cancel() {
        version.incrementAndGet()
        runCatching { server?.close() }
        server = null
        if (waiting) status = "Offer cancelled."
        waiting = false
    }
    override fun onStop() {
        cancel()
        super.onStop()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        window.decorView.filterTouchesWhenObscured = true
        setContent {
            Screen("Windows draft") {
                Text("Only this text is offered. Your PC reviews the command before it runs. Your speech provider may process audio online.")
                OutlinedTextField(draft, { if (it.length <= 800) draft = it },
                    label = { Text("Speak or paste a request") }, singleLine = true, enabled = !waiting,
                    modifier = Modifier.fillMaxWidth())
                OutlinedButton({
                    try {
                        speech.launch(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                        })
                    } catch (_: ActivityNotFoundException) { status = "Type a request instead." }
                }, enabled = !waiting) { Text("Use phone microphone") }
                Text(status)
                if (waiting) {
                    Button({ cancel() }) { Text("Cancel transfer") }
                } else {
                    Button({ loadDevices() }, enabled = draftFrame(draft) != null) { Text("Paired devices") }
                    devices.forEach { (address, name) ->
                        FilledTonalButton({ offer(address) }, Modifier.fillMaxWidth(), enabled = draftFrame(draft) != null) {
                            Text("Offer to $name")
                        }
                    }
                }
            }
        }
    }
}
