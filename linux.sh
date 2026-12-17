#!/usr/bin/env bash
set -euo pipefail
version=${1:?missing version}
mkdir dist bundle
unzip -q artifacts/flutter-panel/panel.zip -d bundle/web
test -f bundle/web/index.html
cp apps/funclash-cli/{README.md,LICENSE} bundle/
cp artifacts/funclash-cli-linux-x64/FunRoute-LICENSE bundle/
for arch in arm64 x64; do
  install -m 755 "artifacts/funclash-cli-linux-$arch/funclash-cli-linux-$arch" bundle/funclash-cli
  tar -C bundle -czf "dist/FunClash-$version-linux-$arch.tar.gz" .
  tar -C bundle -czf "dist/funclash-cli-$version-linux-$arch.tar.gz" funclash-cli README.md LICENSE FunRoute-LICENSE
done
cp artifacts/flutter-panel/panel.zip "dist/FunClash-$version-panel.zip"
