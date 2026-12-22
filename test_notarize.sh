#!/bin/bash
set -euo pipefail
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export RUNNER_TEMP="$scratch" APPLE_API_KEY_ID=fixture APPLE_API_ISSUER=fixture APPLE_API_KEY_P8=Zml4dHVyZQ==
cat > "$scratch/xcrun" <<'MOCK'
#!/bin/bash
echo "$1 $2" >> "$RUNNER_TEMP/calls"
if [[ $1 == notarytool ]]; then
  printf '{"status":"%s"}' "$STATUS"
fi
MOCK
chmod +x "$scratch/xcrun"
export PATH="$scratch:$PATH"
if STATUS=Invalid bash notarize.sh example.dmg; then exit 1; fi
test "$(cat "$scratch/calls")" = 'notarytool submit'
STATUS=Accepted bash notarize.sh example.dmg
test "$(tail -2 "$scratch/calls")" = $'stapler staple\nstapler validate'
test -z "$(find "$scratch" -name 'notary.*')"
