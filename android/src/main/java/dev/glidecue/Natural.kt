package dev.glidecue

// A short-lived reference to a successful local action, never a transcript
// replay. The service discards it when the underlying window changes.
internal class Natural {
    private var previous: Command? = null
    private var until = 0L

    fun remember(done: Command?, now: Long) {
        previous = done?.takeIf { it.verb in referenceable }
        until = now + 20_000
    }

    fun resolve(raw: String, now: Long): Command? {
        if (raw.length > 120 || raw.any { it.isISOControl() || it in '\u2028'..'\u202e' || it in '\u2066'..'\u2069' }) return null
        // Do not rewrite the body of a dictated note, including punctuation.
        if (raw.trimStart().substringBefore(' ').lowercase() in noteStarts) return parseCommand(raw)
        val text = raw.trim().trimEnd('.', '!', '?', '।').replace(prefix, "").trim()
        val q = text.lowercase()
        val last = previous?.takeIf { now < until }
        if (q in repeat) return last
        if (q in further) return last?.takeIf { it.verb == "up" || it.verb == "down" }
        if (q in reverse) return when (last?.verb) {
            "up" -> Command("down")
            "down" -> Command("up")
            else -> null
        }
        if (q in setOf("circle it", "circle that", "underline it", "underline that")) {
            return last?.takeIf { it.label.isNotBlank() }?.copy(verb = q.substringBefore(' '))
        }
        if (q in below) return Command("down")
        if (q in above) return Command("up")
        if (q in titles) return Command("headings")
        Regex("""(?i)^where(?:['’]s| is) (?:the )?(.{1,70}?) button[?.!]?$""")
            .matchEntire(text)?.let { return Command("find", it.groupValues[1]) }
        locate.matchEntire(text)?.let { return Command("find", it.groupValues[1].trim()) }
        return parseCommand(text)
    }

    fun safeFinal(options: List<String>, confidence: Float?, now: Long): Command? {
        if (confidence != null && confidence != -1f && confidence !in .60f..1f) return null
        val first = options.firstOrNull()?.let { resolve(it, now) } ?: return null
        if (first.verb !in referenceable && first.verb != "note") return null
        // Never promote a lower-ranked alternative to a command.
        if (options.drop(1).any { candidate ->
                endConversation(candidate) || resolve(candidate, now)?.let {
                    it.verb != first.verb || !it.label.equals(first.label, true)
                } == true
            }) return null
        return first
    }

    private companion object {
        val noteStarts = setOf("note","write","नोट","నోట్")
        val referenceable = setOf("up", "down", "headings", "find", "circle", "underline")
        val prefix = Regex("""^(?:(?:hey )?sky ?glide[, ]+)?(?:(?:can|could|would) you +)?(?:please +)?""", RegexOption.IGNORE_CASE)
        val locate = Regex("""^(?:where(?: is|'s)|show me|help me find|point (?:out|to)) +(?:the +)?(.+?)(?: +button)?$""", RegexOption.IGNORE_CASE)
        val repeat = setOf("again", "once more", "do that again", "फिर से", "మళ్ళీ", "మళ్లీ")
        val further = setOf("a little further", "keep going", "a bit more", "more", "थोड़ा और", "ఇంకా కొంచెం")
        val reverse = setOf("the other way", "go the other way", "other direction", "दूसरी तरफ", "మరో వైపు")
        val below = setOf("show me more", "move down", "go down", "scroll down a bit", "what's below", "नीचे दिखाओ", "కింద చూపించు")
        val above = setOf("move up", "go up", "scroll up a bit", "what's above", "ऊपर दिखाओ", "పైన చూపించు")
        val titles = setOf("what are the headings", "show me the headings", "what sections are here")
    }
}
