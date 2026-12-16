#!/usr/bin/env python3
"""Validate every preset + line parsing. Run: python3 tests/test_templates.py"""
import json, math, statistics, subprocess, sys, tempfile, types
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))   # taste_check.py lives there
import render_template as rt  # noqa: E402
import taste_check  # noqa: E402
from render_template import (validate, parse_lines, PRESET_DIR,  # noqa: E402
                             validate_beats_pattern, parse_beats_pattern,
                             plan_slots, parse_clip_list, parse_duo,
                             plan_clip_order, is_still, slot_kind,
                             probe_still, still_frames, still_filter_chain,
                             annotate_still_slots, segment_filter,
                             validate_shake, validate_velocity,
                             validate_freeze, parse_freeze_slots,
                             validate_glitch, glitch_filter,
                             glitch_slice_px,
                             validate_flash, flash_filter,
                             flash_envelope,
                             validate_dark, dark_filter,
                             dark_envelope,
                             shake_gate_s, velocity_plan, velocity_setpts,
                             plan_heroes, demote_still_heroes,
                             adjust_velocity_starts, hero_report,
                             pick_clips, STILL_ZOOM_END,
                             validate_layout, split_cells,
                             split_stack_filters, SPLIT_CELLS,
                             validate_overlay, overlay_filters,
                             overlay_warnings, CONFETTI_PALETTE,
                             CONFETTI_OPACITY_CAP, RETRO_SEPIA,
                             RETRO_OPACITY_CAP, VHS_OPACITY_CAP,
                             VHS_FLICKER_HZ, VHS_FLICKER_MAX,
                             VHS_TRACKING_SPEED, vhs_rgb_shift_px,
                             AURA_COLOR, AURA_OPACITY_CAP,
                             vhs_tracking_band_px,
                             OVERLAY_TYPES, report_header,
                             encode_args, encode_mode,
                             resolve_encode_preset)

EXPECTED = {"lyrics-pop", "montagem-phonk", "voice-motivational",
            "outfit-change", "quote-portrait", "fast-beat",
            "slow-smooth-lyrics", "story-cliffhanger",
            "best-moments-montage", "transformation-loop",
            "capcut-velocity-ramp", "capcut-beat-sync-shake",
            "capcut-flash-glow-reveal", "capcut-cinematic-slow-zoom",
            "capcut-aesthetic-lofi", "capcut-photo-slideshow-beat",
            "capcut-text-hook", "capcut-glitch-rgb", "capcut-manga-panel",
            "capcut-dark-villain-aura", "capcut-karaoke-highlight",
            "capcut-countdown-drop", "capcut-sad-piano-memories",
            "capcut-speed-lines-anime", "voice-cold-monologue",
            "mass-dance-festival", "capcut-slowed-aura",
            "capcut-birthday-celebration", "capcut-couple-love-story",
            "capcut-shayari-two-line", "capcut-recap-photo-dump",
            "capcut-attitude-slow-walk", "capcut-duo-versus",
            "capcut-ranking-top5", "capcut-guess-reveal",
            "capcut-split-duo", "capcut-manga-panels",
            "capcut-grid4-recap", "capcut-tier-list",
            "tech-tool-repo", "tech-skill-pipeline",
            "tech-gaze-attention",
            "tech-capcut-alternative", "tech-5-skills-list",
            "tech-model-demo", "capcut-travel-landscape",
            "capcut-nature-scenery-green",
            "capcut-food-warm-pop",
            "capcut-alt-double-exposure-dissolve",
            "capcut-sports-action-hype", "capcut-neon-cyber-glow",
            "capcut-pastel-cute-pop",
            "capcut-horror-withheld-reveal"}


