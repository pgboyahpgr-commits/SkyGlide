package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class RouteTimingTest {
    @Test fun localAndProviderSamplesStaySeparate() {
        VoiceTimings.clear()
        VoiceTimings[GuideSpeech.LOCAL].ready.add(40)
        VoiceTimings[GuideSpeech.SYSTEM].ready.add(390)
        val report = VoiceTimings.report()
        assertEquals(2, report.size)
        assertTrue(report.any { it.contains("On device") && it.contains("p95 40 ms") })
        assertTrue(report.any { it.contains("Phone speech service") && it.contains("p95 390 ms") })
        VoiceTimings.clear()
        assertTrue(VoiceTimings.report().isEmpty())
    }
}
