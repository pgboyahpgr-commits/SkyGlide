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
            ui.onNodeWithText("Keep using local mode").performScrollTo().assertIsDisplayed()
        }
        assertEquals(before, context.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
    }
}
