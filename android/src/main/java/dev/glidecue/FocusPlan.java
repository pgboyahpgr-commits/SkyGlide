package dev.glidecue;

import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Pure, side-effect-free planning for one bounded Calendar handoff. No text is executed. */
public final class FocusPlan {
    public enum Stage { EMPTY, REVIEW, CARD, HANDED_OFF }
    public final Stage stage;
    public final String topic;
    public final int minutes;

    private static final int FLAGS = Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE;
    private static final Pattern NEW = Pattern.compile("(?:focus on|study) (.+) for (.{1,28}?) (?:min|mins|minute|minutes)", FLAGS);
    private static final Pattern DURATION = Pattern.compile("(?:make it|change (?:it|the duration) to) (.{1,28}?) (?:min|mins|minute|minutes)", FLAGS);
    private static final Pattern TOPIC = Pattern.compile("(?:change (?:the )?topic to|instead focus on) (.+)", FLAGS);
    private static final String[] SMALL = {"zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"};
    private static final String[] TENS = {"","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"};

    private FocusPlan(Stage stage, String topic, int minutes) {
        this.stage = stage;
        this.topic = topic;
        this.minutes = minutes;
    }

    public static FocusPlan empty() { return new FocusPlan(Stage.EMPTY, "", 0); }

    private static int duration(String value) {
        if (value.matches("[0-9]{1,3}")) return Integer.parseInt(value);
        String s = value.toLowerCase(Locale.ROOT).replace('-', ' ');
        if (s.equals("one hundred") || s.equals("a hundred")) return 100;
        if (s.startsWith("one hundred ") || s.startsWith("a hundred ")) {
            String tail = s.substring(s.indexOf("hundred ") + 8).replaceFirst("^and ", "");
            for (int i = 1; i < 20; i++) if (SMALL[i].equals(tail)) return 100 + i;
            if (tail.equals("twenty")) return 120;
            return -1;
        }
        for (int i = 1; i < 20; i++) if (s.equals(SMALL[i])) return i;
        for (int i = 2; i < TENS.length; i++) {
            if (s.equals(TENS[i])) return 10 * i;
            for (int j = 1; j <= 9; j++) if (s.equals(TENS[i] + " " + SMALL[j])) return 10 * i + j;
        }
        return -1;
    }

    private static FocusPlan review(String topic, int minutes) {
        if (topic.isEmpty() || topic.length() > 80 || minutes < 1 || minutes > 120) return null;
        return new FocusPlan(Stage.REVIEW, topic, minutes);
    }

    /** null means unrecognized. The UI disables previous approvals until valid input is reviewed. */
    public FocusPlan propose(String raw) {
        if (raw == null || raw.length() > 180 || raw.codePoints().anyMatch(c ->
                Character.isISOControl(c) || Character.getType(c) == Character.FORMAT || c == 0x2028 || c == 0x2029)) return null;
        String s = raw.trim().replaceAll(" +", " ").replaceFirst("[.!?]+$", "").trim();
        if (s.equalsIgnoreCase("stop") || s.equalsIgnoreCase("cancel") || s.equalsIgnoreCase("stop listening")) return empty();
        Matcher full = NEW.matcher(s);
        if (full.matches()) return review(full.group(1).trim(), duration(full.group(2)));
        if (stage != Stage.REVIEW && stage != Stage.CARD) return null;
        Matcher time = DURATION.matcher(s), rename = TOPIC.matcher(s);
        if (time.matches()) return review(topic, duration(time.group(1)));
        if (rename.matches()) return review(rename.group(1).trim(), minutes);
        return null;
    }

    /** Both require explicit UI actions, never model output or a spoken confirmation. */
    public FocusPlan keepCard() {
        return stage == Stage.REVIEW ? new FocusPlan(Stage.CARD, topic, minutes) : this;
    }
    public FocusPlan handedOff() {
        return stage == Stage.CARD ? new FocusPlan(Stage.HANDED_OFF, topic, minutes) : this;
    }
}