def main():
    files = sorted(PRESET_DIR.glob("*.json"))
    names = {f.stem for f in files}
    assert names == EXPECTED, f"preset set mismatch: {names ^ EXPECTED}"
    for f in files:
        cfg = json.loads(f.read_text())
        validate(cfg, f.stem)
        assert cfg["name"] == f.stem, f"{f}: name != filename"
        assert all(isinstance(t, str) for t in cfg["transitions"])
    # line parsing: plain auto-distribute, timed, explicit end
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as fh:
        fh.write("DUM DUM\nOO APNI\nNAZDIKI\n")
    plain = parse_lines(fh.name, total=12.0, hook_s=1.5)
    assert len(plain) == 3 and plain[0][0] == 1.5 and plain[-1][1] <= 12.0
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as fh:
        fh.write("1.0|first\n3.0|5.0|second\n")
    timed = parse_lines(fh.name, total=12.0, hook_s=1.5)
    assert timed == [(1.0, 3.0, "first"), (3.0, 5.0, "second")], timed
    # beats_pattern validation: good, normalized; bad shapes rejected
    assert validate_beats_pattern([4, 4, 2, 0.5, 16]) == [4.0, 4.0, 2.0, 0.5, 16.0]
    assert parse_beats_pattern("4,4,2,2,1,1,1,2") == [4.0, 4.0, 2.0, 2.0, 1.0, 1.0, 1.0, 2.0]
    for bad in ([], "4,4", [0], [0.25], [17], [1.3], ["2"], [True], [None],
                [float("nan")], [float("inf")], [1] * 129):
        try:
            validate_beats_pattern(bad)
            raise AssertionError(f"accepted bad pattern {bad!r}")
        except ValueError:
            pass
    try:
        parse_beats_pattern("4,x,1")
        raise AssertionError("accepted bad CLI pattern")
    except ValueError:
        pass
    # validate() accepts absent/null pattern, normalizes a present one
    base = json.loads((PRESET_DIR / "fast-beat.json").read_text())
    validate(dict(base), "t")
    validate({**base, "beats_pattern": None}, "t")
    assert validate({**base, "beats_pattern": [4, 1]}, "t")["beats_pattern"] == [4.0, 1.0]
    try:
        validate({**base, "beats_pattern": [3, 0.1]}, "t")
        raise AssertionError("validate accepted bad pattern")
    except ValueError:
        pass

    # plan_slots uniform == legacy formula exactly
    period = 0.5
    plan = plan_slots(duration=18.0, period=period, beats_per_clip=2)
    assert plan["slot_beats"] == [2.0] * 18 and plan["total_s"] == 18.0
    assert plan["centers_s"] == [float(i) for i in range(1, 18)]
    plan = plan_slots(duration=1.0, period=period, beats_per_clip=8)
    assert plan["slot_beats"] == [8.0, 8.0]          # min 2 slots, as before

    # plan_slots pattern: cycles, closest total, centres on beat grid
    pat = [4, 4, 2, 2, 1, 1, 1, 2]                    # 17 beats/cycle
    plan = plan_slots(duration=8.5, period=period, beats_per_clip=1, pattern=pat)
    assert plan["slot_beats"] == [4.0, 4.0, 2.0, 2.0, 1.0, 1.0, 1.0, 2.0]
    assert plan["total_s"] == 8.5
    assert plan["centers_s"] == [2.0, 4.0, 5.0, 6.0, 6.5, 7.0, 7.5]
    # duration mid-cycle: stops at closest point, may end mid-pattern
    plan = plan_slots(duration=10.0, period=period, beats_per_clip=1, pattern=pat)
    assert abs(plan["total_s"] - 10.0) <= 0.5 * max(pat) * period
    assert plan["slot_beats"][:8] == [float(b) for b in pat]  # cycled in order
    assert plan["slot_beats"][8] == 4.0                        # second cycle starts
    for c in plan["centers_s"]:                                # on beat grid
        assert abs(c / period - round(c / period)) < 1e-6, c
    # half-beat entries land on half-beat grid; overshoot kept if closer
    plan = plan_slots(duration=1.4, period=period, beats_per_clip=1, pattern=[2, 0.5])
    assert plan["slot_beats"] == [2.0, 0.5] and plan["centers_s"] == [1.0]
    # very long slots: min 2, never truncated (total may exceed duration)
    plan = plan_slots(duration=2.0, period=period, beats_per_clip=1, pattern=[16])
    assert plan["slot_beats"] == [16.0, 16.0] and plan["total_s"] == 16.0
    # ordered clips: exact order, cycles in order, side None
    assert parse_clip_list(" a.mp4 ,b.mp4 ") == ["a.mp4", "b.mp4"]
    plan = plan_clip_order(7, clips=["a", "b", "c"])
    assert [p["clip"] for p in plan] == ["a", "b", "c", "a", "b", "c", "a"]
    assert [p["source_index"] for p in plan] == [0, 1, 2, 0, 1, 2, 0]
    assert [p["slot"] for p in plan] == list(range(7))
    assert all(p["side"] is None for p in plan)
    assert [p["clip"] for p in plan_clip_order(2, clips=["x"])] == ["x", "x"]
    # duo: A,B,A,B... from A, each side cycles independently (unequal ok)
    assert parse_duo("a1, a2|b1") == (["a1", "a2"], ["b1"])
    plan = plan_clip_order(8, duo=(["a1", "a2"], ["b1", "b2", "b3"]))
    assert [p["clip"] for p in plan] == \
        ["a1", "b1", "a2", "b2", "a1", "b3", "a2", "b1"]
    assert [p["side"] for p in plan] == list("ABABABAB")
    assert [p["source_index"] for p in plan] == [0, 0, 1, 1, 0, 2, 1, 0]
    plan = plan_clip_order(5, duo=(["a1"], ["b1", "b2"]))
    assert [p["clip"] for p in plan] == ["a1", "b1", "a1", "b2", "a1"]
    # parsing / planning rejects bad input instead of dropping slots
    for bad in ("", "  ", ",", "a,,b", "a,", ",a", None):
        try:
            parse_clip_list(bad)
            raise AssertionError(f"accepted bad clip list {bad!r}")
        except ValueError:
            pass
    for bad in ("", "a1,a2", "a|b|c", "|b1", "a1|", "a1,,a2|b1", None):
        try:
            parse_duo(bad)
            raise AssertionError(f"accepted bad duo {bad!r}")
        except ValueError:
            pass
    for args, kw in ((0, {"clips": ["a"]}), (-1, {"clips": ["a"]}),
                     (True, {"clips": ["a"]}), (3, {}),
                     (3, {"clips": ["a"], "duo": (["a"], ["b"])}),
                     (3, {"clips": []}), (3, {"clips": ["a", ""]}),
                     (3, {"duo": (["a"], [])}), (3, {"duo": ["a"]})):
        try:
            plan_clip_order(args, **kw)
            raise AssertionError(f"accepted bad plan {args} {kw}")
        except ValueError:
            pass
    # CLI exclusivity fails fast (before any audio/render work)
    for argv, needle in (
            (["--duo", "a|b", "--clips", "c"], "--duo is exclusive"),
            (["--duo", "a|b", "--clips-ordered"], "--duo is exclusive"),
            (["--clips-ordered", "--character-dir", "d"],
             "--clips-ordered requires --clips"),
            (["--clips-ordered", "--clips", "a", "--character-dir", "d"],
             "--clips-ordered is exclusive"),
            (["--duo", "a-only"], "--duo: expected"),
            (["--master", "--preset", "ultrafast"],
             "--master pins x264 preset medium")):
        r = subprocess.run(
            [sys.executable, str(HERE / "render_template.py"),
             "--template", "fast-beat", "--audio", "x.mp3",
             "--out", "y.mp4", *argv], capture_output=True, text=True)
        assert r.returncode != 0 and needle in (r.stdout + r.stderr), \
            (argv, r.returncode, r.stdout, r.stderr)
    # still-photo slots: extension detection (any case, str or Path)
    for p in ("a.jpg", "a.JPEG", "x/y/poster.PNG", "a.webp",
              Path("a.png")):
        assert is_still(p) and slot_kind(p) == "still", p
    for p in ("a.mp4", "a.mov", "a.mkv", "a.webm", "a.gif", "a.png.mp4",
              "noext", "", None, 3):
        assert not is_still(p) and slot_kind(p) == "video", p
    # still plan: frames for the slot, bad lengths rejected
    assert still_frames(1.0) == 30 and still_frames(0.5) == 15
    assert still_frames(1.075) == 32 and still_frames(0.01) == 1
    for bad in (0, -1, "1", None, True, float("nan"), float("inf")):
        try:
            still_frames(bad)
            raise AssertionError(f"accepted bad still length {bad!r}")
        except ValueError:
            pass
    # push-in chain: supersampled cover-crop, zoompan d=frames at WxH,
    # zoom 1 -> STILL_ZOOM_END centred (no pan-crop expression)
    chain = still_filter_chain(1.0, 270, 480)
    joined = ",".join(chain)
    assert "scale=540:960:force_original_aspect_ratio=increase" in joined
    assert "crop=540:960" in joined
    assert "zoompan=z='1+0.120*on/29'" in joined, joined
    assert "x='iw/2-(iw/zoom/2)'" in joined
    assert "d=30:s=270x480:fps=30" in joined
    assert STILL_ZOOM_END == 1.12
    # 1-frame slot cannot divide by frames-1
    assert "d=1:" in ",".join(still_filter_chain(0.01, 270, 480))
    # segment_filter: still gets zoompan + grade + trim; video unchanged
    cfg = json.loads((PRESET_DIR / "capcut-photo-slideshow-beat.json")
                     .read_text())
    still_seg = segment_filter(0, 1.075, cfg, 270, 480, False, still=True)
    assert still_seg.startswith("[0:v]scale=540:960"), still_seg
    assert "zoompan=" in still_seg and "d=32:" in still_seg
    assert "eq=contrast=" in still_seg
    assert "trim=duration=1.075" in still_seg
    assert still_seg.endswith("[v0]")
    video_seg = segment_filter(1, 1.075, cfg, 270, 480, False)
    assert "zoompan" not in video_seg and video_seg.endswith("[v1]")
    # marking: annotate from path, returns still slot indices
    chosen = [{"path": "a.png"}, {"path": "b.mp4"}, {"path": "c.JPG"}]
    assert annotate_still_slots(chosen) == [0, 2]
    assert [c["kind"] for c in chosen] == ["still", "video", "still"]
    assert [c["still"] for c in chosen] == [True, False, True]
    assert annotate_still_slots([{"path": "a.mp4"}]) == []
    # ordered/duo planning keeps stills in place (kind follows the slot)
    plan = plan_clip_order(4, clips=["a.png", "b.mp4"])
    assert [slot_kind(p["clip"]) for p in plan] == \
        ["still", "video", "still", "video"]
    plan = plan_clip_order(4, duo=(["a.png"], ["b.mp4", "c.webp"]))
    assert [(p["side"], slot_kind(p["clip"])) for p in plan] == \
        [("A", "still"), ("B", "video"), ("A", "still"), ("B", "still")]
    # probe_still: missing / garbage files are unreadable, never a crash
    assert probe_still("/nonexistent/poster.png") is None
    with tempfile.NamedTemporaryFile("wb", suffix=".png",
                                     delete=False) as fh:
        fh.write(b"not a png")
    assert probe_still(fh.name) is None
    # ---- shake/velocity heroes (CAPCUT-SHAKE-VELOCITY.md) ----
    # validators: absent/null = off; defaults filled; no-ops validated
    assert validate_shake(None, "t") is None
    assert validate_velocity(None, "t") is None
    assert validate_shake({"amp": 14, "decay": 6}, "t", "pure-edit") == \
        {"amp": 14.0, "decay": 6.0, "freq": 12.5, "angle_deg": 65.0,
         "heroes": 3, "min_gap_beats": 4.0}
    assert validate_velocity({"slow": 0.45, "floor": 0.25}, "t",
                             "pure-edit") == \
        {"slow": 0.45, "floor": 0.25, "fast": 1.6, "heroes": 3,
         "min_slot_beats": 2.0, "min_gap_beats": 4.0}
    assert validate_shake({"amp": 0, "decay": 6}, "t", "voice")["amp"] == 0
    assert validate_velocity({"slow": 1.0, "floor": 0.25}, "t",
                             "lyrics")["slow"] == 1.0
    # heroes>3 is allowed by the validator (taste warning at plan time)
    assert validate_shake({"amp": 14, "decay": 6, "heroes": 5},
                          "t")["heroes"] == 5
    for fn, bad in (
            (validate_shake, {"decay": 6}),                 # amp required
            (validate_shake, {"amp": 14}),                  # decay required
            (validate_shake, {"amp": 3, "decay": 6}),       # below 4 (not 0)
            (validate_shake, {"amp": 17, "decay": 6}),
            (validate_shake, {"amp": True, "decay": 6}),    # bool rejected
            (validate_shake, {"amp": 14, "decay": 2}),
            (validate_shake, {"amp": 14, "decay": 6, "freq": 15}),
            (validate_shake, {"amp": 14, "decay": 6, "freq": 7}),
            (validate_shake, {"amp": 14, "decay": 6, "angle_deg": 181}),
            (validate_shake, {"amp": 14, "decay": 6, "heroes": 6}),
            (validate_shake, {"amp": 14, "decay": 6, "heroes": 2.5}),
            (validate_shake, {"amp": 14, "decay": 6, "heroes": True}),
            (validate_shake, {"amp": 14, "decay": 6, "min_gap_beats": 3.3}),
            (validate_shake, {"amp": 14, "decay": 6, "amp_px": 14}),
            (validate_shake, "shake"),
            (validate_velocity, {"floor": 0.25}),           # slow required
            (validate_velocity, {"slow": 0.45}),            # floor required
            (validate_velocity, {"slow": 0.2, "floor": 0.25}),
            (validate_velocity, {"slow": 0.9, "floor": 0.25}),
            (validate_velocity, {"slow": False, "floor": 0.25}),
            (validate_velocity, {"slow": 0.45, "floor": 0.05}),
            (validate_velocity, {"slow": 0.45, "floor": 0.5}),
            (validate_velocity, {"slow": 0.45, "floor": 0.25, "fast": 1.1}),
            (validate_velocity, {"slow": 0.45, "floor": 0.25, "fast": 2.1}),
            (validate_velocity, {"slow": 0.45, "floor": 0.25,
                                 "min_slot_beats": 1}),
            (validate_velocity, {"slow": 0.45, "floor": 0.25,
                                 "min_gap_beats": 1}),
            (validate_velocity, {"slow": 0.45, "floor": 0.25, "curve": []}),
            (validate_velocity, [0.45, 0.25])):
        try:
            fn(bad, "t", "pure-edit")
            raise AssertionError(f"{fn.__name__} accepted {bad!r}")
        except ValueError:
            pass
    # mode gates are errors, not silent clamps
    assert validate_shake({"amp": 8, "decay": 6}, "t", "lyrics")
    for fn, cfg, mode in (
            (validate_shake, {"amp": 14, "decay": 6}, "lyrics"),
            (validate_shake, {"amp": 6, "decay": 6}, "voice"),
            (validate_velocity, {"slow": 0.45, "floor": 0.25}, "lyrics"),
            (validate_velocity, {"slow": 0.45, "floor": 0.25}, "voice")):
        try:
            fn(cfg, "t", mode)
            raise AssertionError(f"{fn.__name__} accepted {cfg} in {mode}")
        except ValueError:
            pass
    # validate(): absent stays absent (legacy), present normalized,
    # hero_priority checked. base is fast-beat, which now legitimately
    # carries shake, so strip hero fields to get a legacy (hero-less)
    # cfg; the preset itself is validated as-is in the loop above.
    legacy = {k: v for k, v in base.items()
              if k not in ("shake", "velocity", "freeze", "glitch",
                           "flash", "dark", "hero_priority")}
    cfg = validate(dict(legacy), "t")
    assert "shake" not in cfg and "velocity" not in cfg \
        and "freeze" not in cfg and "glitch" not in cfg \
        and "flash" not in cfg and "dark" not in cfg
    cfg = validate({**legacy, "shake": None, "velocity": None,
                    "flash": None, "dark": None}, "t")
    assert cfg["shake"] is None and cfg["velocity"] is None \
        and cfg["flash"] is None and cfg["dark"] is None
    cfg = validate({**legacy, "shake": {"amp": 14, "decay": 6},
                    "hero_priority": "shake"}, "t")
    assert cfg["shake"]["freq"] == 12.5
    try:
        validate({**legacy, "hero_priority": "both"}, "t")
        raise AssertionError("validate accepted bad hero_priority")
    except ValueError:
        pass
    # shake gate: ln(14)/6 = 0.44s, capped 0.50
    assert abs(shake_gate_s(14, 6) - 0.4398) < 1e-3
    assert shake_gate_s(16, 3) == 0.50 and shake_gate_s(0, 6) == 0.0
    # velocity curve vs doc §2.2 worked example (L=0.8, defaults):
    # source 0.825s with brake_v rounded to 0.85; exact sqrt -> 0.8246
    expr, need = velocity_setpts(0.8, 0.4, 0.45, 0.25, 1.6)
    assert abs(need - 0.8246) < 1e-3, need
    assert expr.startswith("setpts='(if(lt(T,0.24),T/1.6,")
    assert "0.3+(T-0.367279)/0.45" in expr and expr.endswith(")/TB'")
    vp = velocity_plan(0.8, 0.4, 0.45, 0.25, 1.6)
    assert [round(s["speed"], 3) for s in vp["segments"]] == \
        [1.6, 0.849, 0.45, 0.849, 1.6]
    assert abs(vp["segments"][2]["out_start_s"] - 0.3) < 1e-9
    assert abs(vp["segments"][2]["out_end_s"] - 0.5) < 1e-9  # centre 0.4
    for args in ((0.8, 0.0, 0.45, 0.25, 1.6), (0.8, 0.8, 0.45, 0.25, 1.6),
                 (0.8, 0.4, 1.6, 0.25, 0.45), (0.8, 0.1, 0.45, 0.45, 1.6),
                 ("0.8", 0.4, 0.45, 0.25, 1.6)):
        try:
            velocity_setpts(*args)
            raise AssertionError(f"velocity_setpts accepted {args}")
        except ValueError:
            pass
    # hero selection: deterministic, longest first, min gap, overlap rule
    hero_cfg = {"name": "t", "mode": "pure-edit",
                "shake": {"amp": 14, "decay": 6},
                "velocity": {"slow": 0.45, "floor": 0.25}}
    plan = plan_slots(duration=6.8, period=0.4, beats_per_clip=2,
                      pattern=[4, 4, 2, 2, 1, 1, 1, 2])
    hp = plan_heroes(hero_cfg, plan, period=0.4, transition_s=0.18)
    assert [e["slot"] for e in hp["velocity_slots"]] == [0, 1, 3], hp
    assert [e["centre_t"] for e in hp["velocity_slots"]] == [0.8, 2.4, 4.4]
    # shake on slots 0/1 would reach the velocity brake -> demoted
    assert [e["slot"] for e in hp["shake_slots"]] == [2], hp
    assert hp["shake_slots"][0]["beat_t"] == 3.2
    assert {(d["slot"], d["kind"]) for d in hp["demoted"]} == \
        {(0, "shake"), (1, "shake")}
    assert all(abs(e["centre_offset_ms"]) < 17
               for e in hp["velocity_slots"])
    assert all(abs(e["peak_offset_ms"]) < 17 for e in hp["shake_slots"])
    assert plan_heroes(hero_cfg, plan, 0.4, 0.18) == hp   # deterministic
    # hero_priority=shake flips the overlap loser
    hp2 = plan_heroes({**hero_cfg, "hero_priority": "shake"},
                      plan, 0.4, 0.18)
    assert [e["slot"] for e in hp2["shake_slots"]] == [0, 1, 2]
    assert [e["slot"] for e in hp2["velocity_slots"]] == [3]
    # absent fields -> empty plan; short slots get no shake (fit rule)
    assert plan_heroes({"name": "t", "mode": "pure-edit"}, plan,
                       0.4, 0.18)["shake_slots"] == []
    fast_plan = plan_slots(duration=3.2, period=0.4, beats_per_clip=1,
                           pattern=[1, 1, 1, 1, 2, 0.5, 0.5, 1])
    hp3 = plan_heroes({"name": "t", "mode": "pure-edit",
                       "shake": {"amp": 14, "decay": 6}},
                      fast_plan, 0.4, 0.12)
    assert [e["slot"] for e in hp3["shake_slots"]] == [4]  # only 2-beat
    # 1-beat slots never velocity (no internal beat); taste warnings
    hp4 = plan_heroes({"name": "t", "mode": "pure-edit",
                       "velocity": {"slow": 0.3, "floor": 0.25,
                                    "heroes": 5}},
                      fast_plan, 0.4, 0.12)
    assert all(fast_plan["slot_beats"][e["slot"]] >= 2
               for e in hp4["velocity_slots"])
    assert any("taste cap" in w for w in hp4["warnings"])
    assert any("judder" in w for w in hp4["warnings"])
    # report strips internals, keeps offsets/source_needed
    rep = hero_report(hp)
    assert rep["velocity_slots"][0]["source_needed_s"] == 1.793
    assert not any(k.startswith("_") for e in rep["velocity_slots"]
                   + rep["shake_slots"] for k in e)
    # segment_filter: legacy chain unchanged without heroes
    plain = segment_filter(0, 1.0, {"grade": {}}, 540, 960, False)
    assert plain == ("[0:v]scale=540:960:force_original_aspect_ratio="
                     "increase,crop=540:960,fps=30,setsar=1,"
                     "eq=contrast=1.05:saturation=1.12:brightness=0.0,"
                     "trim=duration=1.000,setpts=PTS-STARTPTS[v0]"), plain
    # shake: 1.04x overscan (1124x1996 @1080), yuv444p, cosine decay
    seg = segment_filter(2, 0.98, {"grade": {}}, 1080, 1920, False,
                         shake=hp["shake_slots"][0])
    assert "scale=1124:1996" in seg and "format=yuv444p" in seg
    assert "exp(-6*(t-0.09))*cos(2*PI*12.5*(t-0.09))" in seg, seg
    assert "cos(2*PI*10.5*(t-0.09))" in seg          # fy = freq - 2
    assert seg.index("format=yuv444p") < seg.index("crop=1080:1920")
    # velocity + push_in: setpts before fps before pan crop, one scale
    seg = segment_filter(0, 1.69, {"grade": {}, "push_in": True},
                         540, 960, False, velocity=hp["velocity_slots"][0])
    assert seg.count("scale=") == 1 and "setpts='(if(lt(T," in seg
    assert seg.index("setpts=") < seg.index("fps=30") \
        < seg.index("crop=540:960")
    # shake merges into push_in crop (no second scale)
    seg = segment_filter(2, 0.98, {"grade": {}, "push_in": True},
                         1080, 1920, False, shake=hp["shake_slots"][0])
    assert seg.count("scale=") == 1 and "scale=1188:2112" in seg, seg
    # stills cannot be heroes: demoted + reported, filter refuses
    chosen = [{"path": "a.png", "still": True},
              {"path": "b.mp4", "still": False},
              {"path": "c.mp4", "still": False},
              {"path": "d.mp4", "still": False}]
    hp5 = plan_heroes(hero_cfg, plan, 0.4, 0.18)
    demote_still_heroes(hp5, chosen + chosen)
    assert 0 not in [e["slot"] for e in hp5["velocity_slots"]]
    assert any(d["slot"] == 0 and d["kind"] == "velocity"
               for d in hp5["demoted"])
    try:
        segment_filter(0, 1.0, {"grade": {}}, 540, 960, False, still=True,
                       shake=hp["shake_slots"][0])
        raise AssertionError("still shake hero accepted")
    except ValueError:
        pass
    # velocity source window: start centred, clamp warned, short aborts
    hp6 = plan_heroes(hero_cfg, plan, 0.4, 0.18)
    chosen = [{"path": f"c{i}.mp4", "start": 2.0, "still": False}
              for i in range(8)]
    adjust_velocity_starts(hp6, chosen,
                           probe_fn=lambda p: {"duration": 30.0})
    e0 = hp6["velocity_slots"][0]     # need 1.793 vs segment 1.69
    assert abs(chosen[0]["start"] - (2.0 - (1.793 - 1.69) / 2)) < 0.01
    assert e0["start_s"] == chosen[0]["start"]
    assert e0["source_available_s"] == 30.0
    try:
        adjust_velocity_starts(hp6, chosen,
                               probe_fn=lambda p: {"duration": 1.0})
        raise AssertionError("short velocity clip accepted")
    except ValueError as exc:
        assert "velocity slot 0" in str(exc) and "source_needed" in str(exc)
    # pick_clips source_needed: ordered aborts naming the slot; legacy
    # skips a too-short clip for the velocity slot
    with tempfile.TemporaryDirectory() as td:
        short = Path(td) / "short.mp4"
        long = Path(td) / "long.mp4"
        short.write_bytes(b"x")
        long.write_bytes(b"x")
        real_probe = rt.probe
        rt.probe = lambda p: {"duration":
                               1.0 if "short" in str(p) else 30.0}
        try:
            a = types.SimpleNamespace(duo=None, clips_ordered=True,
                                      clips=str(short))
            try:
                pick_clips(a, 1, 0.8, slot_source_lens=[2.0],
                           velocity_slots={0})
                raise AssertionError("ordered short velocity clip kept")
            except SystemExit as exc:
                assert "slot 0" in str(exc)
                assert "velocity source_needed 2.00s" in str(exc), exc
            a = types.SimpleNamespace(duo=None, clips_ordered=False,
                                      clips=f"{short},{long}",
                                      character_dir=None, clips_file=None,
                                      seed=7)
            got = pick_clips(a, 1, 0.8, slot_source_lens=[2.0],
                             velocity_slots={0})
            assert got[0]["path"] == str(long), got
            a.clips = str(short)
            try:
                pick_clips(a, 1, 0.8, slot_source_lens=[2.0],
                           velocity_slots={0})
                raise AssertionError("legacy short velocity clip kept")
            except SystemExit as exc:
                assert "slot 0" in str(exc), exc
        finally:
            rt.probe = real_probe
    # ---- freeze-frame accents (freeze{heroes,beats} / --freeze-slots) ----
    assert validate_freeze(None, "t") is None
    assert validate_freeze({"beats": 1}, "t", "pure-edit") == \
        {"heroes": 2, "beats": 1.0, "min_gap_beats": 4.0}
    assert validate_freeze({"beats": 0.5, "heroes": 5}, "t",
                           "lyrics")["heroes"] == 5   # lyrics allowed
    assert validate_freeze({"beats": 0}, "t", "voice")["beats"] == 0
    assert validate_freeze({"beats": 1, "heroes": 0}, "t",
                           "voice")["heroes"] == 0    # no-op, voice ok
    for bad in ({},                                # beats required
                {"beats": 0.25}, {"beats": 4.5}, {"beats": 1.3},
                {"beats": True}, {"beats": "1"},
                {"beats": 1, "heroes": 6}, {"beats": 1, "heroes": 1.5},
                {"beats": 1, "min_gap_beats": 3.3},
                {"beats": 1, "hold_s": 0.4},       # unknown key
                [1, 2]):
        try:
            validate_freeze(bad, "t", "pure-edit")
            raise AssertionError(f"validate_freeze accepted {bad!r}")
        except ValueError:
            pass
    try:    # voice mode gate is an error, not a clamp
        validate_freeze({"beats": 1}, "t", "voice")
        raise AssertionError("validate_freeze accepted voice freeze")
    except ValueError:
        pass
    # validate() normalizes freeze in place; voice preset rejected
    cfg = validate({**legacy, "freeze": {"beats": 2}}, "t")
    assert cfg["freeze"] == {"heroes": 2, "beats": 2.0,
                             "min_gap_beats": 4.0}
    try:
        validate({**legacy, "mode": "voice", "freeze": {"beats": 1}}, "t")
        raise AssertionError("validate accepted voice freeze preset")
    except ValueError:
        pass
    # --freeze-slots parsing: sorted, strict
    assert parse_freeze_slots("5, 2") == [2, 5]
    for bad in ("", "2,2", "-1", "a", "1.5", "2,,3", "02"):
        try:
            parse_freeze_slots(bad)
            raise AssertionError(f"parse_freeze_slots accepted {bad!r}")
        except ValueError:
            pass
    # selection: deterministic, longest eligible first (after-hold
    # preferred, hook slot 0 loses), freeze start exactly on a beat,
    # slot duration / beat centres untouched by construction
    fplan = plan_slots(12, 0.4, 2, [4, 2, 2, 1, 1, 2])
    fcfg = {"name": "t", "mode": "pure-edit", "freeze": {"beats": 1}}
    fh = plan_heroes(fcfg, fplan, 0.4, 0.2)
    assert [e["slot"] for e in fh["freeze_slots"]] == [6, 12], fh
    assert [e["freeze_start_t"] for e in fh["freeze_slots"]] == [6.0, 10.8]
    assert all(e["freeze_start_offset_ms"] == 0.0
               and e["moving_beats"] == 3.0 and not e["explicit"]
               and abs(e["_moving_s"] + e["_hold_s"]
                       - e["segment_s"]) < 1e-9
               and e["source_needed_s"] == 1.3
               for e in fh["freeze_slots"])
    assert plan_heroes(fcfg, fplan, 0.4, 0.2) == fh   # deterministic
    # absent / no-op freeze -> empty, legacy hero plan otherwise
    assert plan_heroes({"name": "t", "mode": "pure-edit"}, fplan,
                       0.4, 0.2)["freeze_slots"] == []
    for noop in ({"beats": 0}, {"beats": 1, "heroes": 0}):
        assert plan_heroes({**fcfg, "freeze": noop}, fplan,
                           0.4, 0.2)["freeze_slots"] == []
    # never shares a slot with velocity; shake allowed only when its
    # decay ends before the freeze start (slot 0 here)
    mix = {"name": "t", "mode": "pure-edit",
           "shake": {"amp": 14, "decay": 6, "heroes": 3},
           "velocity": {"slow": 0.45, "floor": 0.25, "heroes": 2},
           "freeze": {"beats": 1, "heroes": 2}}
    mh = plan_heroes(mix, fplan, 0.4, 0.2)
    assert [e["slot"] for e in mh["velocity_slots"]] == [6, 12]
    assert [e["slot"] for e in mh["freeze_slots"]] == [0, 2], mh
    # shake decay reaching the freeze start: selection skips the slot,
    # naming it explicitly is an error
    splan = plan_slots(2, 0.25, 2, [2])
    scfg = {"name": "t", "mode": "pure-edit",
            "shake": {"amp": 14, "decay": 6, "heroes": 1},
            "freeze": {"beats": 1, "heroes": 1}}
    sh = plan_heroes(scfg, splan, 0.25, 0.2)
    # only the hook slot fits the shake decay at this period
    assert [e["slot"] for e in sh["shake_slots"]] == [0]
    assert 0 not in [e["slot"] for e in sh["freeze_slots"]]
    try:
        plan_heroes(scfg, splan, 0.25, 0.2, freeze_slots=[0])
        raise AssertionError("explicit freeze over shake decay accepted")
    except ValueError as exc:
        assert "shake decay" in str(exc)
    # explicit slots: author intent, eligibility still enforced
    eh = plan_heroes(mix, fplan, 0.4, 0.2, freeze_slots=[1])
    assert [e["slot"] for e in eh["freeze_slots"]] == [1]
    assert eh["freeze_slots"][0]["explicit"] is True
    eh2 = plan_heroes({"name": "t", "mode": "pure-edit"}, fplan,
                      0.4, 0.2, freeze_slots=[0])   # no preset freeze
    assert eh2["freeze_slots"][0]["freeze_beats"] == 1.0
    for slots, needle in (([3], "1 beat of motion"),   # 1-beat slot
                          ([6], "velocity hero"),
                          ([99], "out of range")):
        try:
            plan_heroes(mix, fplan, 0.4, 0.2, freeze_slots=slots)
            raise AssertionError(f"explicit freeze {slots} accepted")
        except ValueError as exc:
            assert needle in str(exc), exc
    try:    # beats=0 kill switch cannot name slots
        plan_heroes({**fcfg, "freeze": {"beats": 0}}, fplan, 0.4, 0.2,
                    freeze_slots=[0])
        raise AssertionError("beats=0 + explicit freeze accepted")
    except ValueError:
        pass
    # half-beat hold stays on the half-beat grid (offset = half period)
    hh = plan_heroes({**fcfg, "freeze": {"beats": 0.5}}, fplan,
                     0.4, 0.2, freeze_slots=[1])
    assert abs(hh["freeze_slots"][0]["freeze_start_offset_ms"]) == 200.0
    # shortfall + taste warnings are reported, not silent
    small = plan_slots(3.2, 0.4, 4)
    wh = plan_heroes({**fcfg, "freeze": {"beats": 1, "heroes": 5}},
                     small, 0.4, 0.2)
    assert len(wh["freeze_slots"]) == 2
    assert any("taste cap" in w for w in wh["warnings"])
    assert any("only 2 eligible" in w for w in wh["warnings"])
    lh = plan_heroes({**fcfg, "freeze": {"beats": 2}},
                     plan_slots(4.8, 0.6, 2, [4, 4]), 0.6, 0.2)
    assert any("static span" in w for w in lh["warnings"])  # 1.2s hold
    # stills: selected freeze demoted + reported; explicit errors;
    # filter refuses still/velocity freeze and a hold that does not
    # fill the segment
    chosen = [{"path": f"c{i}.mp4", "still": i == 6} for i in range(14)]
    dh = plan_heroes(fcfg, fplan, 0.4, 0.2)
    demote_still_heroes(dh, chosen)
    assert [e["slot"] for e in dh["freeze_slots"]] == [12]
    assert any(d["slot"] == 6 and d["kind"] == "freeze"
               for d in dh["demoted"])
    try:
        demote_still_heroes(plan_heroes(fcfg, fplan, 0.4, 0.2,
                                        freeze_slots=[6]), chosen)
        raise AssertionError("explicit freeze on still accepted")
    except ValueError as exc:
        assert "still-photo" in str(exc)
    fe = fh["freeze_slots"][0]
    seg = segment_filter(6, 1.8, {"grade": {}}, 540, 960, False,
                         freeze=fe)
    assert "trim=duration=1.300,setpts=PTS-STARTPTS," \
        "tpad=stop_mode=clone:stop_duration=0.500," \
        "trim=duration=1.800,setpts=PTS-STARTPTS" in seg, seg
    for kwargs in ({"still": True, "freeze": fe},
                   {"freeze": fe, "velocity": {"_expr": "setpts=T/TB"}},
                   {"freeze": {"_moving_s": 1.0, "_hold_s": 0.5}}):
        try:
            segment_filter(0, 1.8, {"grade": {}}, 540, 960, False,
                           **kwargs)
            raise AssertionError(f"segment_filter accepted {kwargs}")
        except ValueError:
            pass
    frep = hero_report(fh)
    assert frep["freeze_slots"][0]["freeze_start_t"] == 6.0
    assert not any(k.startswith("_") for e in frep["freeze_slots"]
                   for k in e)
    # ---- RGB-split glitch accents (glitch{heroes,beats,rgb_shift}) ----
    assert validate_glitch(None, "t") is None
    assert validate_glitch({}, "t", "pure-edit") == \
        {"heroes": 3, "beats": 0.5, "rgb_shift": 8, "slice": False,
         "min_gap_beats": 4.0}
    assert validate_glitch({"heroes": 2, "beats": 0.25, "rgb_shift": 12,
                            "min_gap_beats": 2}, "t", "pure-edit") == \
        {"heroes": 2, "beats": 0.25, "rgb_shift": 12, "slice": False,
         "min_gap_beats": 2.0}
    # explicit no-ops are allowed in gated modes
    for noop in ({"beats": 0}, {"rgb_shift": 0}, {"heroes": 0}):
        assert validate_glitch(noop, "t", "voice")
        assert validate_glitch(noop, "t", "lyrics")
    for bad in ({"beats": 0.1}, {"beats": 1.25}, {"beats": 0.3},
                {"beats": True}, {"rgb_shift": 1}, {"rgb_shift": 17},
                {"rgb_shift": 8.5}, {"rgb_shift": "8"},
                {"heroes": 6}, {"heroes": 1.5},
                {"min_gap_beats": 3.3}, {"slice": "yes"},
                {"shift_px": 8}, [8]):
        try:
            validate_glitch(bad, "t", "pure-edit")
            raise AssertionError(f"validate_glitch accepted {bad!r}")
        except ValueError:
            pass
    # slice=true: band-slice glitch, alone or with the RGB split;
    # rgb_shift=0 + slice is slice-only (still active, mode-gated),
    # beats=0/heroes=0 + slice stays an explicit no-op
    assert validate_glitch({"slice": True}, "t", "pure-edit") == \
        {"heroes": 3, "beats": 0.5, "rgb_shift": 8, "slice": True,
         "min_gap_beats": 4.0}
    assert validate_glitch({"slice": True, "rgb_shift": 0},
                           "t", "pure-edit")["slice"] is True
    for noop in ({"slice": True, "beats": 0},
                 {"slice": True, "heroes": 0}):
        assert validate_glitch(noop, "t", "voice")
        assert validate_glitch(noop, "t", "lyrics")
    for mode in ("lyrics", "voice"):
        try:
            validate_glitch({"slice": True, "rgb_shift": 0}, "t", mode)
            raise AssertionError(f"validate_glitch accepted slice "
                                 f"in {mode}")
        except ValueError:
            pass
    # mode gates: pure-edit only
    for mode in ("lyrics", "voice"):
        try:
            validate_glitch({}, "t", mode)
            raise AssertionError(f"validate_glitch accepted {mode}")
        except ValueError:
            pass
    cfg = validate({**legacy, "glitch": {"rgb_shift": 10}}, "t")
    assert cfg["glitch"]["rgb_shift"] == 10
    cfg = validate({**legacy, "glitch": {"slice": True}}, "t")
    assert cfg["glitch"]["slice"] is True
    try:
        validate({**legacy, "mode": "lyrics", "glitch": {}}, "t")
        raise AssertionError("validate accepted lyrics glitch preset")
    except ValueError:
        pass
    # selection: longest slots, window centred on the incoming beat,
    # slot 0 clamps at t=0 (gated_s = visible half), deterministic
    gcfg = {"name": "t", "mode": "pure-edit", "glitch": {}}
    gh = plan_heroes(gcfg, fplan, 0.4, 0.2)
    assert [e["slot"] for e in gh["glitch_slots"]] == [0, 6, 12], gh
    assert [e["beat_t"] for e in gh["glitch_slots"]] == [0.0, 4.8, 9.6]
    assert [(e["window_start_t"], e["window_end_t"], e["gated_s"])
            for e in gh["glitch_slots"]] == \
        [(0.0, 0.1, 0.1), (4.7, 4.9, 0.2), (9.5, 9.7, 0.2)]
    assert all(e["centre_offset_ms"] == 0.0 and e["beats"] == 0.5
               and e["duration_s"] == 0.2 and e["rgb_shift"] == 8
               and e["slice"] is False
               # local window centre is the incoming beat (pre-roll)
               and abs((e["_window_start_local_s"]
                        + e["_window_end_local_s"]) / 2 - e["_t0"]) < 1e-9
               for e in gh["glitch_slots"][1:])
    assert plan_heroes(gcfg, fplan, 0.4, 0.2) == gh   # deterministic
    # absent / no-op glitch -> empty, legacy hero plan otherwise
    assert plan_heroes({"name": "t", "mode": "pure-edit"}, fplan,
                       0.4, 0.2)["glitch_slots"] == []
    for noop in ({"beats": 0}, {"rgb_shift": 0}, {"heroes": 0}):
        assert plan_heroes({**gcfg, "glitch": noop}, fplan,
                           0.4, 0.2)["glitch_slots"] == []
    # 1-beat slots are eligible (glitch preset shape); min gap holds
    ones = plan_slots(3.2, 0.4, 1, [1] * 8)
    oh = plan_heroes({**gcfg, "glitch": {"heroes": 2}}, ones, 0.4, 0.08)
    assert [e["slot"] for e in oh["glitch_slots"]] == [0, 4]
    assert oh["glitch_slots"][1]["window_start_t"] == 1.5
    # shake + glitch share slots (documented combo)
    sh2 = plan_heroes({**gcfg, "shake": {"amp": 14, "decay": 6}},
                      fplan, 0.4, 0.2)
    assert [e["slot"] for e in sh2["shake_slots"]] == \
        [e["slot"] for e in sh2["glitch_slots"]] == [0, 6, 12]
    # taste warnings: heroes>3, rgb_shift>10px, window>0.3s, shortfall
    wh2 = plan_heroes({**gcfg, "glitch": {"heroes": 5, "beats": 1,
                                          "rgb_shift": 12}},
                      small, 0.4, 0.2)
    assert len(wh2["glitch_slots"]) == 2
    assert any("taste cap" in w for w in wh2["warnings"])
    assert any("10px" in w for w in wh2["warnings"])
    assert any("0.3s" in w for w in wh2["warnings"])
    assert any("only 2 eligible" in w for w in wh2["warnings"])
    # stills KEEP glitch (channel split needs no motion)
    chosen = [{"path": f"c{i}.mp4", "still": i == 6} for i in range(14)]
    dh2 = plan_heroes(gcfg, fplan, 0.4, 0.2)
    demote_still_heroes(dh2, chosen)
    assert [e["slot"] for e in dh2["glitch_slots"]] == [0, 6, 12]
    assert not any(d["kind"] == "glitch" for d in dh2["demoted"])
    # segment_filter: rgbashift after grade, before trim, gate exact;
    # px scales from 1080 reference (8px -> 4px at 540 wide)
    ge = gh["glitch_slots"][1]
    seg = segment_filter(6, 1.8, {"grade": {}}, 1080, 1920, False,
                         glitch=ge)
    assert "rgbashift=rh=8:bh=-8:edge=smear" \
        ":enable='between(t,0.000,0.200)'" in seg, seg
    assert seg.index("eq=") < seg.index("rgbashift=") \
        < seg.index("trim=")
    seg = segment_filter(6, 1.8, {"grade": {}}, 540, 960, False,
                         glitch=ge)
    assert "rgbashift=rh=4:bh=-4" in seg, seg
    seg = segment_filter(6, 1.8, {"grade": {}}, 540, 960, False,
                         still=True, glitch=ge)
    assert "zoompan=" in seg and "rgbashift=" in seg, seg
    for bad in ({"rgb_shift": 8, "_window_start_local_s": 1.0,
                 "_window_end_local_s": 2.0},          # past segment
                {"rgb_shift": 8, "_window_start_local_s": 0.5,
                 "_window_end_local_s": 0.5},          # empty window
                {"rgb_shift": 0, "_window_start_local_s": 0.0,
                 "_window_end_local_s": 0.2}):
        try:
            glitch_filter(bad, 1.8, 1080)
            raise AssertionError(f"glitch_filter accepted {bad}")
        except ValueError:
            pass
    grep = hero_report(gh)
    assert grep["glitch_slots"][1]["beat_t"] == 4.8
    assert not any(k.startswith("_") for e in grep["glitch_slots"]
                   for k in e)
    # ---- band-slice glitch (glitch.slice=true) ----
    # same hero selection/windows as legacy, slice flagged in report;
    # slice-only (rgb_shift=0) still selects, no-ops still empty
    sh3 = plan_heroes({**gcfg, "glitch": {"slice": True}},
                      fplan, 0.4, 0.2)
    assert [(e["slot"], e["window_start_t"], e["window_end_t"])
            for e in sh3["glitch_slots"]] == \
        [(e["slot"], e["window_start_t"], e["window_end_t"])
         for e in gh["glitch_slots"]]
    assert all(e["slice"] is True for e in sh3["glitch_slots"])
    assert hero_report(sh3)["glitch_slots"][1]["slice"] is True
    so = plan_heroes({**gcfg, "glitch": {"slice": True,
                                         "rgb_shift": 0}},
                     fplan, 0.4, 0.2)
    assert [e["slot"] for e in so["glitch_slots"]] == [0, 6, 12]
    for noop in ({"slice": True, "beats": 0},
                 {"slice": True, "heroes": 0}):
        assert plan_heroes({**gcfg, "glitch": noop}, fplan,
                           0.4, 0.2)["glitch_slots"] == []
    # legacy filter string bit-for-bit (slice absent/false, any H)
    legacy_vf = ("rgbashift=rh=8:bh=-8:edge=smear"
                 ":enable='between(t,0.000,0.200)'")
    assert glitch_filter(ge, 1.8, 1080) == legacy_vf
    assert glitch_filter({**ge, "slice": False}, 1.8, 1080,
                         1920) == legacy_vf
    assert "geq=" not in segment_filter(6, 1.8, {"grade": {}},
                                        1080, 1920, False, glitch=ge)
    # dx: 2*rgb_shift at 1080 ref (8px floor), even, min 2, scaled
    assert glitch_slice_px({"rgb_shift": 8}, 1080) == 16
    assert glitch_slice_px({"rgb_shift": 0}, 1080) == 16
    assert glitch_slice_px({"rgb_shift": 16}, 540) == 16
    assert glitch_slice_px({"rgb_shift": 2}, 108) == 2
    # slice chain: gated geq bands before rgbashift, same window;
    # slice-only has no rgbashift; slice without H / non-bool errors
    se = sh3["glitch_slots"][1]
    seg = segment_filter(6, 1.8, {"grade": {}}, 1080, 1920, False,
                         glitch=se)
    assert "format=yuv420p,geq=lum='p(clip(X+(if(lt(mod(Y,480),240)" \
        ",-16,16)),0,1079),Y)'" in seg, seg
    assert seg.index("eq=") < seg.index("geq=") \
        < seg.index("rgbashift=") < seg.index("trim=")
    assert seg.count("between(t,0.000,0.200)") == 2, seg
    seg = segment_filter(6, 1.8, {"grade": {}}, 1080, 1920, False,
                         glitch=so["glitch_slots"][1])
    assert "geq=" in seg and "rgbashift=" not in seg, seg
    for bad, bad_h in (({**se}, None), ({**se, "slice": "yes"}, 1920),
                       ({**se, "rgb_shift": 0, "slice": False}, 1920)):
        try:
            glitch_filter(bad, 1.8, 1080, bad_h)
            raise AssertionError(f"glitch_filter accepted {bad} "
                                 f"H={bad_h}")
        except ValueError:
            pass
    # pixel smoke: black|white edge at x=108 (216x64, band=8px,
    # dx=4), 3 frames @10fps, window 0.05-0.15 = middle frame only.
    # Outside: pixel-exact legacy (format-only baseline); inside:
    # even bands edge +4, odd bands -4, edges smear (no wrap).
    def slice_frames(vf):
        frame = (bytes([0, 0, 0] * 108 + [255, 255, 255] * 108)
                 * 64)
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", "216x64", "-r", "10",
             "-i", "-", "-vf", vf,
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            input=frame * 3, capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        assert len(r.stdout) == 216 * 64 * 3 * 3, len(r.stdout)
        return r.stdout

    def edge_x(data, f, y):
        row = data[(f * 64 + y) * 216 * 3:(f * 64 + y + 1) * 216 * 3]
        return min(x for x in range(216) if row[x * 3] > 128)

    slice_vf = glitch_filter(
        {"rgb_shift": 0, "slice": True,
         "_window_start_local_s": 0.05, "_window_end_local_s": 0.15},
        0.3, 216, 64)
    sliced = slice_frames(slice_vf)
    baseline = slice_frames("format=yuv420p")   # legacy pixels
    fsz = 216 * 64 * 3
    assert sliced[:fsz] == baseline[:fsz]       # before window
    assert sliced[2 * fsz:] == baseline[2 * fsz:]   # after window
    assert [edge_x(sliced, 0, y) for y in (0, 8, 16, 24)] == \
        [108, 108, 108, 108]
    assert [edge_x(sliced, 1, y) for y in (0, 8, 16, 24, 32, 56)] == \
        [112, 104, 112, 104, 112, 104]
    assert sliced[(64 + 0) * 216 * 3] < 128    # even band x=0 black
    assert sliced[(64 + 8) * 216 * 3 + 215 * 3] > 128  # odd x=215 white
    # ---- white-flash accents (flash{heroes,beats,strength}) ----
    assert validate_flash(None, "t") is None
    assert validate_flash({}, "t", "pure-edit") == \
        {"heroes": 3, "beats": 0.5, "strength": 0.35,
         "min_gap_beats": 4.0}
    assert validate_flash({"heroes": 1, "beats": 0.25,
                           "strength": 0.6, "min_gap_beats": 2},
                          "t", "pure-edit") == \
        {"heroes": 1, "beats": 0.25, "strength": 0.6,
         "min_gap_beats": 2.0}
    # explicit no-ops are allowed in gated modes
    for noop in ({"beats": 0}, {"strength": 0}, {"heroes": 0},
                 {"beats": 0, "strength": 0.6},
                 {"heroes": 0, "strength": 0.6}):
        assert validate_flash(noop, "t", "voice")
        assert validate_flash(noop, "t", "lyrics")
    for bad in ({"beats": 0.1}, {"beats": 1.25}, {"beats": 0.3},
                {"beats": True}, {"strength": 0.04},
                {"strength": 0.61}, {"strength": "0.35"},
                {"strength": float("nan")}, {"heroes": 6},
                {"heroes": 1.5}, {"min_gap_beats": 3.3},
                {"brightness": 0.35}, [0.35]):
        try:
            validate_flash(bad, "t", "pure-edit")
            raise AssertionError(f"validate_flash accepted {bad!r}")
        except ValueError:
            pass
    # mode gates: voice banned, lyrics strength capped at 0.35
    assert validate_flash({"strength": 0.35}, "t", "lyrics")
    for cfg, mode in (({}, "voice"), ({"strength": 0.36}, "lyrics")):
        try:
            validate_flash(cfg, "t", mode)
            raise AssertionError(f"validate_flash accepted {mode}")
        except ValueError:
            pass
    cfg = validate({**legacy, "flash": {"strength": 0.5}}, "t")
    assert cfg["flash"]["strength"] == 0.5
    try:
        validate({**legacy, "mode": "voice", "flash": {}}, "t")
        raise AssertionError("validate accepted voice flash preset")
    except ValueError:
        pass
    try:    # layout + flash is an error, never a silent drop
        validate({**legacy, "layout": {"type": "grid4"},
                  "flash": {}}, "t")
        raise AssertionError("validate accepted layout+flash")
    except ValueError:
        pass
    # envelope math: peak = strength on the centre, 0 at both
    # edges and outside, half strength at the quarter points
    assert flash_envelope(0.5, 0.5, 0.4, 0.4) == 0.4
    assert abs(flash_envelope(0.3, 0.5, 0.4, 0.4)) < 1e-12
    assert abs(flash_envelope(0.7, 0.5, 0.4, 0.4)) < 1e-12
    assert flash_envelope(0.29, 0.5, 0.4, 0.4) == 0.0
    assert flash_envelope(0.71, 0.5, 0.4, 0.4) == 0.0
    assert abs(flash_envelope(0.4, 0.5, 0.4, 0.4) - 0.2) < 1e-12
    assert abs(flash_envelope(0.6, 0.5, 0.4, 0.4) - 0.2) < 1e-12
    try:
        flash_envelope(0.5, 0.5, 0, 0.4)
        raise AssertionError("flash_envelope accepted duration 0")
    except ValueError:
        pass
    # selection: longest slots, window centred on the incoming
    # beat, slot 0 clamps at t=0 (gated_s = visible half),
    # deterministic; absent/no-op -> empty, legacy plan otherwise
    fcfg2 = {"name": "t", "mode": "pure-edit", "flash": {}}
    fh2 = plan_heroes(fcfg2, fplan, 0.4, 0.2)
    assert [e["slot"] for e in fh2["flash_slots"]] == [0, 6, 12], fh2
    assert [e["beat_t"] for e in fh2["flash_slots"]] == [0.0, 4.8, 9.6]
    assert [(e["window_start_t"], e["window_end_t"], e["gated_s"])
            for e in fh2["flash_slots"]] == \
        [(0.0, 0.1, 0.1), (4.7, 4.9, 0.2), (9.5, 9.7, 0.2)]
    assert all(e["centre_offset_ms"] == 0.0 and e["beats"] == 0.5
               and e["duration_s"] == 0.2 and e["strength"] == 0.35
               # local window centre is the incoming beat (pre-roll)
               and abs((e["_window_start_local_s"]
                        + e["_window_end_local_s"]) / 2
                       - e["_centre_local_s"]) < 1e-9
               for e in fh2["flash_slots"][1:])
    assert fh2["flash_slots"][0]["_centre_local_s"] == 0.0
    assert plan_heroes(fcfg2, fplan, 0.4, 0.2) == fh2  # deterministic
    assert plan_heroes({"name": "t", "mode": "pure-edit"}, fplan,
                       0.4, 0.2)["flash_slots"] == []
    for noop in ({"beats": 0}, {"strength": 0}, {"heroes": 0}):
        assert plan_heroes({**fcfg2, "flash": noop}, fplan,
                           0.4, 0.2)["flash_slots"] == []
    # 1-beat slots are eligible; min gap holds
    oh2 = plan_heroes({**fcfg2, "flash": {"heroes": 2}}, ones,
                      0.4, 0.08)
    assert [e["slot"] for e in oh2["flash_slots"]] == [0, 4]
    assert oh2["flash_slots"][1]["window_start_t"] == 1.5
    # shake + glitch + flash share slots (impact combo)
    combo = plan_heroes({**fcfg2, "shake": {"amp": 14, "decay": 6},
                         "glitch": {}}, fplan, 0.4, 0.2)
    assert [e["slot"] for e in combo["shake_slots"]] == \
        [e["slot"] for e in combo["glitch_slots"]] == \
        [e["slot"] for e in combo["flash_slots"]] == [0, 6, 12]
    # taste warnings: heroes>3, strength>0.5, window>0.3s, shortfall
    wh3 = plan_heroes({**fcfg2, "flash": {"heroes": 5, "beats": 1,
                                          "strength": 0.55}},
                      small, 0.4, 0.2)
    assert len(wh3["flash_slots"]) == 2
    assert any("taste cap" in w for w in wh3["warnings"])
    assert any("0.6 white-flash cap" in w for w in wh3["warnings"])
    assert any("0.3s per hit" in w for w in wh3["warnings"])
    assert any("only 2 eligible" in w for w in wh3["warnings"])
    # stills KEEP flash (brightness needs no motion)
    chosen = [{"path": f"c{i}.mp4", "still": i == 6}
              for i in range(14)]
    dh3 = plan_heroes(fcfg2, fplan, 0.4, 0.2)
    demote_still_heroes(dh3, chosen)
    assert [e["slot"] for e in dh3["flash_slots"]] == [0, 6, 12]
    assert not any(d["kind"] == "flash" for d in dh3["demoted"])
    # segment_filter: envelope after grade (+glitch), before trim;
    # stills keep it; legacy chain without flash is pinned above
    fe2 = fh2["flash_slots"][1]
    seg = segment_filter(6, 1.8, {"grade": {}}, 1080, 1920, False,
                         glitch=ge, flash=fe2)
    assert "eq=brightness='0.35*if(between(t,0,0.2)," \
        "0.5*(1+cos(2*PI*(t-0.1)/0.2)),0)':eval=frame" in seg, seg
    assert seg.index("eq=contrast") < seg.index("rgbashift=") \
        < seg.index("eq=brightness") < seg.index("trim=")
    seg = segment_filter(6, 1.8, {"grade": {}}, 540, 960, False,
                         still=True, flash=fe2)
    assert "zoompan=" in seg and "eq=brightness=" in seg, seg
    for bad in ({"strength": 0.35, "_centre_local_s": 1.5,
                 "_window_start_local_s": 1.4,
                 "_window_end_local_s": 2.0, "_duration_s": 0.2},
                {"strength": 0.35, "_centre_local_s": 0.5,
                 "_window_start_local_s": 0.5,
                 "_window_end_local_s": 0.5, "_duration_s": 0.2},
                {"strength": 0, "_centre_local_s": 0.1,
                 "_window_start_local_s": 0.0,
                 "_window_end_local_s": 0.2, "_duration_s": 0.2},
                {"strength": 0.35, "_centre_local_s": 0.9,
                 "_window_start_local_s": 0.0,
                 "_window_end_local_s": 0.2, "_duration_s": 0.2}):
        try:
            flash_filter(bad, 1.8)
            raise AssertionError(f"flash_filter accepted {bad}")
        except ValueError:
            pass
    frep2 = hero_report(fh2)
    assert frep2["flash_slots"][1]["beat_t"] == 4.8
    assert frep2["flash_slots"][1]["strength"] == 0.35
    assert not any(k.startswith("_") for e in frep2["flash_slots"]
                   for k in e)
    # pixel smoke: solid 0x808080 at 10fps, window 0.3-0.7s
    # centred on the 0.5s beat. Envelope is pixel-exact: legacy
    # grey at/outside both edges, half-strength lift at the
    # quarter points (t=0.4/0.6), peak on the beat frame; half
    # strength peaks where full strength's quarter points sit;
    # slot-0 clamp peaks on frame 1 and decays to legacy.
    def flash_frames(entry):
        vf = flash_filter(entry, 1.1) if entry else "null"
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
             "color=c=0x808080:s=16x16:r=10:d=1.1", "-vf", vf,
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        data, fsz = r.stdout, 16 * 16 * 3
        assert len(data) == fsz * 11, len(data)
        assert all(data[i * fsz:(i + 1) * fsz]
                   == bytes([data[i * fsz]] * 3) * 256
                   for i in range(11))       # uniform stays uniform
        return [data[i * fsz] for i in range(11)]

    flash_entry = {"strength": 0.4, "_centre_local_s": 0.5,
                   "_window_start_local_s": 0.3,
                   "_window_end_local_s": 0.7, "_duration_s": 0.4}
    assert flash_frames(None) == [128] * 11          # legacy
    assert flash_frames(flash_entry) == \
        [128, 128, 128, 128, 186, 245, 186, 128, 128, 128, 128]
    assert flash_frames({**flash_entry, "strength": 0.2}) == \
        [128, 128, 128, 128, 157, 186, 157, 128, 128, 128, 128]
    assert flash_frames({"strength": 0.4, "_centre_local_s": 0.0,
                         "_window_start_local_s": 0.0,
                         "_window_end_local_s": 0.2,
                         "_duration_s": 0.4}) == \
        [245, 186, 128, 128, 128, 128, 128, 128, 128, 128, 128]
    # ---- dark-beat accents (dark{heroes,beats,strength}) ----
    assert validate_dark(None, "t") is None
    assert validate_dark({}, "t", "pure-edit") == \
        {"heroes": 3, "beats": 0.5, "strength": 0.5,
         "min_gap_beats": 4.0}
    assert validate_dark({"heroes": 1, "beats": 0.25,
                          "strength": 1, "min_gap_beats": 2},
                         "t", "pure-edit") == \
        {"heroes": 1, "beats": 0.25, "strength": 1.0,
         "min_gap_beats": 2.0}          # strength (0,1] hard range
    assert validate_dark({"strength": 0.01}, "t",
                         "pure-edit")["strength"] == 0.01
    # explicit no-ops are allowed in gated modes
    for noop in ({"beats": 0}, {"strength": 0}, {"heroes": 0},
                 {"beats": 0, "strength": 1},
                 {"heroes": 0, "strength": 1}):
        assert validate_dark(noop, "t", "voice")
        assert validate_dark(noop, "t", "lyrics")
    for bad in ({"beats": 0.1}, {"beats": 1.25}, {"beats": 0.3},
                {"beats": True}, {"strength": -0.1},
                {"strength": 1.01}, {"strength": "0.5"},
                {"strength": float("nan")},
                {"strength": float("inf")}, {"heroes": 6},
                {"heroes": 1.5}, {"min_gap_beats": 3.3},
                {"darkness": 0.5}, [0.5]):
        try:
            validate_dark(bad, "t", "pure-edit")
            raise AssertionError(f"validate_dark accepted {bad!r}")
        except ValueError:
            pass
    # mode gates: voice banned, lyrics strength capped at 0.35
    assert validate_dark({"strength": 0.35}, "t", "lyrics")
    for cfg, mode in (({}, "voice"), ({"strength": 0.36}, "lyrics")):
        try:
            validate_dark(cfg, "t", mode)
            raise AssertionError(f"validate_dark accepted {mode}")
        except ValueError:
            pass
    cfg = validate({**legacy, "dark": {"strength": 0.85}}, "t")
    assert cfg["dark"]["strength"] == 0.85
    try:
        validate({**legacy, "mode": "voice", "dark": {}}, "t")
        raise AssertionError("validate accepted voice dark preset")
    except ValueError:
        pass
    try:    # layout + dark is an error, never a silent drop
        validate({**legacy, "layout": {"type": "grid4"},
                  "dark": {}}, "t")
        raise AssertionError("validate accepted layout+dark")
    except ValueError:
        pass
    # envelope math: factor 1-strength on the centre, exactly 1
    # at both edges and outside, 1-strength/2 at quarter points
    assert dark_envelope(0.5, 0.5, 0.4, 0.5) == 0.5
    assert dark_envelope(0.5, 0.5, 0.4, 1.0) == 0.0
    assert abs(dark_envelope(0.3, 0.5, 0.4, 0.5) - 1.0) < 1e-12
    assert abs(dark_envelope(0.7, 0.5, 0.4, 0.5) - 1.0) < 1e-12
    assert dark_envelope(0.29, 0.5, 0.4, 0.5) == 1.0
    assert dark_envelope(0.71, 0.5, 0.4, 0.5) == 1.0
    assert abs(dark_envelope(0.4, 0.5, 0.4, 0.5) - 0.75) < 1e-12
    assert abs(dark_envelope(0.6, 0.5, 0.4, 0.5) - 0.75) < 1e-12
    try:
        dark_envelope(0.5, 0.5, 0, 0.5)
        raise AssertionError("dark_envelope accepted duration 0")
    except ValueError:
        pass
    # selection: longest slots, window centred on the incoming
    # beat, slot 0 clamps at t=0 (gated_s = visible half),
    # deterministic; absent/no-op -> empty, legacy plan otherwise
    dcfg = {"name": "t", "mode": "pure-edit", "dark": {}}
    dh = plan_heroes(dcfg, fplan, 0.4, 0.2)
    assert [e["slot"] for e in dh["dark_slots"]] == [0, 6, 12], dh
    assert [e["beat_t"] for e in dh["dark_slots"]] == [0.0, 4.8, 9.6]
    assert [(e["window_start_t"], e["window_end_t"], e["gated_s"])
            for e in dh["dark_slots"]] == \
        [(0.0, 0.1, 0.1), (4.7, 4.9, 0.2), (9.5, 9.7, 0.2)]
    assert all(e["centre_offset_ms"] == 0.0 and e["beats"] == 0.5
               and e["duration_s"] == 0.2 and e["strength"] == 0.5
               # local window centre is the incoming beat (pre-roll)
               and abs((e["_window_start_local_s"]
                        + e["_window_end_local_s"]) / 2
                       - e["_centre_local_s"]) < 1e-9
               for e in dh["dark_slots"][1:])
    assert dh["dark_slots"][0]["_centre_local_s"] == 0.0
    assert plan_heroes(dcfg, fplan, 0.4, 0.2) == dh   # deterministic
    assert plan_heroes({"name": "t", "mode": "pure-edit"}, fplan,
                       0.4, 0.2)["dark_slots"] == []
    for noop in ({"beats": 0}, {"strength": 0}, {"heroes": 0}):
        assert plan_heroes({**dcfg, "dark": noop}, fplan,
                           0.4, 0.2)["dark_slots"] == []
    # 1-beat slots are eligible; min gap holds
    od = plan_heroes({**dcfg, "dark": {"heroes": 2}}, ones,
                     0.4, 0.08)
    assert [e["slot"] for e in od["dark_slots"]] == [0, 4]
    assert od["dark_slots"][1]["window_start_t"] == 1.5
    # shake + glitch + dark share slots (impact combo); flash +
    # dark share too, composing multiplicatively (flash first,
    # dark multiplies it -- pixel-pinned below), warned per slot
    combo_d = plan_heroes({**dcfg, "shake": {"amp": 14, "decay": 6},
                           "glitch": {}}, fplan, 0.4, 0.2)
    assert [e["slot"] for e in combo_d["shake_slots"]] == \
        [e["slot"] for e in combo_d["glitch_slots"]] == \
        [e["slot"] for e in combo_d["dark_slots"]] == [0, 6, 12]
    combo_fd = plan_heroes({**dcfg, "flash": {}}, fplan, 0.4, 0.2)
    assert [e["slot"] for e in combo_fd["flash_slots"]] == \
        [e["slot"] for e in combo_fd["dark_slots"]] == [0, 6, 12]
    assert sum("flash+dark share" in w
               for w in combo_fd["warnings"]) == 3
    assert not any("flash+dark" in w for w in dh["warnings"])
    # taste warnings: heroes>3, strength>0.85, window>0.3s, shortfall
    wd = plan_heroes({**dcfg, "dark": {"heroes": 5, "beats": 1,
                                       "strength": 0.9}},
                     small, 0.4, 0.2)
    assert len(wd["dark_slots"]) == 2
    assert any("taste cap of 3" in w for w in wd["warnings"])
    assert any("0.85 taste cap" in w for w in wd["warnings"])
    assert any("0.3s per hit" in w for w in wd["warnings"])
    assert any("only 2 eligible" in w for w in wd["warnings"])
    # at the 0.85 taste cap: no strength warning
    wd2 = plan_heroes({**dcfg, "dark": {"strength": 0.85}},
                      fplan, 0.4, 0.2)
    assert not any("0.85" in w for w in wd2["warnings"])
    # stills KEEP dark (dimming needs no motion)
    chosen = [{"path": f"c{i}.mp4", "still": i == 6}
              for i in range(14)]
    dd = plan_heroes(dcfg, fplan, 0.4, 0.2)
    demote_still_heroes(dd, chosen)
    assert [e["slot"] for e in dd["dark_slots"]] == [0, 6, 12]
    assert not any(d["kind"] == "dark" for d in dd["demoted"])
    # segment_filter: dip after grade (+glitch+flash), before
    # trim; stills keep it; no dark = legacy chain bit-identical
    de = dh["dark_slots"][1]
    seg = segment_filter(6, 1.8, {"grade": {}}, 1080, 1920, False,
                         glitch=ge, flash=fe2, dark=de)
    factor = ("(1-0.5*if(between(T,0,0.2),"
              "0.5*(1+cos(2*PI*(T-0.1)/0.2)),0))")
    assert f"geq=lum='16+(p(X,Y)-16)*{factor}'" in seg, seg
    assert f":cb='128+(p(X,Y)-128)*{factor}'" in seg, seg
    assert ":interpolation=nearest:enable='between(t,0,0.2)'" in seg
    assert seg.index("eq=contrast") < seg.index("rgbashift=") \
        < seg.index("eq=brightness") < seg.index("geq=") \
        < seg.index("trim=")
    seg = segment_filter(6, 1.8, {"grade": {}}, 540, 960, False,
                         still=True, dark=de)
    assert "zoompan=" in seg and "geq=" in seg, seg
    assert segment_filter(0, 1.0, {"grade": {}}, 540, 960, False,
                          dark=None) == plain   # legacy pin above
    for bad in ({"strength": 0.5, "_centre_local_s": 1.5,
                 "_window_start_local_s": 1.4,
                 "_window_end_local_s": 2.0, "_duration_s": 0.2},
                {"strength": 0.5, "_centre_local_s": 0.5,
                 "_window_start_local_s": 0.5,
                 "_window_end_local_s": 0.5, "_duration_s": 0.2},
                {"strength": 0, "_centre_local_s": 0.1,
                 "_window_start_local_s": 0.0,
                 "_window_end_local_s": 0.2, "_duration_s": 0.2},
                {"strength": 1.5, "_centre_local_s": 0.1,
                 "_window_start_local_s": 0.0,
                 "_window_end_local_s": 0.2, "_duration_s": 0.2},
                {"strength": 0.5, "_centre_local_s": 0.9,
                 "_window_start_local_s": 0.0,
                 "_window_end_local_s": 0.2, "_duration_s": 0.2}):
        try:
            dark_filter(bad, 1.8)
            raise AssertionError(f"dark_filter accepted {bad}")
        except ValueError:
            pass
    drep = hero_report(dh)
    assert drep["dark_slots"][1]["beat_t"] == 4.8
    assert drep["dark_slots"][1]["strength"] == 0.5
    assert drep["dark_slots"][1]["centre_offset_ms"] == 0.0
    assert not any(k.startswith("_") for e in drep["dark_slots"]
                   for k in e)
    # pixel smoke: solid 0x808080 at 10fps, window 0.3-0.7s
    # centred on the 0.5s beat. Multiplier is pixel-exact:
    # legacy grey at/outside both edges, x0.75 at the quarter
    # points (t=0.4/0.6), x0.5 on the beat frame at strength
    # 0.5; strength 0.85 peaks near black, 1.0 pure black;
    # slot-0 clamp peaks on frame 1 and decays to legacy;
    # colour dims toward black with hue kept; flash+dark
    # compose multiplicatively (dark multiplies flashed frame).
    def dark_frames(vf, color="0x808080"):
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
             f"color=c={color}:s=16x16:r=10:d=1.1", "-vf", vf,
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        data, fsz = r.stdout, 16 * 16 * 3
        assert len(data) == fsz * 11, len(data)
        assert all(data[i * fsz:(i + 1) * fsz]
                   == data[i * fsz:i * fsz + 3] * 256
                   for i in range(11))       # uniform stays uniform
        return [tuple(data[i * fsz:i * fsz + 3]) for i in range(11)]

    dark_entry = {"strength": 0.5, "_centre_local_s": 0.5,
                  "_window_start_local_s": 0.3,
                  "_window_end_local_s": 0.7, "_duration_s": 0.4}
    grey = dark_frames(dark_filter(dark_entry, 1.1))
    assert [g[0] for g in grey] == \
        [128, 128, 128, 128, 95, 64, 95, 128, 128, 128, 128], grey
    assert all(g[0] == g[1] == g[2] for g in grey)   # no hue shift
    assert abs(grey[5][0] / 128 - 0.5) < 0.01        # peak factor
    assert abs(grey[4][0] / 128 - 0.75) < 0.01       # quarter factor
    assert [g[0] for g in dark_frames(
        dark_filter({**dark_entry, "strength": 0.85}, 1.1))] == \
        [128, 128, 128, 128, 73, 18, 73, 128, 128, 128, 128]
    black = dark_frames(dark_filter({**dark_entry, "strength": 1.0},
                                    1.1))
    assert black[5] == (0, 0, 0)                     # pure-black beat
    assert all(60 <= black[i][0] <= 66 for i in (4, 6)), black
    assert [g[0] for g in dark_frames(dark_filter(
        {"strength": 0.5, "_centre_local_s": 0.0,
         "_window_start_local_s": 0.0, "_window_end_local_s": 0.2,
         "_duration_s": 0.4}, 1.1))] == \
        [64, 95, 128, 128, 128, 128, 128, 128, 128, 128, 128]
    colour = dark_frames(dark_filter(dark_entry, 1.1), "0xC86432")
    assert colour[0] == (199, 99, 49)                # outside legacy
    assert colour[5] == (97, 49, 22), colour         # ~half, hue kept
    assert all(abs(colour[5][c] - colour[0][c] / 2) <= 3
               for c in range(3)), colour
    # flash+dark same slot: flash adds, dark multiplies the
    # result -- peak is ~x0.5 of flash-alone, between the two
    # single-effect peaks, outside window legacy-exact
    both = dark_frames(flash_filter(flash_entry, 1.1) + ","
                       + dark_filter(dark_entry, 1.1))
    assert [g[0] for g in both] == \
        [128, 128, 128, 128, 139, 122, 139, 128, 128, 128, 128], both
    assert abs(both[5][0] / 245 - 0.5) < 0.01        # x(1-0.5) of flash
    assert grey[5][0] < both[5][0] < 245
    # outside-window frames pixel-exact on non-uniform content:
    # random yuv420p frames, dark vs null identical outside the
    # gate (and at its edges), different at the centre
    import random as _random
    _rng = _random.Random(7)
    _frame = bytes(_rng.randrange(256) for _ in range(64 * 64 * 3 // 2))

    def raw_frames(vf):
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "yuv420p", "-s", "64x64", "-r", "10",
             "-i", "-", "-vf", vf, "-f", "rawvideo",
             "-pix_fmt", "yuv420p", "-"],
            input=_frame * 11, capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        return r.stdout

    _null = raw_frames("null")
    _dark = raw_frames(dark_filter(dark_entry, 1.1))
    _fsz = len(_frame)
    assert [_null[i * _fsz:(i + 1) * _fsz]
            == _dark[i * _fsz:(i + 1) * _fsz] for i in range(11)] == \
        [True, True, True, True, False, False, False,
         True, True, True, True]
    # ---- split-panel layout (layout{type,gutter,gutter_color}) ----
    assert validate_layout(None) is None
    assert validate_layout({"type": "grid4"}) == \
        {"type": "grid4", "gutter": 12, "gutter_color": "black"}
    assert validate_layout({"type": "manga3", "gutter": 0,
                            "gutter_color": "white"})["gutter"] == 0
    # tier4 (B17-C engine; B18-A ships capcut-tier-list on it):
    # same gutter/color rules; bare "tier" stays an error below
    assert SPLIT_CELLS == {"duo-stack": 2, "manga3": 3, "grid4": 4,
                           "tier4": 4}
    assert validate_layout({"type": "tier4"}) == \
        {"type": "tier4", "gutter": 12, "gutter_color": "black"}
    for bad in ({}, {"type": "tier"}, {"type": "grid4", "gutter": 13},
                {"type": "grid4", "gutter": -2},
                {"type": "grid4", "gutter": 66},
                {"type": "grid4", "gutter": True},
                {"type": "grid4", "gutter": 12.0},
                {"type": "grid4", "gutter_color": "red"},
                {"type": "grid4", "cells": []}, "grid4", 4):
        try:
            validate_layout(bad)
            raise AssertionError(f"validate_layout accepted {bad!r}")
        except ValueError:
            pass
    # exact CAPCUT-SPLIT geometry at 1080x1920, gutter 12
    duo = split_cells(validate_layout({"type": "duo-stack"}), 1080, 1920)
    assert [(c["id"], c["x"], c["y"], c["w"], c["h"], c["reveal_index"])
            for c in duo] == [("top", 0, 0, 1080, 954, 0),
                              ("bottom", 0, 966, 1080, 954, 1)], duo
    manga = split_cells(validate_layout({"type": "manga3"}), 1080, 1920)
    assert [(c["id"], c["x"], c["y"], c["w"], c["h"], c["reveal_index"])
            for c in manga] == [("hero", 0, 0, 1080, 954, 2),
                                ("bottom-left", 0, 966, 534, 954, 0),
                                ("bottom-right", 546, 966, 534, 954, 1)]
    grid = split_cells(validate_layout({"type": "grid4"}), 1080, 1920)
    assert [(c["x"], c["y"], c["w"], c["h"], c["reveal_index"])
            for c in grid] == [(0, 0, 534, 954, 0), (546, 0, 534, 954, 1),
                               (0, 966, 534, 954, 2),
                               (546, 966, 534, 954, 3)], grid
    # tier4: 4 full-width S/A/B/C rows in assignment order (first
    # clip = S), reveal rising C->B->A->S last (CAPCUT-SPLIT §7);
    # remainder 2px steps go to the top rows, as in _partition
    tier = split_cells(validate_layout({"type": "tier4"}), 1080, 1920)
    assert [(c["id"], c["x"], c["y"], c["w"], c["h"], c["reveal_index"])
            for c in tier] == [("tier-s", 0, 0, 1080, 472, 3),
                               ("tier-a", 0, 484, 1080, 472, 2),
                               ("tier-b", 0, 968, 1080, 470, 1),
                               ("tier-c", 0, 1450, 1080, 470, 0)], tier
    # gutter 0 = seamless rows tiling the height exactly
    tier0 = split_cells(validate_layout({"type": "tier4", "gutter": 0}),
                        1080, 1920)
    assert [(c["y"], c["h"]) for c in tier0] == \
        [(0, 480), (480, 480), (960, 480), (1440, 480)], tier0
    # every layout tiles any even canvas exactly, cells even, reveal
    # indices a permutation; gutter 0 = seamless
    for kind, n in SPLIT_CELLS.items():
        for (W, H, g) in ((1080, 1920, 12), (540, 960, 12),
                          (1080, 1920, 0), (720, 1280, 8)):
            cs = split_cells(validate_layout({"type": kind,
                                              "gutter": g}), W, H)
            assert len(cs) == n
            assert sorted(c["reveal_index"] for c in cs) == list(range(n))
            assert all(c["w"] % 2 == 0 and c["h"] % 2 == 0 for c in cs)
            assert all(0 <= c["x"] and c["x"] + c["w"] <= W
                       and 0 <= c["y"] and c["y"] + c["h"] <= H
                       for c in cs)
            # no overlaps
            for i, a in enumerate(cs):
                for b in cs[i + 1:]:
                    assert a["x"] + a["w"] <= b["x"] or \
                        b["x"] + b["w"] <= a["x"] or \
                        a["y"] + a["h"] <= b["y"] or \
                        b["y"] + b["h"] <= a["y"], (kind, W, H, g, a, b)
    for bad_wh in ((1079, 1920), (1080, 1919), (0, 1920), (1080, -2)):
        try:
            split_cells(validate_layout({"type": "grid4"}), *bad_wh)
            raise AssertionError(f"split_cells accepted {bad_wh}")
        except ValueError:
            pass
    # stack filters: xstack layout exact, covers lift on beats,
    # first-revealed cell has no cover
    sf, cur = split_stack_filters(grid, period=0.5)
    assert cur == "split"
    assert sf[0] == ("[c0][c1][c2][c3]xstack=inputs=4:"
                     "layout=0_0|546_0|0_966|546_966:fill=black:"
                     "shortest=1[split0]"), sf[0]
    assert len(sf) == 1 + 3 + 1     # xstack + 3 covers + null relabel
    assert "drawbox=x=546:y=0:w=534:h=954:color=black:t=fill" \
        ":enable='lt(t,0.500)'" in sf[1], sf[1]
    assert "enable='lt(t,1.500)'" in sf[3], sf[3]
    sf, _ = split_stack_filters(manga, period=0.5,
                                gutter_color="white")
    assert "fill=white" in sf[0]
    # manga hero (cell 0) is covered longest: reveal 2 beats = 1.0s
    assert any("drawbox=x=0:y=0:w=1080:h=954" in s
               and "lt(t,1.000)" in s for s in sf), sf
    # tier4 stack: rows xstacked top->bottom, covers lift C first;
    # S row (cell 0) covered longest (3 beats), C row has no cover
    sf, cur = split_stack_filters(tier, period=0.5)
    assert cur == "split"
    assert sf[0] == ("[c0][c1][c2][c3]xstack=inputs=4:"
                     "layout=0_0|0_484|0_968|0_1450:fill=black:"
                     "shortest=1[split0]"), sf[0]
    assert len(sf) == 1 + 3 + 1     # xstack + 3 covers + null relabel
    assert "drawbox=x=0:y=0:w=1080:h=472" in sf[1] \
        and "enable='lt(t,1.500)'" in sf[1], sf[1]      # S last
    assert "drawbox=x=0:y=968:w=1080:h=470" in sf[3] \
        and "enable='lt(t,0.500)'" in sf[3], sf[3]      # B second
    assert not any("y=1450" in s for s in sf), sf       # C uncovered
    # tier4 pixel smoke: synthetic colour rows (S red, A green,
    # B blue, C yellow) through the real xstack+cover graph on a
    # 64x96 canvas, white gutter so gutter != black cover. Frames
    # at 10fps: 0.2s only C lit, 1.2s A/B/C lit with S still
    # covered, 1.7s all rows lit (S payoff last)
    tier_small = split_cells(
        validate_layout({"type": "tier4", "gutter": 4}), 64, 96)
    assert [(c["y"], c["h"]) for c in tier_small] == \
        [(0, 22), (26, 22), (52, 20), (76, 20)], tier_small
    sf, _ = split_stack_filters(tier_small, period=0.5,
                                gutter_color="white")
    fc = ";".join(
        [f"[{i}:v]scale={c['w']}:{c['h']},format=yuv420p[c{i}]"
         for i, c in enumerate(tier_small)] + sf + ["[split]null[v]"])
    cmd = ["ffmpeg", "-v", "error"]
    for colour in ("0xFF0000", "0x00FF00", "0x0000FF", "0xFFFF00"):
        cmd += ["-f", "lavfi", "-i",
                f"color=c={colour}:s=64x96:r=10:d=2"]
    r = subprocess.run(cmd + ["-filter_complex", fc, "-map", "[v]",
                              "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-"], capture_output=True)
    assert r.returncode == 0, r.stderr.decode()[:500]
    frame = 64 * 96 * 3
    assert len(r.stdout) == 20 * frame, len(r.stdout)

    def tier_px(frame_i, x, y):
        i = frame_i * frame + (y * 64 + x) * 3
        return tuple(r.stdout[i:i + 3])

    def is_black(p):
        return all(v < 30 for v in p)

    row_y = [11, 37, 62, 86]        # S/A/B/C row centres
    early = [tier_px(2, 32, y) for y in row_y]      # t=0.2s
    assert all(is_black(p) for p in early[:3]), early
    assert early[3][0] > 180 and early[3][1] > 180 \
        and early[3][2] < 80, early                 # C yellow lit
    mid = [tier_px(12, 32, y) for y in row_y]       # t=1.2s
    assert is_black(mid[0]), mid                    # S still covered
    assert mid[1][1] > 150 and mid[1][0] < 80, mid  # A green
    assert mid[2][2] > 150 and mid[2][0] < 80, mid  # B blue
    late = [tier_px(17, 32, y) for y in row_y]      # t=1.7s
    assert late[0][0] > 180 and late[0][1] < 80 \
        and late[0][2] < 80, late                   # S red, last
    assert not any(is_black(p) for p in late), late
    # gutter row between S and A stays white fill, not a cover
    assert all(v > 200 for v in tier_px(17, 32, 24)), \
        tier_px(17, 32, 24)
    # validate(): layout normalized in place; layout+hero is an error;
    # absent/null layout leaves legacy presets untouched
    manga_preset = json.loads(
        (PRESET_DIR / "capcut-manga-panel.json").read_text())
    assert "layout" not in validate(dict(manga_preset), "t")
    assert validate({**manga_preset, "layout": None}, "t")["layout"] \
        is None
    got = validate({**manga_preset, "layout": {"type": "manga3"}}, "t")
    assert got["layout"] == {"type": "manga3", "gutter": 12,
                             "gutter_color": "black"}
    hero_preset = json.loads((PRESET_DIR / "fast-beat.json").read_text())
    try:
        validate({**hero_preset, "layout": {"type": "grid4"}}, "t")
        raise AssertionError("validate accepted layout+shake/glitch")
    except ValueError:
        pass
    # shipped split presets (B14-A + B18-A tier): exactly these four
    # enable a layout, one per type, with no slot-only fields the split
    # prototype would silently drop (heroes/beats_pattern/bw/centre)
    shipped_layouts = {}
    for f in files:
        cfg = json.loads(f.read_text())
        if cfg.get("layout") is not None:
            shipped_layouts[f.stem] = validate(cfg, f.stem)["layout"]
            for field in ("shake", "velocity", "freeze", "glitch",
                          "flash", "dark", "beats_pattern",
                          "bw_first_ratio", "center_portrait",
                          "blur_open_s"):
                assert not cfg.get(field), (f.stem, field)
            assert cfg["mode"] == "pure-edit", f.stem
    assert shipped_layouts == {
        "capcut-split-duo": {"type": "duo-stack", "gutter": 12,
                             "gutter_color": "black"},
        "capcut-manga-panels": {"type": "manga3", "gutter": 16,
                                "gutter_color": "white"},
        "capcut-grid4-recap": {"type": "grid4", "gutter": 12,
                               "gutter_color": "black"},
        "capcut-tier-list": {"type": "tier4", "gutter": 12,
                             "gutter_color": "black"},
    }, shipped_layouts
    assert len(files) == 53, len(files)
    # capcut-tier-list honest-no-labels contract (B18-A): tier is
    # position only -- the description must say no letters/labels
    # are rendered, so routing copy can never promise a labelled
    # tier grid the engine does not draw; S row is clip 0, revealed
    # last, and the ending invites the argument instead of naming
    # rows the whole-canvas text cannot point at
    tier_preset = json.loads(
        (PRESET_DIR / "capcut-tier-list.json").read_text())
    assert tier_preset["ending_text"] == "YOUR TIER?"
    for needle in ("layout tier4", "S, A, B and C rows",
                   "C first, then B, then A",
                   "S row revealed last on beat 3",
                   "no labels", "NO S/A/B/C letters",
                   "header/label column", "rank badges",
                   "per-row names", "tier is position only",
                   "one clip per tier", "capcut-ranking-top5",
                   "capcut-grid4-recap"):
        assert needle in tier_preset["description"], needle
    assert not any(k in tier_preset for k in
                   ("shake", "velocity", "freeze", "glitch",
                    "flash", "dark", "beats_pattern", "overlay"))
    # ---- whole-canvas overlay (overlay{type,opacity} prototype) ----
    assert OVERLAY_TYPES == {"grain", "vignette", "lightleak",
                             "particles", "speedlines", "glow",
                             "confetti", "retro", "vhs",
                             "aura"}   # B40-B retro, B42-B vhs,
    # B44-B aura (fixed-hue violet wash, {type,opacity} only)
    assert validate_overlay(None) is None
    for kind in sorted(OVERLAY_TYPES - {"glow"}):
        assert validate_overlay({"type": kind, "opacity": 0.25},
                                "t", "lyrics") == \
            {"type": kind, "opacity": 0.25}     # no mode gate (under text)
        assert validate_overlay({"type": kind, "opacity": 0},
                                "t", "voice")["opacity"] == 0.0
        assert validate_overlay({"type": kind, "opacity": 1},
                                "t")["opacity"] == 1.0
    for bad in ({}, {"opacity": 0.5},            # type required
                {"type": "grain"},               # opacity required
                {"type": "dust", "opacity": 0.5},
                {"type": "GRAIN", "opacity": 0.5},
                {"type": "grain", "opacity": -0.1},
                {"type": "grain", "opacity": 1.1},
                {"type": "grain", "opacity": True},
                {"type": "grain", "opacity": "0.5"},
                {"type": "grain", "opacity": float("nan")},
                {"type": "grain", "opacity": float("inf")},
                {"type": "grain", "opacity": 0.5, "seed": 7},
                "grain", [0.5]):
        try:
            validate_overlay(bad, "t")
            raise AssertionError(f"validate_overlay accepted {bad!r}")
        except ValueError:
            pass
    # glow (B23-A canonical threshold bloom): canonical
    # {type,opacity} plus glow-only threshold/knee/sigma/legacy,
    # defaults filled in; other types reject the glow keys
    glow_defaults = {"type": "glow", "opacity": 0.85,
                     "threshold": 0.72, "knee": 0.08, "sigma": 18.0,
                     "legacy": False}
    assert validate_overlay({"type": "glow", "opacity": 0.85},
                            "t", "lyrics") == glow_defaults
    assert validate_overlay({"type": "glow", "opacity": 0},
                            "t", "voice") == {**glow_defaults,
                                              "opacity": 0.0}
    assert validate_overlay(
        {"type": "glow", "opacity": 0.6, "threshold": 0.55,
         "knee": 0.15, "sigma": 24, "legacy": True}, "t") == \
        {"type": "glow", "opacity": 0.6, "threshold": 0.55,
         "knee": 0.15, "sigma": 24.0, "legacy": True}
    for bad in ({"type": "glow"},               # opacity required
                {"type": "glow", "opacity": 0.5, "threshold": -0.1},
                {"type": "glow", "opacity": 0.5, "threshold": 1.1},
                {"type": "glow", "opacity": 0.5, "threshold": True},
                {"type": "glow", "opacity": 0.5, "knee": 0.6},
                {"type": "glow", "opacity": 0.5, "knee": "soft"},
                {"type": "glow", "opacity": 0.5, "sigma": -1},
                {"type": "glow", "opacity": 0.5, "sigma": 201},
                {"type": "glow", "opacity": 0.5,
                 "sigma": float("nan")},
                {"type": "glow", "opacity": 0.5, "legacy": 1},
                {"type": "glow", "opacity": 0.5, "legacy": "yes"},
                {"type": "glow", "opacity": 0.5, "seed": 7},
                {"type": "grain", "opacity": 0.5, "threshold": 0.7},
                {"type": "confetti", "opacity": 0.5,
                 "threshold": 0.7},      # glow keys rejected
                {"type": "confetti", "opacity": 0.5, "seed": 7},
                {"type": "retro", "opacity": 0.5,
                 "threshold": 0.7},      # glow keys rejected
                {"type": "retro", "opacity": 0.5, "seed": 7},
                {"type": "vhs", "opacity": 0.5,
                 "threshold": 0.7},      # glow keys rejected
                {"type": "vhs", "opacity": 0.5, "seed": 7},
                {"type": "aura", "opacity": 0.5,
                 "threshold": 0.7},      # glow keys rejected
                {"type": "aura", "opacity": 0.5,
                 "color": "purple"},     # hue is fixed, no field
                {"type": "aura", "opacity": 0.5, "hue": 270},
                {"type": "aura", "opacity": 0.5, "seed": 7},
                {"type": "speedlines", "opacity": 0.5,
                 "legacy": True}):
        try:
            validate_overlay(bad, "t")
            raise AssertionError(f"validate_overlay accepted {bad!r}")
        except ValueError:
            pass
    # validate(): absent stays absent (legacy), null stays null,
    # present normalized in place
    assert "overlay" not in validate(dict(legacy), "t")
    assert validate({**legacy, "overlay": None}, "t")["overlay"] is None
    assert validate({**legacy,
                     "overlay": {"type": "grain", "opacity": 0.2}},
                    "t")["overlay"] == {"type": "grain", "opacity": 0.2}
    assert validate({**legacy,
                     "overlay": {"type": "glow", "opacity": 0.85}},
                    "t")["overlay"] == glow_defaults
    assert validate({**legacy,
                     "overlay": {"type": "confetti",
                                 "opacity": 0.35}},
                    "t")["overlay"] == {"type": "confetti",
                                        "opacity": 0.35}
    assert validate({**legacy,
                     "overlay": {"type": "retro", "opacity": 0.4}},
                    "t")["overlay"] == {"type": "retro",
                                        "opacity": 0.4}
    # retro composes with a split layout (whole-canvas overlay
    # after the split stack, under text -- heroes are the ones
    # banned with layout, overlays are not)
    assert validate({**legacy, "layout": {"type": "grid4"},
                     "overlay": {"type": "retro",
                                 "opacity": 0.4}},
                    "t")["overlay"] == {"type": "retro",
                                        "opacity": 0.4}
    # vhs (B42-B): canonical {type,opacity} only, normalized in
    # place, and composes with a split layout like retro (whole-
    # canvas overlay after the split stack, under text)
    assert validate({**legacy,
                     "overlay": {"type": "vhs", "opacity": 0.4}},
                    "t")["overlay"] == {"type": "vhs",
                                        "opacity": 0.4}
    assert validate({**legacy, "layout": {"type": "grid4"},
                     "overlay": {"type": "vhs", "opacity": 0.4}},
                    "t")["overlay"] == {"type": "vhs",
                                        "opacity": 0.4}
    # aura (B44-B): canonical {type,opacity} only (fixed violet
    # hue), normalized in place, composes with a split layout
    # like retro/vhs (whole-canvas overlay after the split
    # stack, under text)
    assert validate({**legacy,
                     "overlay": {"type": "aura", "opacity": 0.4}},
                    "t")["overlay"] == {"type": "aura",
                                        "opacity": 0.4}
    assert validate({**legacy, "layout": {"type": "grid4"},
                     "overlay": {"type": "aura", "opacity": 0.4}},
                    "t")["overlay"] == {"type": "aura",
                                        "opacity": 0.4}
    # confetti taste cap: >0.4 warns (never an error -- opacity
    # up to 1 still validates/renders as authored), at/under cap
    # and every other type/absent/invalid stay warning-free, so
    # legacy reports gain no overlay_warnings key
    assert CONFETTI_OPACITY_CAP == 0.4
    assert len(CONFETTI_PALETTE) == 4
    for op in (0, 0.25, 0.4):
        assert overlay_warnings({"type": "confetti",
                                 "opacity": op}) == [], op
    warns = overlay_warnings({"type": "confetti", "opacity": 0.41})
    assert len(warns) == 1 and "confetti@0.41" in warns[0] \
        and "taste cap 0.4" in warns[0], warns
    assert overlay_warnings({"type": "confetti", "opacity": 1})
    # retro taste cap 0.5 (B40-B engine, B41-A taste_check mirror):
    # same warning-not-error contract; opacity up to 1 still
    # validates/renders as authored
    assert RETRO_OPACITY_CAP == 0.5
    assert RETRO_SEPIA == ((0.393, 0.769, 0.189),
                           (0.349, 0.686, 0.168),
                           (0.272, 0.534, 0.131))
    for op in (0, 0.25, 0.5):
        assert overlay_warnings({"type": "retro",
                                 "opacity": op}) == [], op
    warns = overlay_warnings({"type": "retro", "opacity": 0.51})
    assert len(warns) == 1 and "retro@0.51" in warns[0] \
        and "taste cap 0.5" in warns[0], warns
    assert overlay_warnings({"type": "retro", "opacity": 1})
    assert validate_overlay({"type": "retro", "opacity": 1},
                            "t")["opacity"] == 1.0
    # vhs taste cap 0.5 (B42-B engine warning, B43-A taste_check
    # mirror): same warning-not-error contract; opacity up to 1
    # still validates/renders as authored
    assert VHS_OPACITY_CAP == 0.5
    for op in (0, 0.25, 0.5):
        assert overlay_warnings({"type": "vhs",
                                 "opacity": op}) == [], op
    warns = overlay_warnings({"type": "vhs", "opacity": 0.51})
    assert len(warns) == 1 and "vhs@0.51" in warns[0] \
        and "taste cap 0.5" in warns[0], warns
    assert overlay_warnings({"type": "vhs", "opacity": 1})
    assert validate_overlay({"type": "vhs", "opacity": 1},
                            "t")["opacity"] == 1.0
    # aura taste cap 0.5 (B44-B engine warning, B45-A taste_check
    # mirror, like retro/vhs before theirs):
    # same warning-not-error contract; opacity up to 1 still
    # validates/renders as authored, hue fixed violet
    assert AURA_OPACITY_CAP == 0.5
    assert AURA_COLOR == (150, 70, 255)
    for op in (0, 0.25, 0.5):
        assert overlay_warnings({"type": "aura",
                                 "opacity": op}) == [], op
    warns = overlay_warnings({"type": "aura", "opacity": 0.51})
    assert len(warns) == 1 and "aura@0.51" in warns[0] \
        and "taste cap 0.5" in warns[0], warns
    assert overlay_warnings({"type": "aura", "opacity": 1})
    assert validate_overlay({"type": "aura", "opacity": 1},
                            "t")["opacity"] == 1.0
    # flicker caps pinned slow+shallow (photosensitivity):
    # 0.7 Hz, eq-brightness amplitude at most 0.03 at opacity=1
    assert VHS_FLICKER_HZ == 0.7 and VHS_FLICKER_HZ < 1
    assert VHS_FLICKER_MAX == 0.03
    assert VHS_TRACKING_SPEED == 0.12
    # fringe px: 3px at 1080-wide/opacity=1, scales, 1px floor
    assert vhs_rgb_shift_px(1, 1080) == 3
    assert vhs_rgb_shift_px(0.5, 1080) == 2
    assert vhs_rgb_shift_px(0.25, 1080) == 1
    assert vhs_rgb_shift_px(0.5, 540) == 1
    assert vhs_rgb_shift_px(0.01, 64) == 1     # quantisation floor
    # band height ~9% of H, even, clamped for tiny canvases
    assert vhs_tracking_band_px(1920) == 172
    assert vhs_tracking_band_px(480) == 44
    assert vhs_tracking_band_px(96) == 8
    assert vhs_tracking_band_px(4) == 2
    for other in (None, {"type": "particles", "opacity": 0.9},
                  {"type": "glow", "opacity": 0.9},
                  {"type": "dust", "opacity": 0.9}, "confetti"):
        assert overlay_warnings(other) == [], other
    # shipped overlay presets (B16-A + B20-A birthday, now
    # confetti + B22-A speedlines + B24-A glow + B41 retro in
    # recap + B43 vhs in lo-fi + B45 aura in slowed-aura +
    # B47A travel lightleak / nature particles, CAPCUT-STYLES
    # section 7.1/7.4 + B48A food particles / alt glow,
    # section 7.2/7.3): exactly these thirteen enable one
    # (all 10 types; lightleak/particles/glow in two each),
    # taste-capped per
    # type (grain dirties fastest, so its cap is the lowest;
    # vignette/lightleak stay a
    # tint, never a wash). Choices: lo-fi gets the vhs tape look
    # at 0.35 (under the 0.5 cap, replacing its weaker grain),
    # sad-piano the one grain, low at 0.1; cinematic already vignettes
    # in its grade, so it takes the warm light-leak instead of
    # double-darkening corners with a second vignette; manga-panel
    # (singular, no grade vignette) takes the vignette as inked
    # corners, while manga-panels (plural) stays clean so its white
    # gutter is not greyed by an overlay; birthday is the one
    # confetti preset — falling coloured rectangles at 0.35
    # (under the 0.4 cap) suit a celebration, while couple/mass
    # stay overlay-free (below); particles ships in
    # nature-scenery-green at 0.12 (dust/pollen seasoning)
    # and food-warm-pop at 0.15 (warm spark seasoning, B48A);
    # speed-lines-anime (B22-A) is the one speedlines preset —
    # face-clear white radial rays at 0.35 for impact heroes;
    # dark-villain-aura (B24-A) glow threshold bloom at 0.6
    # (under the 0.85 cap) so aura/eye highlights bleed while
    # its dark grade stays dark; alt-double-exposure-dissolve
    # (B48A) is the second glow preset at 0.35 (canonical
    # threshold/knee/sigma) blooming through the dissolve;
    # recap-photo-dump is the one retro preset — sepia/grain/
    # vignette stack at 0.35 (under the 0.5 cap) seasoning a
    # photo-dump recap, never washing it out; slowed-aura is
    # the one aura preset — fixed-violet radial wash at 0.35
    # (under the 0.5 cap) matching its violet text/cold grade,
    # edges/bottom strongest, face ellipse clear.
    # confetti cap 0.4, retro/vhs/aura caps 0.5 are all
    # engine-side (overlay_warnings, B36-B/B40-B/B42-B/B44-B) and
    # in taste_check.OVERLAY_CAPS (B41-A retro mirror, B43-A vhs
    # mirror, B45-A aura mirror); birthday ships confetti at
    # 0.35, recap ships retro at 0.35, lo-fi ships vhs at 0.35
    # and slowed-aura ships aura at 0.35, all under their caps
    overlay_caps = {"grain": 0.25, "vignette": 0.35, "lightleak": 0.35,
                    "particles": 0.35, "speedlines": 0.5,
                    "glow": 0.85, "confetti": 0.4, "retro": 0.5,
                    "vhs": 0.5, "aura": 0.5}
    shipped_overlays = {}
    for f in files:
        cfg = json.loads(f.read_text())
        if cfg.get("overlay") is not None:
            ov = validate(cfg, f.stem)["overlay"]
            shipped_overlays[f.stem] = ov
            assert 0 < ov["opacity"] <= overlay_caps[ov["type"]], \
                (f.stem, ov)
            # description must name the shipped overlay + strength,
            # so the honest-limits text can never drift from the JSON
            assert f"{ov['type']}@{ov['opacity']:g}" in \
                cfg["description"], f.stem
    assert shipped_overlays == {
        "capcut-aesthetic-lofi": {"type": "vhs", "opacity": 0.35},
        "capcut-birthday-celebration": {"type": "confetti",
                                        "opacity": 0.35},
        "capcut-cinematic-slow-zoom": {"type": "lightleak",
                                       "opacity": 0.3},
        "capcut-sad-piano-memories": {"type": "grain", "opacity": 0.1},
        "capcut-manga-panel": {"type": "vignette", "opacity": 0.3},
        "capcut-speed-lines-anime": {"type": "speedlines",
                                      "opacity": 0.35},
        # glow validates with its canonical defaults filled in
        "capcut-dark-villain-aura": {**glow_defaults,
                                     "opacity": 0.6},
        "capcut-recap-photo-dump": {"type": "retro",
                                    "opacity": 0.35},
        "capcut-slowed-aura": {"type": "aura", "opacity": 0.35},
        "capcut-travel-landscape": {"type": "lightleak",
                                    "opacity": 0.18},
        "capcut-nature-scenery-green": {"type": "particles",
                                        "opacity": 0.12},
        "capcut-food-warm-pop": {"type": "particles",
                                 "opacity": 0.15},
        # glow validates with its canonical defaults filled in
        "capcut-alt-double-exposure-dissolve": {**glow_defaults,
                                               "opacity": 0.35},
        "capcut-neon-cyber-glow": {**glow_defaults,
                                   "opacity": 0.45},
        "capcut-pastel-cute-pop": {"type": "confetti",
                                   "opacity": 0.2},
        "capcut-horror-withheld-reveal": {"type": "grain",
                                          "opacity": 0.15},
    }, shipped_overlays
    # B24-B/B41-A/B43-A/B45-A: taste_check overlay caps mirror
    # overlay_caps exactly (all 10 canonical types, retro, vhs
    # and aura included — shipped confetti, speedlines, glow,
    # retro and vhs reports, and any aura report, must not warn
    # "unknown type"), and every shipped overlay passes the
    # taste report check warning-free. Retro's 0.5 cap is the
    # engine RETRO_OPACITY_CAP, vhs's 0.5 cap the engine
    # VHS_OPACITY_CAP and aura's 0.5 cap the engine
    # AURA_OPACITY_CAP (all overlay_warnings), now all mirrored
    # in taste_check.OVERLAY_CAPS; retro ships in the recap
    # preset (parallel lane, verified at B41-A finish) and vhs
    # in the lo-fi preset (parallel preset lane, verified at
    # B43-A finish) and aura in the slowed-aura preset
    # (parallel preset lane, verified at B45-A finish).
    assert taste_check.OVERLAY_CAPS == overlay_caps
    assert set(taste_check.OVERLAY_CAPS) == OVERLAY_TYPES
    assert taste_check.OVERLAY_CAPS["retro"] == \
        RETRO_OPACITY_CAP == 0.5
    assert taste_check.OVERLAY_CAPS["vhs"] == \
        VHS_OPACITY_CAP == 0.5
    assert taste_check.OVERLAY_CAPS["aura"] == \
        AURA_OPACITY_CAP == 0.5
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "retro"] == \
        ["capcut-recap-photo-dump"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "vhs"] == \
        ["capcut-aesthetic-lofi"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "aura"] == \
        ["capcut-slowed-aura"]

    def taste_overlay(ov):
        out = {"warnings": []}
        summary = taste_check.report_checks({"overlay": ov}, out)
        return summary["overlay"][0], out["warnings"]

    for name, ov in shipped_overlays.items():
        entry, warns = taste_overlay(ov)
        assert entry["ok"] and entry["cap"] == overlay_caps[ov["type"]] \
            and not warns, (name, entry, warns)
    # at-cap is ok for the new types (retro/vhs/aura at 0.5
    # included); over-cap warns + not ok
    for kind in ("particles", "speedlines", "glow", "confetti",
                 "retro", "vhs", "aura"):
        entry, warns = taste_overlay(
            {"type": kind, "opacity": overlay_caps[kind]})
        assert entry["ok"] and not warns, (kind, entry, warns)
        entry, warns = taste_overlay(
            {"type": kind, "opacity": overlay_caps[kind] + 0.01})
        assert not entry["ok"] and any(
            "exceeds taste cap" in w for w in warns), (kind, warns)
    # glow normalized report (defaults filled) passes, fields echoed
    entry, warns = taste_overlay(glow_defaults)
    assert entry["ok"] and not warns, (entry, warns)
    assert (entry["threshold"], entry["knee"], entry["sigma"],
            entry["legacy"]) == (0.72, 0.08, 18.0, False)
    # legacy glow renders full-strength ignoring opacity (even 0):
    # taste gate judges effective strength, not the slider
    for op in (0, 0.2, 0.85):
        entry, warns = taste_overlay({**glow_defaults, "opacity": op,
                                      "legacy": True})
        assert not entry["ok"] and entry["effective_opacity"] == 1.0 \
            and any("legacy renders full-strength" in w
                    for w in warns), (op, entry, warns)
    # glow field ranges / types mirror validate_overlay; glow keys
    # on other types and unknown keys warn (engine rejects them)
    for bad in ({**glow_defaults, "threshold": 1.1},
                {**glow_defaults, "threshold": True},
                {**glow_defaults, "knee": 0.6},
                {**glow_defaults, "sigma": 201},
                {**glow_defaults, "sigma": float("nan")},
                {**glow_defaults, "legacy": "yes"},
                {"type": "particles", "opacity": 0.25,
                 "threshold": 0.7},
                {"type": "speedlines", "opacity": 0.35, "seed": 7},
                {"type": "vhs", "opacity": 0.35, "seed": 7},
                {"type": "aura", "opacity": 0.35, "seed": 7},
                {"type": "dust", "opacity": 0.5}):
        entry, warns = taste_overlay(bad)
        assert not entry["ok"] and warns, (bad, entry, warns)
    # Particles ships in nature-scenery-green (B47A; birthday
    # moved to confetti) + food-warm-pop (B48A).
    # B22-A: speedlines ships in exactly one preset
    # (speed-lines-anime); the other two candidates stay
    # overlay-free (one enable, not a sweep). Glow ships in
    # dark-villain-aura (B24-A) + alt-double-exposure (B48A).
    # Confetti ships
    # in exactly one preset (birthday). Retro ships in exactly
    # one preset (recap-photo-dump, parallel lane). Vhs ships in
    # exactly one preset (aesthetic-lofi, parallel preset lane
    # verified at B43-A finish; grain is now sad-piano only).
    # Aura ships in exactly one preset (slowed-aura, parallel
    # preset lane verified at B45-A finish). Lightleak ships
    # in two presets (cinematic 0.3 + travel-landscape 0.18,
    # B47A); glow in two (dark-villain-aura 0.6 + alt 0.35,
    # B48A). So shipped types are all 10 canonical types.
    assert {ov["type"] for ov in shipped_overlays.values()} == \
        OVERLAY_TYPES
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "confetti"] == \
        ["capcut-birthday-celebration",
         "capcut-pastel-cute-pop"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "particles"] == \
        ["capcut-food-warm-pop", "capcut-nature-scenery-green"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "lightleak"] == \
        ["capcut-cinematic-slow-zoom", "capcut-travel-landscape"]
    # B47A+B48A gap presets: all pure-edit (verified modes; no
    # numeric mode-count pin exists, modes_seen set below is
    # unchanged), honest limits named, nature has no heroes
    for gap_name, needle in (
            ("capcut-travel-landscape", "no landscape grade world"),
            ("capcut-nature-scenery-green",
             "no selective-green/HDR grade"),
            ("capcut-food-warm-pop", "not steam/confetti"),
            ("capcut-alt-double-exposure-dissolve",
             "no true superposition/double exposure")):
        gap = json.loads(
            (PRESET_DIR / f"{gap_name}.json").read_text())
        assert gap["mode"] == "pure-edit", gap_name
        assert needle in gap["description"], gap_name
    nature = json.loads(
        (PRESET_DIR / "capcut-nature-scenery-green.json").read_text())
    assert not any(k in nature for k in
                   ("shake", "velocity", "freeze", "glitch",
                    "flash", "dark", "layout"))
    assert "not petals/fireflies" in nature["description"]
    # B48A food/alt field pins (CAPCUT-STYLES 7.2/7.3 sketches):
    # food = freeze+flash heroes + gold border, no layout;
    # alt = slice-only glitch (rgb_shift 0) + dark, bw ratio +
    # blur open, long dissolve window, no layout/freeze/flash
    food = json.loads(
        (PRESET_DIR / "capcut-food-warm-pop.json").read_text())
    assert food["beats_pattern"] == [2, 1, 1, 2, 1, 1, 2, 4]
    assert food["freeze"] == {"heroes": 1, "beats": 0.5,
                              "min_gap_beats": 8}
    assert food["flash"] == {"heroes": 1, "beats": 0.5,
                             "strength": 0.35, "min_gap_beats": 8}
    assert food["border"] == {"color": "#ffb300", "width": 10}
    assert "no selective red/green grade" in food["description"]
    assert "no ingredient list/step cards" in food["description"]
    alt = json.loads((PRESET_DIR /
                      "capcut-alt-double-exposure-dissolve.json"
                      ).read_text())
    assert alt["beats_pattern"] == [6, 6, 2, 2, 6]
    assert alt["transition_s"] == 0.85
    assert alt["bw_first_ratio"] == 0.4 and alt["blur_open_s"] == 0.8
    assert alt["glitch"] == {"heroes": 1, "beats": 0.5,
                             "rgb_shift": 0, "slice": True,
                             "min_gap_beats": 8}
    assert alt["dark"] == {"heroes": 1, "beats": 0.5,
                           "strength": 0.45, "min_gap_beats": 8}
    assert not any(k in alt for k in
                   ("freeze", "flash", "shake", "velocity", "layout"))
    assert "only inside each 0.85s transition window" in \
        alt["description"]
    assert "no morph/swirl/spin/kaleidoscope" in alt["description"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "speedlines"] == \
        ["capcut-speed-lines-anime"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "glow"] == \
        ["capcut-alt-double-exposure-dissolve",
         "capcut-dark-villain-aura", "capcut-neon-cyber-glow"]
    assert [n for n, ov in shipped_overlays.items()
            if ov["type"] == "grain"] == \
        ["capcut-horror-withheld-reveal",
         "capcut-sad-piano-memories"]
    for candidate in ("capcut-couple-love-story",
                      "mass-dance-festival"):
        cand = json.loads(
            (PRESET_DIR / f"{candidate}.json").read_text())
        assert cand.get("overlay") is None, candidate
    # birthday description stays honest: procedural confetti
    # rectangles, not paper physics / balloon shapes
    birthday = json.loads(
        (PRESET_DIR / "capcut-birthday-celebration.json").read_text())
    assert birthday["overlay"] == {"type": "confetti",
                                   "opacity": 0.35}
    assert "confetti@0.35" in birthday["description"]
    assert "procedural falling coloured rectangles" in \
        birthday["description"]
    assert "face-thinned" in birthday["description"]
    assert "not paper physics" in birthday["description"]
    assert "no balloon shapes" in birthday["description"]
    # speed-lines description stays honest: static procedural
    # face-clear rays, not animated/hand-drawn lines
    speed_lines = json.loads(
        (PRESET_DIR / "capcut-speed-lines-anime.json").read_text())
    assert "speedlines@0.35" in speed_lines["description"]
    assert "face-clear" in speed_lines["description"]
    assert "static procedural rays" in speed_lines["description"]
    assert "not animated/hand-drawn" in speed_lines["description"]
    assert "no drawn speed-line overlay" not in \
        speed_lines["description"]
    # dark-villain description stays honest: threshold bloom of
    # the highlights, not a coloured aura wash over the dark grade
    villain = json.loads(
        (PRESET_DIR / "capcut-dark-villain-aura.json").read_text())
    assert villain["overlay"] == {"type": "glow", "opacity": 0.6}
    assert "glow@0.6" in villain["description"]
    assert "threshold bloom" in villain["description"]
    assert "dark areas stay dark" in villain["description"]
    assert "not a coloured aura wash" in villain["description"]
    # lo-fi description stays honest: vhs tape stack under the
    # text, not a date stamp / head-switching / dropout sim
    lofi = json.loads(
        (PRESET_DIR / "capcut-aesthetic-lofi.json").read_text())
    assert lofi["overlay"] == {"type": "vhs", "opacity": 0.35}
    assert "vhs@0.35" in lofi["description"]
    assert "scanlines" in lofi["description"]
    assert "tracking-noise band" in lofi["description"]
    assert "chroma fringe" in lofi["description"]
    assert "capped slow flicker" in lofi["description"]
    assert "no date/time stamp" in lofi["description"]
    assert "tape dropout" in lofi["description"]
    # slowed-aura description stays honest: fixed-violet wash
    # under the text, face-clear, not a subject matte/rim light
    slowed = json.loads(
        (PRESET_DIR / "capcut-slowed-aura.json").read_text())
    assert slowed["overlay"] == {"type": "aura", "opacity": 0.35}
    assert "aura@0.35" in slowed["description"]
    assert "fixed-violet radial wash" in slowed["description"]
    assert "clear inside the central face ellipse" in \
        slowed["description"]
    assert "not a subject matte or rim light" in \
        slowed["description"]
    assert "does not segment or trace the subject" in \
        slowed["description"]
    # sad-piano grain stays the quietest shipped overlay
    assert shipped_overlays["capcut-sad-piano-memories"]["opacity"] == \
        min(ov["opacity"] for ov in shipped_overlays.values())
    # no double vignette: cinematic's grade vignette is why it is
    # lightleak, and manga-panel's overlay is its only vignette
    cinematic = json.loads(
        (PRESET_DIR / "capcut-cinematic-slow-zoom.json").read_text())
    assert cinematic["grade"]["vignette"] is True
    manga_one = json.loads(
        (PRESET_DIR / "capcut-manga-panel.json").read_text())
    assert not manga_one["grade"].get("vignette")
    manga_page = json.loads(
        (PRESET_DIR / "capcut-manga-panels.json").read_text())
    assert manga_page.get("overlay") is None   # white gutter stays clean
    # filter builder: absent / opacity=0 = legacy graph unchanged
    assert overlay_filters("x3", None, 1080, 1920) == ([], "x3")
    assert overlay_filters("x3", {"type": "grain", "opacity": 0},
                           1080, 1920) == ([], "x3")
    assert overlay_filters("x3", {"type": "particles", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    assert overlay_filters("x3", {"type": "speedlines", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    assert overlay_filters("x3", {"type": "glow", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    assert overlay_filters("x3", {"type": "confetti", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    assert overlay_filters("x3", {"type": "retro", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    assert overlay_filters("x3", {"type": "vhs", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    assert overlay_filters("x3", {"type": "aura", "opacity": 0},
                           1080, 1920) == ([], "x3")   # legacy no-op
    gf, cur = overlay_filters("x3", {"type": "grain", "opacity": 0.25},
                              1080, 1920)
    assert cur == "ovout" and gf == ["[x3]noise=alls=10:allf=t+u[ovout]"]
    gf, _ = overlay_filters("x3", {"type": "grain", "opacity": 0.01},
                            1080, 1920)
    assert "alls=1" in gf[0]                     # min strength, not 0
    vf, _ = overlay_filters("x3", {"type": "vignette", "opacity": 0.5},
                            1080, 1920)
    assert vf == ["[x3]vignette=angle=0.523599[ovout]"], vf   # PI/6
    # retro: ONE chain on the finished canvas (no split/blend) --
    # sepia matrix halfway from identity at opacity 0.5 in gbrp,
    # eq contrast/saturation/brightness, vignette PI/8, grain
    # alls=12 last; the split-stack label composes identically
    rf, cur = overlay_filters("split", {"type": "retro",
                                        "opacity": 0.5}, 1080, 1920)
    assert cur == "ovout" and rf == [
        "[split]format=gbrp,colorchannelmixer=rr=0.6965:rg=0.3845"
        ":rb=0.0945:gr=0.1745:gg=0.843:gb=0.084:br=0.136:bg=0.267"
        ":bb=0.5655,format=yuv420p,eq=contrast=1.075"
        ":saturation=0.9:brightness=0.0075,vignette=angle=0.392699"
        ",noise=alls=12:allf=t+u[ovout]"], rf
    # opacity scales every component: quarter strength is a
    # quarter of the way to sepia, gentler eq/vignette/grain
    rf_low, _ = overlay_filters("x3", {"type": "retro",
                                       "opacity": 0.25}, 1080, 1920)
    assert "rr=0.84825" in rf_low[0] and "bb=0.78275" in rf_low[0]
    assert "eq=contrast=1.0375:saturation=0.95:brightness=0.00375" \
        in rf_low[0], rf_low
    assert "vignette=angle=0.19635" in rf_low[0]      # PI/16
    assert "noise=alls=6:allf=t+u" in rf_low[0], rf_low
    rf_min, _ = overlay_filters("x3", {"type": "retro",
                                       "opacity": 0.01}, 1080, 1920)
    assert "noise=alls=1" in rf_min[0]                # min grain
    # vhs: split canvas -- base capped flicker (0.015 amp at 0.5,
    # 0.7 Hz) -> rgbashift fringe 2px -> drawgrid scanlines
    # black@0.175 every 2 rows (x=-1/w=W+2: no vertical line);
    # strip = 172px tracking band, mid-grey + temporal noise,
    # feathered alpha peak 0.35, overlaid travelling down at
    # 0.12 heights/s wrapping in at the top. The split-stack
    # label composes identically (under text, split included).
    xf, cur = overlay_filters("split", {"type": "vhs",
                                        "opacity": 0.5}, 1080, 1920)
    assert cur == "ovout" and xf == [
        "[split]split[ovbase][ovsrc]",
        "[ovbase]eq=brightness='0.015*sin(2*PI*0.7*t)':eval=frame,"
        "rgbashift=rh=2:bh=-2:edge=smear,format=yuv420p,"
        "drawgrid=x=-1:w=1082:h=2:t=1:c=black@0.175[ovbase2]",
        "[ovsrc]crop=1080:172:0:0,format=gray,lut=y=128,"
        "noise=alls=90:allf=t+u,format=yuva420p,"
        "geq=lum='p(X,Y)':cb='128':cr='128'"
        ":a='255*0.35*clip(1-abs(Y-H/2)/(H/2),0,1)'"
        ":interpolation=nearest[ovstrip]",
        "[ovbase2][ovstrip]overlay=x=0"
        ":y='mod(t*0.12*main_h+0.25*main_h,main_h+overlay_h)"
        "-overlay_h':eval=frame,format=yuv420p[ovout]"], xf
    # opacity scales every component: quarter strength halves
    # flicker amp, scanline alpha and band alpha, fringe 1px
    xf_low, _ = overlay_filters("x3", {"type": "vhs",
                                       "opacity": 0.25}, 1080, 1920)
    assert "brightness='0.0075*sin(2*PI*0.7*t)'" in xf_low[1]
    assert "rgbashift=rh=1:bh=-1" in xf_low[1]
    assert "c=black@0.0875" in xf_low[1], xf_low[1]
    assert ":a='255*0.175*" in xf_low[2], xf_low[2]
    # full opacity still caps flicker amp at VHS_FLICKER_MAX
    xf_max, _ = overlay_filters("x3", {"type": "vhs",
                                       "opacity": 1}, 1080, 1920)
    assert "brightness='0.03*sin(2*PI*0.7*t)'" in xf_max[1]
    assert "rgbashift=rh=3:bh=-3" in xf_max[1]
    # aura: split canvas -- static quarter-res gray field
    # (trim+loop like speedlines, geq once), face-clear ellipse
    # radii 0.32W x 0.21H with the q<=0.85 clear ramp, edge +
    # bottom ((Y+0.5)/H)^2 ramps, mixer to the fixed violet
    # AURA_COLOR (150,70,255) in gbrp, screen blend shortest=1.
    # The split-stack label composes identically (under text,
    # split included). Whole-canvas wash only: no subject
    # matte/rim in the graph (nothing reads the picture).
    af, cur = overlay_filters("split", {"type": "aura",
                                        "opacity": 0.5}, 1080, 1920)
    assert cur == "ovout" and af == [
        "[split]split[ovbase][ovsrc]",
        "[ovbase]format=gbrp[ovbase2]",   # screen in RGB
        "[ovsrc]trim=end_frame=1,scale=270:480,format=gray,"
        "geq=lum='255*(st(0,sqrt(pow((X+0.5-W/2)/(0.32*W),2)"
        "+pow((Y+0.5-H/2)/(0.21*H),2)))*0"
        "+clip(clip((ld(0)-0.85)/0.75,0,1)"
        "*(0.35+0.45*clip((ld(0)-1)/1.4,0,1)"
        "+0.35*pow((Y+0.5)/H,2)),0,1))',format=gbrp,"
        "colorchannelmixer=rr=0.588235:gg=0.27451:bb=1,"
        "scale=1080:1920,loop=loop=-1:size=1:start=0[ovaura]",
        "[ovbase2][ovaura]blend=all_mode=screen"
        ":all_opacity=0.5:shortest=1,format=yuv420p[ovout]"], af
    # opacity is the one strength knob (blend mix only)
    af_low, _ = overlay_filters("x3", {"type": "aura",
                                       "opacity": 0.25}, 1080, 1920)
    assert af_low[:3] == [f.replace("[split]", "[x3]", 1)
                          if i == 0 else f
                          for i, f in enumerate(af[:3])]
    assert ":all_opacity=0.25:shortest=1" in af_low[3], af_low[3]
    lf, cur = overlay_filters("split", {"type": "lightleak",
                                        "opacity": 0.6}, 1080, 1920)
    assert cur == "ovout" and len(lf) == 4
    assert lf[0] == "[split]split[ovbase][ovsrc]"
    assert "scale=270:480" in lf[2]              # quarter-res glow
    assert "geq=r='255*exp(-2.5*sqrt(" in lf[2]
    assert "scale=1080:1920[ovleak]" in lf[2]
    # screen blend in RGB (gbrp), never YUV (purple chroma)
    assert lf[1] == "[ovbase]format=gbrp[ovbase2]"
    assert lf[3] == ("[ovbase2][ovleak]blend=all_mode=screen"
                     ":all_opacity=0.6,format=yuv420p[ovout]"), lf[3]
    pf, cur = overlay_filters("x3", {"type": "particles",
                                     "opacity": 0.3}, 1080, 1920)
    assert cur == "ovout" and len(pf) == 4
    assert pf[0] == "[x3]split[ovbase][ovsrc]"
    assert pf[1] == "[ovbase]format=gbrp[ovbase2]"   # screen in RGB
    # quarter-res procedural field: gray geq hash grid (cell 15 at
    # 270 wide, generation height a whole number of cells so the
    # scrolled field tiles), warmed, upscaled, then scrolled up
    assert "scale=270:480,format=gray,geq=lum='255*if(gt(mod(abs(sin(" \
        in pf[2], pf[2][:120]
    assert "floor(X/15)" in pf[2] and "floor(Y/15)" in pf[2]
    assert "format=gbrp,colorchannelmixer=rr=1:gg=0.86:bb=0.67," \
        "scale=1080:1920,scroll=v=0.0012[ovpart]" in pf[2], pf[2][-160:]
    assert pf[3] == ("[ovbase2][ovpart]blend=all_mode=screen"
                     ":all_opacity=0.3,format=yuv420p[ovout]"), pf[3]
    sf, cur = overlay_filters("x3", {"type": "speedlines",
                                     "opacity": 0.4}, 1080, 1920)
    assert cur == "ovout" and len(sf) == 4
    assert sf[0] == "[x3]split[ovbase][ovsrc]"
    assert sf[1] == "[ovbase]format=gbrp[ovbase2]"   # screen in RGB
    # half-res procedural radial field: 64 atan2 sectors, face-clear
    # ellipse radii 0.32W x 0.21H, per-line hashed start >= q 0.95
    assert "trim=end_frame=1,scale=540:960,format=gray," \
        "geq=lum='255*(st(0,sqrt(" in sf[2], sf[2][:120]
    assert "pow((X-W/2)/(0.32*W),2)" in sf[2]
    assert "pow((Y-H/2)/(0.21*H),2)" in sf[2]
    assert "atan2((Y-H/2),(X-W/2))*64/6.283185" in sf[2]
    assert "-(0.95+0.45*mod(abs(sin(floor(ld(1))*" in sf[2]  # hashed start
    # static field: generated once (trim+loop), blend ends with base
    assert "format=gbrp,scale=1080:1920," \
        "loop=loop=-1:size=1:start=0[ovspeed]" in sf[2], sf[2][-160:]
    assert sf[3] == ("[ovbase2][ovspeed]blend=all_mode=screen"
                     ":all_opacity=0.4:shortest=1,"
                     "format=yuv420p[ovout]"), sf[3]
    # confetti: quarter-res gray hash grid (cell 15 at 270 wide,
    # rows hashed at Y-fall*T so pieces fall, sway sin on a hashed
    # phase, face-ellipse presence thinning 0.3 vs 0.52), colour
    # bucket levels -> lutrgb palette, neighbour upscale (exact
    # levels, crisp rectangles), screen blend in gbrp
    cf, cur = overlay_filters("x3", {"type": "confetti",
                                     "opacity": 0.35}, 1080, 1920)
    assert cur == "ovout" and len(cf) == 4
    assert cf[0] == "[x3]split[ovbase][ovsrc]"
    assert cf[1] == "[ovbase]format=gbrp[ovbase2]"   # screen in RGB
    assert "scale=270:480,format=gray,geq=lum='(st(3,floor(X/15))*0" \
        "+st(4,floor((Y-86.4*T)/15))*0" in cf[2], cf[2][:160]
    assert "sin(6.283185*(0.6*T+mod(ld(2)*9.17,1)))" in cf[2]  # sway
    assert "if(lt(" in cf[2] and ",1),0.3,0.52)" in cf[2]  # face thin
    assert "(0.32*W)" in cf[2] and "(0.21*H)" in cf[2]
    assert "48+48*floor(mod(ld(1)*5.37,1)*4)" in cf[2]  # 4 buckets
    assert "format=gbrp,lutrgb=r='if(eq(val,48),255," in cf[2]
    assert "scale=1080:1920:flags=neighbor[ovconf]" in cf[2]
    assert cf[3] == ("[ovbase2][ovconf]blend=all_mode=screen"
                     ":all_opacity=0.35,format=yuv420p[ovout]"), cf[3]
    # glow: canvas split, base + threshold extract both in gbrp
    # (screen in RGB, never YUV), lutrgb soft knee by default
    # (threshold 0.72 -> ramp 163.2..204), gblur sigma at the
    # 1080-wide reference, screen back at all_opacity=opacity
    wf, cur = overlay_filters("x3", {"type": "glow", "opacity": 0.85},
                              1080, 1920)
    assert cur == "ovout" and len(wf) == 4
    assert wf[0] == "[x3]split[ovbase][ovsrc]"
    assert wf[1] == "[ovbase]format=gbrp[ovbase2]"   # screen in RGB
    soft = "val*clip((val-(163.2))/40.8,0,1)"
    assert wf[2] == (f"[ovsrc]format=gbrp,lutrgb=r='{soft}'"
                     f":g='{soft}':b='{soft}',gblur=sigma=18[ovglow]"), wf[2]
    assert wf[3] == ("[ovbase2][ovglow]blend=all_mode=screen"
                     ":all_opacity=0.85,format=yuv420p[ovout]"), wf[3]
    # sigma scales with canvas width (preview blooms the same
    # relative width); sigma=0 omits the blur (pointwise bloom)
    wf, _ = overlay_filters("x3", {"type": "glow", "opacity": 0.85},
                            540, 960)
    assert "gblur=sigma=9[ovglow]" in wf[2], wf[2]
    wf, _ = overlay_filters("x3", {"type": "glow", "opacity": 0.85,
                                   "sigma": 0}, 1080, 1920)
    assert "gblur" not in wf[2] and wf[2].endswith("[ovglow]"), wf[2]
    # legacy glow: hard threshold (gt at 183.6) + full-strength
    # screen, knee/opacity ignored -- renders even at opacity 0,
    # the one exception to the opacity=0 no-op
    hard = "if(gt(val,183.6),val,0)"
    for legacy_ov in ({"type": "glow", "opacity": 0.2, "knee": 0.4,
                       "legacy": True},
                      {"type": "glow", "opacity": 0, "legacy": True}):
        wf, cur = overlay_filters("x3", legacy_ov, 1080, 1920)
        assert cur == "ovout" and len(wf) == 4
        assert wf[2] == (f"[ovsrc]format=gbrp,lutrgb=r='{hard}'"
                         f":g='{hard}':b='{hard}',"
                         "gblur=sigma=18[ovglow]"), wf[2]
        assert wf[3] == ("[ovbase2][ovglow]blend=all_mode=screen"
                         ":all_opacity=1,format=yuv420p[ovout]"), wf[3]
    for bad_args in (({"type": "dust", "opacity": 0.5}, 1080, 1920),
                     ({"type": "grain", "opacity": 0.5}, 0, 1920),
                     ({"type": "grain", "opacity": 0.5}, 1080, -2)):
        try:
            overlay_filters("x3", *bad_args)
            raise AssertionError(f"overlay_filters accepted {bad_args}")
        except ValueError:
            pass
    # pixel smoke: solid 0x808080 canvas through the real graph.
    # legacy/no-op is pixel-exact; each type moves pixels its own way
    def overlay_frame(overlay, W=64, H=96, skip=0, color="0x808080"):
        filters, out = overlay_filters("0:v", overlay, W, H)
        fc = ";".join(filters + [f"[{out}]null[v]"])
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
             f"color=c={color}:s={W}x{H}:r=10:d={(skip + 2) / 10}",
             "-filter_complex", fc, "-map", "[v]",
             "-frames:v", str(skip + 1),
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        assert len(r.stdout) == W * H * 3 * (skip + 1), len(r.stdout)
        return r.stdout[-W * H * 3:]

    def px(data, x, y, W=64):
        i = (y * W + x) * 3
        return tuple(data[i:i + 3])

    def lum_stats(data):
        lum = [(data[i] + data[i + 1] + data[i + 2]) / 3
               for i in range(0, len(data), 3)]
        return statistics.mean(lum), statistics.pstdev(lum)

    for noop in (None, {"type": "vignette", "opacity": 0},
                 {"type": "glow", "opacity": 0}):
        data = overlay_frame(noop)
        assert lum_stats(data) == (128.0, 0.0), lum_stats(data)
    # glow on the mid-grey canvas: 128 is below the extract ramp
    # (163.2..204), screen(black) is identity, pixel-exact
    data = overlay_frame({"type": "glow", "opacity": 0.85})
    assert lum_stats(data) == (128.0, 0.0), lum_stats(data)
    data = overlay_frame({"type": "grain", "opacity": 0.5})
    mean, stdev = lum_stats(data)
    assert stdev > 5 and 115 < mean < 140, (mean, stdev)
    _, stdev_low = lum_stats(overlay_frame({"type": "grain",
                                            "opacity": 0.15}))
    assert 0 < stdev_low < stdev                 # opacity scales grain
    data = overlay_frame({"type": "vignette", "opacity": 0.5})
    centre, corner = px(data, 32, 48), px(data, 2, 2)
    assert abs(centre[0] - 128) <= 2, centre     # centre untouched
    assert corner[0] < centre[0] - 40, (centre, corner)
    data_low = overlay_frame({"type": "vignette", "opacity": 0.25})
    assert px(data_low, 2, 2)[0] > corner[0]    # opacity scales angle
    # retro pixels: region means (grain is per-pixel, so single
    # pixels prove nothing). Grey canvas warms (R>G>B, R-B ~+24
    # at 0.5), corners darken vs centre (~-35 lum), grain is
    # temporal (frame-to-frame mean abs diff ~7.7 at 0.5, ~3.9
    # at 0.25), and every effect scales with opacity. No VHS
    # tracking lines etc. -- grade+grain+vignette only.
    def region_mean(data, x0, x1, y0, y1, W=64):
        pxs = [tuple(data[(y * W + x) * 3:(y * W + x) * 3 + 3])
               for y in range(y0, y1) for x in range(x0, x1)]
        return tuple(statistics.mean(p[i] for p in pxs)
                     for i in range(3))

    def frame_mad(a, b):
        return statistics.mean(abs(x - y) for x, y in zip(a, b))

    retro = overlay_frame({"type": "retro", "opacity": 0.5})
    centre = region_mean(retro, 24, 40, 40, 56)
    corner = region_mean(retro, 0, 8, 0, 8)
    assert centre[0] > centre[1] > centre[2], centre   # warm sepia
    assert centre[0] - centre[2] > 15, centre          # R-B ~+24
    assert sum(corner) / 3 < sum(centre) / 3 - 20, \
        (centre, corner)                               # vignette
    retro_next = overlay_frame({"type": "retro", "opacity": 0.5},
                               skip=1)
    mad = frame_mad(retro, retro_next)
    assert mad > 4, mad                                # temporal grain
    retro_low = overlay_frame({"type": "retro", "opacity": 0.25})
    centre_low = region_mean(retro_low, 24, 40, 40, 56)
    corner_low = region_mean(retro_low, 0, 8, 0, 8)
    assert 0 < centre_low[0] - centre_low[2] \
        < centre[0] - centre[2], (centre_low, centre)
    assert sum(centre_low) / 3 - sum(corner_low) / 3 \
        < sum(centre) / 3 - sum(corner) / 3           # vignette scales
    mad_low = frame_mad(
        retro_low,
        overlay_frame({"type": "retro", "opacity": 0.25}, skip=1))
    assert 0 < mad_low < mad, (mad_low, mad)           # grain scales
    # colour canvas shifts warm too: a blue field's R-B rises
    # (less blue, more red) and blue itself falls
    blue = region_mean(overlay_frame(None, color="0x4060c0"),
                       24, 40, 40, 56)
    blue_retro = region_mean(
        overlay_frame({"type": "retro", "opacity": 0.5},
                      color="0x4060c0"), 24, 40, 40, 56)
    assert blue_retro[0] - blue_retro[2] > blue[0] - blue[2] + 40, \
        (blue, blue_retro)
    assert blue_retro[0] > blue[0] and blue_retro[2] < blue[2], \
        (blue, blue_retro)
    # contrast lift: dark/light halves separate wider than the
    # legacy 128 (sepia gain + eq contrast; ~147 at 0.5)
    halves = b"".join(bytes([64] * 3) * 32 + bytes([192] * 3) * 32
                      for _ in range(96))

    def retro_raw(overlay):
        filters, out = overlay_filters("0:v", overlay, 64, 96)
        fc = ";".join(filters + [f"[{out}]null[v]"])
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", "64x96", "-r", "10",
             "-i", "-", "-filter_complex", fc, "-map", "[v]",
             "-frames:v", "1", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-"],
            input=halves, capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        return r.stdout

    plain = retro_raw(None)
    sep_plain = sum(region_mean(plain, 40, 56, 40, 56)) / 3 \
        - sum(region_mean(plain, 8, 24, 40, 56)) / 3
    lifted = retro_raw({"type": "retro", "opacity": 0.5})
    sep_retro = sum(region_mean(lifted, 40, 56, 40, 56)) / 3 \
        - sum(region_mean(lifted, 8, 24, 40, 56)) / 3
    assert sep_retro > sep_plain + 8, (sep_plain, sep_retro)
    # vhs pixels (grey canvas, opacity 0.5, r=10 so skip=n is
    # t=n/10): scanline rows darker (even 105 vs odd 128 away
    # from the band), tracking band present at t=0 (rows ~18-22
    # noisy, centre 20) and moved down by t=1 (rows ~28-32,
    # row 20 clean again), flicker shallow (plain row swings
    # only a few levels peak-to-trough at 0.7 Hz), and every
    # component scales with opacity. No date stamp/head-switch:
    # rows away from the band stay flat grey/scanline only.
    def row_stats(data, y, W=64):
        vals = [sum(data[(y * W + x) * 3:(y * W + x) * 3 + 3]) / 3
                for x in range(W)]
        return statistics.mean(vals), statistics.pstdev(vals)

    vhs = overlay_frame({"type": "vhs", "opacity": 0.5})
    dark_row, _ = row_stats(vhs, 60)          # scanline row
    plain_row, plain_sd = row_stats(vhs, 61)
    assert plain_row - dark_row > 15, (dark_row, plain_row)
    assert plain_sd < 1, plain_sd             # flat away from band
    _, band_sd = row_stats(vhs, 20)           # band centre t=0
    assert band_sd > 4, band_sd               # tracking noise
    vhs_t1 = overlay_frame({"type": "vhs", "opacity": 0.5},
                           skip=10)           # t=1.0, band +0.12H
    assert row_stats(vhs_t1, 20)[1] < 1       # band has moved on
    assert row_stats(vhs_t1, 30)[1] > 4       # ...down to ~row 30
    vhs_low = overlay_frame({"type": "vhs", "opacity": 0.25})
    low_gap = row_stats(vhs_low, 61)[0] - row_stats(vhs_low, 60)[0]
    assert 0 < low_gap < plain_row - dark_row  # scanlines scale
    assert 0 < row_stats(vhs_low, 20)[1] < band_sd  # band scales
    # flicker: plain row at sine peak (t=0.3) vs trough (t=1.1)
    peak = row_stats(overlay_frame({"type": "vhs", "opacity": 0.5},
                                   skip=3), 61)[0]
    trough = row_stats(overlay_frame({"type": "vhs", "opacity": 0.5},
                                     skip=11), 61)[0]
    assert 2 < peak - trough < 15, (peak, trough)   # shallow, capped
    # chroma fringe on a hard black|white edge (odd row 61, away
    # from the band): blue leaks left of the edge, red lags
    # right of it; the legacy edge is channel-clean
    edge = b"".join(bytes([0, 0, 0] * 32 + [255, 255, 255] * 32)
                    for _ in range(96))

    def vhs_raw(overlay):
        filters, out = overlay_filters("0:v", overlay, 64, 96)
        fc = ";".join(filters + [f"[{out}]null[v]"])
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", "64x96", "-r", "10",
             "-i", "-", "-filter_complex", fc, "-map", "[v]",
             "-frames:v", "1", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-"],
            input=edge, capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        return r.stdout

    plain_edge = vhs_raw(None)
    assert px(plain_edge, 30, 61) == (0, 0, 0)
    assert px(plain_edge, 33, 61) == (255, 255, 255)
    fringed = vhs_raw({"type": "vhs", "opacity": 0.5})
    left = px(fringed, 30, 61)                # blue fringe
    right = px(fringed, 33, 61)               # red lag
    assert left[2] > left[0] + 40, left
    assert right[2] > right[0] + 40, right
    data = overlay_frame({"type": "lightleak", "opacity": 0.6})
    leak, far = px(data, 61, 2), px(data, 2, 93)   # top-right vs BL
    assert leak[0] > far[0] + 30, (leak, far)    # glow at its corner
    assert leak[0] - leak[2] > 30, leak          # warm, not purple/grey
    assert all(abs(c - 128) <= 6 for c in far), far
    assert lum_stats(data)[0] > 128              # screen only brightens
    # aura pixels (grey canvas, opacity 0.5): face centre exact
    # (q<=0.85 clear ellipse), colour shift B>R>G (fixed violet)
    # stronger at edges than centre and strongest at the bottom
    # (bottom > top > side-mid > centre), screen never darkens,
    # opacity scales the shift. Region means at 0.5 measured:
    # centre (128,128,128), side ~(142,133,152), top
    # ~(155,139,174), bottom ~(164,144,190).
    aura = overlay_frame({"type": "aura", "opacity": 0.5})
    a_centre = region_mean(aura, 24, 40, 40, 56)
    a_top = region_mean(aura, 24, 40, 0, 8)
    a_bottom = region_mean(aura, 24, 40, 88, 96)
    a_left = region_mean(aura, 0, 8, 44, 52)
    a_right = region_mean(aura, 56, 64, 44, 52)
    assert a_centre == (128.0, 128.0, 128.0), a_centre  # face clear
    assert px(aura, 32, 48) == (128, 128, 128)
    for region in (a_left, a_right, a_top, a_bottom):
        assert region[2] > region[0] > region[1] > 128, region
    # edges > centre, bottom strongest, left/right symmetric
    assert a_left[2] - 128 > 15 and a_right[2] - 128 > 15
    assert abs(a_left[2] - a_right[2]) <= 2, (a_left, a_right)
    assert a_bottom[2] > a_top[2] + 8 > a_left[2] + 8, \
        (a_bottom, a_top, a_left)
    assert a_bottom[2] - a_bottom[1] > 35, a_bottom   # violet, not grey
    assert min(aura) >= 127                    # screen never darkens
    aura_low = overlay_frame({"type": "aura", "opacity": 0.25})
    low_bottom = region_mean(aura_low, 24, 40, 88, 96)
    assert region_mean(aura_low, 24, 40, 40, 56) == \
        (128.0, 128.0, 128.0)                  # centre clear at any op
    assert 128 < low_bottom[2] < a_bottom[2], (low_bottom, a_bottom)
    assert lum_stats(aura_low)[0] < lum_stats(aura)[0]
    # particles: sparse warm dots on an untouched median, screen
    # brightening only, opacity scales the dot cores, and the field
    # scrolls up (bright centroid rises over 30 frames)
    def bright_centroid_y(data, W=64):
        num = den = 0.0
        for i in range(0, len(data), 3):
            lum = (data[i] + data[i + 1] + data[i + 2]) / 3
            if lum > 140:
                num += (i // 3 // W) * (lum - 128)
                den += lum - 128
        assert den > 0
        return num / den

    data = overlay_frame({"type": "particles", "opacity": 0.6})
    lum = [(data[i] + data[i + 1] + data[i + 2]) / 3
           for i in range(0, len(data), 3)]
    assert statistics.median(lum) == 128         # most pixels untouched
    assert 128 < statistics.mean(lum) < 132, statistics.mean(lum)
    assert sum(v > 140 for v in lum) < len(lum) // 10   # sparse dots
    core = max(range(len(lum)), key=lambda i: lum[i])
    assert lum[core] > 170, lum[core]
    assert data[core * 3] - data[core * 3 + 2] > 10     # warm, not grey
    data_low = overlay_frame({"type": "particles", "opacity": 0.25})
    assert lum_stats(data_low)[0] < lum_stats(data)[0]
    assert max((data_low[i] + data_low[i + 1] + data_low[i + 2]) / 3
               for i in range(0, len(data_low), 3)) < lum[core]
    later = overlay_frame({"type": "particles", "opacity": 0.6}, skip=30)
    assert bright_centroid_y(later) < bright_centroid_y(data) - 1, \
        (bright_centroid_y(data), bright_centroid_y(later))  # rises
    # speedlines: white radial rays, screen brightening only, the
    # face ellipse (q<=0.9 of 0.32W x 0.21H) pixel-untouched, outer
    # ring has bright line cores AND untouched gaps between them,
    # opacity scales the cores
    data = overlay_frame({"type": "speedlines", "opacity": 0.6})
    lum = [(data[i] + data[i + 1] + data[i + 2]) / 3
           for i in range(0, len(data), 3)]
    assert px(data, 32, 48) == (128, 128, 128)   # centre untouched
    face = [lum[y * 64 + x] for y in range(96) for x in range(64)
            if math.hypot((x - 32) / (0.32 * 64),
                          (y - 48) / (0.21 * 96)) <= 0.9]
    assert face and all(v == 128 for v in face), max(face)  # face clear
    outer = [lum[y * 64 + x] for y in range(96) for x in range(64)
             if math.hypot((x - 32) / (0.32 * 64),
                           (y - 48) / (0.21 * 96)) >= 1.6]
    assert statistics.mean(outer) > 135, statistics.mean(outer)
    assert sum(v > 170 for v in outer) >= 20     # bright line cores
    assert sum(v <= 132 for v in outer) > len(outer) // 4  # gaps stay
    assert min(lum) >= 127                       # screen never darkens
    core = max(range(len(lum)), key=lambda i: lum[i])
    assert abs(data[core * 3] - data[core * 3 + 2]) <= 2  # white, not tinted
    data_low = overlay_frame({"type": "speedlines", "opacity": 0.25})
    assert lum_stats(data_low)[0] < lum_stats(data)[0]
    assert max((data_low[i] + data_low[i + 1] + data_low[i + 2]) / 3
               for i in range(0, len(data_low), 3)) < lum[core]
    # confetti pixels (540x960 so quarter-res pieces are several
    # px): sparse coloured rectangles on an untouched median, at
    # least 3 of the 4 palette families present, face ellipse
    # mostly untouched (thinned, never buried), opacity scales
    # saturation, and the field moves between frames (fall+sway:
    # a uniform-density falling field's centroid stays put, so
    # movement is proven by the changed-pixel count, not centroid)
    def confetti_stats(data, W=540, H=960):
        pxs = [tuple(data[i:i + 3]) for i in range(0, len(data), 3)]
        sat = [max(p) - min(p) for p in pxs]
        coloured = [p for p, s in zip(pxs, sat) if s > 40]
        families = {(r > 170, g > 170, b > 170)
                    for r, g, b in coloured}
        face = [pxs[y * W + x] for y in range(H) for x in range(W)
                if math.hypot((x - W / 2) / (0.32 * W),
                              (y - H / 2) / (0.21 * H)) <= 0.9]
        return pxs, sat, coloured, families, face

    data = overlay_frame({"type": "confetti", "opacity": 0.6},
                         W=540, H=960)
    pxs, sat, coloured, families, face = confetti_stats(data)
    lum = [sum(p) / 3 for p in pxs]
    assert statistics.median(lum) == 128       # most pixels untouched
    assert 0.003 < len(coloured) / len(pxs) < 0.05, len(coloured)
    assert len(families) >= 3, families        # multi-colour pieces
    assert max(sat) > 50, max(sat)
    assert sum(p == (128, 128, 128) for p in face) / len(face) > 0.9
    data_low = overlay_frame({"type": "confetti", "opacity": 0.25},
                             W=540, H=960)
    _, sat_low, _, _, _ = confetti_stats(data_low)
    assert 0 < max(sat_low) < max(sat)         # opacity scales colour
    assert statistics.mean(
        sum(data_low[i:i + 3]) / 3
        for i in range(0, len(data_low), 3)) < statistics.mean(lum)
    later = overlay_frame({"type": "confetti", "opacity": 0.6},
                          W=540, H=960, skip=9)
    _, _, coloured_later, families_later, _ = confetti_stats(later)
    assert coloured_later and len(families_later) >= 3
    changed = sum(1 for i in range(0, len(data), 3)
                  if data[i:i + 3] != later[i:i + 3])
    assert changed > len(pxs) // 20, changed   # pieces fell/swayed
    # glow pixels, exact: raw rgb24 uniform fields through the
    # real graph with only the shared final yuv420p canvas
    # conversion swapped for rgb24 (gbrp extract/blend is then
    # exact; uniform fields are blur-invariant). Legacy numbers
    # are pinned -- changing them changes legacy renders.
    def glow_frame(data, W, H, overlay):
        filters, out = overlay_filters("0:v", overlay, W, H)
        assert filters[-1].endswith(",format=yuv420p[ovout]"), filters
        filters[-1] = filters[-1].replace(",format=yuv420p[ovout]",
                                          ",format=rgb24[ovout]")
        fc = ";".join(filters + [f"[{out}]null[v]"])
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "10",
             "-i", "-", "-filter_complex", fc, "-map", "[v]",
             "-frames:v", "1", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-"],
            input=data, capture_output=True)
        assert r.returncode == 0, r.stderr.decode()[:500]
        assert len(r.stdout) == W * H * 3, len(r.stdout)
        return r.stdout

    def glow_uniform(rgb, overlay):
        out = glow_frame(bytes(rgb) * 64 * 96, 64, 96, overlay)
        assert out == out[:3] * 64 * 96      # uniform stays uniform
        return tuple(out[:3])

    legacy_glow = {"type": "glow", "opacity": 1, "legacy": True}
    # hard threshold T=183.6: extract (240,200,0), screen full
    assert glow_uniform((240, 200, 170), legacy_glow) == (255, 244, 170)
    # legacy ignores knee/opacity: identical pixels
    assert glow_uniform((240, 200, 170),
                        {"type": "glow", "opacity": 0.2, "knee": 0.4,
                         "legacy": True}) == (255, 244, 170)
    assert glow_uniform((0, 220, 255), legacy_glow) == (0, 251, 255)
    # soft default: extract (240,180,28), screen at opacity 0.85
    assert glow_uniform((240, 200, 170),
                        {"type": "glow", "opacity": 0.85}) == \
        (252, 233, 178)
    # below threshold and white are exact identities
    assert glow_uniform((10, 20, 30),
                        {"type": "glow", "opacity": 0.85}) == (10, 20, 30)
    assert glow_uniform((255, 255, 255), legacy_glow) == (255, 255, 255)
    # boundary is gt, not gte: val == threshold*255 does not pass
    edge = {"type": "glow", "opacity": 1, "legacy": True,
            "threshold": 180 / 255}
    assert glow_uniform((180, 180, 180), edge) == (180, 180, 180)
    assert glow_uniform((181, 181, 181), edge) == (234, 234, 234)
    # opacity scales the bloom (soft, same extract, weaker screen)
    weak = glow_uniform((240, 200, 170), {"type": "glow",
                                          "opacity": 0.3})
    assert 240 < weak[0] < 252 and 200 < weak[1] < 233, weak
    # every lut entry: 256-wide grey ramp, sigma=0, vs the
    # reference extract+screen math (lut truncates; blend screen
    # is 255-((255-a)*(255-b))//255; opacity mix truncates)
    def ref_glow(v, threshold, knee, opacity):
        t = threshold * 255
        if knee == 0:
            glow = v if v > t else 0
        else:
            lo = t - knee * 255
            hi = min(255.0, t + knee * 255)
            glow = 0 if hi <= lo else int(
                v * min(1.0, max(0.0, (v - lo) / (hi - lo))))
        screened = 255 - ((255 - v) * (255 - glow)) // 255
        return screened if opacity == 1 else int(
            screened * opacity + v * (1 - opacity))

    ramp = b"".join(bytes([v, v, v]) for v in range(256)) * 16
    for ov, thr, knee, op in (
            ({**legacy_glow, "sigma": 0}, 0.72, 0.0, 1.0),
            ({"type": "glow", "opacity": 0.85, "sigma": 0},
             0.72, 0.08, 0.85),
            ({"type": "glow", "opacity": 0.7, "sigma": 0,
              "threshold": 0.4, "knee": 0.25}, 0.4, 0.25, 0.7)):
        out = glow_frame(ramp, 256, 16, ov)
        expect = b"".join(
            bytes([ref_glow(v, thr, knee, op)] * 3)
            for v in range(256)) * 16
        assert out == expect, ov
    # impulse: one cyan aura pixel on black blooms, keeps its hue
    # (R never appears), falls off symmetrically, far field clean.
    # sigma 67.5 at 64 wide scales to 4px.
    frame = bytearray(64 * 96 * 3)
    centre = (48 * 64 + 32) * 3
    frame[centre:centre + 3] = bytes([0, 220, 255])
    out = glow_frame(bytes(frame), 64, 96,
                     {**legacy_glow, "sigma": 67.5})
    assert max(out[0::3]) == 0                # no red invented
    assert 220 < px(out, 32, 48)[1] < 251     # centre blooms, diluted
    assert px(out, 36, 48) == px(out, 28, 48) == px(out, 32, 52)
    assert 0 < px(out, 36, 48)[2] < px(out, 32, 48)[2]   # spread+falloff
    assert px(out, 44, 48) == (0, 0, 0) and px(out, 0, 0) == (0, 0, 0)
    # full graph incl. the yuv420p canvas conversion: brightens
    # toward the pinned legacy pixel, hue order kept
    filters, out_label = overlay_filters("0:v", legacy_glow, 64, 96)
    fc = ";".join(filters + [f"[{out_label}]null[v]"])
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
         "color=c=0xf0c8aa:s=64x96:r=10:d=0.2",
         "-filter_complex", fc, "-map", "[v]", "-frames:v", "1",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True)
    assert r.returncode == 0, r.stderr.decode()[:500]
    full = px(r.stdout, 32, 48)
    assert full[0] >= 248 and 235 <= full[1] <= 250 \
        and 160 <= full[2] <= 180, full       # ~(255,244,170) via YUV
    # ---- master encode (--master): arg pins, default unchanged ----
    # Default tail is the legacy encode bit-for-bit (ultrafast
    # unless --preset says otherwise; nothing else moves).
    assert encode_mode(False) == "default"
    assert encode_mode(True) == "master"
    assert resolve_encode_preset() == "ultrafast"
    assert resolve_encode_preset(preset="veryfast") == "veryfast"
    assert resolve_encode_preset(master=True) == "medium"
    assert resolve_encode_preset(master=True, preset="medium") == \
        "medium"
    try:
        resolve_encode_preset(master=True, preset="ultrafast")
        raise AssertionError("--master + --preset ultrafast accepted")
    except ValueError:
        pass
    assert encode_args(2.0, "out.mp4") == [
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
        "-r", "30", "-c:a", "aac", "-b:a", "192k",
        "-t", "2.000", "-movflags", "+faststart", "out.mp4"]
    assert encode_args(2.0, "out.mp4", preset="veryfast") == [
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-r", "30", "-c:a", "aac", "-b:a", "192k",
        "-t", "2.000", "-movflags", "+faststart", "out.mp4"]
    # Master: profile high, preset medium, VBV 14M/28M, GOP pinned
    # 60 (keyint_min + sc_threshold 0: scene cuts cannot move
    # keyframes), bt709 tags, AAC 48kHz; crf/fps/bitrate/faststart
    # kept from the default tail.
    assert encode_args(2.0, "out.mp4", master=True) == [
        "-c:v", "libx264", "-profile:v", "high",
        "-preset", "medium", "-crf", "20",
        "-maxrate", "14M", "-bufsize", "28M",
        "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709",
        # VUI pin: frame props override -color_primaries/-color_trc,
        # so without this ffprobe sees only color_space (see below)
        "-x264-params",
        "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", "2.000", "-movflags", "+faststart", "out.mp4"]
    assert encode_args(2.0, "out.mp4", master=True,
                       preset="medium") == \
        encode_args(2.0, "out.mp4", master=True)
    # ---- report JSON mode (taste_check voice/lyrics hero gates) ----
    # report_header is shared by the dry-run and render report JSON,
    # so both carry top-level mode; every shipped preset reports its
    # own mode and all three modes are represented.
    modes_seen = set()
    for f in files:
        cfg = json.loads(f.read_text())
        assert report_header(cfg) == {"template": f.stem,
                                      "mode": cfg["mode"]}, f.stem
        modes_seen.add(cfg["mode"])
    assert modes_seen == rt.MODES == {"pure-edit", "lyrics", "voice"}, \
        modes_seen
    # End-to-end shape on synthetic media: dry-run JSON for one
    # preset per mode, plus a tiny real render whose sibling .json
    # is the report taste_check reads. Legacy keys stay (mode is
    # additive only; bpm already rides along in both shapes).
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clip, audio = td / "clip.mp4", td / "audio.wav"
        for cmd in (
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 "testsrc2=size=270x480:rate=30:duration=10",
                 "-c:v", "libx264", "-preset", "ultrafast",
                 "-pix_fmt", "yuv420p", str(clip)],
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 "sine=frequency=440:duration=10",
                 "-c:a", "pcm_s16le", str(audio)]):
            r = subprocess.run(cmd, capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[-500:]

        def run_template(name, bpm, duration, *extra):
            out = td / f"{name}.mp4"
            r = subprocess.run(
                [sys.executable, str(HERE / "render_template.py"),
                 "--template", name, "--clips", str(clip),
                 "--clips-ordered", "--audio", str(audio),
                 "--audio-start", "0", "--bpm", str(bpm),
                 "--duration", str(duration), "--width", "270",
                 "--height", "480", "--out", str(out), *extra],
                capture_output=True, text=True)
            assert r.returncode == 0, \
                (name, r.stdout[-1000:], r.stderr[-1000:])
            return out, r.stdout

        dry = {}
        for name, mode, bpm, duration in (
                ("best-moments-montage", "pure-edit", 240, 4),
                ("lyrics-pop", "lyrics", 120, 3),
                ("voice-motivational", "voice", 180, 4)):
            _, stdout = run_template(name, bpm, duration, "--dry-run")
            report = json.loads(
                stdout[stdout.index("\n{") + 1:
                       stdout.index("\nfilter_complex:")])
            dry[mode] = report
            assert report["template"] == name \
                and report["mode"] == mode, report
            assert report["encode_mode"] == "default", report
            assert report["bpm"] == bpm, report
            assert {"beats_pattern", "slot_beats", "slot_durations_s",
                    "clip_order_mode", "clip_order", "still_slots",
                    "clips", "centers_s", "lines", "total_s"} \
                <= set(report), sorted(report)
            assert "[vout]" in stdout   # filter chain still emitted
        # The reported mode actually arms taste_check's hero gates:
        # a 0.5-strength flash is banned in voice, over the 0.35 cap
        # in lyrics, and unremarkable in pure-edit.
        flash = {"flash_slots": [{"slot": 0, "strength": 0.5,
                                  "beats": 0.5}]}
        for mode in ("voice", "lyrics"):
            out = {"warnings": []}
            taste_check.report_checks({**dry[mode], **flash}, out)
            assert any(mode in w for w in out["warnings"]), (mode, out)
        out = {"warnings": []}
        taste_check.report_checks({**dry["pure-edit"], **flash}, out)
        assert not out["warnings"], out
        # Render report: same header in the sibling JSON, legacy
        # keys (incl. bpm_measured) intact.
        rendered, _ = run_template("voice-motivational", 120, 2,
                                   "--beats-per-clip", "2")
        report = json.loads(
            rendered.with_suffix(".json").read_text())
        assert report["template"] == "voice-motivational" \
            and report["mode"] == "voice", report
        assert report["encode_mode"] == "default", report
        assert report["bpm_measured"] == 120.0, report
        assert {"out", "cover", "sheet", "duration_s", "width",
                "height", "audio_start_s", "beats_per_clip",
                "beats_pattern", "slot_beats", "slot_durations_s",
                "transition_s", "transition_centers_s",
                "beat_offset_ms", "mean_volume_db", "max_volume_db",
                "clip_order_mode", "clip_order", "still_slots",
                "lines", "clips", "render_total_s"} <= set(report), \
            sorted(report)
        # Master encode, tiny real render: report carries the mode
        # in dry-run and render JSON; ffprobe verifies what the
        # arg pins promise (High profile, bt709 tags, 48kHz AAC)
        # and faststart puts moov before mdat.
        _, stdout = run_template("voice-motivational", 120, 2,
                                 "--beats-per-clip", "2", "--master",
                                 "--dry-run")
        report = json.loads(
            stdout[stdout.index("\n{") + 1:
                   stdout.index("\nfilter_complex:")])
        assert report["encode_mode"] == "master", report
        assert "encode=master" in stdout, stdout[:500]
        rendered, _ = run_template("voice-motivational", 120, 2,
                                   "--beats-per-clip", "2",
                                   "--master")
        report = json.loads(
            rendered.with_suffix(".json").read_text())
        assert report["encode_mode"] == "master", report
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,codec_name,profile,color_space,"
             "color_primaries,color_transfer,sample_rate",
             "-of", "json", str(rendered)],
            capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-500:]
        streams = json.loads(r.stdout)["streams"]
        video = next(s for s in streams
                     if s["codec_type"] == "video")
        audio_s = next(s for s in streams
                       if s["codec_type"] == "audio")
        assert video["codec_name"] == "h264" \
            and video["profile"] == "High", video
        assert video["color_space"] == "bt709" \
            and video["color_primaries"] == "bt709" \
            and video["color_transfer"] == "bt709", video
        assert audio_s["codec_name"] == "aac" \
            and audio_s["sample_rate"] == "48000", audio_s
        blob = rendered.read_bytes()
        assert 0 <= blob.index(b"moov") < blob.index(b"mdat")
    print(f"OK: {len(files)} presets valid, line parsing + beats_pattern "
          "+ ordered/duo clip order + still-photo slots "
          "+ shake/velocity/freeze/glitch/flash/dark heroes "
          "(flash+dark pixel envelopes, legacy grey pinned) "
          "+ split layouts "
          "(incl. tier4 rows + capcut-tier-list preset, pixel smoke) "
          "+ overlay grain/vignette/lightleak/particles/speedlines/glow"
          "/confetti/retro/vhs/aura (pixel smoke, face-clear/thinned, "
          "legacy glow pixels pinned, confetti/retro/vhs/aura taste "
          "caps, retro warm/corner/grain/opacity-scaling, vhs "
          "scanlines/tracking-band-moves/fringe/capped flicker, "
          "aura violet wash edges/bottom>centre, face-clear) "
          "+ shipped overlay presets (taste caps) "
          "+ report mode in dry-run/render JSON (taste gates) "
          "+ master encode (arg pins, default tail bit-identical, "
          "ffprobe High/bt709/48kHz/faststart) OK")


if __name__ == "__main__":
    main()
