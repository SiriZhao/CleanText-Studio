# Release process

Formal releases are built from annotated version tags by
`.github/workflows/release.yml`. The application version is maintained in
`src/cleantext_studio/version.py` and `web/package.json`; release tags may use
a revision suffix while the application version stays the same.

Before proposing a release:

1. Update the version and `CHANGELOG.md` only when a product release is intended.
2. Run the full CI checks and inspect each platform build on its native runner.
3. Confirm package names, provenance manifests, SBOMs, and SHA256 checksums.
4. Publish the tag and review the GitHub Release assets and generated notes.
5. Verify downloads against the checksum file from that same release.

Local candidate builds and hosted release builds are separate artifacts and
may have different hashes. Do not replace or relabel an already published
asset. Windows installers are currently unsigned; macOS packages are unsigned
and not notarized.

GitHub Pages builds the Web workspace from the published release tag using
`web/` and deploys `web/dist`. See [the Pages workflow](../.github/workflows/pages.yml)
and [the Windows build guide](BUILD_WINDOWS.md).
