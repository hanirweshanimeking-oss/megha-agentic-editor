# Megha Editor APK v1.0

CapCut-like mobile editor by Megha — clean-room, no CapCut assets/templates/files copied.

## Install
Download `MeghaEditor.apk` (49 KB) on Android phone → tap → allow "install unknown apps" → Install.
Package `com.dragonstudios.meghaeditor`, Android 8.0+ (minSdk 26), target SDK 34, signed (debug-style self-signed key, not Play Store).

## Features integrated
- **316 templates/presets** (recreated mechanics from Megha preset library, searchable, one-click apply)
- **Transitions: 5,79,33,824 combinations** (58 xfade families + varied curated mix, random-from-lakhs, flash white/black/gold, duration; transition centre on beat)
- **Filters: 2,09,95,200 combinations** (anime styles cel-pop/manga-bw/neon-night/pastel/golden/cold-villain/retro-80s, saturation/contrast/hue, random)
- **Beat sync**: real BPM measured from song (energy-onset autocorr), beats-per-clip 1/1.5/2/3/4, drop start, bass boost
- **AI Creator + Taste**: auto-edit recipe (montagem-velocity, varied transitions, no captions, action hook), taste score calibrated to Master's ratings (Arlecchino 50%, v16 51%, Raiden approved, Gojo 1%), rating save = next training label
- **Captions default OFF** (pure-edit lesson), optional hook/caption text
- **Watermark @dragon.studios.india** default ON, editable
- Timeline: import multiple clips, reorder, delete, demo clips, 9:16 preview, velocity punch-zoom
- **Export**: real-time render to MP4/WebM (device dependent), saved to Downloads folder

## Honest limits (v1)
- Export is real-time (12s edit ≈ 12s export) via WebView MediaRecorder; some phones export WebM instead of MP4. Desktop Megha Editor (ffmpeg) remains faster/higher quality.
- Transition families are canvas approximations of the 58 xfade types (slide/zoom/circle/squeeze/pixelize/flash families exact-feel; others map to zoom/fade family).
- Taste score is the distilled-rules hook, not the full sklearn model running on phone; full model stays in Megha Editor desktop.
- No BG removal / auto-captions in APK v1 (desktop has them).
- Not tested on a physical phone yet — first install is the test. Report any crash/black preview.

## Files
- `MeghaEditor.apk` — installable APK (verified: apksigner verify OK, aapt2 badging OK)
- `preview.png` — app screenshot (headless Chrome render)
- `app/` — PWA version (same editor, installable from browser, offline via service worker)
- `android/` — native source (MainActivity.java WebView + file picker + save-to-Downloads bridge)
- `build.sh` — rebuild script (JDK 17 + Android build-tools 34 in ~/workspace/tools/megha-android-toolchain)
