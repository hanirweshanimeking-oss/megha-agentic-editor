#!/usr/bin/env python3
"""Megha Editor — AGENTIC CLI for AI agents (JSON in / JSON out).

Any AI agent (Muse, Codex, Antigravity, a script, an MCP wrapper) edits video
through this file without the web UI:

    python3 agent_cli.py capabilities
    python3 agent_cli.py beats --input song.mp3
    python3 agent_cli.py presets list --query gojo --limit 10
    python3 agent_cli.py project create --name reel1 --clips a.mp4,b.mp4 \
        --audio song.mp3 --detect-beats --hook "WAIT FOR IT" --out projects/reel1.json
    python3 agent_cli.py presets apply --project projects/reel1.json --name trend-jjk-flash-reveal
    python3 agent_cli.py project snap-beats --project projects/reel1.json
    python3 agent_cli.py project sheet --project projects/reel1.json --out exports/reel1-sheet.jpg
    python3 agent_cli.py project export --project projects/reel1.json --out exports/reel1.mp4

Contract (stable for agents):
  * stdout is ALWAYS one JSON object. Logs/progress go to stderr.
  * Success: {"ok": true, "command": "...", ...result...}
  * Failure: {"ok": false, "error": {"code": "...", "message": "...", "hint": "..."}}
    exit codes: 2 usage/validation, 3 not-found, 4 render/external-tool, 1 other.
  * Every command also accepts --json '{...}' or --stdin (JSON object) whose
    keys fill the same-named options (explicit flags win). This is the
    machine-readable input path; flags are the human-readable equivalent.
  * Project files are plain JSON (see project.schema.json / SCHEMA.md).
    Agents may edit project JSON directly, then `project validate`.
  * No network, no paid APIs, no uploads. Music/clips are local files the
    caller supplies; this tool never downloads copyrighted audio/video or
    proprietary CapCut template files/assets.

Read AGENTS.md / SKILL.md in this folder before first use.
"""
import argparse, copy, json, os, random, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import megha_editor as me          # core engine (UI + renderer) — do not fork logic
import transitions_lakhs as lakhs  # parametric transitions/filters engine

VERSION = "1.0.0"


class AgentError(Exception):
    def __init__(self, code, message, hint="", exit_code=2):
        super().__init__(message)
        self.code, self.message, self.hint, self.exit_code = code, message, hint, exit_code


def err_not_found(what, path):
    return AgentError("not_found", f"{what} not found: {path}",
                      "Check the path exists and is readable; paths may be absolute or relative to cwd.", 3)


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False))
    return 0


def need_file(path, what="file"):
    if not path:
        raise AgentError("missing_argument", f"{what} path is required")
    p = Path(path).expanduser()
    if not p.exists():
        raise err_not_found(what, path)
    return p


def load_project(path):
    p = need_file(path, "project")
    try:
        proj = json.loads(p.read_text())
    except Exception as e:
        raise AgentError("invalid_json", f"project is not valid JSON: {e}",
                         "Fix the JSON or recreate with `project create`.")
    if not isinstance(proj, dict):
        raise AgentError("invalid_project", "project JSON must be an object")
    return proj, p


def save_project(proj, path):
    p = Path(path).expanduser()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(proj, indent=1, ensure_ascii=False))
    return p


def project_summary(proj, path=None):
    clips = proj.get("clips", [])
    durs = []
    for c in clips:
        try:
            durs.append(round(me.clip_duration(c), 3))
        except Exception:
            durs.append(None)
    total = None
    if clips and all(d is not None for d in durs):
        tsum = sum(min(float(c.get("transition", {}).get("duration", 0.18)), durs[i] / 2, durs[i + 1] / 2)
                   for i, c in enumerate(clips[:-1]))
        total = round(sum(durs) - tsum, 3)
    out = {"name": proj.get("name"), "width": proj.get("width"), "height": proj.get("height"),
           "fps": proj.get("fps"), "clips": len(clips), "clip_durations_s": durs,
           "estimated_duration_s": total, "preset": proj.get("preset", ""),
           "audio": (proj.get("audio") or {}).get("path", ""),
           "bpm": (proj.get("audio") or {}).get("bpm", 0),
           "beats": len((proj.get("audio") or {}).get("beats", [])),
           "captions": len(proj.get("captions", [])),
           "hook": (proj.get("hook") or {}).get("text", "")}
    if path:
        out["project"] = str(path)
    return out


