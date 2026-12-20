package dev.glidecue

import java.io.BufferedReader
import java.io.IOException

internal fun hasPlanAccess(scope: String, access: String) =
    access.isNotBlank() && "chatgpt.tokens.use.direct" in scope.split(' ')

internal fun BufferedReader.readBounded(limit: Int): String {
    val result = StringBuilder()
    val buffer = CharArray(8192)
    while (true) {
        val size = read(buffer)
        if (size == -1) return result.toString()
        if (result.length + size > limit) throw IOException("Response too large")
        result.append(buffer, 0, size)
    }
}

internal fun BufferedReader.boundedLine(limit: Int): String? {
    val result = StringBuilder()
    while (result.length <= limit) {
        when (val c = read()) {
            -1 -> return null
            10 -> return result.toString().removeSuffix("\r")
            else -> result.append(c.toChar())
        }
    }
    throw IOException("Line too long")
}

// Only accept a browser return for this listener. Ignore unrelated connections.
internal fun callbackTarget(reader: BufferedReader, host: String): String? {
    val parts = reader.boundedLine(16384)?.split(' ') ?: return null
    if (parts.size != 3 || parts[0] != "GET" || !parts[1].startsWith("/auth/callback?") ||
        '#' in parts[1] || parts[2] !in listOf("HTTP/1.0", "HTTP/1.1")) return null
    var matched = false
    var remaining = 16384
    while (remaining > 0) {
        val line = reader.boundedLine(remaining) ?: return null
        remaining -= line.length + 1
        if (line.isEmpty()) return parts[1].takeIf { matched }
        if (line.substringBefore(':').trim().equals("Host", ignoreCase = true)) {
            if (matched || line.substringAfter(':').trim() != host) return null
            matched = true
        }
    }
    return null
}

internal class AccountFailure(val notice: String) : IOException(notice)

// Map statuses to fixed messages. Never display callback URLs, tokens or server bodies.
internal fun accountNotice(status: Int) = when (status) {
    400 -> "That request was rejected. Start sign-in again or choose another available model."
    401 -> "Session expired. Reconnect your account."
    403 -> "This account, workspace or region does not allow that request. Local mode is available."
    429 -> "Usage limit reached. Try again later or use local mode."
    in 500..599 -> "The service is unavailable. Try again later."
    else -> "Connection failed. Check your network and try again."
}
