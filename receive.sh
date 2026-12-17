#!/usr/bin/env bash
set -euo pipefail
digest=${1:?missing artifact SHA-256}
destination=${2:?missing destination}
[[ $digest =~ ^[a-f0-9]{64}$ ]]
[[ $PRODUCT_URL == https://* ]]
file=$(mktemp)
trap 'rm -f "$file"' EXIT
curl --silent --show-error --fail --retry 2 --proto '=https' "$PRODUCT_URL" -o "$file"
printf '%s  %s\n' "$digest" "$file" | shasum -a 256 -c -
unzip -qo "$file" -d "$destination"