def validate_project(proj, check_files=True):
    """Return (errors, warnings). Errors block export; warnings do not."""
    errors, warnings = [], []
    for k in ("width", "height", "fps"):
        v = proj.get(k)
        if not isinstance(v, (int, float)) or v <= 0:
            errors.append(f"{k} must be a positive number, got {v!r}")
    for k in ("width", "height"):
        if isinstance(proj.get(k), (int, float)) and int(proj[k]) % 2:
            warnings.append(f"{k}={proj[k]} is odd; H.264 needs even dimensions, renderer may fail")
    clips = proj.get("clips")
    if not isinstance(clips, list) or not clips:
        errors.append("clips must be a non-empty list")
        clips = clips if isinstance(clips, list) else []
    for i, c in enumerate(clips):
        if not isinstance(c, dict):
            errors.append(f"clips[{i}] must be an object"); continue
        if not c.get("path"):
            errors.append(f"clips[{i}].path is required")
        elif check_files and not Path(c["path"]).expanduser().exists():
            errors.append(f"clips[{i}].path not found: {c['path']}")
        try:
            if float(c.get("out", 0)) <= float(c.get("in", 0)):
                errors.append(f"clips[{i}]: out ({c.get('out')}) must be > in ({c.get('in')})")
        except (TypeError, ValueError):
            errors.append(f"clips[{i}].in/out must be numbers (seconds in source clip)")
        if float(c.get("speed", 1) or 0) <= 0:
            errors.append(f"clips[{i}].speed must be > 0")
        tr = (c.get("transition") or {}).get("type")
        if tr and tr not in me.TRANSITIONS:
            warnings.append(f"clips[{i}].transition.type {tr!r} not in renderer list; "
                            f"use one of {me.TRANSITIONS} or generate via `transitions preview`")
        if c.get("effect") and c["effect"] not in me.EFFECTS:
            warnings.append(f"clips[{i}].effect {c['effect']!r} unknown; known: {me.EFFECTS}")
        if c.get("filter") and c["filter"] not in me.NAMED_FILTERS:
            warnings.append(f"clips[{i}].filter {c['filter']!r} unknown; known: {list(me.NAMED_FILTERS)}")
        v = c.get("velocity")
        if isinstance(v, str) and v not in me.VELOCITY_PRESETS:
            warnings.append(f"clips[{i}].velocity {v!r} unknown; known: {list(me.VELOCITY_PRESETS)}")
    audio = proj.get("audio") or {}
    if audio.get("path") and check_files and not Path(audio["path"]).expanduser().exists():
        errors.append(f"audio.path not found: {audio['path']}")
    if not audio.get("path"):
        warnings.append("no audio.path: export will be silent (add user-supplied/authorized music, "
                        "or add from Instagram library at upload time)")
    for i, cap in enumerate(proj.get("captions", []) or []):
        if not cap.get("text"):
            errors.append(f"captions[{i}].text is required")
        if float(cap.get("end", 0)) <= float(cap.get("start", 0)):
            errors.append(f"captions[{i}]: end must be > start")
        if cap.get("style") and cap["style"] not in me.CAPTION_STYLES:
            warnings.append(f"captions[{i}].style {cap['style']!r} unknown; known: {me.CAPTION_STYLES}")
    return errors, warnings


# ---------------- commands ----------------

def cmd_capabilities(a):
    tpl = me.list_templates()
    return {"ok": True, "command": "capabilities", "tool": "megha-editor-agent-cli",
            "version": VERSION,
            "description": "Agentic video editor for AI agents: JSON project + JSON CLI, "
                           "beat-sync reels, one-click templates, parametric transitions/filters, "
                           "captions, bg removal, contact-sheet visual check, ffmpeg export. "
                           "Optional web UI for humans (megha_editor.py serve).",
            "contract": {"stdout": "one JSON object", "logs": "stderr",
                         "error_shape": {"ok": False, "error": {"code": "str", "message": "str", "hint": "str"}},
                         "exit_codes": {"0": "ok", "2": "usage/validation", "3": "not found",
                                        "4": "render/external tool", "1": "other"},
                         "json_input": "every command accepts --json '{...}' or --stdin; flags win"},
            "commands": [
                "capabilities", "features", "probe --input F", "beats --input F [--max-s N]",
                "presets list [--query Q] [--mode M] [--limit N]", "presets show --name NAME",
                "presets apply --project P --name NAME [--out P2] [--template]",
                "project create --name N --clips a.mp4,b.mp4 [--audio F] [--detect-beats] [--hook T] --out P",
                "project show|validate|summary --project P",
                "project edit --project P --ops '[{...}]' [--out P2]   (see AGENTS.md for ops)",
                "project snap-beats --project P [--start-beat N] [--out P2]",
                "project captions-add --project P --text T --start S --end E [--style S] [--anim A]",
                "project captions-lyrics --project P --text T --start S --end E [--per word|line]",
                "project captions-srt --project P --input subs.srt",
                "project sheet --project P --out sheet.jpg",
                "project export --project P --out out.mp4 [--export-mode preview|fast|master] [--width W --height H] [--sheet sheet.jpg]",
                "transitions catalog|random [--seed N]|preview --clip-a A --clip-b B --out F [--seed N] [--beat S]",
                "filters catalog|random [--seed N]|preview --clip A --out F [--seed N] [--seconds S]",
                "bg-remove status", "bg-remove run --input F [--out F] [--bg green|transparent|blur|color:#RRGGBB|image:PATH] [--quality preview|fast|balanced|quality] (default fast, mask cache)",
                "schema"],
            "counts": {"templates_presets": len(tpl),
                       "renderer_transitions": len(me.TRANSITIONS),
                       "effects": me.EFFECTS, "caption_styles": me.CAPTION_STYLES,
                       "named_filters": list(me.NAMED_FILTERS),
                       "velocity_presets": list(me.VELOCITY_PRESETS),
                       "text_anims": me.TEXT_ANIMS, "masks": me.MASK_TYPES,
                       "canvas_ratios": me.CANVAS_RATIOS,
                       "parametric_transitions": lakhs.transition_count()[2],
                       "parametric_filters": lakhs.filter_count()},
            "bg_removal": me.bg_removal_status(),
            "docs": {"agents": str(ROOT / "AGENTS.md"), "skill": str(ROOT / "SKILL.md"),
                     "schema": str(ROOT / "project.schema.json"),
                     "schema_md": str(ROOT / "SCHEMA.md"), "examples": str(ROOT / "examples")},
            "rules": ["Local files only; never download copyrighted music/video or proprietary "
                      "template files/assets — caller supplies media or uses platform music library.",
                      "Always `project validate` + `project sheet` (visual check) before export.",
                      "Transition centres land on beats only after beats are detected + snap-beats."]}


