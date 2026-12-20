package dev.glidecue

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Bitmap
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createEmptyComposeRule
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test

/** Exercise the actual local UI without granting permissions or invoking another app. */
class GalleryDeviceTest {
    @get:Rule val ui = createEmptyComposeRule()

    @Test fun reviewThenCancelAndOpenTools() {
        val app = ApplicationProvider.getApplicationContext<Context>()
        val render = InstrumentationRegistry.getArguments().getString("gallery") == "yes"
        val before = app.checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        fun picture(name: String) {
            if (!render) return
            ui.waitForIdle()
            // Only the app's own Compose root. No device screenshot or other window.
            val pixels = ui.onRoot().captureToImage().asAndroidBitmap()
            app.openFileOutput("$name.png", Context.MODE_PRIVATE).use {
                check(pixels.compress(Bitmap.CompressFormat.PNG, 100, it))
            }
        }
        ActivityScenario.launch(Main::class.java).use {
            ui.onNodeWithContentDescription("Speak until stopped").assertExists()
            ui.onNodeWithText("ChatGPT ↗").assertIsDisplayed()
            ui.onNodeWithText("Phone tools").assertIsDisplayed()
            picture("home")
            ui.onNode(hasSetTextAction()).performTextReplacement("Open camera")
            ui.onNodeWithContentDescription("Run").performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Confirm").performScrollTo().assertIsDisplayed()
            picture("review")
            ui.onNodeWithText("Cancel").performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Confirm").assertDoesNotExist()
            ui.onNodeWithText("Phone tools").performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Practice list").assertExists()
            picture("tools")
            ui.onNodeWithContentDescription("Back").performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithContentDescription("Settings").performSemanticsAction(SemanticsActions.OnClick)
            ui.onNodeWithText("Microphone").assertExists()
            picture("settings")
        }
        assertEquals(before, app.checkSelfPermission(Manifest.permission.RECORD_AUDIO))
        assertEquals(PackageManager.PERMISSION_GRANTED, app.checkSelfPermission(Manifest.permission.INTERNET))
    }
}
