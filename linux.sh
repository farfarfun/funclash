#!/usr/bin/env bash
set -euo pipefail
platform=$1 edition=$2 arch=$3 output=$4
panel=artifacts/flutter-panel/panel.zip
if [[ $platform == web ]]; then
  cp "$panel" "$output.zip"
  exit
fi
mkdir -p bundle
cp apps/funclash-cli/{README.md,LICENSE} bundle/
source_dir=artifacts/funclash-cli-linux-$arch
cp "$source_dir/FunRoute-LICENSE" bundle/
install -m 755 "$source_dir/funclash-cli-linux-$arch" bundle/funclash-cli
parts=(funclash-cli README.md LICENSE FunRoute-LICENSE)
if [[ $edition == full ]]; then
  if [[ ! -d bundle/web ]]; then unzip -q "$panel" -d bundle/web; fi
  test -f bundle/web/index.html
  parts+=(web)
fi
tar -C bundle -czf "$output.tar.gz" "${parts[@]}"
