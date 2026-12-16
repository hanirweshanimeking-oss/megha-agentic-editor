---
name: coldframe-parallel-render
description: "Chunked parallel Remotion render pattern: split frames across many workers, stitch without re-encode, verify frame count, honest setup overhead. Adapted from Razee4315/coldframe (MIT, read via GitHub 2026-12-16, not cloned/run). GATED: cloud variant uploads project to GitHub — explicit user approval only; short reels usually faster locally."
---

# coldframe-parallel-render — adapted (gated)

Learned: split a composition into equal frame chunks, render chunks in parallel
(upstream: up to 20 GitHub Actions machines, default 8, each at 100% concurrency),
stitch without re-encoding with lossless PCM audio joins, and FAIL the run if final
frame count is wrong instead of shipping a broken file. Honest numbers upstream:
20s/600-frame 1080p30 demo took 46s on a 4-core laptop vs 1m53s on 8 cloud machines —
each worker spends ~40s getting ready, so short videos are quicker at home; cloud wins
for long text/UI/image/footage videos or freeing the local machine. No GPU on those
runners: WebGL/3D is software-drawn and much slower — pre-render 3D shots on a GPU and
use them as clips. Private-repo minutes are metered (8 machines x 3min = 24min).

Unique speed upgrade for us: the LOCAL version of the same idea — chunk a long/batch
render across local processes/machines we already control, stitch losslessly, verify
frame count + audio join. For 100-reel batches: parallelize across REELS first (whole
videos per worker), chunk within a video only when one video is long/heavy.

Hard gates: upstream setup puts the project on GitHub and renders what is pushed —
that is an upload. NEVER run it, push code, or create repos/workflows without explicit
user approval naming that upload. Nothing in this integration was uploaded/published.
Paid cloud (Lambda etc.) likewise gated. Default remains local render.

Adaptation rules: hook frame 1, beat 5-10s, voice above music / pure edit no voice,
character locks verbatim, real ≠ preview, no copyrighted downloads, free voice first,
paid gated, upload/post only on user yes. Verify frames + loudness after stitch.

Safety: MIT; Remotion licence separate. Read-only web review; no clone, npx-from-GitHub,
setup, or workflow creation run.
