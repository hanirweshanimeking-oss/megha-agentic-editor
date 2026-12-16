# CapCut AI features + mobile workflow — lessons for anime reels

Batch 3C, 2026-12-16. **Style/workflow lessons only.** No CapCut assets,
templates, music, fonts, presets, or UI copied. No paid plan, install, or
download is authorised by this file. Feature availability varies by platform,
region, account, and free/Pro/credit tier — treat every CapCut claim below as
"check on the actual phone/account before promising it."

Companion shortlist: [GITHUB-HF-TOOLS.md](GITHUB-HF-TOOLS.md) — candidate
numbers below (e.g. B3-1) refer to that file. Nothing there is installed by
this note either; it is a candidate shelf with its own licence flags.

## The one lesson under all of it

CapCut's AI layer is not magic editing taste. It is a set of single-purpose
automations sitting on a normal timeline: transcribe, segment a subject,
track a point, upscale, reframe, draft a script, generate a clip/song. Each
one removes a tedious step; none of them chooses the right clip for the lyric,
lands a cut on the measured beat with intent, or knows the user's verdict
history. That is exactly our split too:

- **Automate the mechanical:** captions timing, cutout masks, tracking
  anchors, loudness, export encode, naming, verdict logging.
- **Keep human/agent judgment for taste:** hook frame, clip-to-lyric match,
  energy curve, colour world, when *not* to use an effect.
- **Never let an AI feature silently change the deliverable's identity:**
  generated faces/voices/music, relit skin, upscaled line art, and
  auto-reframed crops all need a visual check before upload.

## Feature → our equivalent / gap / licence flag

