# SkyGlide website

The public landing page lives in this folder. The Windows application uses the separate `ui/` directory.

## Cloudflare Pages

Deploy from `main` with the repository root as the working directory. Leave the build command empty and use `website` as the output directory. The browser demo runs locally without microphone or screen permissions.

## Updating downloads

When publishing a new preview, update both download links for that platform in `index.html`, along with the checksum, release notes, requirements and signing details. Windows and Android may use different release tags.

## Check the tour and gallery

From the repository root, install Playwright for Python and a Chromium browser, then run `python tests/site_tour.py`. Set `CHROME` to an existing Chromium executable to reuse it. The test checks the demos, keyboard navigation, motion settings, screenshots and six video chapters at seven viewport widths. The full tour has open captions, a transcript and no autoplay.

See [the film guide](../tools/FILM.md) to edit the narration or render the two video layouts. Keep the vertical export outside the site output so regular visitors only load the widescreen player.
