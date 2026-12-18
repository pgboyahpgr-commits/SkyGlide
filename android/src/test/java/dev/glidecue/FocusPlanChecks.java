package dev.glidecue;

/** No Android toolchain needed: the same assertions run from Gradle and the portable JVM check. */
public final class FocusPlanChecks {
    private static int checks;
    private static void check(boolean condition, String description) {
        if (!condition) throw new AssertionError(description);
        checks++;
    }
    public static void run() {
        checks = 0;
        FocusPlan empty = FocusPlan.empty();
        check(empty.stage == FocusPlan.Stage.EMPTY && empty.keepCard() == empty && empty.handedOff() == empty, "empty cannot launch");
        check(empty.propose("make it 15 minutes") == null, "cannot modify nonexistent plan");
        FocusPlan draft = empty.propose("  Focus on Database revision for twenty-five minutes. ");
        check(draft != null && draft.stage == FocusPlan.Stage.REVIEW && draft.topic.equals("Database revision") && draft.minutes == 25, "natural draft");
        check(draft.handedOff() == draft, "cannot skip step one");
        FocusPlan card = draft.keepCard();
        check(card.stage == FocusPlan.Stage.CARD && draft.stage == FocusPlan.Stage.REVIEW, "explicit and immutable");
        check(card.keepCard() == card, "no duplicate keep");
        FocusPlan revised = card.propose("make it fifteen minutes");
        check(revised.stage == FocusPlan.Stage.REVIEW && revised.minutes == 15 && revised.topic.equals(card.topic), "revision invalidates grant");
        check(revised.handedOff() == revised, "revised card cannot bypass review");
        FocusPlan changed = revised.propose("Change the topic to Physics");
        check(changed.stage == FocusPlan.Stage.REVIEW && changed.minutes == 15 && changed.topic.equals("Physics"), "steer topic");
        FocusPlan handed = card.handedOff();
        check(handed.stage == FocusPlan.Stage.HANDED_OFF && handed.handedOff() == handed, "handoff once");
        check(handed.propose("make it 12 minutes") == null, "completed plans aren't implicitly reopened");
        check(handed.propose("study optics for 8 mins").stage == FocusPlan.Stage.REVIEW, "can start independent second plan");
        for (FocusPlan p : new FocusPlan[]{card, draft, handed, empty}) {
            for (String cancel : new String[]{"stop", "Cancel.", "STOP LISTENING"}) {
                FocusPlan cleared = p.propose(cancel);
                check(cleared.stage == FocusPlan.Stage.EMPTY && cleared.topic.isEmpty() && cleared.minutes == 0, "cancel clears data");
            }
        }
        for (String s : new String[]{"focus on Maths for 0 minutes", "focus on Maths for -1 minute", "focus on Maths for 121 minutes",
                "focus on Maths for 1.5 minutes", "focus on Maths for zero minutes", "focus on x\n for 10 minutes",
                "focus on x\u202Eabc for 20 minutes", "focus on x\u2066abc for 30 minutes", "focus on " + "x".repeat(81) + " for 20 minutes",
                "approve", "submit Calendar", "focus on maps for 30 minutes and open other app", "x".repeat(181)}) {
            check(draft.propose(s) == null, "reject: " + s);
        }
        check(empty.propose("Study math for one minute").minutes == 1, "lower limit");
        check(empty.propose("Study math for one hundred and twenty minutes").minutes == 120, "upper limit spoken");
        check(empty.propose("Study math for 120 min").minutes == 120, "upper limit numeric");
        check(empty.propose("study calendar and send mail for 10 minutes").topic.equals("calendar and send mail"), "topic is inert");
    }
    public static void main(String[] args) {
        run();
        System.out.println("Focus plan: " + checks + " checks passed.");
    }
}
