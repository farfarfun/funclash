#!/usr/bin/env bash
set -euo pipefail
umask 077
input=$(realpath "$1")
out="$PWD/signed-harmony"
mkdir "$out"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
curl -fsSL --retry 2 --proto '=https' https://raw.githubusercontent.com/openharmony/developtools_hapsigner/24ef0c843d94f68d16975cac42e377f31def48c6/dist/hap-sign-tool.jar -o signer.jar
echo '9cee965bb292080a0d29fb48450091f5dcc9d010bb18da39175f581ffed7c4f4  signer.jar' | sha256sum -c -
printf %s "$P12" | base64 -d > key.p12
printf %s "$CERT" | base64 -d > cert.pem
printf %s "$PROFILE" | base64 -d > profile.p7b
unset P12 CERT PROFILE
openssl cms -verify -inform DER -in profile.p7b -CAfile cert.pem -purpose any -out profile.json
jq -e '.type=="release" and ."app-distribution-type"=="app_gallery" and
    ."bundle-info"."bundle-name"=="com.farfarfun.funclash" and
    (.validity."not-before" <= now and now < .validity."not-after")' profile.json >/dev/null
jq -r '."bundle-info"."distribution-certificate"' profile.json | openssl x509 -outform DER > expected.der
openssl pkcs12 -in key.p12 -passin env:PASSWORD -clcerts -nokeys | openssl x509 -outform DER | cmp - expected.der
awk '/BEGIN CERTIFICATE/{i++} i {print > (i ".pem")}' cert.pem
cat 3.pem 2.pem 1.pem > chain.pem
openssl x509 -in chain.pem -outform DER | cmp - expected.der
if [[ $input == *.app ]]; then
  unzip -p "$input" entry-default.hap > unsigned.hap
else
  cp "$input" unsigned.hap
fi
unzip -p unsigned.hap module.json > module.json
version=$(jq -er 'select(.app.bundleName=="com.farfarfun.funclash" and .module.mainElement=="EntryAbility"
  and ([.module.requestPermissions[].name] | sort) ==
    (if any(.module.extensionAbilities[]?; .type=="vpn" and .name=="FunClashVpn")
     then ["ohos.permission.GET_NETWORK_INFO","ohos.permission.INTERNET"]
     else ["ohos.permission.INTERNET"] end)) | .app.versionName' module.json)
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
name="FunClash-$version-harmony-panel-signed"
sign_package() {
  echo "Signing $1"
  java -jar signer.jar sign-app -mode localSign -keyAlias "$ALIAS" -signAlg SHA256withECDSA \
    -keystoreFile key.p12 -keystorePwd "$PASSWORD" -keyPwd "$PASSWORD" -appCertFile chain.pem \
    -profileFile profile.p7b -inFile "$1" -outFile "$2" > sign.log 2>&1
  echo "Verifying $1"
  java -jar signer.jar verify-app -inFile "$2" -outCertChain verified.cer -outProfile verified.p7b > verify.log 2>&1 || { grep -iE "error|failed|exception" verify.log | cut -c1-155 | head -8; exit 1; }
  cmp profile.p7b verified.p7b
  awk '/BEGIN CERTIFICATE/{i++} i {print > ("verified" i ".pem")}' verified.cer
  for cert in verified*.pem; do
    openssl x509 -in "$cert" -noout -fingerprint -sha256
  done | sort > verified.fingerprints
  for cert in 1.pem 2.pem 3.pem; do
    openssl x509 -in "$cert" -noout -fingerprint -sha256
  done | sort | diff -u verified.fingerprints -
  rm verified*.pem
  rm verified.cer verified.p7b
}
sign_package unsigned.hap "$out/$name.hap"
if [[ $input == *.app ]]; then
  cp "$input" candidate.app
  cp "$out/$name.hap" entry-default.hap
  zip -q candidate.app entry-default.hap
  sign_package candidate.app "$out/$name.app"
  unzip -p "$out/$name.app" entry-default.hap | cmp - entry-default.hap
fi
cd "$out"
sha256sum FunClash-* > SHA256SUMS