def cmd_features(a):
    return {"ok": True, "command": "features", **me.features_status()}


def cmd_probe(a):
    p = need_file(a.input, "input")
    return {"ok": True, "command": "probe", "path": str(p), **me.probe(str(p))}


def cmd_beats(a):
    p = need_file(a.input, "audio")
    t0 = time.time()
    r = me.detect_beats(str(p), max_s=a.max_s or 120)
    return {"ok": True, "command": "beats", "path": str(p), **r,
            "note": "Energy/autocorr estimate; may half/double-time phonk. Verify BPM before snap.",
            "elapsed_s": round(time.time() - t0, 2)}


def cmd_pro(a):
    """Pro tools downloaded 2026-12-16: faster-whisper captions, librosa beats,
    OpenCV reframe tracking, silence ranges. See edit_tools.py."""
    import edit_tools
    if a.action == "status":
        return {"ok": True, "command": "pro status", **edit_tools.status()}
    p = need_file(a.input, "input")
    if a.action == "captions":
        r = edit_tools.auto_captions(str(p), getattr(a, "model", None) or "tiny")
    elif a.action == "beats":
        r = edit_tools.beats_pro(str(p), a.max_s or 60)
    elif a.action == "reframe":
        r = edit_tools.reframe_track(str(p))
    elif a.action == "silence":
        r = edit_tools.silence_ranges(str(p))
    else:
        raise AgentError("usage", f"unknown pro action {a.action}")
    return {"command": f"pro {a.action}", "path": str(p), **r}


def cmd_presets_list(a):
    tpl = me.list_templates()
    q = (a.query or "").lower()
    if q:
        tpl = [t for t in tpl if q in t["name"].lower() or q in t.get("description", "").lower()
               or q in t.get("mode", "").lower()]
    if a.mode:
        tpl = [t for t in tpl if t.get("mode") == a.mode or t.get("category") == a.mode]
    total = len(tpl)
    tpl = tpl[: a.limit or 50]
    for t in tpl:
        t.pop("thumb", None)
    return {"ok": True, "command": "presets list", "total_matching": total,
            "returned": len(tpl), "presets": tpl}


def cmd_presets_show(a):
    if not a.name:
        raise AgentError("missing_argument", "--name is required",
                         "List names with `presets list --query <word>`.")
    try:
        path = me._preset_path(a.name)
    except FileNotFoundError:
        raise AgentError("not_found", f"preset/template not found: {a.name}",
                         "Run `presets list --query <word>`; names are exact, no .json suffix.", 3)
    return {"ok": True, "command": "presets show", "name": a.name, "path": str(path),
            "preset": json.loads(path.read_text())}


def cmd_presets_apply(a):
    proj, ppath = load_project(a.project)
    if not a.name:
        raise AgentError("missing_argument", "--name is required")
    try:
        # --template = full one-click (preset + beats/clip + ending caption);
        # default = preset styling only (transitions/grade/filter/bass).
        proj = me.apply_template(proj, a.name) if a.template else me.apply_preset(proj, a.name)
    except FileNotFoundError:
        raise AgentError("not_found", f"preset/template not found: {a.name}",
                         "Run `presets list --query <word>`.", 3)
    out = save_project(proj, a.out or ppath)
    errors, warnings = validate_project(proj)
    return {"ok": True, "command": "presets apply", "applied": a.name,
            "mode": "template-one-click" if a.template else "preset",
            "project": str(out), "summary": project_summary(proj, out),
            "validation": {"errors": errors, "warnings": warnings}}


def _split_clips(raw):
    if not raw:
        return []
    if isinstance(raw, list):
        return [str(x) for x in raw]
    return [s.strip() for s in str(raw).replace("\n", ",").split(",") if s.strip()]


