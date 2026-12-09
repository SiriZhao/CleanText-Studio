#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 4 ]]; then
  echo "Usage: $0 <dmg> <expected-version> <evidence-json> <require-notarization>" >&2
  exit 2
fi

input_dmg=$1
expected_version=$2
evidence_path=$3
case "$4" in
  true|TRUE|yes|YES) require_notarization=true ;;
  *) require_notarization=false ;;
esac

if [[ "$input_dmg" = /* ]]; then
  dmg_path="$input_dmg"
else
  dmg_path="$PWD/$input_dmg"
fi
if [[ "$evidence_path" != /* ]]; then
  evidence_path="$PWD/$evidence_path"
fi
mkdir -p "$(dirname "$evidence_path")"

temp_parent=$RUNNER_TEMP
test_root=$(mktemp -d "$temp_parent/cts-macos-acceptance.XXXXXX")
case "$test_root" in
  "$temp_parent"/cts-macos-acceptance.*) ;;
  *) echo "Temporary acceptance path escaped its root." >&2; exit 1 ;;
esac

mount_point="$test_root/mount"
install_root="$test_root/Installed App Location"
installed_app="$install_root/CleanText Studio.app"
launch_log="$test_root/launch.log"
mkdir -p "$mount_point" "$install_root"

bundle_id=unknown
bundle_version=unknown
bundle_architectures=unknown
sidecar_architectures=unknown
architecture=$(uname -m)
package_hash=unknown
signature_status=not_checked
notarization_status=not_checked
install_status=not_run
launch_status=not_run
core_smoke_status=not_run
uninstall_status=not_run
user_data_preserved=false
failure_stage=initialization
mounted=false
open_pid=

write_evidence() {
  local exit_code=$1
  local status=PASS
  if [[ $exit_code -ne 0 ]]; then
    status=FAIL
  fi
  cat > "$evidence_path" <<EOF
{"status":"$status","platform":"macOS","architecture":"$architecture","package":"$(basename "$dmg_path")","package_sha256":"$package_hash","bundle_id":"$bundle_id","version":"$bundle_version","bundle_architectures":"$bundle_architectures","sidecar_architectures":"$sidecar_architectures","signature":"$signature_status","notarization":"$notarization_status","install":"$install_status","launch":"$launch_status","core_smoke":"$core_smoke_status","uninstall":"$uninstall_status","user_data_preserved":$user_data_preserved,"failure_stage":"$failure_stage"}
EOF
}

finish() {
  local exit_code=$?
  trap - EXIT
  if [[ -n "$open_pid" ]] && kill -0 "$open_pid" 2>/dev/null; then
    if [[ "$bundle_id" != unknown ]]; then
      osascript -e "tell application id \"$bundle_id\" to quit" >/dev/null 2>&1 || true
    fi
    kill -TERM "$open_pid" 2>/dev/null || true
    wait "$open_pid" 2>/dev/null || true
  fi
  write_evidence "$exit_code" || true
  if [[ "$mounted" == true ]]; then
    hdiutil detach -quiet "$mount_point" >/dev/null 2>&1 || true
  fi
  rm -rf "$test_root"
  exit "$exit_code"
}
trap finish EXIT

failure_stage=validate_package
[[ -f "$dmg_path" ]] || { echo "DMG does not exist: $dmg_path" >&2; exit 1; }
[[ "$architecture" == arm64 ]] || { echo "Expected an arm64 macOS runner, got $architecture." >&2; exit 1; }
package_hash=$(shasum -a 256 "$dmg_path" | awk '{print $1}')

failure_stage=mount_dmg
hdiutil attach -quiet -nobrowse -readonly -mountpoint "$mount_point" "$dmg_path"
mounted=true
source_app=
for candidate in "$mount_point"/*.app; do
  if [[ -d "$candidate" ]]; then
    source_app=$candidate
    break
  fi
done
[[ -n "$source_app" ]] || { echo "The DMG does not contain an application bundle." >&2; exit 1; }

failure_stage=install_from_dmg
ditto "$source_app" "$installed_app"
bundle_id=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$installed_app/Contents/Info.plist")
bundle_version=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$installed_app/Contents/Info.plist")
[[ "$bundle_version" == "$expected_version" ]] || {
  echo "Installed app version $bundle_version does not match $expected_version." >&2
  exit 1
}
main_executable_name=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$installed_app/Contents/Info.plist")
main_executable="$installed_app/Contents/MacOS/$main_executable_name"
[[ -x "$main_executable" ]] || { echo "The installed app has no executable main binary." >&2; exit 1; }
bundle_architectures=$(lipo -archs "$main_executable")
[[ " $bundle_architectures " == *" arm64 "* ]] || {
  echo "The installed app does not contain an arm64 main binary: $bundle_architectures" >&2
  exit 1
}
engine_path=$(find "$installed_app/Contents" -type f -name 'cleantext-engine*' -perm -111 -print -quit)
[[ -n "$engine_path" ]] || { echo "The installed app has no executable CleanText sidecar." >&2; exit 1; }
sidecar_architectures=$(lipo -archs "$engine_path")
[[ " $sidecar_architectures " == *" arm64 "* ]] || {
  echo "The installed sidecar does not contain an arm64 binary: $sidecar_architectures" >&2
  exit 1
}
install_status=passed
test_home="$test_root/home"
profile="$test_home/Library/Application Support/$bundle_id"
profile_marker="$profile/release-uninstall-fixture.txt"
mkdir -p "$profile"
printf 'Preserve user data across app-bundle removal.\n' > "$profile_marker"

failure_stage=inspect_signature
signature_details=$(codesign -dv --verbose=4 "$installed_app" 2>&1 || true)
if codesign --verify --deep --strict "$installed_app" >/dev/null 2>&1 &&
   printf '%s\n' "$signature_details" | grep -q 'Authority=Developer ID Application:'; then
  signature_status=developer_id_valid
elif printf '%s\n' "$signature_details" | grep -q 'Signature=adhoc'; then
  signature_status=ad_hoc
else
  signature_status=unsigned_or_invalid
fi
if xcrun stapler validate "$installed_app" >/dev/null 2>&1; then
  notarization_status=stapled
else
  notarization_status=not_stapled
fi

if [[ "$require_notarization" == true ]]; then
  failure_stage=verify_signed_notarized_app
  if [[ "$signature_status" != developer_id_valid ]]; then
    echo "The macOS app does not have a valid Developer ID signature." >&2
    echo "$signature_details" >&2
    exit 1
  fi
  spctl --assess --type execute --verbose=2 "$installed_app"
  if [[ "$notarization_status" != stapled ]]; then
    echo "The macOS app has no valid stapled notarization ticket." >&2
    exit 1
  fi
fi

failure_stage=core_sidecar_smoke
printf '%s\n' '{"protocolVersion":1,"requestId":"release-smoke","operation":"clean","payload":{"text":"# CleanText release smoke"}}' |
  HOME="$test_home" "$engine_path" |
  python3 -c 'import json, sys; frames = [json.loads(line) for line in sys.stdin if line.strip()]; result = next(frame for frame in frames if frame.get("requestId") == "release-smoke" and "ok" in frame); assert result["ok"], result; assert "CleanText release smoke" in result["result"]["text"], result; print("Installed sidecar cleaned text successfully.")'
core_smoke_status=passed

failure_stage=launch_installed_app
env HOME="$test_home" open -n -W "$installed_app" > "$launch_log" 2>&1 &
open_pid=$!
sleep 8
if ! kill -0 "$open_pid" 2>/dev/null; then
  wait "$open_pid" || true
  cat "$launch_log" >&2
  echo "The app did not remain open for the startup smoke test." >&2
  exit 1
fi
launch_status=passed
osascript -e "tell application id \"$bundle_id\" to quit"
if ! wait "$open_pid"; then
  cat "$launch_log" >&2
  echo "The installed app did not close cleanly." >&2
  exit 1
fi
open_pid=

failure_stage=uninstall_app_bundle
rm -rf "$installed_app"
[[ ! -e "$installed_app" ]] || { echo "The installed app bundle remains after removal." >&2; exit 1; }
[[ -f "$profile_marker" ]] || { echo "App removal deleted the user data fixture." >&2; exit 1; }
uninstall_status=passed
user_data_preserved=true
failure_stage=complete
echo "macOS DMG install, architecture, sidecar core smoke, launch, app removal, version, signature, and notarization checks completed."
