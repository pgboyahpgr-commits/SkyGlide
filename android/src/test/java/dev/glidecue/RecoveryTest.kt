package dev.glidecue

import org.junit.Test
import org.junit.Assert.*

class RecoveryTest {
    @Test fun repeatedFailuresBackOffThenRequireUserAction() {
        val recovery = SpeechRecovery()
        assertEquals(550L, recovery.retryDelay())
        assertEquals(1350L, recovery.retryDelay())
        assertNull(recovery.retryDelay())
        recovery.progress()
        assertEquals(550L, recovery.retryDelay())
    }
    @Test fun accountMessagesDistinguishTheRecoveryOptions() {
        assertTrue(accountNotice(401).contains("Reconnect"))
        assertTrue(accountNotice(403).contains("Local mode"))
        assertTrue(accountNotice(429).contains("limit"))
    }
}
