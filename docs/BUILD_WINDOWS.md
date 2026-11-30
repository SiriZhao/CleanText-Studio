# Windows build

Build on Windows 10 or 11 with Python 3.12 and PowerShell. From the repository
root, run:

```powershell
./scripts/build_windows.ps1
```

The script checks the configured source, creates an onedir PyInstaller build,
packages the portable ZIP, invokes Inno Setup for the installer, and records
SHA256 checksums. Use the release workflow for formal cross-platform
artifacts; macOS and Linux packages are built on their respective runners.

If the packaged Qt application does not start, check the staged
`PySide6/plugins/platforms/qwindows.dll` and runtime dependency contents.
Prompt resources must remain in the packaged
`cleantext_studio/llm/prompts` directory.

The SBOM is produced from `requirements.lock` by `scripts/build_sbom.py` and
validated before release. See [release procedures](RELEASE.md) for provenance,
checksums, and publication steps.
