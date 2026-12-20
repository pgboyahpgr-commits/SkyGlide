package dev.glidecue

import org.junit.Assert.*
import org.junit.Test

class PlanDeviceTest {
    @Test fun planCommandsRequireSingleSupportedPreview() {
        val wifi = parseProposal("""{"command":"Open Wi-Fi"}""")
        assertEquals(Destination.WIFI, (wifi as PhoneResult.Preview).target)
        listOf(
            """{"answer":"Open camera"}""",
            """{"command":"Open camera","other":"Open settings"}""",
            """{"command":"Open camera\nOpen settings"}""",
            """{"command":"Open https://example.com"}""",
            """{"command":"Send a message"}""",
            "Open camera"
        ).forEach { assertTrue(parseProposal(it) is PhoneResult.Answer) }
    }
}
