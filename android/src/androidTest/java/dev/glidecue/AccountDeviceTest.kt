package dev.glidecue

import android.Manifest
import android.content.ComponentName
import android.content.Context
import android.view.WindowManager
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createEmptyComposeRule
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test

class AccountDeviceTest {
    @get:Rule val ui = createEmptyComposeRule()

    @Test fun useDeviceLanguageUnlessOverridden() {
        val key = android.speech.RecognizerIntent.EXTRA_LANGUAGE
        val request = localSpeechRequest("", true)
        assertEquals(java.util.Locale.getDefault().toLanguageTag(), request.getStringExtra(key))
        assertEquals(700L, request.getLongExtra(android.speech.RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, -1L))
        assertTrue(request.getBooleanExtra(android.speech.RecognizerIntent.EXTRA_PARTIAL_RESULTS, false))
        assertTrue(request.getBooleanExtra(android.speech.RecognizerIntent.EXTRA_PREFER_OFFLINE, false))
        assertEquals("te-IN", localSpeechRequest("te-IN", true).getStringExtra(key))
    }

    @Test fun onlyCompleteAssistantMessagesReachReview() {
        val response = org.json.JSONObject("""{"status":"completed","output":[{"type":"reasoning"},
            {"type":"message","status":"completed","role":"assistant",
             "content":[{"type":"output_text","text":"{\"command\":\"Open Camera\"}"}]}]}""")
        val raw = completedText(response, "")
        val preview = parseProposal(raw) as PhoneResult.Preview
        assertEquals(Destination.CAMERA, preview.target)
        assertEquals(raw, completedText(response, raw))
        assertTrue(runCatching { completedText(response, "different") }.isFailure)
        response.put("status", "incomplete")
        assertTrue(runCatching { completedText(response, raw) }.isFailure)
    }

    @Test fun accountScreenIsPrivateAndDoesNotStartAudioOrSignIn() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val before = context.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        val info = context.packageManager.getActivityInfo(ComponentName(context, AccountActivity::class.java), 0)
        assertFalse(info.exported)
        ActivityScenario.launch(AccountActivity::class.java).use { scenario ->
            scenario.onActivity {
                assertTrue(it.window.attributes.flags and WindowManager.LayoutParams.FLAG_SECURE != 0)
            }
            ui.waitUntil(10000) {
                ui.onAllNodesWithText("Continue with ChatGPT").fetchSemanticsNodes().isNotEmpty()
            }
            ui.onNodeWithText("List available models").assertDoesNotExist()
            ui.onNodeWithText("Back to SkyGlide").performScrollTo().assertIsDisplayed()
        }
        assertEquals(before, context.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
    }
}
