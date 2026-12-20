package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class QuickActionsTest {
    @Test fun onlyRoutineNavigationSkipsReview() {
        for (s in listOf("Go home","Scroll down","Find Search","Tap Search","Circle Help","Write on screen Buy milk"))
            assertTrue(s, panelCommand(s, 0)!!.canNavigate())
        for (s in listOf("Tap Send","Tap Delete","Tap Pay","Tap Allow","Type hello","Show notifications"))
            assertFalse(s, panelCommand(s, 0)!!.canNavigate())
        assertTrue(quickDestination(Destination.TIMER))
        assertFalse(quickDestination(Destination.CALENDAR))
        assertFalse(quickDestination(Destination.PLACE))
        for (s in listOf("Pay now", "Buy", "Allow", "Transfer money", "Delete all"))
            assertFalse(s, safeToInvoke(s))
    }
    @Test fun theBarTreatsWrittenContentAsData() {
        assertEquals(Command("note","Tap Send"), panelCommand("Write on screen Tap Send",0))
        assertEquals(Command("note","Pick up tea"), panelCommand("Write on the screen Pick up tea",0))
        assertEquals(Command("type","Hello, there!"), panelCommand("Type Hello, there!",0))
        assertNull(panelCommand("Type x\nSend",0))
        assertNull(parseCommand("Type hello"))
        assertNull(Natural().safeFinal(listOf("Type hello"),.93f,0))
    }
    @Test fun voiceHandoffOnlyAcceptsUnambiguousInWindowCommands() {
        assertTrue(Command("down").windowRoutine())
        assertFalse(Command("home").windowRoutine())
        assertFalse(Command("type", "Hello").windowRoutine())
        assertEquals("tap", quickVoiceTap(listOf("Tap Search"), .93f)?.verb)
        assertNull(quickVoiceTap(listOf("Tap Search", "Tap Pay"), .9f))
        assertNull(quickVoiceTap(listOf("Tap Help"), .4f))
        assertNull(quickVoiceTap(listOf("Tap Allow"), .98f))
        assertNull(quickVoiceTap(listOf("Tap Send"), .98f))
        assertTrue(planLimited(accountNotice(429)))
        assertFalse(planLimited(accountNotice(401)))
    }
    @Test fun rejectInvalidConfidence() {
        assertTrue(needsRepeat(Float.NaN))
        assertTrue(needsRepeat(.5f))
        assertTrue(needsRepeat(2f))
    }
}
