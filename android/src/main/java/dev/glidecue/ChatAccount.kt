package dev.glidecue

import android.content.Context
import android.net.Uri
import android.os.SystemClock
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.io.IOException
import java.math.BigInteger
import java.net.*
import java.security.*
import java.security.spec.RSAPublicKeySpec
import java.util.Base64
import java.util.UUID
import javax.crypto.*
import javax.crypto.spec.GCMParameterSpec
import javax.net.ssl.HttpsURLConnection
import org.json.JSONArray
import org.json.JSONObject

/** A single workspace. No screen, speech, launcher or command access. */
internal class ChatAccount(context: Context) {
    private val prefs = context.getSharedPreferences("account", Context.MODE_PRIVATE)
    private val auth = "https://auth.openai.com"
    private val api = "https://api.openai.com/v1"
    private val encode = Base64.getUrlEncoder().withoutPadding()
    private val decode = Base64.getUrlDecoder()
    private fun random() = encode.encodeToString(ByteArray(32).also { SecureRandom().nextBytes(it) })
    private fun form(values: Map<String,String>) = values.entries.joinToString("&") {
        it.key + "=" + URLEncoder.encode(it.value, "UTF-8")
    }
    private fun key(): SecretKey {
        val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        val name = "SkyGlideAccount"
        (store.getKey(name, null) as? SecretKey)?.let { return it }
        return KeyGenerator.getInstance("AES", "AndroidKeyStore").apply {
            init(KeyGenParameterSpec.Builder(name, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        }.generateKey()
    }
    private fun save(data: JSONObject) {
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, key())
        val blob = cipher.iv + cipher.doFinal(data.toString().toByteArray())
        check(prefs.edit().putString("session", encode.encodeToString(blob)).commit())
    }
    private fun session(): JSONObject? {
        val blob = decode.decode(prefs.getString("session", null) ?: return null)
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, blob, 0, 12))
        return JSONObject(String(cipher.doFinal(blob, 12, blob.size - 12), Charsets.UTF_8))
    }
    fun identity() = session()?.getString("label").orEmpty()
    fun registered() = prefs.contains("client")
    private fun request(url: String, body: String? = null, bearer: String? = null, stream: Boolean = false): String {
        val connection = URL(url).openConnection() as HttpsURLConnection
        try {
            connection.instanceFollowRedirects = false
            connection.connectTimeout = 12000
            connection.readTimeout = 45000
            connection.useCaches = false
            if (bearer != null) connection.setRequestProperty("Authorization", "Bearer $bearer")
            if (body != null) {
                connection.doOutput = true
                connection.setRequestProperty("Content-Type", if (stream) "application/json" else "application/x-www-form-urlencoded")
                connection.outputStream.use { it.write(body.toByteArray()) }
            }
            if (connection.responseCode !in 200..299) throw IOException("Request declined")
            connection.inputStream.bufferedReader().use { reader ->
                if (!stream) return reader.readText()
                val answer = StringBuilder()
                while (true) {
                    val line = reader.readLine() ?: break
                    if (!line.startsWith("data:")) continue
                    val event = JSONObject(line.substring(5).trim())
                    when (event.optString("type")) {
                        "response.output_text.delta", "response.refusal.delta" -> answer.append(event.getString("delta"))
                        "response.completed" -> return answer.toString().ifBlank { "No text returned." }
                        "response.failed", "response.incomplete", "error" -> break
                    }
                    check(answer.length <= 250000)
                }
                throw IOException("Incomplete response")
            }
        } finally { connection.disconnect() }
    }
    private fun validate(id: String, client: String, nonce: String?): JSONObject {
        val part = id.split('.')
        require(part.size == 3)
        fun json(value: String) = JSONObject(String(decode.decode(value), Charsets.UTF_8))
        val header = json(part[0])
        require(header.getString("alg") == "RS256")
        val keys = JSONObject(request("$auth/.well-known/jwks.json")).getJSONArray("keys")
        val jwk = (0 until keys.length()).map { keys.getJSONObject(it) }.single {
            it.getString("kid") == header.getString("kid") && it.optString("kty") == "RSA"
        }
        fun number(field: String) = BigInteger(1, decode.decode(jwk.getString(field)))
        val publicKey = KeyFactory.getInstance("RSA").generatePublic(RSAPublicKeySpec(number("n"), number("e")))
        val signature = Signature.getInstance("SHA256withRSA")
        signature.initVerify(publicKey)
        signature.update((part[0] + "." + part[1]).toByteArray())
        require(signature.verify(decode.decode(part[2])))
        val claims = json(part[1])
        val aud = claims.get("aud")
        require(aud == client || (aud is JSONArray && (0 until aud.length()).any { aud.getString(it) == client }))
        require(claims.optString("azp",client) == client && claims.getString("iss") == auth)
        require(claims.getLong("exp") > System.currentTimeMillis()/1000 && claims.getString("sub").isNotBlank())
        if (nonce != null) require(claims.getString("nonce") == nonce)
        return claims
    }
    private fun exchange(values: Map<String,String>, nonce: String?, previous: JSONObject? = null): JSONObject {
        val client = prefs.getString("client", null) ?: error("Register first")
        val data = JSONObject(request("$auth/api/accounts/oauth/token", form(values + mapOf("resource" to api, "client_id" to client))))
        val record = previous ?: JSONObject()
        if (nonce != null || data.has("id_token")) {
            val claims = validate(data.getString("id_token"), client, nonce)
            val subject = claims.getString("sub")
            check(prefs.getString("subject",subject) == subject)
            check(prefs.edit().putString("subject",subject).commit())
            record.put("label",claims.optString("email").ifBlank { "Connected account" })
        }
        for (k in listOf("id_token","access_token","refresh_token","scope")) if (data.has(k)) record.put(k,data.getString(k))
        check(data.getString("access_token").isNotBlank())
        record.put("until",System.currentTimeMillis()/1000 + data.getLong("expires_in"))
        save(record)
        return record
    }
    @Volatile private var listener: ServerSocket? = null
    fun cancel() { listener?.close() }
    fun connect(open: (Uri) -> Unit) {
        val state = random()
        val nonce = random()
        val verifier = random()
        val host = prefs.getString("host",null) ?: "urn:uuid:" + UUID.randomUUID()
        check(prefs.edit().putString("host",host).commit())
        val client = prefs.getString("client",null)
        ServerSocket(0, 4, InetAddress.getByName("127.0.0.1")).use { socket ->
            listener = socket
            val redirect = "http://127.0.0.1:${socket.localPort}/auth/callback"
            val args = mutableMapOf("client_id" to (client ?: "dynamic_agent_client"), "ext_agent_host_id" to host,
                "redirect_uri" to redirect, "response_type" to "code", "resource" to api, "nonce" to nonce,
                "state" to state, "scope" to "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct",
                "code_challenge_method" to "S256", "code_challenge" to encode.encodeToString(
                    MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray())))
            if (client == null) args["agent_name_hint"] = "SkyGlide"
            open(Uri.parse("$auth/api/accounts/authorize?" + form(args)))
            val end = SystemClock.elapsedRealtime() + 180000
            while (SystemClock.elapsedRealtime() < end) {
                socket.soTimeout = (end - SystemClock.elapsedRealtime()).toInt().coerceAtLeast(1)
                val callback = socket.accept().use { peer ->
                    peer.soTimeout = 4000
                    val reader = peer.getInputStream().bufferedReader()
                    val line = StringBuilder()
                    while (line.length < 16384) {
                        val c = reader.read()
                        if (c == -1 || c == 13 || c == 10) break
                        line.append(c.toChar())
                    }
                    if (!line.startsWith("GET /auth/callback?")) return@use null
                    val uri = Uri.parse("http://127.0.0.1" + line.toString().split(" ")[1])
                    if (uri.getQueryParameters("state") != listOf(state)) return@use null
                    runCatching { peer.getOutputStream().write(("HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nCache-Control: no-store\r\nConnection: close\r\n\r\nReturn to SkyGlide to check your connection.").toByteArray()) }
                    uri
                } ?: continue
                check(callback.getQueryParameter("error") == null)
                val code = callback.getQueryParameters("code").single()
                val issued = callback.getQueryParameter("client_id") ?: client ?: error("Missing client")
                require(issued.isNotBlank() && issued != "dynamic_agent_client" && (client == null || client == issued))
                check(prefs.edit().putString("client",issued).commit())
                exchange(mapOf("grant_type" to "authorization_code","code" to code,"code_verifier" to verifier,
                    "redirect_uri" to redirect),nonce)
                return
            }
            error("Timed out")
        }
    }
    fun disconnect(): Boolean {
        val confirmed = runCatching {
            val token = session()?.optString("refresh_token").orEmpty()
            if (token.isBlank()) return@runCatching false
            repeat(2) { attempt ->
                if (attempt == 1) Thread.sleep(900)
                if (runCatching { request("$auth/api/accounts/oauth/revoke",form(mapOf("token" to token,
                    "client_id" to prefs.getString("client","").orEmpty(),"token_type_hint" to "refresh_token"))) }.isSuccess)
                    return@runCatching true
            }
            false
        }.getOrDefault(false)
        check(prefs.edit().remove("session").commit())
        return confirmed
    }
    fun forget() { check(!prefs.contains("session")); check(prefs.edit().remove("client").remove("subject").commit()) }
    private fun access(): String {
        var data = session() ?: error("Sign in")
        if (data.getLong("until") <= System.currentTimeMillis()/1000 + 90) {
            data = exchange(mapOf("grant_type" to "refresh_token","refresh_token" to data.getString("refresh_token")),null,data)
        }
        check("chatgpt.tokens.use.direct" in data.getString("scope").split(" "))
        return data.getString("access_token")
    }
    fun models(): List<Pair<String,String>> {
        val list = JSONObject(request("$api/models",bearer=access())).getJSONArray("models")
        return (0 until list.length()).map { list.getJSONObject(it) }.filter { it.optString("visibility") == "list" }
            .map { it.getString("slug") to it.getString("display_name") }
    }
    fun ask(model: String, text: String): String {
        val message = JSONObject().put("role","user").put("content",text)
        val body = JSONObject().put("model",model).put("input",JSONArray().put(message)).put("stream",true).put("store",false)
        return request("$api/responses",body.toString(),access(),true)
    }
}
