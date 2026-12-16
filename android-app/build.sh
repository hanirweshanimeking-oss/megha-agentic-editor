#!/bin/bash
# Rebuild MeghaEditor.apk — needs JDK17 + build-tools34 + platform34
# Toolchain kept at ~/workspace/tools/megha-android-toolchain (jdk/, sdk/, debug.keystore)
set -e
BASE=$(cd "$(dirname "$0")" && pwd)
TC=$HOME/workspace/tools/megha-android-toolchain
export JAVA_HOME=$TC/jdk PATH=$TC/jdk/bin:$PATH
BT=$TC/sdk/build-tools/android-14
AJ=$TC/sdk/platforms/android-34/android.jar
cp $BASE/app/{index.html,presets.json,manifest.json,sw.js,icon-192.png,icon-512.png} $BASE/android/assets/
cd $BASE/android
rm -rf build && mkdir -p build/gen build/classes build/dex
$BT/aapt2 compile --dir res -o build/res.zip
$BT/aapt2 link -o build/unsigned.apk -I $AJ --manifest AndroidManifest.xml -A assets --java build/gen build/res.zip
javac -source 17 -target 17 -cp $AJ -d build/classes $(find src build/gen -name '*.java')
$BT/d8 --lib $AJ --output build/dex $(find build/classes -name '*.class')
(cd build && python3 -c "import zipfile;z=zipfile.ZipFile('unsigned.apk','a');z.write('dex/classes.dex','classes.dex');z.close()")
$BT/zipalign -f 4 build/unsigned.apk build/aligned.apk
$BT/apksigner sign --ks $TC/debug.keystore --ks-pass pass:android --key-pass pass:android --out $BASE/MeghaEditor.apk build/aligned.apk
$BT/apksigner verify $BASE/MeghaEditor.apk && echo BUILD-OK && ls -lh $BASE/MeghaEditor.apk
