package dev.glidecue

import android.Manifest
import android.content.Context
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createEmptyComposeRule
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import androidx.test.runner.lifecycle.ActivityLifecycleMonitorRegistry
import androidx.test.runner.lifecycle.Stage
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test

class FocusDeviceTest {
    @get:Rule val ui = createEmptyComposeRule()

    @Test fun reviewSteerAndCancelWithoutGrantingMicOrOpeningCalendar() {
        val app = ApplicationProvider.getApplicationContext<Context>()
        val before = app.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        val scenario: ActivityScenario<Main> = ActivityScenario.launch(Main::class.java)
        try {
            ui.onNodeWithContentDescription("Settings").performSemanticsAction(androidx.compose.ui.semantics.SemanticsActions.OnClick)
            ui.onNodeWithText("Phone tools", substring = true).performScrollTo().performClick()
            ui.onNodeWithText("Plan a focus session").performScrollTo().performClick()
            ui.onNodeWithText("Try a 25-minute session").performScrollTo().performClick()
            ui.onNodeWithText("Keep focus card").performScrollTo().performClick()
            ui.onNodeWithText("Open Calendar draft").assertIsEnabled()
            ui.onNode(hasSetTextAction()).performScrollTo().performTextReplacement("Make it fifteen minutes")
            ui.onNodeWithText("Open Calendar draft").assertIsNotEnabled()
            ui.onNodeWithText("Preview").performScrollTo().performClick()
            ui.onNodeWithText("15 minutes").assertExists()
            ui.onNodeWithText("Open Calendar draft").assertDoesNotExist()
            ui.onNodeWithText("Stop and clear").performScrollTo().performClick()
            ui.onNodeWithText("Plan and card cleared from SkyGlide.").assertExists()
            ui.onNodeWithText("15 minutes").assertDoesNotExist()
            ui.onNodeWithText("Open Calendar draft").assertDoesNotExist()
        } finally {
            try {
                ui.runOnIdle {
                    // Close the secondary Activity even if an assertion fails or the IME is open.
                    ActivityLifecycleMonitorRegistry.getInstance().getActivitiesInStage(Stage.RESUMED)
                        .filterIsInstance<FocusActivity>().forEach { it.finish() }
                }
            } finally {
                scenario.close()
            }
        }
        assertEquals(before, app.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
    }
}
