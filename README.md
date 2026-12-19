# SkyGlide download site

The public landing page for the Windows preview. GitHub Pages serves this branch from its root. There is no analytics, microphone or screen capture, API key or server runtime.

- Preview locally: `python3 -m http.server 8000`
- Run the dependency-free behavior checks: `node --test tests/site.test.cjs`
- When publishing a verified Windows installer, update all three direct EXE links, the preview badge, the checksum and the release-notes links. Update the link assertions in the tests, and leave the previous releases intact.

The site examples are interactive simulations, not real desktop control. The trace reads the existing demo state. Elapsed time never approves a review. Check all three keyboard-operable modes, explicit approval and cancellation, and the phone layout before publishing.

[Anime.js 4.2.2](https://github.com/juliangarnier/anime/releases/tag/v4.2.2), MIT, is vendored unchanged as `vendor/anime-4.2.2.umd.min.js` with its [license](vendor/anime-LICENSE.md). It powers the sample listening bars, pointer highlight and one-time preview illustrations only; no CDN or runtime network call is needed. If the library is unavailable, controls still work. With reduced motion, examples resolve immediately except explicit approval, and decorative animation is disabled.
