package dev.glidecue

import android.security.NetworkSecurityPolicy
import java.net.InetAddress
import java.net.ServerSocket
import java.util.concurrent.FutureTask
import java.util.concurrent.TimeUnit
import org.junit.Assert.*
import org.junit.Test

class LocalEngineDeviceTest {
    @Test fun localServerReturnsAReviewWithoutCredentials() {
        val policy = NetworkSecurityPolicy.getInstance()
        assertFalse(policy.isCleartextTrafficPermitted("api.openai.com"))
        assertFalse(policy.isCleartextTrafficPermitted("192.168.1.8"))
        assertTrue(policy.isCleartextTrafficPermitted("127.0.0.1"))
        ServerSocket(0, 2, InetAddress.getByName("127.0.0.1")).use { server ->
            server.soTimeout = 8000
            val requests = FutureTask {
                listOf("""{"data":[{"id":"sample"}]}""",
                    """{"choices":[{"finish_reason":"stop","message":{"content":"Open Wi-Fi"}}]}""").map { json ->
                    server.accept().use { peer ->
                        peer.soTimeout = 5000
                        val reader = peer.getInputStream().bufferedReader()
                        val path = reader.readLine()
                        var size = 0
                        while (true) {
                            val header = reader.readLine() ?: error("No header")
                            if (header.isEmpty()) break
                            assertFalse(header.startsWith("Authorization:", true))
                            if (header.startsWith("Content-Length:", true)) size = header.substringAfter(':').trim().toInt()
                        }
                        repeat(size) { check(reader.read() >= 0) }
                        peer.getOutputStream().write(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n" +
                            "Connection: close\r\nContent-Length: ${json.length}\r\n\r\n$json").toByteArray())
                        path
                    }
                }
            }
            Thread(requests).start()
            val engine = LocalEngine(server.localPort)
            val model = engine.models().single()
            assertEquals("sample", model)
            val result = engine.ask(model, "show network preferences", true)
            assertEquals(Destination.WIFI, localDraft(result)?.target)
            assertEquals(listOf("GET /v1/models HTTP/1.1", "POST /v1/chat/completions HTTP/1.1"),
                requests.get(10,TimeUnit.SECONDS))
        }
        assertNull(localDraft("Open camera\nOpen settings"))
        assertNull(localDraft("UNSUPPORTED"))
        assertNull(localDraft("Send a message"))
    }
}
