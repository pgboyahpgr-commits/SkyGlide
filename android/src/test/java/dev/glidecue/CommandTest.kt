package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class CommandTest {
    @Test fun parsesOnlyTheSupportedActionSet() {
        assertEquals(Command("find","My File"),parseCommand("Find My File"))
        assertEquals(Command("tap","Search"),parseCommand("Tap Search."))
        assertEquals(Command("down"),parseCommand("नीचे स्क्रॉल करो"))
        assertEquals(Command("back"),parseCommand("వెనక్కి"))
        assertEquals(Command("home"),parseCommand("Go Home"))
        for (text in listOf("","click","tap \nSend","tap \u202eSend","install app","type a","tap "+"a".repeat(120))) {
            assertNull(text,parseCommand(text))
        }
    }
}
