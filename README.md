# SkyGlide download site
Static landing page for the Windows preview. GitHub Pages serves this branch from its root. It has no analytics, media capture, server runtime or API credentials.

- Preview locally: `python3 -m http.server 8000`
- Test: `node --test tests/site.test.cjs`
- When publishing a new verified app installer, update all three direct EXE anchors, the published preview badge, the checksum and release-notes links in `index.html`, then update the link assertions in the tests. Keep the old app releases unchanged.
- Website demos are simulations, not working desktop control.
