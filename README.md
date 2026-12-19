# SkyGlide landing page

A buildless GitHub Pages site for the Windows preview. The installer, checksum, repository and original capture are ordinary links. The site never asks for a microphone, camera, screen, account, or API key. Fonts, motion, poster and video are served from this site. No telemetry or external runtime requests.

## Develop and check

Serve this directory with a static HTTP server. Run `node --test tests/site.test.cjs` to check demo state transitions, explicit approval/cancellation, stale callbacks, reduced motion, local assets, click-to-play recording, and all three pinned installer links. Also check narrow widths, keyboard navigation, and the actual release link before publishing.

## Artwork, recording and motion

- **Blue cursor:** the historical blue SkyGlide launcher, restored from commit `158d12d:windows/skyglide.svg`. It is a Joyride adaptation; see [attribution and MIT notice](vendor/blue-cursor-LICENSE.txt). Branding on this website does not change an existing release.
- **Interactive desktop:** The browser simulator is the first product exhibit, not a second illustration. The command sidebar, request/response log, synthetic Windows desktop, and progress trail share one state machine. In normal motion, only the harmless find example may play once, when the simulator is visible. Review always waits for a choice. You can pause the chosen example, switch examples, reset, or use the OS motion preference. No microphone or desktop is accessed.
- **Reference:** [Rakazo](https://rakazo.com/) presents a short proposition followed immediately by a product workspace, then a gallery of capabilities. SkyGlide uses a similar information order and pane hierarchy but no Rakazo code, copy, or assets. The small landscape rendered inside the synthetic desktop is SkyGlide's existing original contour artwork.
- **Actual Windows footage:** [The existing project capture](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49796745626) is embedded as `windows-pointer.mp4`, a silent H.264 encode of the repository's `desktop-ink.gif`. Its still is stored as `windows-pointer.webp`. It is an older build with scripted input, not a demonstration of physical microphone reliability. The visitor must press Play. The adjacent text describes the visible action.
- **Motion:** [Anime.js 4.2.2](https://github.com/juliangarnier/anime/releases/tag/v4.2.2) is vendored unchanged with its [MIT license](vendor/anime-LICENSE.md). The sample find runs once when visible when motion is allowed. Demo events control their own motion; time never approves a step. The page respects reduced motion, stops active motion when hidden and keeps native scrolling.
- **Release links:** When a newer verified unsigned Windows installer is published, update all three EXE links, checksum, release notes, copy and tests together. Do not silently relabel the RC5 binary.