| CapCut feature (paraphrased) | What it actually does | Our equivalent here | Gap / honesty | Licence / cost flag |
|---|---|---|---|---|
| **Auto cutout / Smart Cutout** | Semantic segmentation picks the subject and builds a mask per frame, so the character can sit over a new background without a green screen. Manual eraser/brush cleanup for edges. | Candidate shelf: rembg + BiRefNet-lite/isnet/u2netp (#6), skytnt anime-seg ISNet ONNX (B3-1, anime-specific), Robust Video Matting (#12), SAM 2 tiny/small mask propagation (B3-10). FFmpeg alpha compositing once a mask exists. | **Partial.** Still-image cutout is feasible; temporally stable video matting of spiky anime hair + motion blur + speed lines is the hard part and is unproven in our pipeline until tested on a real clip. Flickering edges read worse than no cutout. | CapCut: some cutout/enhance paths are Pro/credit-gated. Ours: check each model licence in GITHUB-HF-TOOLS before use — MODNet (#13) already flagged for a licence conflict; do not assume "open weights = free for everything." |
| **Background removal / replacement** | Same segmentation, then swap in a solid colour, image, or video behind the subject. | Same candidates as above + our own generated/owned backgrounds, blurred-clip backdrop, or one-colour-world grade (GRADE.md). | **Partial**, same edge-stability caveat. Anime backgrounds are part of the shot's colour world; removing them can make a clip look pasted-on unless rim light/shadow/grade are rebuilt. | Replacing a background does not clear rights in the foreground clip. No CapCut stock backgrounds copied. |
| **AI captions / auto captions** | Speech recognition transcribes audio, lays timed caption blocks on the timeline, then styling/animation is applied to the whole set at once. Translation variants exist. | faster-whisper small int8 (#2), WhisperX forced alignment (#3), whisper.cpp fallback (B4-1), stable-ts timestamp stabilisation (B4-2), pysubs2 + libass ASS styling (B2-1), Aegisub karaoke conventions (B4-7). See CAPTIONS.md / VOCAL-ONSET.md. | **Strong equivalent for timing, weak for truth.** ASR gives *when*, not the real lyric. For lyric reels the user-supplied/verified lyric text must be forced onto the timing — ASR mishearing sung Hindi/Telugu/English mix is expected, and captions that are not the actual lyrics already failed a user verdict. Always diff caption text against the real lyric sheet. | CapCut caption styles/fonts are its assets — do not copy. Ours: OFL caption fonts only (B4-6). |
| **AI Writer** | Prompt/topic in, draft script out, inside the editor. | Muse itself: hook-first script, beat sheet, shot list, caption pack — with character locks and verdict history CapCut does not have. | **No gap.** Ours is better contextualised; CapCut's advantage is only that it sits one tap from the timeline. | Generated script still needs the user's story/character rules; no template text copied. |
| **Script-to-video** | Script/topic in, assembled draft out: scenes matched to stock or generated clips, AI voice, music, captions, all placed on a timeline to edit further. | Our pipeline pieces exist separately (script → clip library search → beat grid → captions → voice → render), but there is no honest one-prompt assembler, and there should not be: clip-to-lyric taste is the product. SigLIP/OpenCLIP clip search (B3-4) and moment retrieval (B4-9, later) are the retrieval half. | **Gap by design.** A rough-cut assembler is buildable; an auto-finished reel is the thing that already produced "editing is bad" verdicts. Use automation for the rough cut, verdict gate for the finish. | Stock/generated scene libraries inside CapCut carry their own terms; none copied or relied on here. |
| **Text-to-image** | Prompt → still image for covers, backgrounds, thumbnails; image-to-image and expand/outpaint variants. | Our image generation tools for original covers/backgrounds; character-lock descriptions reused verbatim. | **Equivalent for original art, not for likeness.** Generated stills will not hold an existing anime character's exact design across a batch without reference discipline; check every cover against the lock. | Do not generate imitations of CapCut template art. Model/output terms are the generating tool's, not CapCut's. |
| **Text-to-video / image-to-video** | Prompt or still → short generated clip, increasingly via hosted large video models, region/plan dependent. | Our video generation where available, plus real clip-library edits (the user's main mode). RIFE/GMFSS interpolation (later shelf) only smooths existing motion. | **Gap + expectation risk.** Generated clips are not a substitute for the user's separated clip library in a pure edit, and availability/limits here have changed before — never promise a generated clip as if it were a library clip. Say which it is before sending. | Hosted-model clips inside CapCut are credit/Pro territory. No CapCut-generated media is to be passed off as our render. |
| **AI music / song maker** | Text prompt (mood/genre/tempo/instruments, optional lyrics) → generated track placed and trimmed on the timeline; export in common audio formats. | ACE-Step candidate (B3-13) for original background music, quality/licence flagged; otherwise user-supplied songs and Instagram's music library are the established routes. Basic Pitch (B3-3) / All-In-One (B2-7) analyse music, they do not create it. | **Real gap.** We have no proven, licence-clean, Montagem-grade generated track. A weak homemade phonk already failed hard; generated music must clear the same bar or not ship. Named songs still mean that actual user-supplied audio. | "Royalty-free" claims for AI music are platform terms, not a universal clearance — verify before any commercial use. Never download trending/copyrighted tracks; that line does not move. |
| **Relight** | Virtual light sources are repositioned after filming to fix flat light, add shadow/drama, and lift faces. | No true equivalent. Approximations: grade/LUT one-colour-world (GRADE.md, #7), vignette + glow, Depth Anything V2 Small (#11) for fake parallax/rim separation, masked brightness on a cutout. | **Gap.** On anime footage "relight" is really re-grading flat cel colour; pushing it creates muddy skin and broken line art. Prefer selecting a clip whose lighting already matches the colour world over fixing one that does not. | Pro-gated in CapCut listings. Our approximations use own LUTs only. |
| **Upscale / enhance / smart sharpen** | AI upscaling predicts detail to raise resolution; enhancers denoise, deblur, and sharpen edges; auto-adjust fixes exposure/colour/contrast in one tap. | Real-ESRGAN anime models (#9), Real-CUGAN conservative mode (B3-12), Anime4K/waifu2x (#10), FFmpeg hqdn3d denoise (B3-5), own LUTs (#7). FFmpeg unsharp is the dumb-but-safe sharpen. | **Partial, hero clips only.** Anime line art upscales better than faces, but over-sharpening makes halos that Instagram's re-encode turns into crunch. Modest boost on a soft clip yes; "turn 480p into 4K" no. Test at 100% crop, not phone-preview size. | Heavier enhance/upscale is commonly the paid tier in CapCut. Check anime-model licences in GITHUB-HF-TOOLS (APISR already skip-flagged). |
| **Motion tracking / camera tracking** | Pin text/sticker/effect to a moving subject and the element follows the tracked path; camera tracking stabilises/follows shot movement. | OpenCV CSRT/KCF trackers (B3-6) for follow-crop and text anchors, MediaPipe face/pose (B2-3) for framing anchors, RAFT optical flow (#16, later), vid.stab stabilisation (B2-8). | **Partial.** A tracker box is not a mask: text can follow a character, but occlusion, fast cuts, and effects-heavy frames will lose the track. Re-anchor per shot; never track across a cut. Stabilising anime camera shake usually removes intentional impact shake — default off. | No CapCut stickers/effects copied; tracked elements are our own text/graphics. |
| **Auto reframe** | Detects the subject and re-crops a clip to a new aspect ratio, keeping the subject centred. | MediaPipe framing anchor (B2-3) + centre/anchor crop in FFmpeg; verified character sheets help choose the crop. | **Partial.** Centre-of-face crop can decapitate a two-shot or cut off the glowing motif the hook depends on. For 16:9 anime → 9:16, check headroom, hands/weapon, and caption safe zone per clip; batch auto-crop only after a contact-sheet review. | — |
| **AutoCut / smart cut / scene detection** | Analyses long footage, finds highlight moments, trims silence/filler, splits at scene changes, can sync cuts to music. | PySceneDetect (#1), TransNetV2 check (B4-3), Auto-Editor silence/motion rough cut (B4-4), librosa / Beat This! beat grids (#4/#5), imagededup duplicate frames (B2-5). | **Strong for rough cut, none for taste.** Scene detection finds cuts that already exist; it cannot tell a boring shot from the money shot. Highlight selection still needs the verdict log and the user's eye. | — |
| **Text-to-speech / AI voice / voice clone** | Typed script read in a chosen synthetic voice; cloning/dubbing variants. | Kokoro-82M (B2-4), Piper Hindi/Telugu with voice-licence trap flagged (B2-9), Indic Parler-TTS/IndicF5 later (B3-8), RVC/OpenVoice flagged (B3-9). | **Partial and verdict-sensitive.** Flat/robotic voice is a repeated user failure. Voice must be checked for emotion, pauses, and level above music before sending — a TTS checkbox is not a pass. | **Consent is the licence** for any voice conversion/cloning: only voices the user has rights to. Piper voice licences vary per voice — check the specific voice, not the engine. |
| **Vocal isolation / noise reduction / filler removal** | Separates voice from music/noise, cleans background noise, cuts filler words from talking-head audio. | Demucs stem separation (#15), FFmpeg denoise (B3-5), pyloudnorm LUFS gate (B2-2) for voice-over-music balance. | **Partial.** Stem separation helps lyric timing and voice reels; on dense phonk it leaves artefacts. Keep the original mix as the deliverable unless separation is the point. | Separating a song does not create rights to reuse its stems. |

### Licence/terms flags that apply across the table

- **Free ≠ unrestricted.** Several AI features above are described in sources
  as limited on free tiers and fuller on paid plans, and availability differs
  by region/platform. Do not design a batch workflow that depends on a CapCut
  Pro/credit feature the user has not confirmed they have.
- **Cloud terms matter.** One secondary guide reports that CapCut's 2025 terms
  grant a broad licence over content uploaded to its cloud, including AI
  training use, with no listed opt-out. That is a secondary report, not legal
  advice — but it is reason enough to keep unreleased originals, client/friend
  footage, and private material out of CapCut cloud features until the user
  decides otherwise, and to prefer local/on-device editing where possible.
- **Our side is not automatically clean either.** Every GITHUB-HF-TOOLS
  candidate carries its own code/weights/voice/font licence. The flag column
  there wins over enthusiasm here.

## Export settings for Instagram reels

Instagram re-encodes every upload. The goal is not "maximum numbers"; it is
handing Instagram a clean file in exactly the shape it expects, so its
re-encode has the least damage to do. Sources disagree on some ceilings
because the app, the publishing API, and scheduler tools have different
limits — the table separates the safe target from the reported ceilings.

| Setting | Our export target (anime reels) | Reported limits / notes |
|---|---|---|
| Resolution / aspect | **1080×1920, 9:16** | 9:16 recommended; at least 720p in Help guidance; API max width 1920px. 1440×2560 only if source is genuinely 2K+ — upscaling a 1080p edit to 1440p adds file size, not detail. |
| Container | **MP4**, fast-start (`moov` atom at front) | MP4 or MOV accepted; no edit lists. Fast-start is an API requirement and harmless for app upload. |
| Video codec | **H.264 High profile, yuv420p, progressive, closed GOP** | HEVC also accepted, but H.264 is the compatibility-safe choice across phones/schedulers. Keyframe interval ~2s is a sane default. |
| Frame rate | **30 fps constant** for rendered edits (captions/transitions are authored on this grid) | API accepts 23–60 fps; Help guidance says at least 30 fps. Use 60 only when source motion/interpolation genuinely benefits — it roughly doubles bitrate need. Never claim a 24fps source became "60fps smooth" by container alone. |
| Video bitrate | **VBR ~10–14 Mbps average at 1080×1920/30fps, peak capped ≤20 Mbps**; 14–18 Mbps if 60fps | Reported API ceiling 25 Mbps VBR (5 Mbps recommended minimum in that spec). Instagram publishes no single target bitrate; 8–16 Mbps ranges in guides are starting points, not official figures. Fast-cut phonk edits with grain/glow sit at the top of the range; clean slow edits can sit lower. |
| Audio | **AAC-LC, stereo, 48 kHz, 128 kbps** (192–320 kbps in master is fine; upload copy at 128–192) | API spec: AAC, up to 48 kHz, 128 kbps. Louder/cleaner matters more than kbps: voice clear above music, no clipping, roughly −14 LUFS integrated is a common mastering aim. |
| Colour | **SDR, Rec.709, 8-bit** | HDR/10-bit only if the whole chain was HDR; anime library clips are SDR. A wrong colour tag washes out the grade more than bitrate ever will. |
| File size | **Target <100 MB** (safe for every upload route we know) | Reports conflict by route: some scheduler/API guides cite 100 MB, while Meta's IG User Media reference as reported in late-2026 guides allows Reels up to 300 MB (stories 100 MB, images 8 MB). <100 MB satisfies both, uploads faster on mobile data, and is easy at our durations (below). |
| Duration | Whatever the edit needs; hook in frame 1 | API-reported range 3s–15min. Recommendation eligibility and watch behaviour favour tight edits; length is a taste decision, not an export setting. |
| Cover | **Separate 1080×1920 JPEG, sRGB, <8 MB**, face/title inside the centre square | If no cover is set, the first frame (or a chosen frame offset) is used — so frame 1 must work as a thumbnail anyway. Profile grid crops vertically (reported 3:4) and feed share crops the middle 1:1: keep the character's face and any title text in the centre safe area, nothing important at the very top/bottom edges. |
| Captions in file | Burned-in styled captions (our mode) | Do not rely on platform auto-captions for lyric reels; they will not match the real lyrics or the reference style. |

File-size sanity check (video bitrate dominates):
`MB ≈ Mbps × seconds ÷ 8`. At 12 Mbps: 15s ≈ 23 MB, 30s ≈ 45 MB,
41s ≈ 62 MB, 60s ≈ 90 MB. A full-song reel (e.g. ~248s) cannot be both
12 Mbps and <100 MB — for long reels either accept the larger file on a route
that allows it, or lower bitrate deliberately (e.g. ~6 Mbps ≈ 186 MB still;
~3 Mbps ≈ 93 MB with visible softness on fast cuts). Decide per reel and tell
the user which trade was made; do not silently crush quality.

Reference encode shape (FFmpeg, illustrative — adapt per reel, verify output):

```bash
ffmpeg -i master.mp4 \
  -vf scale=1080:1920:flags=lanczos,fps=30,format=yuv420p \
  -c:v libx264 -profile:v high -preset slow \
  -b:v 12M -maxrate 20M -bufsize 24M -g 60 \
  -c:a aac -b:a 160k -ar 48000 -ac 2 \
  -movflags +faststart reel_1080x1920_30fps.mp4
```

Our engine (2026-12-16): `templates/render_template.py --master` implements
the upload row above in one flag — High profile, medium, CRF20, maxrate 14M/
bufsize 28M, GOP exactly 60, bt709 tags (tags only, no conversion), AAC
192k/48kHz, faststart, report `encode_mode: master`. Default (no flag) stays
ultrafast CRF20 for review/test renders, bit-identical to before.
`fast_reel.py` has no `--master` yet. The reference shape above remains for
re-encodes of existing files.

Verify before upload, every time: `ffprobe` resolution/fps/codec/duration,
file size, first frame as thumbnail, caption safe zones (top ~15% and bottom
~25% are covered by Instagram UI — keep lyric text clear of both), audio peak
and voice-over-music balance on a phone speaker, and one full watch at phone
size. A reel that only looks right on a desktop monitor is not verified.

## Draft / project organisation for 100-reel batches

CapCut's lesson is negative as much as positive: drafts pile up inside the
app, each carrying working data, and performance and findability degrade —
guides advise exporting what matters and deleting stale drafts rather than
letting dozens of half-finished projects sit there. At 100-reel scale, the
app draft list cannot be the system of record. The filesystem + verdict log is.

### Naming (one pattern, no exceptions)

```text
YYYYMMDD_batchNN_###_character_song-or-topic_mode_vN_status.mp4
20261216_batch01_007_makima_kalyani_lyrics_v3_review.mp4
20261216_batch01_007_makima_kalyani_lyrics_v3_cover.jpg
20261216_batch01_007_makima_kalyani_lyrics_v3_captions.ass
```

- `###` is the reel's permanent ID inside the batch — never reused, even if
  the reel is dropped. Verdicts, captions, and covers all key off it.
- `mode` is one of the real modes: `lyrics`, `beat`, `voice`, `story`,
  `montage`. Modes are never mixed in one reel, so the name should say which.
- `status`: `draft → review → approved → uploaded`, or `dropped`. Only the
  user moves a reel to `approved`; only an explicit yes moves it to
  `uploaded`. A file named `final_final2` is a process failure.

### Folders (per batch)

```text
batchNN/
  00_inbox/        user-supplied songs, references, lyric sheets (read-only once logged)
  01_clips/        selected clips per reel ID (symlinks/copies, source library untouched)
  02_work/         timelines, caption files, masks, proxies, scratch renders
  03_review/       small playable review copies (what the user actually watches)
  04_approved/     full-quality exports + covers, ready on user's yes
  05_uploaded/     exact file that was uploaded + caption pack + post link/date
  verdict-log.csv  the system of record (below)
  batch-notes.md   songs available, character locks, known gaps for this batch
```

Rules that keep 100 reels survivable:

1. **Test batch first.** 10 reels through the full loop (render → review →
   verdict → fix) before 100 are queued. A systematic flaw found at reel 7 is
   a fix; found at reel 97 it is a redo.
2. **Songs are the bottleneck, log them.** Each reel needs its actual audio
   source recorded (user-supplied file name, or Instagram library). Reels
   without a song are `blocked`, not silently rendered to substitute music.
3. **Review copies small, masters kept.** The user judges on a phone; send a
   light review encode, keep the full master in `04_approved` untouched.
4. **One reel, one verdict line.** No verdict lives only in chat.
5. **Delete scratch, keep evidence.** Proxies/masks/scratch renders are
   deleted after upload; the uploaded file, cover, captions, and verdict
   stay. Disk full mid-batch is a self-inflicted outage.

### Verdict log (CSV, one row per version)

```csv
reel_id,version,date,character,song,mode,file,status,user_verdict,fix_needed,uploaded_url
007,v3,2026-12-16,makima,kalyani,lyrics,20261216_batch01_007_makima_kalyani_lyrics_v3_review.mp4,review,"20% - clips dont match song","re-pick clips to lyric lines; real lyric captions",
```

- Record the user's words as-is in `user_verdict` — paraphrasing a verdict
  loses the exact failure ("beat does not match" ≠ "bad editing").
- `fix_needed` is the concrete next change, one per row. If a version needs
  three fixes, it is three rows or one row with three numbered fixes that get
  checked off — never a vague "improve quality."
- Progress reporting comes from this log: `approved 23/100, in review 12,
  blocked on songs 9` — counts, not vibes.

### Proxy lesson, translated

Proxy mode = edit against small stand-in copies, export from originals.
Sources conflict on CapCut mobile: some guides describe a mobile proxy
toggle, others say proxy is desktop-only (Settings → Performance) with no
mobile equivalent. Do not promise a phone toggle that may not exist on the
user's version. Our equivalent is unambiguous: 540p/720p review/proxy renders
for judging cuts and captions, full-res master only for approved reels. The
principle transfers even if the button does not: **judge timing on proxies,
judge quality on masters, never confuse the two** — a soft proxy preview is
not a soft export, and a sharp master does not fix an off-beat cut.

## Phone vs here — workflow honesty

| | Phone (CapCut mobile) | Here (Muse environment) |
|---|---|---|
| Strengths | One-tap AI features, templates/effects at finger speed, trending audio in-app, instant preview on the device viewers use, direct share to Instagram. | Batch rendering in parallel, measured beat grids, clip library at scale, caption timing from real lyrics, naming/verdict discipline, repeatable exports, no draft pile-up. |
| Weaknesses | Drafts accumulate and slow the app; storage/heat throttle long exports; fine beat/caption control is fiddly on a small timeline; Pro/credit gates; cloud-terms questions; 100 manual drafts is not a workflow. | No CapCut templates/effects/assets (by design and by licence); AI cutout/relight/upscale are candidate-grade, not one-tap proven; generated music/voice quality must be verdict-checked; phone control (Skydive/CapCut on device) is a separate, user-approved route, not assumed. |
| Best use | User's own quick edits, checking how a reel feels in the real app, adding Instagram-library music at upload, final cover pick. | The 100-reel batch system: selection, beat sync, captions, grade, export, logging — with the user as taste gate. |

Honest lines to keep using:

- "This was rendered here with our pipeline" vs "this needs CapCut on your
  phone" — say which, before sending, not after a verdict.
- A proxy/review copy is labelled as such; a master is labelled as such.
- If a CapCut AI feature would genuinely do a step better (e.g. a tricky
  cutout), say so and offer the phone route — with the user's yes, their
  device, their account. Do not fake the feature here and ship a worse mask.
- Upload still needs the user's yes per reel or per agreed schedule. Batch
  organisation is not batch consent.

## Sources (paraphrased; URLs verbatim)

CapCut AI features:

- https://www.capcut.com/resource/capcut-ai
- https://www.capcut.com/resource/ai-cut
- https://www.capcut.com/resource/how-to-use-capcut-on-pc
- https://www.capcut.com/tools/ai-song-maker
- https://www.capcut.com/resource/top-6-ai-music-tools-for-marketing-content
- https://thebytescout.com/what-is-capcut-ai/
- https://liliumnews.com/capcut-ai-features/
- https://www.aiwire.ai/blog/capcut-ai-features-complete-guide-review-2026
- https://www.mobileappdaily.com/product-review/capcut-app
- https://socialbaddie.com/lab-notes/seo/capcut-ai-tools-for-mobile-video-editing/

Mobile workflow / proxy / drafts:

- https://creatortribune.com/capcut-lagging/
- https://editlogic.io/capcut-proxy-files-for-faster-editing-on-slow-pcs/
- https://trend-rays.com/fix-capcut-crashing-dji-air-3s-4k-mobile/
- https://www.asendify.co/blog/how-to-change-capcut-export-settings/
- https://howtos.video/how-to/edit-your-first-video-in-capcut-on-your-phone

Instagram export specifications (guides reporting Meta's specs; ceilings
differ by app vs API vs scheduler route, as noted in the table):

- https://reeling.app/blog/best-export-settings-instagram-reels
- https://devicebezel.com/blog/best-export-settings-instagram-reels-tiktok/
- https://publishclip.com/blog/instagram-reels-size-and-specs
- https://pulkitediting.com/blog/instagram-reels-export-settings/
- https://mediaspeclab.com/en/instagram-reels-export-settings/
- https://uplonic.com/blog/instagram-reels-specs
- https://adaptlypost.com/blog/instagram-reels-api-max-length-file-size
- https://postproxy.dev/blog/instagram-reels-api-publishing-guide/

---

## B24-C update — 2026-12-16

**Style/workflow lessons only, paraphrased.** No CapCut assets, templates,
music, fonts, voices, avatars, presets, model outputs, or UI copied. No paid
plan, credit purchase, install, download, or phone/cloud upload is authorised
by this update. This section is a delta on the Batch 3C notes above, not a
replacement: where it repeats a feature, it is only to add a new lesson, a
conflict between sources, or a sharper honesty/licence flag.

**Source honesty up front:** the 2026 secondary sources below disagree with
each other on prices, credit allowances, free cloud storage, which hosted
video/image models are listed, and which features are free vs Pro/credit
gated. Several are review/SEO pages, not CapCut documentation, and model
availability is explicitly region-by-region. Treat every specific number,
model name, and "free" claim as *unverified for the user's phone, account,
and region (India)* until checked there. The workflow patterns are the
lesson; the price/credit/model specifics are not to be promised.

### Newer patterns worth borrowing (as patterns, not assets)

| Pattern (paraphrased) | Lesson for anime reels | Our equivalent / honest gap | Licence / cost flag |
|---|---|---|---|
| **Transcript-based editing** — edit the words in a transcript and the timeline cuts follow; filler/pause removal sits beside it. | For voice/story reels, a transcript view is the fastest way to find the dead pause, the repeated word, and the exact frame a line lands. For lyric reels it is a timing tool only: the transcript must be replaced by the verified lyric sheet, never trusted as the lyric. | faster-whisper / WhisperX timing + ASS captions (above) gives the transcript; we do **not** have a click-word-to-cut timeline UI. Gap is interface, not capability: agent-side, word timestamps + FFmpeg trim achieve the same cut, slower to iterate. | Transcription in CapCut may send audio to its servers (see cloud flag below). Our local ASR keeps user-supplied songs on this machine — a real advantage, keep it. |
| **Semantic media search** — search your own footage by described content ("character turning", "city night") instead of by filename. | This is the clip-library problem at 2,929 clips: retrieval by *moment meaning*, not folder name, is what makes clip-to-lyric matching fast enough for batches. | Candidate shelf only: SigLIP/OpenCLIP-style embedding search and moment retrieval were already flagged as later/unproven (above). **Honest gap:** no indexed, verdict-tested semantic search over the separated library exists yet; folder + contact-sheet review is still the real method. Do not claim a search we have not built and tested. | Embedding models carry their own code/weights licences — check before indexing, not after. Indexing the library locally avoids uploading it to a cloud search. |
| **Smart composition / AI auto-edit rough cut** — footage in, an arranged rough timeline out (pacing, silence removal, angle choices), meant to be refined by hand. | Confirms the split already in this file: machine rough cut, human/agent taste finish. The product is still the verdict gate — hook frame, clip-to-lyric match, energy curve. An auto-arranged anime edit that ignores the lyric line and the measured beat will read as generic, however tidy. | Scene detection + silence/motion rough cut + beat grid (above) covers the mechanical half. **Gap by design** for the "arrange it for me" half, same reasoning as script-to-video above. | Reported as Pro/desktop-gated in some sources, absent in others — unverified. No workflow here may depend on it. |
| **Frame interpolation** — synthesise in-between frames to smooth slow motion / raise frame rate. | Useful only for a deliberate slow-mo hero moment (aura reveal, walk cycle) where the source is clean. On fast-cut phonk edits it smears impacts, speed lines, and shake that are supposed to hit hard. Default off; per-clip opt-in with a 100% check. | RIFE/GMFSS-class candidates were already shelf-flagged as later. **Partial/unproven:** not tested on the user's anime clips; interpolation artefacts on line art and effects frames are expected, not exceptional. Never label an interpolated clip as native high-fps source. | Check the specific model's licence before use. Interpolated frames of a copyrighted clip are still that clip — no rights change. |
| **AI avatar / digital presenter + voice changer/clone** — a synthetic presenter reads the script; voices can be restyled or cloned from a sample. | For this channel the presenter *is* the anime character, not a stock avatar — a generic presenter would break the colour world and character lock. The transferable lesson is narrower: script → timed voice → captions in one pass is the right order for story reels, with voice emotion checked before anything is rendered around it. | Kokoro/Piper-class TTS (above), verdict-sensitive and repeatedly failed when flat/robotic. **Gap:** no proven human-emotion voice here; avatar generation is not a gap we want to close for anime reels. | **Consent is the licence** for cloning/changing any real voice — only voices the user has rights to, with that person's permission. Avatar/voice outputs carry the platform's terms; none copied or relied on. |
| **Inpainting / object, people, and text removal** — paint over an unwanted element and the model fills the hole from surrounding pixels. | Occasionally useful to clean a stray watermark-free artefact, subtitle remnant, or edge distraction in a library clip — but on anime frames it invents background detail and can bend line art. Prefer a cleaner clip or a crop; inpaint only when the shot is irreplaceable, and inspect frame-by-frame. | No proven equivalent in our pipeline; masked blur/clone approximations only. **Honest gap**, and a low-priority one for beat/lyric edits. | Removing a watermark or credit with inpainting does not make the clip ours — do not use it to strip attribution/rights marks. |
| **Beat markers / beat sync** — the app marks beats in a song so clips snap to them. | Validates measured-beat cutting, with a warning: an auto beat marker is a *proposal*. Montagem phonk with distorted bass, drops, and half-time feels is exactly where naive beat trackers drift. Cuts and transitions land on the *verified* grid (listened to / waveform-checked), not on unexamined markers. | librosa / Beat This!-class grids (above) plus manual verification. **Strong equivalent**, provided the verification step is never skipped to save time. | — |
| **Model switcher + credit metering** — generation features increasingly sit behind a picker of hosted models, each run spending plan credits, sometimes priced per second. | Batch planning lesson: any per-generation cost makes "render 100 and see" a budget decision, not a free experiment. Our batch system (test 10 → verdict → scale) exists precisely to avoid paying — in credits or in redo time — for a systematic flaw 100 times. | Our renders are local and unmetered; generated clips, where available at all, are the exception and must be labelled as generated, not library footage. | Sources conflict on credit counts and per-second prices, and hosted models bring **their own terms** on top of CapCut's. No credit spend is authorised by this file; confirm cost and terms with the user before any paid generation, every time. |
| **Watermark-on-export for locked items** — using Pro templates/effects on a free plan can watermark the export, per review sources. | Pre-upload check lesson, generalised: verify the *actual exported file* (watermark, resolution, fps, audio) before telling the user a reel is ready — on any tool, including ours. A clean timeline preview is not a clean export. | Our FFmpeg exports have no watermark; the equivalent risk here is a proxy/review copy being mistaken for the master — already covered by the naming/status rules above. Keep labelling review vs master. | Do not use workarounds to strip watermarks from paid features. If a feature is wanted, the route is the user's own plan decision. |

### Licence / cloud flag — sharper than Batch 3C, still secondary

Multiple 2026 secondary analyses of CapCut's terms/privacy documents
(reported as last updated 15 April 2026) paraphrase the position as:
content can reach CapCut's servers during creation/import — including
"pre-uploading" before the user saves or publishes, with caption generation
given as an example; the privacy policy lists training/testing/improving
machine-learning models among its uses, with no opt-out setting found by
those reviewers; and the terms take a non-exclusive, royalty-free,
transferable, sub-licensable, perpetual, worldwide licence to user content
(subject to platform settings), plus a username/image/likeness licence for
identifying the source, including in sponsored content — while stating
CapCut does not own the content. One analysis notes the April 2026 wording
dropped "unconditional, irrevocable" from an earlier grant and widened the
stated purpose; another notes third-party AI models may run under their
own terms.

Honesty limits: these are third-party readings, they differ in detail
(e.g. whether "voice" is in the licence), US and non-US terms reportedly
differ, and none of this is legal advice. What it changes operationally,
without needing a legal conclusion:

- **Unreleased originals stay local.** Ike Dragon / College Bhai / Veer Aur
  Adi material, friends' short-film footage, and anything private or
  client-owned does not go into CapCut cloud/AI features until the user
  explicitly decides otherwise, knowing this flag.
- **"I only edited, I didn't publish" may not mean "nothing uploaded."**
  If the phone route is ever used, assume AI features (captions, cutout,
  generation) can involve servers, and say so before, not after.
- **Deleting a project is not proven to undo a licence or prior training
  use.** Do not promise the user that deletion erases those.
- **Our local pipeline is the privacy-safe default** for songs, lyrics,
  voices, and the clip library — another reason the batch system lives
  here and the phone is for the user's own quick edits and final checks.
- Before any workflow depends on CapCut terms, pricing, credits, or a
  named hosted model, re-check the current in-app terms for the user's
  region/account; this note will age fast.

### What B24-C does not change

- Hook in frame 1, one colour world, cuts/transitions on the verified
  beat, real lyric captions synced word-for-word, voice clear above
  music, modes never mixed — no AI feature above substitutes for any of
  these, and several (auto-edit, script-to-video, avatar) actively work
  against them if used as finishers instead of rough-cut helpers.
- Named songs still mean the actual user-supplied audio or Instagram's
  library. AI music generation remains an unproven, licence-flagged gap,
  not a route around that line.
- Upload still needs the user's yes per reel or per agreed schedule.
  Faster generation is not batch consent.

### B24-C sources (paraphrased; URLs verbatim)

Feature/plan reviews (secondary; conflicting specifics, as flagged):

- https://www.thetoollib.com/reviews/capcut/
- https://www.toolstackerai.com/review/capcut
- https://www.zyentorpicks.com/en/reviews/jianying-ai-review-20250625
- https://rightaichoice.com/tools/capcut
- https://thebytescout.com/what-is-capcut-ai/
- https://online.hitpaw.com/learn/capcut-ai-script-to-video.html

CapCut's own feature pages:

- https://www.capcut.com/resource/ai-video-generator-from-text-free
- https://www.capcut.com/resource/script-to-video-ai
- https://www.capcut.com/resource/text-video-maker

Terms/privacy analyses (secondary readings, not legal advice):

- https://trymorse.ai/blog/does-capcut-train-ai
- https://burncaps.app/is-capcut-safe
- https://www.pryv.ai/guides/is-capcut-safe
- https://jazz.security/dlp-explained/dlp-basics/is-capcut-safe-for-company-data/
- https://burncaps.app/video-editors-ai-training
