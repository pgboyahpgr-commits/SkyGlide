package dev.glidecue

// Compile only the user's own words. Neither a model answer nor screen content
// can add a second instruction. A literal note or draft consumes its whole tail.
internal data class PhonePlan(val app: String?, val actions: List<Command>)
private val separator = Regex("""(?i),? +(?:and +)?then +""")
private val literal = Regex("""(?i)^(type|write|note|search for|map) +""")
internal fun isSequence(text: String) = siteSearch(text) == null &&
    !Regex("""(?i)^(open|launch) (?:the )?(?:calculator|calc) (?:and )?then (?:add|subtract|divide|multiply|calculate) """).containsMatchIn(text) &&
    !literal.containsMatchIn(text.trim()) && separator.containsMatchIn(text)

internal fun phonePlan(text: String): PhonePlan? {
    if (!isSequence(text) || text.length > 200 || draftFrame(text) == null) return null
    var rest = text.trim()
    val parts = mutableListOf<String>()
    while (parts.size < 8 && !literal.containsMatchIn(rest)) {
        val split = separator.find(rest) ?: break
        parts.add(rest.substring(0, split.range.first).trim())
        rest = rest.substring(split.range.last + 1).trim()
    }
    parts.add(rest)
    if (parts.size > 8 || parts.any { it.isBlank() }) return null
    val launch = PhoneCommands.parse(parts.first(), emptyList(), null) as? PhoneResult.Preview
    val app = when (launch?.target) {
        Destination.APP -> launch.value
        Destination.SETTINGS -> "Settings"
        null -> null
        else -> return null
    }
    val actions = parts.drop(if (app == null) 0 else 1).map { panelCommand(it, 0) ?: return null }
    if (actions.isEmpty() || actions.any { !it.windowRoutine() }) return null
    // Only a final click may leave the selected window.
    if (actions.dropLast(1).any { it.verb !in setOf("up", "down", "find", "circle", "underline") }) return null
    return PhonePlan(app, actions)
}

internal fun launcherKey(label: String): String = when (val key = label.trim().lowercase().replace(" ", "")) {
    "calc", "calci", "claculator" -> "calculator"
    "googlechrome" -> "chrome"
    "googlemaps" -> "maps"
    else -> key
}

internal fun PhoneResult.Preview.immediate(pkg: String = "", explicit: Boolean): Boolean {
    if (!explicit) return quickDestination(target, pkg)
    return when (target) {
        Destination.APP -> pkg.isNotBlank() && !Regex("""(?i)\b(install|uninstall|reset|wipe|root)\w*""").containsMatchIn(value)
        Destination.CAMERA -> true
        Destination.SITE -> provider in searchSites && !privateText(value)
        Destination.SEARCH -> !privateText(value)
        else -> quickDestination(target, pkg)
    }
}

internal fun privateText(text: String) = Regex(
    """(?i)@|\d{5}|(?:\d[ -]?){10}|\b(address|phone|password|passcode|bank|pin|otp|secret|token|credentials?|api key|private key|credit card|account number)\b"""
).containsMatchIn(text)
