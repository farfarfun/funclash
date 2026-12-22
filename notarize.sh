#!/bin/bash
set -euo pipefail
umask 077
: "${APPLE_API_KEY_ID:?}" "${APPLE_API_ISSUER:?}" "${APPLE_API_KEY_P8:?}"
work=$(mktemp -d "$RUNNER_TEMP/notary.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
printf '%s' "$APPLE_API_KEY_P8" | openssl base64 -d -A > "$work/key.p8"
unset APPLE_API_KEY_P8
test -s "$work/key.p8"
target=$1
case "$target" in
  *.app)
    upload="$work/app.zip"
    ditto -c -k --keepParent "$target" "$upload"
    ;;
  *.dmg) upload=$target ;;
  *) exit 1 ;;
esac
xcrun notarytool submit "$upload" --key "$work/key.p8" --key-id "$APPLE_API_KEY_ID" \
  --issuer "$APPLE_API_ISSUER" --wait --timeout 20m --output-format json > "$work/result.json"
jq -e '.status == "Accepted"' "$work/result.json" >/dev/null
xcrun stapler staple "$target"
xcrun stapler validate "$target"
