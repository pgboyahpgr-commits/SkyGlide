package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class PhonePlanTest {
    @Test fun literalActionsAndExplicitLaunch() {
        val plan = phonePlan("Please open the Calculator app then scroll down then tap Search")!!
        assertEquals("Calculator", plan.app)
        assertEquals(listOf(Command("down"), Command("tap", "Search")), plan.actions)
        assertEquals("Settings", phonePlan("Open Settings then scroll down")?.app)
        assertEquals("whatsapp", launcherKey("Whats App"))
        assertFalse(isSequence("Type hello then tap Send"))
        assertFalse(isSequence("Write on screen buy then pay"))
        assertNull(phonePlan("Open Chrome then tap Pay"))
        assertNull(phonePlan("Open Chrome then tap Send"))
        assertNull(phonePlan("Open Clock then tap Search then tap Home"))
        assertNull(phonePlan("Open Clock then type hello"))
        assertNull(phonePlan(List(9) { "scroll down" }.joinToString(" then ")))
    }
    @Test fun intentCannotBeGrantedByResponseText() {
        fun request(text: String) = PhoneCommands.parse(text, emptyList(), null) as PhoneResult.Preview
        assertTrue(request("Open Camera").immediate(explicit = true))
        assertFalse(request("Open Camera").immediate(explicit = false))
        assertTrue(request("Search for red pandas").immediate(explicit = true))
        assertFalse(request("Search for me@example.com").immediate(explicit = true))
        assertFalse(Command("type", "my password").canNavigate())
    }
}
