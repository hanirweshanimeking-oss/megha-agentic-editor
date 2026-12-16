# Verified clip lists

Frame-checked 2026-12-16: one frame extracted at t=2.5s from every clip in the
character directory, assembled into labeled contact sheets (`sheets/<slug>-N.jpg`,
index = position in the sorted directory listing), and read visually.
Kept only clips whose 2.5s frame is upright, clearly the named character, and
clean (no big text, gore, black/blank frame, laptop-screen shot, or tiny/inset
subject). Rejected everything sideways/upside-down, wrong-character, or
uncertain at that frame — a clip rejected here may still contain good upright
footage at other timestamps; it is simply not verified.

Format matches `gojo.json`: `[{"file": <basename in character dir>, "start": 2.0, "note": "upright <char> frame-checked 2026-12-16"}]`.

| Character | Directory (`~/workspace/your_files/reels-separated/…`) | JSON | Kept / Total |
|---|---|---|---|
| Makima | `Chainsaw-Man/Makima/` | `makima.json` | 6 / 12 |
| Tanjiro | `Demon-Slayer/Tanjiro-Kamado/` | `tanjiro.json` | 3 / 24 |
| Naruto | `Naruto/Naruto-Uzumaki/` | `naruto.json` | 5 / 27 |
| Sasuke | `Naruto/Sasuke-Uchiha/` | `sasuke.json` | 5 / 20 |
| Luffy | `One-Piece/Monkey-D-Luffy/` | `luffy.json` | 2 / 23 |
| Yuji | `Jujutsu-Kaisen/Yuji-Itadori/` | `yuji.json` | 2 / 10 |
| Rengoku | `Demon-Slayer/Kyojuro-Rengoku/` | `rengoku.json` | 3 / 11 |
| Marin | `My-Dress-Up-Darling/Marin-Kitagawa/` | `marin.json` | 5 / 8 |
| Gojo (pre-existing, 2026-12-15) | `Jujutsu-Kaisen/Satoru-Gojo/` | `gojo.json` | 15 / 39 |

## Notes / caveats

- Yield is low for several characters because most of this library is rotated
  90°/180°, is a laptop-screen recording, or shows a different character at 2.5s
  (e.g. Tanjiro 3/24, Luffy 2/23, Yuji 2/10). This is a property of the source
  clips at the checked frame, not a sampling shortcut — every clip was checked.
- Uncertain identities were excluded, not guessed: Makima #2 (pink hair, eyes
  closed, no ring-eye/braid visible) and #3 (pink-haired schoolgirl, looks like
  Marin, not Makima); Marin #4 (brown eyes + bow uniform, not clearly Marin)
  and #5 (sexualized bikini fanart, eyes closed, identity not confirmable).
- Near-duplicate kept frames: Luffy's 2 kept clips show essentially the same
  Gear 5 shot; Rengoku's 3 kept clips are the same sword-grip pose (one is a
  zoom). They are different files, kept as verified, but an edit should not
  treat them as distinct shots.
- Index numbers above refer to the sorted directory listing and match the
  labels on the contact sheets in `sheets/`.
