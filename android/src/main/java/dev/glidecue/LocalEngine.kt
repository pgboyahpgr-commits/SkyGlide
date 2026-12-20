package dev.glidecue

import java.net.HttpURLConnection
import java.net.Proxy
import java.net.URL
import org.json.JSONArray
import org.json.JSONObject

/** One user-selected loopback service. No keys, browser session, tools or screen data. */
internal class LocalEngine(private val port: Int) {
    init { require(port in 1024..65535) }

    private fun request(path: String, json: JSONObject? = null): JSONObject {
        val url = URL("http://127.0.0.1:$port/v1/$path")
        val c = url.openConnection(Proxy.NO_PROXY) as HttpURLConnection
        try {
            c.connectTimeout = 3000
            c.readTimeout = if (json == null) 6000 else 60000
            c.instanceFollowRedirects = false
            c.useCaches = false
            c.setRequestProperty("Accept", "application/json")
            if (json != null) {
                c.doOutput = true
                c.setRequestProperty("Content-Type", "application/json")
                val body = json.toString().toByteArray()
                c.setFixedLengthStreamingMode(body.size)
                c.outputStream.use { it.write(body) }
            }
            check(c.responseCode == 200)
            return c.inputStream.bufferedReader().use { JSONObject(it.readBounded(512 * 1024)) }
        } finally { c.disconnect() }
    }

    fun models(): List<String> {
        val data = request("models").getJSONArray("data")
        return (0 until data.length()).mapNotNull { data.optJSONObject(it)?.optString("id") }
            .filter { it.isNotBlank() && it.length <= 160 && it.none { ch -> ch.isISOControl() } }
            .distinct().take(32)
    }

    fun ask(model: String, text: String, draft: Boolean): String {
        require(model.isNotBlank() && text.isNotBlank() && text.length <= 2000)
        val messages = JSONArray()
        if (draft) messages.put(JSONObject().put("role", "system").put("content",
            "Translate the request into one supported Android command. Output just the command. " +
            "Allowed forms: Open Camera, Open Wi-Fi, Open Settings, Open APP, Map PLACE, " +
            "Search for WORDS, Timer for NUMBER minutes. Never claim to have run a command. " +
            "For unsupported or ambiguous requests output UNSUPPORTED."))
        messages.put(JSONObject().put("role","user").put("content",text))
        val body = JSONObject().put("model",model).put("messages",messages).put("stream",false)
            .put("max_tokens", if (draft) 80 else 512)
        val choice = request("chat/completions",body).getJSONArray("choices").getJSONObject(0)
        if (draft) check(choice.optString("finish_reason") == "stop")
        val answer = choice.getJSONObject("message").getString("content").trim()
        check(answer.isNotBlank() && answer.length <= 12000)
        return answer
    }
}

// Only parsed previews are returned to Home. The caller still has to confirm the action.
internal fun localDraft(text: String) =
    PhoneCommands.parse(text, emptyList(), null) as? PhoneResult.Preview
