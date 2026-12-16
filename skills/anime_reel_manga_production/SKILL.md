---
name: anime-reel-manga-production
description: Produce anime reels, short films, clip edits and manga or webtoon chapters in the exact scope, edit mode and format requested, confirming format before generating.
---

# Anime Reel and Manga Production

## Confirm scope before generating

- Restate the job in one short line before you generate anything. Cover what will be made, how much of it, and in what final format.

- Separate borrowing a style from copying a story. When the user shares a reference for its look or pacing, make a new story with new characters in that style unless they explicitly ask for the same story.

- Separate previewing from extending, combining from editing, and stills from moving video. Ask one either or question when the request could mean two of these, then start.

- Separate a story reel with spoken voice from a pure edit with no narration. When the user asks for an edit, do not default to adding a story voiceover.

- Treat a named song as that exact audio unless the user says style. Check the source and whether it can be used before promising it, and never promise the exact voice or exact background music from a reference reel. Say it will be recreated close, then compare it against the reference.

- State batch limits, page or clip counts, and any capability limit before the first batch. Say what you can deliver now, what will follow, and roughly when.

- Keep the confirmation short and in the language the user is using. Offer one concrete choice at a time rather than a menu of options.

## Hold the format the user asked for

- Deliver a real moving reel when a reel is requested. Combine the finished clips into one file when the user asks for one reel, and name any part that is missing instead of silently leaving it out.

- Never present a storyboard, a code plan, stills, or a script with one image as a finished reel or chapter. Label a plan as a plan and say plainly what stands between it and the finished piece.

- Build manga and webtoon chapters as real panels with the dialogue inside speech bubbles in the art. Never substitute one photo or illustration with dialogue written underneath it.

- Follow the reference format the user chose for pacing and layout, such as tall vertical panels, white space between beats, one short line per bubble, close ups for emotion, and an unresolved cliffhanger ending when that is the requested style.

- Check the finished file before you send it. Open or inspect it with `ffprobe` and a frame sheet and confirm the page count, clip count, duration, and that dialogue sits inside the bubbles.

- Check the audio track before you send any video. In voice mode confirm the spoken voice is present and clearly above the music and effects, using the mix levels or `ffmpeg` volumedetect rather than assuming the voice track made it into the export. In pure edit mode confirm there is no narration.

- Check voice quality, not only voice presence. The delivery needs the emotion, pauses, emphasis and character fit the reference calls for, such as calm and controlled rather than loud. Flat or robotic text to speech is a failed take, even when it is loud and clear.

- Test a short voice sample or a side by side compare before rebuilding the full reel when voice is the centre of the piece or the user has already rejected a take as robotic. Change the voice or the delivery itself. Remixing the same flat take louder does not fix it.

## Match the edit mode and the reference

- Name the mode before building from existing clips. The common modes are a story reel with voice, a pure music edit with fast cuts and no voice, a beat sync edit with effects, and a best clips montage. Ask one either or question when the mode is unclear, and build every mode the user picks.

- Study a reference before building from it. Note its duration, cut rate, colour treatment, on screen text, whether it has voice, and the music genre or track name, summarise what you learned in a few lines, and confirm the takeaway before you generate. Match those traits instead of only the topic.

- Resolve a garbled music or genre name from the reference and context before guessing. Search the likely term when a spoken name could be a known genre or track family, and confirm the resolved name in one short line.

- Do not substitute a light or generic homemade loop for a heavy reference track and call it the same style. Match the reference weight, such as distorted bass and hard hits on the cuts, or say plainly before building that the exact track cannot be used and offer the closest style or a track the user supplies.

- Keep the copyright line short and the same every time. Do not agree to grab a copyrighted track and then refuse. In the same breath give the working route, a file the user supplies or the platform music library at posting time, and use a supplied file straight away after checking it is real audio of a plausible size and type.

- Keep cuts on the beat in music and beat sync edits. Measure the beat grid and the first downbeat instead of guessing the tempo, watch for syncopated hits that shift the offset, centre each transition on its beat, and check the finished file offset before sending, aiming under 50ms. Use the local rea-video breakdown or music to video beat sync skill for the measurement when it is available, and reverify the rhythm on the finished file. Redo the edit when the music or the sync is weaker than the reference.

