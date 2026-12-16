# Megha Editor
Megha's own CapCut/Edits-style editor. Zero deps: Python stdlib + ffmpeg + numpy.
Start: `python3 megha_editor.py serve --port 8765` then http://127.0.0.1:8765
CLI: `beats song.mp3` · `export projects/x.json out.mp4` · `sheet projects/x.json sheet.jpg` · `presets`
Projects are JSON in projects/ - Muse edits JSON, checks timeline/contact sheet, exports.
