package dev.glidecue

/** This describes prerequisites, not a successful recording or a language pack check. */
internal enum class LocalVoiceInput {
    ANDROID_TOO_OLD, NO_SERVICE, NEEDS_PERMISSION, CAN_TEST;

    companion object {
        fun from(sdk: Int, recognizerAvailable: Boolean, microphoneAllowed: Boolean) = when {
            sdk < 31 -> ANDROID_TOO_OLD
            !recognizerAvailable -> NO_SERVICE
            !microphoneAllowed -> NEEDS_PERMISSION
            else -> CAN_TEST
        }
    }
}