def cmd_project_create(a):
    clip_paths = _split_clips(a.clips)
    if not clip_paths:
        raise AgentError("missing_argument", "--clips is required (comma-separated paths or JSON list)",
                         'Example: --clips "a.mp4,b.mp4" or --json \'{"clips":["a.mp4"]}\'')
    ratio = me.CANVAS_RATIOS.get(a.ratio or "9:16")
    if a.ratio and not ratio:
        raise AgentError("invalid_argument", f"unknown --ratio {a.ratio!r}",
                         f"Known: {list(me.CANVAS_RATIOS)}")
    W, H = ratio
    proj = me.default_project(a.name or "untitled")
    proj.update({"width": a.width or W, "height": a.height or H, "fps": a.fps or 30})
    clip_s = a.clip_seconds or 1.0
    for cp in clip_paths:
        p = need_file(cp, "clip")
        info = me.probe(str(p))
        start = min(a.clip_start or 0.0, max(0.0, info["duration"] - 0.2))
        end = min(info["duration"], start + clip_s) if info["duration"] else start + clip_s
        proj["clips"].append({"path": str(p), "in": round(start, 3), "out": round(max(end, start + 0.2), 3),
                              "speed": 1.0, "effect": "none",
                              "transition": {"type": "slideleft", "duration": 0.18}})
    if a.audio:
        ap = need_file(a.audio, "audio")
        proj["audio"].update({"path": str(ap), "offset": a.audio_offset or 0,
                              "volume": a.volume if a.volume is not None else 1.0})
        if a.detect_beats:
            beats = me.detect_beats(str(ap))
            proj["audio"].update({"bpm": beats["bpm"], "beats": beats["beats"]})
            log(f"beats: {beats['bpm']} BPM, {len(beats['beats'])} beats")
    if a.hook:
        proj["hook"] = {"text": a.hook, "duration": a.hook_seconds or 1.0, "anim": "pop"}
    if a.preset:
        try:
            proj = me.apply_template(proj, a.preset) if a.template else me.apply_preset(proj, a.preset)
        except FileNotFoundError:
            raise AgentError("not_found", f"preset/template not found: {a.preset}", "", 3)
    if a.snap_beats and proj["audio"].get("beats"):
        proj = me.snap_to_beats(proj, a.start_beat or 0)
    out = save_project(proj, a.out or (ROOT / "projects" / f"{proj['name']}.json"))
    errors, warnings = validate_project(proj)
    return {"ok": True, "command": "project create", "project": str(out),
            "summary": project_summary(proj, out),
            "validation": {"errors": errors, "warnings": warnings},
            "next": ["project sheet (visual check)", "project export"]}


def cmd_project_show(a):
    proj, ppath = load_project(a.project)
    return {"ok": True, "command": "project show", "project": str(ppath),
            "summary": project_summary(proj, ppath), "data": proj}


def cmd_project_validate(a):
    proj, ppath = load_project(a.project)
    errors, warnings = validate_project(proj, check_files=not a.no_file_check)
    return {"ok": not errors, "command": "project validate", "project": str(ppath),
            "valid": not errors, "errors": errors, "warnings": warnings,
            "summary": project_summary(proj, ppath)}


def _set_path(obj, dotted, value):
    parts = dotted.split(".")
    cur = obj
    for part in parts[:-1]:
        if part.isdigit():
            cur = cur[int(part)]
        else:
            cur = cur.setdefault(part, {})
    last = parts[-1]
    if last.isdigit():
        cur[int(last)] = value
    else:
        cur[last] = value


def apply_ops(proj, ops):
    """Declarative edit ops for agents. Each op: {"op": "...", ...}. Returns log list."""
    done = []
    for i, op in enumerate(ops):
        if not isinstance(op, dict) or "op" not in op:
            raise AgentError("invalid_op", f"ops[{i}] must be an object with an 'op' key",
                             "See AGENTS.md 'project edit ops'.")
        kind = op["op"]
        if kind == "set":
            _set_path(proj, op["path"], op.get("value"))
        elif kind == "add_clip":
            clip = {"path": str(need_file(op.get("path"), "clip")), "in": op.get("in", 0),
                    "out": op.get("out", (op.get("in", 0) + op.get("duration", 1.0))),
                    "speed": op.get("speed", 1.0), "effect": op.get("effect", "none"),
                    "transition": op.get("transition", {"type": "slideleft", "duration": 0.18})}
            for k in ("filter", "velocity", "keyframes", "mask", "chroma", "reverse", "freeze",
                      "crop", "rotate_deg", "opacity", "lut"):
                if k in op:
                    clip[k] = op[k]
            idx = op.get("index")
            proj.setdefault("clips", []).insert(idx, clip) if idx is not None else proj["clips"].append(clip)
        elif kind == "remove_clip":
            proj["clips"].pop(int(op["index"]))
        elif kind == "move_clip":
            clip = proj["clips"].pop(int(op["from"]))
            proj["clips"].insert(int(op["to"]), clip)
        elif kind == "set_clip":
            proj["clips"][int(op["index"])].update(op.get("fields", {}))
        elif kind == "set_all_clips":
            for c in proj["clips"]:
                c.update(op.get("fields", {}))
        elif kind == "add_caption":
            proj.setdefault("captions", []).append(
                {"text": op["text"], "start": op["start"], "end": op["end"],
                 "style": op.get("style", "pop-bold"), "anim": op.get("anim", "pop")})
        elif kind == "clear_captions":
            proj["captions"] = []
        elif kind == "set_hook":
            proj["hook"] = {"text": op.get("text", ""), "duration": op.get("duration", 1.0),
                            "anim": op.get("anim", "pop")}
        elif kind == "set_audio":
            proj.setdefault("audio", {}).update(
                {k: v for k, v in op.items() if k != "op"})
            if op.get("path"):
                proj["audio"]["path"] = str(need_file(op["path"], "audio"))
            if op.get("detect_beats") and proj["audio"].get("path"):
                b = me.detect_beats(proj["audio"]["path"])
                proj["audio"].update({"bpm": b["bpm"], "beats": b["beats"]})
        elif kind == "set_grade":
            proj.setdefault("grade", {}).update(op.get("fields", {}))
        elif kind == "apply_preset":
            proj = me.apply_preset(proj, op["name"])
        elif kind == "apply_template":
            proj = me.apply_template(proj, op["name"])
        elif kind == "snap_beats":
            proj = me.snap_to_beats(proj, int(op.get("start_beat", 0)))
        elif kind == "detect_beats":
            if not (proj.get("audio") or {}).get("path"):
                raise AgentError("invalid_op", "detect_beats needs audio.path set first")
            b = me.detect_beats(proj["audio"]["path"])
            proj["audio"].update({"bpm": b["bpm"], "beats": b["beats"]})
        else:
            raise AgentError("invalid_op", f"unknown op {kind!r}",
                             "Known: set, add_clip, remove_clip, move_clip, set_clip, set_all_clips, "
                             "add_caption, clear_captions, set_hook, set_audio, set_grade, "
                             "apply_preset, apply_template, snap_beats, detect_beats")
        done.append(kind)
    return proj, done


