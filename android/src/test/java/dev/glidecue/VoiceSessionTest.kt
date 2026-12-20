package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class VoiceSessionTest {
    @Test fun shortcutsCheckIdentityAndKeepPrivateActionsUnderReview() {
        assertTrue(quickDestination(Destination.APP, "com.android.chrome"))
        assertTrue(quickDestination(Destination.WIFI))
        assertFalse(quickDestination(Destination.APP, "com.fake.chrome"))
        assertFalse(quickDestination(Destination.CAMERA))
        assertFalse(quickDestination(Destination.SEARCH))
        assertEquals(Destination.APP, (PhoneCommands.parse("Launch Chrome", emptyList(), null) as PhoneResult.Preview).target)
        assertEquals("Chrome", (PhoneCommands.parse("Hey SkyGlide, could you please open Chrome for me?", emptyList(), null) as PhoneResult.Preview).value)
        assertEquals(PhoneResult.Unknown, PhoneCommands.parse("Don't start Chrome", emptyList(), null))
        assertEquals(Destination.TIMER, (PhoneCommands.parse("Start a timer for 5 minutes", emptyList(), null) as PhoneResult.Preview).target)
    }
    @Test fun versionOrder() {
        assertFalse(newerVersion("v0.12.0-rc.9", "v0.12.0-rc.15"))
        assertTrue(newerVersion("v0.12.0", "v0.12.0-rc.15"))
        assertFalse(newerVersion("v2.0.0/../", "v0.12.0"))
    }

    @Test fun lowConfidenceDoesNotSubmit() {
        assertTrue(needsRepeat(.2f))
        assertFalse(needsRepeat(.9f))
        assertFalse(needsRepeat(null))
        assertFalse(needsRepeat(-1f))
    }
    @Test fun rollingTimingsAreBoundedAndErasable() {
        val d = Durations()
        assertNull(d.summary("Action"))
        for (n in 0L..64L) d.add(n)
        assertEquals("Action · 64 samples\nMedian 32.5 ms · p95 61 ms",d.summary("Action"))
        d.clear()
        assertNull(d.summary("Action"))
    }

    @Test fun onlyFreshSuccessfulActionsHaveReferences() {
        val session = Natural()
        assertNull(session.resolve("Again", 0))
        val down = session.resolve("Hey SkyGlide, could you show me more?", 1)
        assertEquals(Command("down"), down)
        session.remember(down, 5)
        assertEquals(down, session.resolve("a little further", 10))
        assertEquals(Command("up"), session.resolve("the other way", 11))
        assertNull(session.resolve("again", 20005))
        session.remember(session.resolve("Where is the Search button?", 30000), 30000)
        assertEquals(Command("circle", "Search"), session.resolve("circle that", 30010))
        session.remember(null, 30020)
        assertNull(session.resolve("circle it", 30021))
    }

    @Test fun refuseUnsafeAndUncertainSpeech() {
        val session = Natural()
        for (text in listOf("click Send", "tap Save", "go home", "go back", "show notifications",
                "do not scroll down", "scroll down then tap Pay", "Follow headings", "install app")) {
            assertNull(session.safeFinal(listOf(text), .98f, 1))
        }
        assertNull(session.safeFinal(listOf("scroll up","scroll down"), .98f, 1))
        assertNull(session.safeFinal(listOf("no","scroll down"), .98f, 1))
        assertNull(session.safeFinal(listOf("scroll up"), .3f, 1))
        assertEquals(Command("note","Next."),session.safeFinal(listOf("Note Next."), .98f, 1))
        assertEquals(Command("note","tap Send"),session.safeFinal(listOf("note tap Send"), .98f, 1))
        assertEquals(Command("down"),session.safeFinal(listOf("కింద చూపించు"), null, 1))
        assertEquals(Command("up"),session.safeFinal(listOf("ऊपर दिखाओ"), .9f, 2))
    }

    @Test fun springConvergesRegardlessOfFrameCadenceAndThenSleeps() {
        val a = VoiceBars()
        val b = VoiceBars()
        val bands = DoubleArray(5) { .8 }
        assertTrue(a.level(bands, 0))
        assertTrue(b.level(bands, 0))
        for (i in 1L..6L) a.advance(i * 16)
        b.advance(96)
        assertArrayEquals(a.heights, b.heights, .0001f)
        assertTrue(a.heights.all { it in 0.4f..0.6f })
        assertFalse(a.advance(900))
        assertFalse(a.level(bands, 920))
        assertTrue(a.level(DoubleArray(5), 950))
        assertFalse(a.advance(1700))
        assertTrue(a.heights.all { it == 0f })
    }
}
