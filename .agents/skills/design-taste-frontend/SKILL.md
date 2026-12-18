---
name: design-taste-frontend
description: Project-local, review-only adaptation of Taste Skill for designing or polishing SkyGlide's Windows overlay and preferences. Use for panel layout, typography, clear states, accessibility, motion, or visual review. Preserve the existing application and verify with local screenshots.
---

# Taste Skill for SkyGlide

Use the actual panel and visible task states while designing. This is a compact Windows desktop control, not a landing page. Preserve existing UI bindings, shortcuts, native actions, approvals, privacy notices, focus safety and Stop behavior. Do not add runtime packages, tracking, external fonts, visual stock, or new network calls.

## Direction

- Give one thing visual priority at a time: the request, current step, approval, or result. Use an aligned edge, compact type hierarchy and actual state text instead of extra cards, decorative badges or vague copy.
- Keep mic state, approvals, cancellation and Stop readable without relying on color. In compact widths use clear labels and stable target sizing.
- Animation should show a state change, not delay interaction. Use short opacity or position transitions, honor reduced motion, and avoid unnecessary loops away from active speech.
- Follow the existing code and color system. Style what is there; do not invent actions, content, or integration status.

## Review

1. Capture a baseline in Chromium at 360 and 410 CSS px. Use the real bundled HTML, with the existing mock bridge for host/device actions.
2. Check idle, listening/compact, approval, current and completed steps, paused/stopped, and light/dark states. For narrow views check clipping, horizontal overflow, long text, and reflow. Compare real screenshots after editing.
3. Verify visible keyboard focus, reduced motion and the preexisting approval/Stop tests. Report which checks use fixture responses and which pass on physical Windows.
4. Keep controls and logic behavior unchanged unless the user separately asked for functional changes.

## Upstream reference

This documentation-only project installation is based on [Taste Skill v2.5.1](https://github.com/Leonxlnx/taste-skill/tree/f6b76575f949707b4e3c37cd86cb44b0b98643e8/skills/taste-skill), commit f6b76575f949707b4e3c37cd86cb44b0b98643e8, under the included MIT license. Read [layout](references/layout-v4.md), [motion](references/motion.md), [system](references/system.md), [performance](references/perf.md) or [copy](references/copy-moves.md) selectively as references for a project-specific decision. [The upstream guide](references/upstream-skill.md) is included for context with its automatic hook omitted. Its marketing-site templates, asset downloads, parts library, scripts and finish gate are not installed here; do not run the commands in the references. The SkyGlide checks above replace the landing-page gate for this overlay.
