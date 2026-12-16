package dev.glidecue

data class Command(val verb: String, val label: String = "")

fun parseCommand(raw: String): Command? {
    if (raw.length > 120 || raw.any { it.isISOControl() || it in '\u202a'..'\u202e' || it in '\u2066'..'\u2069' }) return null
    val text = raw.trim().trimEnd('.', '।')
    return when (text.lowercase()) {
        "scroll down", "नीचे स्क्रॉल करो", "కిందకి స్క్రోల్ చేయి" -> Command("down")
        "scroll up", "ऊपर स्क्रॉल करो", "పైకి స్క్రోల్ చేయి" -> Command("up")
        "go home", "home", "होम", "హోమ్" -> Command("home")
        "go back", "back", "वापस", "వెనక్కి" -> Command("back")
        "recent apps" -> Command("recent")
        "notifications", "show notifications" -> Command("notifications")
        else -> {
            val label = text.substringAfter(' ', "").trim()
            if (label.isEmpty()) return null
            when (text.substringBefore(' ').lowercase()) {
                "tap", "click", "टैप", "ట్యాప్" -> Command("tap", label)
                "find", "highlight", "ढूंढो", "చూపించు" -> Command("find", label)
                else -> null
            }
        }
    }
}

fun draftFrame(text: String): ByteArray? {
    if (text.isBlank() || text.length > 800 || text.any {
        it.isISOControl() || it in '\u202a'..'\u202e' || it in '\u2066'..'\u2069'
    }) return null
    val bytes = text.toByteArray(Charsets.UTF_8)
    if (bytes.size > 2400) return null
    return byteArrayOf((bytes.size shr 8).toByte(), bytes.size.toByte()) + bytes
}


// No arbitrary command text travels on the approval channel.
data class Placement(val nonce: String, val move: String)
fun placement(text: String): Placement? {
    val parts = text.split('|')
    if (parts.size != 2 || !parts[0].matches(Regex("[0-9a-f]{32}"))) return null
    if (parts[1] !in setOf("snap left", "snap right", "maximize", "center")) return null
    return Placement(parts[0], parts[1])
}
