package dev.glidecue

// Only explicit, locally recognised navigation can skip the preview.
// Unknown labels, text insertion and anything returned by a model need review.
internal fun Command.canNavigate() = when (verb) {
    "up", "down", "home", "back", "recent", "find", "circle", "underline", "note", "headings" -> true
    "tap" -> label.lowercase() in setOf("search", "home", "back", "next page", "previous page", "help")
    else -> false
}

internal fun Command.previewLabel(): String = when (verb) {
    "type" -> "Insert into the empty field: $label"
    "tap" -> "Tap “$label”"
    "follow" -> "Show visible headings for one minute"
    "notifications" -> "Open notifications"
    "note" -> "Show note: $label"
    else -> (verb + " " + label).trim().replaceFirstChar { it.uppercase() }
}

internal fun safeToInvoke(label: String): Boolean {
    // Authorization belongs to the user in the destination app. Never use
    // Accessibility to approve payments, device access or a destructive operation.
    return !Regex("""(?i)\b(pay\w*|buy|purchase|transfer|checkout|send money|allow|grant|authorize|approve|install|delete|erase|uninstall|password|unlock|sign in|log in)\b""")
        .containsMatchIn(label)
}

internal fun speechRoute(phone: Boolean, local: Boolean, system: Boolean): GuideSpeech? = when {
    phone && system -> GuideSpeech.SYSTEM
    local -> GuideSpeech.LOCAL
    else -> null
}

// Insertion is available only from the foreground bar, never the hands-free parser.
internal fun panelCommand(words: String, now: Long): Command? {
    if (words.length > 120 || draftFrame(words) == null) return null
    val insert = Regex("""^type +(.+)$""", RegexOption.IGNORE_CASE).matchEntire(words)
    if (insert != null) return Command("type", insert.groupValues[1].trim())
    return Natural().resolve(words, now)
}
