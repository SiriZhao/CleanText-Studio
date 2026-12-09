Place target-specific PyInstaller sidecars here during a native Tauri build.

Expected file names use Tauri's target suffix convention, such as `cleantext-engine-x86_64-pc-windows-msvc.exe`, `cleantext-engine-aarch64-apple-darwin`, or `cleantext-engine-x86_64-unknown-linux-gnu`. Build each binary on its native platform. Generated binaries are ignored by Git.

On Windows the build installs the matching `cleantext-engine-runtime` directory beside the engine. The directory contains the frozen Python runtime and dependencies. macOS and Linux use single-file native sidecars.
