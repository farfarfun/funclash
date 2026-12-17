#!/usr/bin/env bash
set -euo pipefail
profile=${1:?missing native profile}
case "$profile" in
  macos|macos-lite|android) local_host=true ;;
  macos-controller|android-controller) local_host=false ;;
  *) echo "Unknown profile" >&2; exit 2 ;;
esac
platform=${profile%%-*}
root=$PWD
assembly=$root/apps/funclash
client=$root/apps/funclash-client
work=$(mktemp -d "${RUNNER_TEMP:?}/funclash.XXXXXXXX")
version=$(awk '/^version:/{print $2}' "$client/pubspec.yaml" | cut -d+ -f1)
test -n "$version"
mkdir -p "$root/dist"
flutter create --empty --no-pub --org com.farfarfun --project-name funclash \
  --platforms="$platform" "$work/app"
cd "$work/app"
cp -R "$client"/{web,lib,l10n.yaml,pubspec.yaml,LICENSE} .
if [[ $platform == macos ]]; then
  cp "$assembly/macos/Release.entitlements" macos/Runner/
else
  cp "$assembly/android/app/"{build.gradle.kts,proguard-rules.pro} android/app/
  cp "$assembly/android/app/src/main/AndroidManifest.xml" android/app/src/main/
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
flutter pub get
flutter gen-l10n
flag=--dart-define=FUNCLASH_LOCAL=$local_host
output="$root/dist/FunClash-$version-$profile"
if [[ $platform == android ]]; then
  mkdir -p android/app/src/main/assets
  cp LICENSE android/app/src/main/assets/FunClash-LICENSE
  if [[ $local_host == true ]]; then
    cp "$root/products/FunRoute-LICENSE" android/app/src/main/assets/FunRoute-LICENSE
  fi
  if [[ ${ANDROID_RELEASE:-false} == true ]]; then
    PROFILE="$profile" flutter build apk --release --target-platform android-arm64 "$flag"
    cp build/app/outputs/flutter-apk/app-release.apk "$output-arm64.apk"
  else
    flutter build apk --debug --target-platform android-arm64 "$flag"
    cp build/app/outputs/flutter-apk/app-debug.apk "$output-arm64-debug.apk"
  fi
  exit 0
fi
flutter build macos --release "$flag"
app=build/macos/Build/Products/Release/funclash.app
resources=$app/Contents/Resources
cp LICENSE "$resources/FunClash-LICENSE"
if [[ $local_host == true ]]; then
  cli=$app/Contents/MacOS/funclash-cli
  install -m 755 "$root/products/funclash-cli-macos-arm64" "$cli"
  cp "$root/products/FunRoute-LICENSE" "$resources/FunRoute-LICENSE"
  codesign --force --sign - --entitlements "$assembly/macos/Child.entitlements" "$cli"
fi
if [[ $profile == macos ]]; then
  flutter build web --release --wasm --no-web-resources-cdn
  cp -R build/web "$resources/web"
fi
plutil -replace NSLocalNetworkUsageDescription -string 'Connect to FunClash devices on your local network.' "$app/Contents/Info.plist"
codesign --force --sign - --entitlements "$assembly/macos/Release.entitlements" "$app"
codesign --verify --deep --strict "$app"
ditto -c -k --keepParent "$app" "$output-$(uname -m).zip"
