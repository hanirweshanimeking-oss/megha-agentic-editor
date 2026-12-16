# ZONOS3-Mini Voice (pending build approval)
Zyphra ZONOS3-Mini multilingual TTS, 43 languages incl Hindi/Telugu, 44.1kHz.
License: runtime code MIT (github.com/Zyphra/ZONOS3-Mini), weights Apache-2.0 (HF Zyphra/ZONOS3-Mini).
CPU route: C++/ggml CLI, quantized GGUF backbone-ptq 0.66GB + zac-keep2 0.45GB + spk-encoder 0.05GB (~1.16GB), needs Rust toolchain + cmake build.
Rules: original designed/default voices only; never clone a real person without consent. Hindi cold-controlled voice candidate for Ayanokoji-style reels; voice above music, duck BG.
Status 2026-12-16: cloned source failed execution-risk check; build stopped pending explicit user go-ahead despite check. Install script/log: ~/workspace/tools/zonos3/

## Verified 2026-12-16
Built ggml CPU CLI: `~/workspace/tools/zonos3/ZONOS3-Mini/servers/ggml/build/zonos3-cli`, weights in `gguf/` (1.1GB). Command: `zonos3-cli gguf/backbone-ptq.gguf --tts '<Hinglish text>' out.wav --seed 1` from servers/ggml dir. Hindi sample 16.7s, -16.9 LUFS, ~35s gen CPU. Default voice (speaker_rows=0), no cloning.
