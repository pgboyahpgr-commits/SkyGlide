# SkyGlide landing page

A buildless GitHub Pages site for the Windows preview. The installer, checksum, repository and original capture are ordinary links. The site never asks for a microphone, camera, screen, account, or API key. Fonts, motion, poster and video are served from this site. No telemetry or external runtime requests.

## Develop and check

Serve this directory with a static HTTP server. Run `node --test tests/site.test.cjs` to check demo state transitions, explicit approval/cancellation, stale callbacks, reduced motion, local assets, click-to-play recording, and all three pinned installer links. Also check narrow widths, keyboard navigation, and the actual release link before publishing.

## Artwork, recording and motion

- **Blue cursor:** the historical blue SkyGlide launcher, restored from commit `158d12d:windows/skyglide.svg`. It is a Joyride adaptation; see [attribution and MIT notice](vendor/blue-cursor-LICENSE.txt). Branding on this website does not change an existing release.
- **Desktop study:** `blue-hour.svg` is an original contour landscape. The visitor can select each scene moment or replay a finite sequence; this illustration and the example below never access a microphone or a desktop.
- **Reference:** [Rakazo](https://rakazo.com/) leads with a conversation and a visible computer action. Our scene shows how a spoken request maps to a cursor and a marked control, not a decorative flight animation. No reference-site code or assets are used. The Inspicado gallery could not be retrieved during this pass.
- **Actual Windows footage:** [The existing project capture](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49796745626) is embedded as `windows-pointer.mp4`, a silent H.264 encode of the repository's `desktop-ink.gif`. Its still is stored as `windows-pointer.webp`. It is an older build with scripted input, not a demonstration of physical microphone reliability. The visitor must press Play. The adjacent text describes the visible action.
- **Motion:** [Anime.js 4.2.2](https://github.com/juliangarnier/anime/releases/tag/v4.2.2) is vendored unchanged with its [MIT license](vendor/anime-LICENSE.md). A short illustration plays once and can be replayed. Demo events control their own motion; time never approves a step. The page respects reduced motion, stops active motion when hidden and keeps native scrolling.
- **Release links:** When a newer verified unsigned Windows installer is published, update all three EXE links, checksum, release notes, copy and tests together. Do not silently relabel the RC5 binary.
