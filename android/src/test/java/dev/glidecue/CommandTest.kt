package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class CommandTest {
    @Test fun temporaryNotesAndMarksDoNotDispatchInput() {
        assertEquals(Command("note","Tap Send;Review later."),parseCommand("Note Tap Send; Review later."))
        assertEquals(Command("note","कल"),parseCommand("नोट लिखो कल"))
        assertEquals(Command("note","రేపు"),parseCommand("నోట్ రాయి రేపు"))
        assertEquals(Command("headings"),parseCommand("Show headings"))
        assertEquals(Command("underline","Save"),parseCommand("Underline Save"))
        assertEquals(Command("circle","Save"),parseCommand("Circle Save"))
        assertEquals(Command("up"),parseCommand("Paiki scroll cheyi"))
        for(text in listOf("Note a;;b","Note a;b;c;d","Note a\u2028b","Note ;")) assertNull(parseCommand(text))
    }

    @Test fun placementReviewIsNotACommandChannel() {
        val token = "ab".repeat(16)
        assertEquals(Placement(token, "snap left"), placement("$token|snap left"))
        for (bad in listOf("0|center", "$token|click", "$token|center|type", "$token|center\n", "$token|maximize now"))
            assertNull(placement(bad))
    }

    @Test fun draftUsesUtf8AndAnUnsignedNetworkLength() {
        val text = "ఓపెన్ Chrome".repeat(30)
        val encoded = draftFrame(text)!!
        val length = (encoded[0].toInt() and 255) * 256 + (encoded[1].toInt() and 255)
        assertEquals(encoded.size - 2, length)
        assertEquals(text, String(encoded, 2, length, Charsets.UTF_8))
        for (bad in listOf("  ", "first\nsecond", "a".repeat(801))) assertNull(draftFrame(bad))
    }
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
