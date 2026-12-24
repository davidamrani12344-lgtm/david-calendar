#!/usr/bin/env bash
# Build the "דויד" calendar APK (com.david.calendar) manually with aapt2/javac/d8.
# Requires: JDK 17 and the Android SDK in ./android-sdk
# (platforms;android-34 and build-tools;34.0.0 installed via sdkmanager).
set -euo pipefail
cd "$(dirname "$0")"
if [ -x "$PWD/jdk/bin/java" ]; then
  export JAVA_HOME="$PWD/jdk"
  export PATH="$JAVA_HOME/bin:$PATH"
fi
SDK="$PWD/android-sdk"
BT="$SDK/build-tools/34.0.0"
ANDROID_JAR="$SDK/platforms/android-34/android.jar"
OUT="$HOME/workspace/your_files/David.apk"
mkdir -p build/classes build/dex "$(dirname "$OUT")"

"$BT/aapt2" compile --dir res -o build/compiled.zip
"$BT/aapt2" link -o build/unsigned.apk \
  -I "$ANDROID_JAR" \
  --manifest AndroidManifest.xml \
  -A assets \
  --java build/gen \
  build/compiled.zip

find src build/gen -name '*.java' > build/sources.txt
javac -source 8 -target 8 -cp "$ANDROID_JAR" -d build/classes @build/sources.txt
"$BT/d8" --lib "$ANDROID_JAR" --min-api 26 --output build/dex \
  $(find build/classes -name '*.class')
cp build/unsigned.apk build/with-dex.apk
(cd build/dex && zip -q ../with-dex.apk classes.dex)

if [ ! -f debug.keystore ]; then
  keytool -genkeypair -v -keystore debug.keystore -storepass android -keypass android \
    -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=David Calendar,O=David,C=IL"
fi

"$BT/zipalign" -p -f 4 build/with-dex.apk build/aligned.apk
"$BT/apksigner" sign --ks debug.keystore --ks-pass pass:android --key-pass pass:android \
  --out "$OUT" build/aligned.apk
"$BT/apksigner" verify --verbose "$OUT"
"$BT/aapt2" dump badging "$OUT" | head -20
ls -lh "$OUT"
sha256sum "$OUT"
