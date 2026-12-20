package dev.glidecue

import java.io.IOException
import org.junit.Assert.*
import org.junit.Test

class AccountProtocolTest {
    @Test fun grantRequiresAnExactPermissionAndCredentials() {
        assertFalse(hasPlanAccess("openid email", "sample"))
        assertFalse(hasPlanAccess("chatgpt.tokens.use.direct.extra", "sample"))
        assertFalse(hasPlanAccess("chatgpt.tokens.use.direct", ""))
        assertTrue(hasPlanAccess("openid chatgpt.tokens.use.direct profile", "sample"))
    }

    @Test fun acceptsOnlyThisBrowserReturn() {
        val host = "127.0.0.1:60582"
        val path = "/auth/callback?code=a&state=b"
        fun parse(headers: String, method: String = "GET") =
            callbackTarget("$method $path HTTP/1.1\r\n$headers\r\n\r\n".reader().buffered(), host)
        assertEquals(path, parse("host: $host"))
        assertNull(parse("Host: $host", "POST"))
        assertNull(parse("Host: 127.0.0.1:60581"))
        assertNull(parse("Host: $host\r\nHost: $host"))
        assertNull(parse("Accept: */*"))
    }

    @Test fun enforceResponseLimits() {
        assertEquals("abc", "abc".reader().buffered().readBounded(3))
        assertThrows(IOException::class.java) { "abcd".reader().buffered().readBounded(3) }
        assertThrows(IOException::class.java) { "abcd\n".reader().buffered().boundedLine(3) }
    }
}
