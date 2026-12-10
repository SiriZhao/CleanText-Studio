#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "Usage: $0 <deb> <expected-version> <evidence-json>" >&2
  exit 2
fi

input_deb=$1
expected_version=$2
evidence_path=$3
if [[ "$input_deb" = /* ]]; then
  deb_path="$input_deb"
else
  deb_path="$PWD/$input_deb"
fi
if [[ "$evidence_path" != /* ]]; then
  evidence_path="$PWD/$evidence_path"
fi
mkdir -p "$(dirname "$evidence_path")"

temp_parent=$RUNNER_TEMP
test_root=$(mktemp -d "$temp_parent/cts-linux-acceptance.XXXXXX")
case "$test_root" in
  "$temp_parent"/cts-linux-acceptance.*) ;;
  *) echo "Temporary acceptance path escaped its root." >&2; exit 1 ;;
esac

package=unknown
package_version=unknown
architecture=unknown
package_hash=unknown
binary_path=unknown
engine_path=unknown
install_status=not_run
launch_status=not_run
core_smoke_status=not_run
uninstall_status=not_run
user_data_preserved=false
failure_stage=initialization

write_evidence() {
  local exit_code=$1
  local status=PASS
  if [[ $exit_code -ne 0 ]]; then
    status=FAIL
  fi
  cat > "$evidence_path" <<EOF
{"status":"$status","platform":"Linux","architecture":"$architecture","package":"$(basename "$deb_path")","package_sha256":"$package_hash","package_id":"$package","version":"$package_version","install":"$install_status","launch":"$launch_status","core_smoke":"$core_smoke_status","uninstall":"$uninstall_status","user_data_preserved":$user_data_preserved,"failure_stage":"$failure_stage"}
EOF
}

finish() {
  local exit_code=$?
  trap - EXIT
  if [[ "$package" != unknown ]] && dpkg-query -W "$package" >/dev/null 2>&1; then
    sudo apt-get purge --yes "$package" >/dev/null 2>&1 || true
  fi
  write_evidence "$exit_code" || true
  rm -rf "$test_root"
  exit "$exit_code"
}
trap finish EXIT

failure_stage=validate_package
[[ -f "$deb_path" ]] || { echo "DEB does not exist: $deb_path" >&2; exit 1; }
package=$(dpkg-deb -f "$deb_path" Package)
package_version=$(dpkg-deb -f "$deb_path" Version)
architecture=$(dpkg-deb -f "$deb_path" Architecture)
package_hash=$(sha256sum "$deb_path" | awk '{print $1}')
if [[ "$package_version" != "$expected_version" && "$package_version" != "$expected_version"-* ]]; then
  echo "DEB version $package_version does not match $expected_version." >&2
  exit 1
fi
[[ "$architecture" == amd64 ]] || {
  echo "Expected an amd64 DEB, got $architecture." >&2
  exit 1
}

failure_stage=install_deb
sudo apt-get install --yes "$deb_path"
desktop_entry=$(dpkg -L "$package" | awk 'index($0, "/usr/share/applications/") == 1 && $0 ~ /\.desktop$/ { print; exit }')
[[ -n "$desktop_entry" && -f "$desktop_entry" ]] || {
  echo "The installed package ships no .desktop entry." >&2
  exit 1
}
desktop_exec=$(sed -n 's/^Exec=\([^ ]*\).*/\1/p' "$desktop_entry" | head -1)
[[ -n "$desktop_exec" ]] || {
  echo "The installed .desktop entry has no Exec target." >&2
  exit 1
}
case "$desktop_exec" in
  /*) binary_path="$desktop_exec" ;;
  *) binary_path=$(dpkg -L "$package" | awk -v name="$desktop_exec" -F/ '$NF == name { print; exit }') ;;
esac
[[ -n "$binary_path" && -x "$binary_path" ]] || {
  echo "The .desktop Exec target is not an installed executable: $desktop_exec" >&2
  exit 1
}
binary_format=$(file -b "$binary_path")
[[ "$binary_format" == *"ELF 64-bit"* && "$binary_format" == *"x86-64"* ]] || {
  echo "The installed application is not an x86_64 ELF executable: $binary_format" >&2
  exit 1
}
engine_path=$(dpkg -L "$package" | awk '/\/cleantext-engine(-[^/]*)?$/ { print; exit }')
[[ -n "$engine_path" && -x "$engine_path" ]] || {
  echo "The installed package has no executable CleanText sidecar." >&2
  exit 1
}
engine_format=$(file -b "$engine_path")
[[ "$engine_format" == *"ELF 64-bit"* && "$engine_format" == *"x86-64"* ]] || {
  echo "The installed sidecar is not an x86_64 ELF executable: $engine_format" >&2
  exit 1
}
[[ "$binary_path" != "$engine_path" ]] || {
  echo "The application executable must differ from the bundled sidecar: $binary_path" >&2
  exit 1
}
install_status=passed

test_home="$test_root/home"
mkdir -p "$test_home"
failure_stage=core_sidecar_smoke
printf '%s\n' '{"protocolVersion":1,"requestId":"release-smoke","operation":"clean","payload":{"text":"# CleanText release smoke"}}' |
  HOME="$test_home" "$engine_path" |
  python -c 'import json, sys; frames = [json.loads(line) for line in sys.stdin if line.strip()]; result = next(frame for frame in frames if frame.get("requestId") == "release-smoke" and "ok" in frame); assert result["ok"], result; assert "CleanText release smoke" in result["result"]["text"], result; print("Installed sidecar cleaned text successfully.")'
core_smoke_status=passed

profile="$test_home/.local/share/com.sirizhao.cleantextstudio"
profile_marker="$profile/release-uninstall-fixture.txt"
mkdir -p "$profile" "$test_home/.config" "$test_home/.cache"
printf 'Preserve user data across package removal.\n' > "$profile_marker"

failure_stage=launch_installed_app
set +e
(
  cd "$test_root"
  xvfb-run -a -s '-screen 0 1440x900x24' timeout --signal=TERM --kill-after=5s 12s \
    env HOME="$test_home" \
      XDG_CONFIG_HOME="$test_home/.config" \
      XDG_DATA_HOME="$test_home/.local/share" \
      XDG_CACHE_HOME="$test_home/.cache" \
      GTK_A11Y=none GDK_BACKEND=x11 WEBKIT_DISABLE_COMPOSITING_MODE=1 \
      "$binary_path"
) > "$test_root/launch.log" 2>&1
launch_exit=$?
set -e
if [[ $launch_exit -ne 124 ]]; then
  cat "$test_root/launch.log" >&2
  echo "The installed app exited before the 12-second GUI startup smoke completed (exit $launch_exit)." >&2
  exit 1
fi
launch_status=passed
[[ -f "$profile_marker" ]] || { echo "The app profile fixture disappeared during launch." >&2; exit 1; }

failure_stage=uninstall_deb
sudo apt-get purge --yes "$package"
if [[ -e "$binary_path" ]]; then
  echo "The application executable remains after package removal." >&2
  exit 1
fi
[[ -f "$profile_marker" ]] || { echo "Package removal deleted the user data fixture." >&2; exit 1; }
uninstall_status=passed
user_data_preserved=true
failure_stage=complete
echo "Linux DEB install, architecture, sidecar core smoke, launch, user-data preservation, and removal checks completed."
