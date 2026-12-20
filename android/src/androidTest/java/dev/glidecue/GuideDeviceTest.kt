package dev.glidecue

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.compose.ui.test.*
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.junit4.createEmptyComposeRule
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test

class GuideDeviceTest {
    @get:Rule val ui = createEmptyComposeRule()

    @Test fun homeRunsLocalMathAndInvalidatesEditedPreviews() {
        ActivityScenario.launch(Main::class.java).use {
            val field = ui.onNode(hasSetTextAction())
            field.performScrollTo().performTextReplacement("18 times 4")
            field.assertTextContains("18 times 4")
            field.performImeAction()
            ui.onNodeWithText("18 times 4 = 72").performScrollTo().assertIsDisplayed()
            field.performScrollTo().performTextReplacement("Open Camera")
            field.assertTextContains("Open Camera")
            // Invoke the button independently of keyboard inset transitions.
            ui.onNodeWithContentDescription("Run").performScrollTo().performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Confirm").assertExists()
            field.performTextReplacement("Open Settings")
            ui.onNodeWithText("Confirm").assertDoesNotExist()
        }
    }

    @Test fun phoneToolsAndCompanionStayLocal() {
        val app = ApplicationProvider.getApplicationContext<Context>()
        val before = app.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        ActivityScenario.launch(Main::class.java).use {
            ui.onNodeWithContentDescription("Settings").performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Sky").performScrollTo().assertIsDisplayed()
            ui.onNodeWithText("Phone tools").performScrollTo().performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Where is Tide?").performScrollTo().performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Tide").assertIsSelected()
            ui.onNodeWithText("Open it").performScrollTo().performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("You opened Tide.", substring = true).assertExists()
            ui.onNodeWithText("Close").performClick()
            ui.onNodeWithText("Change list").performScrollTo().performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Dawn").assertExists()
            ui.onNodeWithText("Tide").assertDoesNotExist()
        }
        assertEquals(before, app.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
    }

    @Test fun accountStartsDisconnectedAndLocalModeNeedsNoGrant() {
        val app = ApplicationProvider.getApplicationContext<Context>()
        val before = app.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        ActivityScenario.launch(AccountActivity::class.java).use {
            ui.onNodeWithText("Continue with ChatGPT").assertIsEnabled()
            ui.onNodeWithText("List available models").assertDoesNotExist()
            ui.onNodeWithText("Keep using local mode").assertIsEnabled()
        }
        assertEquals(before, app.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
        assertFalse(android.security.NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted)
    }

    @Test fun launchAndReviewDoNotOpenTheMicrophone() {
        val app = ApplicationProvider.getApplicationContext<Context>()
        val before = app.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        ActivityScenario.launch(Main::class.java).use {
            ui.onNodeWithText("ChatGPT ↗").assertExists()
        }
        val request = Intent(app, Request::class.java).putExtra("package","test.reader")
            .putExtra("session", 5L).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        ActivityScenario.launch<Request>(request).use {
            ui.onNodeWithText("test.reader").assertExists()
            ui.onNodeWithText("Hands-free").assertExists()
            if (Build.VERSION.SDK_INT < 31) {
                assertFalse(GuideSpeech.LOCAL.available(app))
                ui.onNodeWithText("Listen on device · 1 min").assertDoesNotExist()
            }
            ui.onNodeWithText("One request").assertExists()
        }
        assertEquals(before, app.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
        assertEquals(PackageManager.PERMISSION_GRANTED, app.checkSelfPermission(Manifest.permission.INTERNET))
    }
}

// Render each availability combination without requiring a speech pack.
// These tests verify consent and routing, never feed synthetic commands to a phone.
class VoiceChoiceTest {
    @get:Rule val ui = createComposeRule()

    @Test fun usingTheSystemProviderRequiresANewDecisionEachTime() {
        val calls = mutableListOf<GuideSpeech>()
        ui.setContent { VoiceChoice(false, true) { calls.add(it) } }
        val button = ui.onNodeWithText("Phone speech service · 30 sec")
        button.performClick()
        ui.onNodeWithText("Cancel").performClick()
        assertTrue(calls.isEmpty())
        button.performClick()
        ui.onNodeWithText("Allow this session").performClick()
        assertEquals(listOf(GuideSpeech.SYSTEM),calls)
        button.performClick()
        ui.onNodeWithText("Cancel").performClick()
        assertEquals(1,calls.size)
    }

    @Test fun localChoiceDoesNotSelectThePhoneProvider() {
        val calls = mutableListOf<GuideSpeech>()
        ui.setContent { VoiceChoice(true, true) { calls.add(it) } }
        ui.onNodeWithText("Listen on device · 1 min").performClick()
        assertEquals(listOf(GuideSpeech.LOCAL),calls)
        ui.onNodeWithText("Listen on device until I stop").performClick()
        assertEquals(listOf(GuideSpeech.LOCAL, GuideSpeech.CONTINUOUS), calls)
    }

    @Test fun missingRecognizerKeepsTypingAvailable() {
        ui.setContent { VoiceChoice(false, false) { fail("No recognizer installed") } }
        ui.onNodeWithText("No speech service found", substring = true).assertExists()
        ui.onNodeWithText("Listen on device · 1 min").assertDoesNotExist()
        ui.onNodeWithText("Phone speech service · 30 sec").assertDoesNotExist()
    }
}
