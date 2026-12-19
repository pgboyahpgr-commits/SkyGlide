package dev.glidecue

import android.speech.SpeechRecognizer
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class TalkMicFeedbackTest {
    @Test fun aTurnShowsListeningOnlyAfterReadyAndNeverAfterSpeechEnded() {
        val newTurn = TalkMicStage.STARTING
        assertFalse(newTurn.message.contains("Listening"))
        val ready = newTurn.ready()
        assertEquals(TalkMicStage.LISTENING, ready)
        assertEquals(ready, ready.ready())
        assertEquals(TalkMicStage.TRANSCRIBING, ready.speechEnded())
        assertEquals(TalkMicStage.TRANSCRIBING, newTurn.speechEnded().ready())
    }

    @Test fun distinguishPermissionFromBusyUnavailableLanguageAndSilence() {
        assertTrue(talkMicFailure(SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS).contains("permission"))
        assertTrue(talkMicFailure(SpeechRecognizer.ERROR_RECOGNIZER_BUSY).contains("busy"))
        assertTrue(talkMicFailure(SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE).contains("language pack"))
        assertTrue(talkMicFailure(SpeechRecognizer.ERROR_SPEECH_TIMEOUT).contains("No speech detected"))
        assertTrue(talkMicFailure(SpeechRecognizer.ERROR_NO_MATCH).contains("No words recognized"))
        assertTrue(talkMicFailure(SpeechRecognizer.ERROR_NETWORK).contains("didn’t switch to a network recognizer"))
    }
}
