package dev.glidecue

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ReviewedActionFeedbackTest {
    @Test fun acceptedTapIsNotPresentedAsAConfirmedResult() {
        val verb = parseCommand("Tap Search")!!.verb
        assertEquals("Tap sent. The result isn’t verified.", reviewedActionFeedback(verb, true))
    }

    @Test fun bothScrollDirectionsAreOnlyDispatched() {
        for (input in listOf("Scroll up", "Scroll down")) {
            val verb = parseCommand(input)!!.verb
            assertEquals("Scroll sent. The result isn’t verified.", reviewedActionFeedback(verb, true))
        }
    }

    @Test fun visibleMarksAreNotPresentedAsTaps() {
        for (input in listOf("Find Search", "Circle Search", "Underline Search")) {
            val verb = parseCommand(input)!!.verb
            assertEquals("Marker shown. Nothing tapped.", reviewedActionFeedback(verb, true))
        }
    }

    @Test fun rejectedActionsStillShowTheExistingFailure() {
        for (verb in listOf("tap", "down", "up", "find", "circle", "underline", "home")) {
            assertEquals("No unique, available target. Try the exact label.", reviewedActionFeedback(verb, false))
        }
    }

    @Test fun otherActionsKeepTheirExistingFeedback() {
        for (verb in listOf("home", "back", "recent", "notifications", "follow", "headings", "note", "unknown")) {
            assertNull(reviewedActionFeedback(verb, true))
        }
    }
}