def cmd_project_edit(a):
    proj, ppath = load_project(a.project)
    ops = a.ops
    if isinstance(ops, str):
        try:
            ops = json.loads(ops)
        except Exception as e:
            raise AgentError("invalid_json", f"--ops is not valid JSON: {e}",
                             'Example: --ops \'[{"op":"set_hook","text":"GOJO"}]\'')
    if not isinstance(ops, list) or not ops:
        raise AgentError("missing_argument", "--ops must be a non-empty JSON list of ops")
    proj, done = apply_ops(proj, ops)
    out = save_project(proj, a.out or ppath)
    errors, warnings = validate_project(proj)
    return {"ok": True, "command": "project edit", "ops_applied": done,
            "project": str(out), "summary": project_summary(proj, out),
            "validation": {"errors": errors, "warnings": warnings}}


def cmd_project_snap(a):
    proj, ppath = load_project(a.project)
    if not (proj.get("audio") or {}).get("beats"):
        raise AgentError("no_beats", "project has no audio.beats to snap to",
                         "Run `beats --input song` then project edit detect_beats, or create with --detect-beats.")
    proj = me.snap_to_beats(proj, a.start_beat or 0)
    out = save_project(proj, a.out or ppath)
    return {"ok": True, "command": "project snap-beats", "project": str(out),
            "summary": project_summary(proj, out),
            "note": "Clip out-points set so transition centres land on beats."}


def cmd_captions_add(a):
    proj, ppath = load_project(a.project)
    if not a.text or a.start is None or a.end is None:
        raise AgentError("missing_argument", "--text, --start and --end are required")
    proj.setdefault("captions", []).append(
        {"text": a.text, "start": a.start, "end": a.end,
         "style": a.style or "pop-bold", "anim": a.anim or "pop"})
    out = save_project(proj, a.out or ppath)
    return {"ok": True, "command": "project captions-add", "project": str(out),
            "captions": len(proj["captions"]), "summary": project_summary(proj, out)}


def cmd_captions_lyrics(a):
    """Split lyric text into timed captions. NOTE: even split of [start,end];
    for real sung sync, caller supplies ASR word onsets via captions-add/edit ops."""
    proj, ppath = load_project(a.project)
    if not a.text or a.start is None or a.end is None or a.end <= a.start:
        raise AgentError("missing_argument", "--text, --start, --end (end>start) are required")
    per = a.per or "line"
    if per == "word":
        units = a.text.split()
    else:
        units = [s.strip() for s in re.split(r"[|\n]+", a.text) if s.strip()] or [a.text]
    span = (a.end - a.start) / len(units)
    caps = [{"text": u, "start": round(a.start + i * span, 3),
             "end": round(a.start + (i + 1) * span, 3),
             "style": a.style or "lyrics-glow",
             "anim": a.anim or ("karaoke" if per == "word" else "pop")}
            for i, u in enumerate(units)]
    if a.replace:
        proj["captions"] = caps
    else:
        proj.setdefault("captions", []).extend(caps)
    out = save_project(proj, a.out or ppath)
    return {"ok": True, "command": "project captions-lyrics", "project": str(out),
            "added": len(caps), "captions": caps,
            "note": "Even timing split only. For word-accurate sung lyrics use ASR onsets "
                    "with captions-add / edit ops (real lyrics, synced to audio)."}


def cmd_captions_srt(a):
    proj, ppath = load_project(a.project)
    p = need_file(a.input, "subtitles")
    caps = me.parse_subtitles(p.read_text(errors="ignore"))
    if not caps:
        raise AgentError("invalid_argument", f"no captions parsed from {p}",
                         "Expected SRT/VTT with 'HH:MM:SS,mmm --> HH:MM:SS,mmm' lines.")
    if a.replace:
        proj["captions"] = caps
    else:
        proj.setdefault("captions", []).extend(caps)
    out = save_project(proj, a.out or ppath)
    return {"ok": True, "command": "project captions-srt", "project": str(out),
            "added": len(caps), "summary": project_summary(proj, out)}


