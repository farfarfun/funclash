#!/usr/bin/env bash
set -euo pipefail
platform=$1 edition=$2 arch=$3 output=$4
local_host=true
if [[ $edition == controller ]]; then local_host=false; fi
root=$PWD
assembly=$root/apps/funclash
client=$root/apps/funclash-client
work=$(mktemp -d "${RUNNER_TEMP:?}/funclash.XXXXXXXX")
flutter create --empty --no-pub --org com.farfarfun --project-name funclash \
  --platforms="$platform" "$work/app"
cd "$work/app"
cp -R "$client"/{web,lib,assets,build.yaml,analysis_options.yaml,tool,pubspec.yaml,pubspec.lock,LICENSE} .
if [[ $platform == macos ]]; then
  cp "$assembly/macos/Release.entitlements" macos/Runner/
  icons=macos/Runner/Assets.xcassets/AppIcon.appiconset
  cp "$assembly"/macos/AppIcon/*.png "$icons/"
  for file in "$icons"/*.png; do cmp "$file" "$assembly/macos/AppIcon/${file##*/}"; done
else
  cp "$assembly/android/app/"{build.gradle.kts,proguard-rules.pro} android/app/
  cp "$assembly/android/app/src/main/AndroidManifest.xml" android/app/src/main/
  for size in mdpi hdpi xhdpi xxhdpi xxxhdpi; do
    rm "android/app/src/main/res/mipmap-$size/ic_launcher.png"
  done
  cp -R "$assembly/android/app/src/main/res" android/app/src/main/
  if [[ $local_host == false ]]; then
    cp "$assembly/android/controller.xml" android/app/src/main/AndroidManifest.xml
  fi
fi
if [[ $platform == android && $local_host == true ]]; then
  cp -R "$assembly/android/app/src/main/kotlin" android/app/src/main/
  cp "$root/apps/funclash-api/android/LocalVpn.kt" android/app/src/main/kotlin/com/farfarfun/funclash/
  jni=android/app/src/main/jniLibs/arm64-v8a
  mkdir -p "$jni"
  cp "$root/products/libfunclash_android.so" "$jni/"
fi
flutter pub get --enforce-lockfile
dart run intl_utils:generate
dart run build_runner build
flag=--dart-define=FUNCLASH_LOCAL=$local_host
if [[ $platform == android ]]; then
  mkdir -p android/app/src/main/assets
  cp LICENSE android/app/src/main/assets/FunClash-LICENSE
  if [[ $local_host == true ]]; then
    cp "$root/products/FunRoute-LICENSE" android/app/src/main/assets/FunRoute-LICENSE
  fi
  EDITION="$edition" flutter build apk --release --target-platform android-arm64 "$flag"
  cp build/app/outputs/flutter-apk/app-release.apk "$output.apk"
  exit 0
fi
flutter build macos --release "$flag"
app=build/macos/Build/Products/Release/funclash.app
resources=$app/Contents/Resources
cp LICENSE "$resources/FunClash-LICENSE"
if [[ $local_host == true ]]; then
  helper=$app/Contents/MacOS/funclash-proxy
  xcrun swiftc -O "$assembly/macos/proxy.swift" -o "$helper"
  "$helper" --self-test
  codesign --force --sign - "$helper"
  cli=$app/Contents/MacOS/funclash-cli
  install -m 755 "$root/products/funclash-cli-macos-arm64" "$cli"
  cp "$root/products/FunRoute-LICENSE" "$resources/FunRoute-LICENSE"
  codesign --force --sign - --entitlements "$assembly/macos/Child.entitlements" "$cli"
fi
if [[ $edition == full ]]; then
  flutter build web --release --no-web-resources-cdn
  cp LICENSE build/web/
  cp -R build/web "$resources/web"
fi
plutil -replace NSLocalNetworkUsageDescription -string 'Connect to FunClash devices on your local network.' "$app/Contents/Info.plist"
codesign --force --sign - --entitlements "$assembly/macos/Release.entitlements" "$app"
codesign --verify --deep --strict "$app"
ditto -c -k --keepParent "$app" "$output.zip"
test "$(uname -m)" = "$arch"
mkdir "$work/image" "$work/mount"
ditto "$app" "$work/image/FunClash.app"
ln -s /Applications "$work/image/Applications"
hdiutil create -volname "FunClash $edition" -srcfolder "$work/image" -fs HFS+ -format UDZO "$output.dmg"
hdiutil verify "$output.dmg"
hdiutil attach "$output.dmg" -readonly -nobrowse -mountpoint "$work/mount"
trap 'hdiutil detach "$work/mount"' EXIT
test "$(readlink "$work/mount/Applications")" = /Applications
mounted="$work/mount/FunClash.app"
codesign --verify --deep --strict "$mounted"
test -s "$mounted/Contents/Resources/AppIcon.icns"
if [[ $local_host == true ]]; then
  test -x "$mounted/Contents/MacOS/funclash-cli"
  "$mounted/Contents/MacOS/funclash-proxy" --self-test
else
  test ! -e "$mounted/Contents/MacOS/funclash-cli"
  test ! -e "$mounted/Contents/MacOS/funclash-proxy"
fi
if [[ $edition == full ]]; then
  test -f "$mounted/Contents/Resources/web/index.html"
else
  test ! -e "$mounted/Contents/Resources/web"
fi