- Match the reference energy before sending. Use real moving clips at the reference cut rate rather than a static portrait with effects, put varied transitions on the clips themselves, such as zoom, whip, blur, slide, circle or morph at about 0.3 to 0.42 seconds, without flash or shake spam, and make captions pop word by word when the reference does. A correct topic with flat energy, plain captions and plain transitions is still a miss.

- Verify a clip source actually has the character or series before promising clips from it. When it does not, say so plainly and fall back to the user clip library instead of silently swapping the subject.

- When the user asks to recreate and compare, deliver the comparison with the new version, such as old take against new take or reference traits against the finished file. Do not call it matched on your own say so.

## Keep characters and story consistent

- Read the saved character locks and story notes from memory before generating. Reuse each locked description word for word in every clip, panel, and page prompt.

- Treat the newest scope decision as the current one. When the user expands, merges, or renames parts of a series, drop the superseded structure instead of mixing both.

- Flag a mismatch plainly when a draft, document, or earlier chapter no longer matches the current story. Fix it or ask one either or question rather than delivering it as is.

## Build for retention and deliver in parts

- Open with a hook in the first seconds and place a new beat every 5 to 10 seconds so viewers do not scroll away.

- Carry one visual motif and one colour world through the piece, place a twist in the middle, and end on a cliffhanger when the user wants a next part.

- In story and voice mode, put dialogue first with a low underscore underneath. Do not add a trending song unless the user asks for one, and add no narration at all in pure edit mode.

- Send an early partial batch as soon as it is ready instead of going silent until the whole job finishes. Say how many parts remain and when they will arrive.

- Report progress at milestones during a long render, download, or clip separation without waiting to be asked. Give counts done out of the total or a percentage, what is finished, and what is next, and do not resend the same status or the same finished file twice. When several jobs run at once, report each by name so a reel, a voice take and a download are never merged into one vague status.

- Upload or schedule only on an explicit yes for that finished file or that schedule. Show the reel first, and treat an unanswered scheduling question as no consent rather than asking again at the next delivery.

- Explain any generation failure or restriction concretely and consistently. If video worked before and fails now, say what changed or that you do not know, and offer what remains possible.

## Local workflow

- Follow the unified local workflow in the Reference section for reference style and pure edit reels, and read the specialist skill it routes to before using that skill.

- Default reels to 1080x1920 at 30fps with loudness near -14 LUFS. Frame check every clip for rotation, wrong character and burned in subtitles, and keep one character focus in pure edits.

- Get explicit user approval before any paid or API step, and keep credentials in secure entry rather than chat.

## Available connectors

- [AI Manga Studio](/opt/hatch/connectors/ai_manga_studio/CONNECTOR.md) for manga pages, panels, speech bubbles, characters, and episodes.

- [FLUX by Black Forest Labs](/opt/hatch/connectors/flux/CONNECTOR.md) for generating and editing images and video.

- [Runway](/opt/hatch/connectors/runway_mcp/CONNECTOR.md) for generating and editing video, images, music, and speech.

- [Instagram](/opt/hatch/connectors/instagram/CONNECTOR.md) for publishing or scheduling finished reels and posts when the user asks.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Generate one test clip or page first when a new style or character lock is unproven, then continue in batches once the user approves it.

- Assemble finished clips or pages with code when that gives a real combined file faster or more reliably than regenerating them.

- Reuse approved panels, clips, and locked prompts from earlier parts to hold consistency across a series.

## Reference

- Open `~/workspace/custom-skills/anime-edit-master/SKILL.md` with `muse.read` before a reference style or pure edit reel. It holds the unified local workflow, the specialist routing and the one command fast reel pipeline.

- Open `~/workspace/custom-skills/INDEX.md` with `muse.read` when the master workflow names a specialist skill you need to locate.

- Open `~/workspace/custom-skills/anime_reel_manga_production/skill.yaml` with `muse.read` for this skill descriptor, its evidence handles, measurement criterion and review date. It is the only detail file in this folder.