def cmd_project_sheet(a):
    proj, ppath = load_project(a.project)
    out = Path(a.out or (ROOT / "exports" / f"{proj.get('name','project')}-sheet.jpg")).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    me.contact_sheet(proj, str(out), cols=a.cols or 6)
    if not out.exists():
        raise AgentError("render_failed", "contact sheet was not created",
                         "Check clip paths exist (project validate).", 4)
    return {"ok": True, "command": "project sheet", "project": str(ppath),
            "sheet": str(out), "bytes": out.stat().st_size,
            "elapsed_s": round(time.time() - t0, 2),
            "note": "Visual check: one frame per clip. Agent/human should view this before export."}


def cmd_project_export(a):
    proj, ppath = load_project(a.project)
    errors, warnings = validate_project(proj)
    if errors:
        raise AgentError("invalid_project", "project failed validation: " + "; ".join(errors),
                         "Fix errors (project validate shows them), then export again.")
    if a.width or a.height:
        proj = copy.deepcopy(proj)
        if a.width: proj["width"] = a.width
        if a.height: proj["height"] = a.height
    out = Path(a.out or (ROOT / "exports" / f"{proj.get('name','export')}.mp4")).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        res = me.export_project(proj, str(out), log=log,
                                mode=getattr(a, "export_mode", None) or "fast",
                                progress=lambda pct: log(f"progress {pct}%"))
    except Exception as e:
        raise AgentError("render_failed", f"export failed: {e}",
                         "Run project validate + sheet; check clip/audio paths and ffmpeg.", 4)
    result = {"ok": True, "command": "project export", "project": str(ppath),
              "out": str(out), "bytes": out.stat().st_size if out.exists() else 0,
              "elapsed_s": round(time.time() - t0, 2), "warnings": warnings, **res}
    if a.sheet:
        sheet = Path(a.sheet).expanduser(); sheet.parent.mkdir(parents=True, exist_ok=True)
        me.contact_sheet(proj, str(sheet))
        result["sheet"] = str(sheet)
    return result


def cmd_transitions(a):
    if a.action == "catalog":
        return {"ok": True, "command": "transitions catalog", **lakhs.catalog()["transitions"],
                "renderer_transitions": me.TRANSITIONS,
                "note": "Project JSON transition.type uses renderer_transitions; parametric "
                        "combinations render standalone via `transitions preview`."}
    if a.action == "random":
        return {"ok": True, "command": "transitions random", "seed": a.seed or 1,
                "params": lakhs.random_transition(random.Random(a.seed or 1))}
    if a.action == "preview":
        ca, cb = need_file(a.clip_a, "clip-a"), need_file(a.clip_b, "clip-b")
        out = Path(a.out or (ROOT / "exports" / "transition-preview.mp4")).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        params = json.loads(a.params) if isinstance(a.params, str) else (
            a.params or lakhs.random_transition(random.Random(a.seed or 1)))
        t0 = time.time()
        try:
            lakhs.render_transition(params, str(ca), str(cb), str(out),
                                    beat=a.beat if a.beat is not None else 1.0,
                                    total=a.seconds or 2.0)
        except Exception as e:
            raise AgentError("render_failed", f"transition preview failed: {e}", "", 4)
        return {"ok": True, "command": "transitions preview", "out": str(out),
                "bytes": out.stat().st_size, "params": params,
                "beat_s": a.beat if a.beat is not None else 1.0,
                "elapsed_s": round(time.time() - t0, 2)}
    raise AgentError("invalid_argument", f"unknown transitions action {a.action!r}",
                     "Use catalog | random | preview.")


def cmd_filters(a):
    if a.action == "catalog":
        return {"ok": True, "command": "filters catalog", **lakhs.catalog()["filters"],
                "named_filters": list(me.NAMED_FILTERS), "luts": me.list_luts(),
                "note": "Project JSON clip.filter/project.filter uses named_filters; parametric "
                        "combinations render standalone via `filters preview`."}
    if a.action == "random":
        p = lakhs.random_filter(random.Random(a.seed or 1))
        return {"ok": True, "command": "filters random", "seed": a.seed or 1,
                "params": p, "ffmpeg_chain": lakhs.filter_chain(p)}
    if a.action == "preview":
        clip = need_file(a.clip, "clip")
        out = Path(a.out or (ROOT / "exports" / "filter-preview.mp4")).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        params = json.loads(a.params) if isinstance(a.params, str) else (
            a.params or lakhs.random_filter(random.Random(a.seed or 1)))
        t0 = time.time()
        try:
            lakhs.run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-filter_complex",
                       lakhs.filter_graph(params), "-map", "[vout]", "-t", str(a.seconds or 2),
                       "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", str(out)])
        except Exception as e:
            raise AgentError("render_failed", f"filter preview failed: {e}", "", 4)
        return {"ok": True, "command": "filters preview", "out": str(out),
                "bytes": out.stat().st_size, "params": params,
                "elapsed_s": round(time.time() - t0, 2)}
    raise AgentError("invalid_argument", f"unknown filters action {a.action!r}",
                     "Use catalog | random | preview.")


