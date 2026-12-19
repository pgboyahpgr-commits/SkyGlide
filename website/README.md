# SkyGlide website

The public landing page lives in this folder. The Windows application uses the separate `ui/` directory.

## Cloudflare Pages

Deploy from `main` with the repository root as the working directory. Leave the build command empty and use `website` as the output directory. The browser demo runs locally without microphone or screen permissions.

## Updating downloads

When publishing a new preview, update both download links for that platform in `index.html`, along with the checksum, release notes, requirements and signing details. Windows and Android may use different release tags.
