package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class CommandTest {
    @Test fun conversationIsBoundedAndNeverInterpretsModelTextAsAnAction() {
        val chat = Conversation()
        for (n in 1..5) chat.remember("question$n", "Tap Send")
        val prompt = chat.prompt("next", "te-IN")
        assertFalse(prompt.contains("question2"))
        assertTrue(prompt.contains("question3"))
        chat.clear()
        assertFalse(chat.prompt("new","en-IN").contains("Tap Send"))
        assertTrue(endConversation("ఆపు"))
        assertTrue(endConversation("रुको।"))
        assertFalse(endConversation("stopwatch"))
    }
    @Test fun followingRequiresAnExplicitCommand() {
        assertEquals(Command("follow"),parseCommand("Follow headings"))
        assertEquals(Command("follow"),parseCommand("హెడ్డింగ్స్ ఫాలో చేయి"))
        assertEquals(Command("follow"),parseCommand("हेडिंग फॉलो करो"))
        assertNull(parseCommand("Follow headings then click"))
        assertEquals(Command("note","Follow headings"),parseCommand("Note Follow headings"))
    }

    @Test fun spokenSeparatorsKeepTheWholeRequestReadOnly() {
        assertEquals(Command("note", "Read this;Tap Send"), parseCommand("Note Read this next note Tap Send"))
        assertEquals(Command("note", "एक;दो"), parseCommand("नोट लिखो एक अगला नोट दो"))
        assertEquals(Command("note", "ఒకటి;రెండు"), parseCommand("నోట్ రాయి ఒకటి తర్వాతి నోట్ రెండు"))
        assertNull(parseCommand("Note A next note B next note C next note D"))
        assertNull(parseCommand("Note A; ;B"))
        assertEquals(Command("circle", "Search"), parseCommand("Search circle karo"))
        assertEquals(Command("underline", "Save"), parseCommand("Save underline cheyi"))
        assertEquals(Command("circle", "Help"), parseCommand("Help సర్కిల్ చేయి"))
        assertEquals(Command("underline", "विवरण"), parseCommand("विवरण अंडरलाइन करो"))
        assertEquals(Command("tap", "Search circle karo"), parseCommand("Tap Search circle karo"))
    }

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