def cmd_bg_remove(a):
    if a.action == "status":
        return {"ok": True, "command": "bg-remove status", **me.bg_removal_status()}
    if a.action == "run":
        p = need_file(a.input, "input")
        status = me.bg_removal_status()
        if not status.get("available"):
            raise AgentError("unavailable", "AI background removal is not available here",
                             status.get("note", "Install rembg venv; chroma key in project JSON still works."), 4)
        t0 = time.time()
        try:
            res = me.bg_remove_clip(str(p), bg=a.bg or "green", model=a.model or "isnet-anime",
                                    width=a.width or 540, start=a.start or 0.0,
                                    dur=a.dur, out=a.out, quality=getattr(a,'quality',None) or 'fast')
        except Exception as e:
            raise AgentError("render_failed", f"bg-remove failed: {e}",
                             "Try --quality preview/fast and a short clip window.", 4)
        return {"ok": True, "command": "bg-remove run", "input": str(p),
                "elapsed_s": round(time.time() - t0, 2), **res}
    raise AgentError("invalid_argument", f"unknown bg-remove action {a.action!r}",
                     "Use status | run.")


def cmd_schema(a):
    p = ROOT / "project.schema.json"
    if not p.exists():
        raise err_not_found("schema", p)
    return {"ok": True, "command": "schema", "path": str(p),
            "schema": json.loads(p.read_text())}


# ---------------- CLI wiring ----------------

def add_common(sp):
    sp.add_argument("--json", dest="json_in", help="JSON object with option values (machine input)")
    sp.add_argument("--stdin", action="store_true", help="read JSON object of option values from stdin")


def build_parser():
    ap = argparse.ArgumentParser(
        prog="agent_cli.py",
        description="Megha Editor AGENTIC CLI — JSON in/out video editing for AI agents. "
                    "stdout is always one JSON object; see AGENTS.md.")
    ap.add_argument("--version", action="version", version=f"megha-editor-agent-cli {VERSION}")
    sub = ap.add_subparsers(dest="cmd")

    def cmd(name, help_text, fn):
        sp = sub.add_parser(name, help=help_text, description=help_text)
        add_common(sp)
        sp.set_defaults(fn=fn)
        return sp

    cmd("capabilities", "What this tool can do (start here)", cmd_capabilities)
    cmd("features", "Full feature status incl. honest partials", cmd_features)
    cmd("schema", "Print project JSON schema", cmd_schema)

    sp = cmd("probe", "Probe a media file (duration/size/fps)", cmd_probe)
    sp.add_argument("--input", required=False)
    sp = cmd("beats", "Detect BPM + beat times in audio/video", cmd_beats)
    sp.add_argument("--input"); sp.add_argument("--max-s", type=float, dest="max_s")

    sp = sub.add_parser("pro", help="Pro tools: status|captions|beats|reframe|silence")
    psub2 = sp.add_subparsers(dest="action")
    for name in ["status", "captions", "beats", "reframe", "silence"]:
        s2 = psub2.add_parser(name, help=f"pro {name}"); add_common(s2); s2.set_defaults(fn=cmd_pro)
        s2.add_argument("--input"); s2.add_argument("--model", default="tiny")
        s2.add_argument("--max-s", type=float, dest="max_s")

    sp = sub.add_parser("presets", help="Templates/presets: list | show | apply")
    psub = sp.add_subparsers(dest="action")
    for name, help_text, fn in [("list", "List/search presets", cmd_presets_list),
                                ("show", "Show one preset JSON", cmd_presets_show),
                                ("apply", "Apply preset/template to project", cmd_presets_apply)]:
        s2 = psub.add_parser(name, help=help_text); add_common(s2); s2.set_defaults(fn=fn)
        s2.add_argument("--query"); s2.add_argument("--mode"); s2.add_argument("--limit", type=int)
        s2.add_argument("--name"); s2.add_argument("--project"); s2.add_argument("--out")
        s2.add_argument("--template", action="store_true",
                        help="full one-click template (beats/clip + ending caption)")

    sp = sub.add_parser("project", help="Project: create|show|validate|edit|snap-beats|captions-*|sheet|export")
    psub = sp.add_subparsers(dest="action")
    specs = [("create", "Create project from clips (+audio/hook/preset)", cmd_project_create),
             ("show", "Show project JSON + summary", cmd_project_show),
             ("validate", "Validate project (errors block export)", cmd_project_validate),
             ("edit", "Apply declarative edit ops (JSON list)", cmd_project_edit),
             ("snap-beats", "Snap transition centres onto beats", cmd_project_snap),
             ("captions-add", "Add one caption", cmd_captions_add),
             ("captions-lyrics", "Timed lyric captions from text", cmd_captions_lyrics),
             ("captions-srt", "Import SRT/VTT captions", cmd_captions_srt),
             ("sheet", "Contact sheet visual check (jpg)", cmd_project_sheet),
             ("export", "Export MP4 via ffmpeg", cmd_project_export)]
    for name, help_text, fn in specs:
        s2 = psub.add_parser(name, help=help_text); add_common(s2); s2.set_defaults(fn=fn)
        s2.add_argument("--project"); s2.add_argument("--out"); s2.add_argument("--name")
        s2.add_argument("--clips", help="comma-separated clip paths (or JSON list via --json)")
        s2.add_argument("--audio"); s2.add_argument("--audio-offset", type=float, dest="audio_offset")
        s2.add_argument("--volume", type=float)
        s2.add_argument("--detect-beats", action="store_true", dest="detect_beats")
        s2.add_argument("--snap-beats", action="store_true", dest="snap_beats")
        s2.add_argument("--start-beat", type=int, dest="start_beat")
        s2.add_argument("--hook"); s2.add_argument("--hook-seconds", type=float, dest="hook_seconds")
        s2.add_argument("--preset"); s2.add_argument("--template", action="store_true")
        s2.add_argument("--ratio", help="9:16 | 1:1 | 4:5 | 16:9 | 3:4")
        s2.add_argument("--width", type=int); s2.add_argument("--height", type=int)
        s2.add_argument("--fps", type=int)
        s2.add_argument("--clip-seconds", type=float, dest="clip_seconds")
        s2.add_argument("--clip-start", type=float, dest="clip_start")
        s2.add_argument("--ops", help='JSON list, e.g. [{"op":"set_hook","text":"GOJO"}]')
        s2.add_argument("--text"); s2.add_argument("--start", type=float); s2.add_argument("--end", type=float)
        s2.add_argument("--style"); s2.add_argument("--anim"); s2.add_argument("--per",
                        choices=["word", "line"])
        s2.add_argument("--input"); s2.add_argument("--replace", action="store_true")
        s2.add_argument("--cols", type=int); s2.add_argument("--sheet")
        s2.add_argument("--no-file-check", action="store_true", dest="no_file_check")
        s2.add_argument("--export-mode", dest="export_mode", choices=["preview","fast","master"],
                        help="preview=540 ultrafast no loudnorm | fast=540 ultrafast+loudnorm (default) | master=ultrafast crf19 (use --width 1080 --height 1920)")

    for group, fn, help_text in [("transitions", cmd_transitions, "Parametric transitions: catalog|random|preview"),
                                 ("filters", cmd_filters, "Parametric filters: catalog|random|preview"),
                                 ("bg-remove", cmd_bg_remove, "AI background removal: status|run")]:
        sp = sub.add_parser(group, help=help_text)
        gsub = sp.add_subparsers(dest="action")
        actions = ["catalog", "random", "preview"] if group != "bg-remove" else ["status", "run"]
        for name in actions:
            s2 = gsub.add_parser(name, help=f"{group} {name}"); add_common(s2); s2.set_defaults(fn=fn)
            s2.add_argument("--seed", type=int); s2.add_argument("--params", help="JSON params object")
            s2.add_argument("--clip-a", dest="clip_a"); s2.add_argument("--clip-b", dest="clip_b")
            s2.add_argument("--clip"); s2.add_argument("--out"); s2.add_argument("--input")
            s2.add_argument("--beat", type=float); s2.add_argument("--seconds", type=float)
            s2.add_argument("--bg", help="green|transparent|blur|color:#RRGGBB|image:PATH")
            s2.add_argument("--model"); s2.add_argument("--width", type=int)
            s2.add_argument("--start", type=float); s2.add_argument("--dur", type=float)
            s2.add_argument("--quality", choices=["preview","fast","balanced","quality"], default="fast")
    return ap


