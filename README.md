# SkyGlide landing page

A buildless GitHub Pages site for the Windows preview. The installer, checksum, repository and original capture are ordinary links. The site never asks for a microphone, camera, screen, account, or API key. Fonts, motion, poster and video are served from this site. No telemetry or external runtime requests.

## Develop and check

Serve this directory with a static HTTP server. Run `node --test tests/site.test.cjs` to check demo state transitions, explicit approval/cancellation, stale callbacks, reduced motion, local assets, click-to-play recording, and all three pinned installer links. Also check narrow widths, keyboard navigation, and the actual release link before publishing.

## Artwork, recording and motion

- **Updraft:** `glide.svg` is the original SkyGlide emblem. Keep it synchronized with the native Windows source `windows/skyglide.svg`. The emblem does not change an installer already on the release page.
- **Flight study:** `flight-ribbon.svg` is an original, mathematically drawn folded ribbon, not an external picture. Regenerate with `python3 create-flight-art.py`. The printed plate and trajectory are artwork, not a product screenshot.
- **Reference:** [Rakazo](https://rakazo.com/) puts a working example before its feature catalogue. Here, three interactive scenes let people try window placement, finding Search, and a reviewed action. The artwork, layout, content and code are independently designed.
- **Actual Windows footage:** [The existing project capture](https://github.com/sivasaiboggu/SkyGlide/actions/runs/49796745626) is embedded as `windows-pointer.mp4`, a silent H.264 encode of the repository's `desktop-ink.gif`. Its still is stored as `windows-pointer.webp`. It is an older build with scripted input, not a demonstration of physical microphone reliability. The visitor must press Play. The adjacent text describes the visible action.
- **Motion:** [Anime.js 4.2.2](https://github.com/juliangarnier/anime/releases/tag/v4.2.2) is vendored unchanged with its [MIT license](vendor/anime-LICENSE.md). A short illustration plays once and can be replayed. Demo events control their own motion; time never approves a step. The page respects reduced motion, stops active motion when hidden and keeps native scrolling.
- **Release links:** When a newer verified unsigned Windows installer is published, update all three EXE links, checksum, release notes, copy and tests together. Do not silently relabel the RC5 binary.
