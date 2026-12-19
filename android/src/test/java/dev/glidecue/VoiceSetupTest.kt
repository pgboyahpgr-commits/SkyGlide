package dev.glidecue

import org.junit.Assert.assertEquals
import org.junit.Test

class VoiceSetupTest {
    @Test fun requiresSupportedAndroidBeforeOtherChecks() {
        assertEquals(LocalVoiceInput.ANDROID_TOO_OLD, LocalVoiceInput.from(26, false, false))
        assertEquals(LocalVoiceInput.ANDROID_TOO_OLD, LocalVoiceInput.from(30, true, true))
    }

    @Test fun doesNotAskForPermissionWhenNoLocalServiceCanRun() {
        assertEquals(LocalVoiceInput.NO_SERVICE, LocalVoiceInput.from(31, false, false))
        assertEquals(LocalVoiceInput.NO_SERVICE, LocalVoiceInput.from(35, false, true))
    }

    @Test fun distinguishesPermissionFromAbilityToTest() {
        assertEquals(LocalVoiceInput.NEEDS_PERMISSION, LocalVoiceInput.from(35, true, false))
        assertEquals(LocalVoiceInput.CAN_TEST, LocalVoiceInput.from(35, true, true))
    }
}