def merge_json_input(args):
    """--json / --stdin fill unset options (flags win). Keys use underscores."""
    data = {}
    if getattr(args, "stdin", False):
        raw = sys.stdin.read().strip()
        if raw:
            data = json.loads(raw)
    if getattr(args, "json_in", None):
        data.update(json.loads(args.json_in))
    if data and not isinstance(data, dict):
        raise AgentError("invalid_json", "--json/--stdin must be a JSON object")
    for k, v in (data or {}).items():
        key = k.replace("-", "_")
        if not hasattr(args, key):
            raise AgentError("invalid_argument", f"unknown option in JSON input: {k!r}",
                             "Run the subcommand with --help for valid options.")
        if getattr(args, key) in (None, False):
            setattr(args, key, v)
    return args


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if not getattr(args, "fn", None):
        ap.print_help(sys.stderr)
        print(json.dumps({"ok": False, "error": {"code": "usage",
              "message": "no command given", "hint": "Run `agent_cli.py capabilities` or --help."}}))
        return 2
    try:
        args = merge_json_input(args)
        result = args.fn(args)
        return emit(result)
    except AgentError as e:
        print(json.dumps({"ok": False, "error": {"code": e.code, "message": e.message,
                                                 "hint": e.hint}}, ensure_ascii=False))
        return e.exit_code
    except FileNotFoundError as e:
        print(json.dumps({"ok": False, "error": {"code": "not_found", "message": str(e),
                                                 "hint": "Check paths with probe / presets list."}}))
        return 3
    except Exception as e:  # never leak a traceback to stdout; agents parse JSON
        log(f"error: {type(e).__name__}: {e}")
        print(json.dumps({"ok": False, "error": {"code": "internal",
                                                 "message": f"{type(e).__name__}: {e}",
                                                 "hint": "Check inputs; run project validate."}},
                         ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
