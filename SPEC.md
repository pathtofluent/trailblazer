---
project: Trailblazer
status: testing
owner: PathToFluent
type: Local browser app (Python)
created: 2026-11-28
updated: 2026-12-27
---

# Trailblazer: whole-folder import

This spec covers importing a whole season in one pass. The single-episode flow is described in `README.md` and `CHANGELOG.md` and is unchanged by it.

## 1. Goal
Making cards one episode at a time means ten rounds of picking files and pressing Create for a ten-episode season. Pointing Trailblazer at a folder should pair every video with its subtitles, show the pairing for a check, and build the whole season into one deck file in one go. Episodes already built are skipped unless asked for again.

## 2. How I'll use it
1. I start Trailblazer and choose **Whole folder** instead of One episode.
2. I pick the season's folder.
3. I pick the subtitle language I'm learning and, optionally, the translation language.
4. Trailblazer lists every episode it found: number, video, subtitles, translation, line count. Episodes already built and episodes with no subtitles start unticked.
5. I check the pairing, untick anything I don't want, set the deck name, choose one deck for the whole show or one per episode, set the audio padding, and press **Create season deck**.
6. A progress bar runs through the episodes. At the end I get one `.apkg` file and a note of anything that failed.
7. I double-click the file and Anki imports the cards.

## 3. Rules

Finding episodes
1. Whole-folder mode reads the folder chosen and nothing beneath it. Sub-folders are not searched.
2. Every video or audio file Trailblazer already accepts counts as an episode.
3. An episode's number is read from its file name, first match wins: `S01E03` / `s1e3`, then `1x03`, then `E03` / `Ep 3` / `Episode 3`. Case does not matter.
4. A file with none of those patterns gets no number. It is listed last, unticked, marked "no episode number", and can still be paired by hand-ticking only if its subtitles share its file name (rule 6).
5. Two videos with the same season and episode number are both listed unticked, marked "duplicate episode".

Pairing subtitles
6. A subtitle file belongs to a video if its name starts with the video's name (`Show S01E03.mp4` and `Show S01E03.es.srt`), or failing that, if it carries the same season and episode number.
7. Subtitles inside the video file (embedded text tracks) count too, matched by the track's language tag.
8. The language is chosen once for the whole folder. A file counts as that language if its name carries the code or name (`.es.`, `.spa.`, `Spanish`, `español`) or, for an embedded track, if its language tag matches.
8a. A subtitle file whose name carries no language at all is used for the language being learned only when that episode has no file marked with it, and the row says "language not marked in file name". An unmarked file is never used as the translation.
9. When an episode has both a separate file and an embedded track in the chosen language, the separate file wins.
10. When an episode has two candidates of the same kind in the chosen language, the first in alphabetical order is used and the row says "2 found".
11. An episode with no subtitles in the chosen language is listed unticked, marked "no subtitles".
12. The translation track follows rules 6 to 10 with the translation language. A missing translation is not an error; those cards simply have no translation.

Building
13. Ticked episodes are built into `.apkg` files. The deck name defaults to the folder's name and can be changed.
13a. A **Decks** choice decides how they are packed. **One deck for the whole show** (the default) gives one file with every card in the named deck. **One deck and one file per episode** gives a file for each episode, named `<deck name> - <episode label>.apkg`, with that episode's cards in a deck of its own, named after the episode label. The choice is remembered.
13b. A card's identity and the built-episodes record use the deck name typed in, under both choices, even though with a deck per episode no deck carries that name. Building a show again with the other choice updates its cards rather than duplicating them.
13c. With a deck and a file per episode, an optional **Put episode decks under** names a parent deck: each episode's deck becomes `<parent>::<episode label>`. Left empty, the episode decks sit at the top level. The parent is remembered, and does not change a card's identity.
14. Each episode's label is its video's file name without the extension, the same default the single-episode flow uses. Cards made earlier one episode at a time are therefore updated, not duplicated, if built again into the same deck.
15. Each card is tagged `Trailblazer` and with its episode label, and its Source line names the episode and time, as now.
16. Clean-up, sentence joining, subtitle shift, audio padding, bitrate and snapshot size are set once and apply to every episode.
17. There is no line-by-line review in whole-folder mode.
18. If one episode fails (unreadable subtitles, ffmpeg error), it is left out, the others are still built, and the end screen names the episode and the reason.
19. Cancelling stops the run. With one deck for the whole show, no file is written and nothing is recorded. With a file per episode, the files already finished are kept and recorded, and the message says how many.
20. Files are saved in the season's folder, or in Downloads if that folder can't be written to. The whole-show file is named `<deck name>.apkg`.

Skipping episodes already built
21. After a successful build, Trailblazer records each episode it built in `trailblazer_done.json` in the season's folder: the episode label, the deck name, the number of cards and the date.
22. When the folder is opened again, episodes in that record for the same deck name start unticked, marked "built on <date>". Ticking one builds it again.
22a. An episode recorded only under a different deck name also starts unticked, marked "built on <date> into deck <name>". Ticking it builds it into the deck typed in, as new cards (rule 13b).
22b. One episode mode adds its episode to the same record, in the video's folder, under the deck name typed in. If the record can't be written the deck is still made.
22c. A deck file's name does not repeat the episode: when the deck name, or its last part after `::`, is the episode's name, the file is `<deck name>.apkg`.
23. If the folder can't be written to, the record goes beside the deck file instead, and the end screen says where.
24. The record is never used to delete or change anything in Anki. It only decides which rows start ticked.

When there are no usable subtitles (Whisper)
25. A video with no subtitles in the language being learned has its audio transcribed on this computer by Whisper, and the transcript is used as its subtitles. Nothing is sent anywhere.
26. Subtitles are also not usable when they are a forced track (a file with `forced` in its name after the video's name, or an embedded track flagged or titled forced), or when they have fewer than 1.5 lines for each minute of a video two minutes or longer. A full track is always chosen before a forced one in the same language.
27. Any usable subtitle file or embedded track wins over a transcript, saved or not.
28. Whisper is given the language being learned (`de`, `fr`, `es` and the rest). It never detects the language.
29. Voice-activity filtering is always on, so silence and music are not transcribed; without the voice-activity model Whisper is not offered. Whisper is not shown its own earlier text as it goes, which is what sets it repeating itself. Subtitle credits, which Whisper is known to invent, and lines that are only a caption such as `[Musik]` are dropped.
30. The transcript is saved beside the video as `<video name>.whisper.srt` and used again on every later run, whether or not Whisper is switched on or installed. To have an episode transcribed again, delete that file.
31. No existing file is ever written over: not a subtitle file, and not a transcript.
32. The transcript is cut into sentences. A cue ends at a full stop, question mark or exclamation mark, or at a pause of a second and a half. A sentence longer than ten seconds or 110 characters is cut at its middle-most comma, failing that at its longest pause. A number, an initial or a common title followed by a full stop (`3.`, `Dr.`, `z.B.`, `Sr.`) does not end a cue. Trailblazer's own joining of split sentences is not applied to a transcript.
33. Where Whisper's word times run across a stretch it was not given (a pause, music), the cue is pulled back to where the speech is.
34. Every card made from a transcript carries the tag `whisper`, beside its usual tags.
35. In Whole folder mode a tick box, on when Whisper is set up, switches transcribing on for the folder, with a choice of model. Rows say what will happen ("no subtitles: Whisper will transcribe the audio") and stay ticked. Transcribing is done episode by episode before any clips are cut, and the progress line names the episode and the percentage. One episode mode offers "transcribe the audio with Whisper" in the subtitles list when the video has no transcript yet, with the language and model beside it.
36. Cancelling while Whisper is working stops it. Transcripts already finished are kept.
37. Whisper needs `whisper-cli` (whisper.cpp), a speech model (`ggml-large-v3.bin` or `ggml-large-v3-turbo.bin`) and a voice-activity model (`ggml-silero-*.bin`). The models are looked for in `~/.pathtofluent/whisper`, or the folder given with `--whisper-models`. With any of the three missing, the tick box is greyed and says what is missing, and everything else works as before.

## 4. Examples

| # | Given | Expected |
|---|-------|----------|
| 1 | `Show S01E01.mkv` … `Show S01E10.mkv` with `Show S01E01.es.srt` … `.es.srt` beside them | 10 rows, all ticked, each paired with its own `.es.srt` |
| 2 | `Serie.1x04.mkv` and `Serie - S01E04 - Spanish.srt` | Paired by number (rule 6, second half) |
| 3 | `ep3.mkv` with an embedded Spanish text track and no separate file | Paired with the embedded track |
| 4 | Episode 5 has `.es.srt` and an embedded Spanish track | The `.es.srt` is used (rule 9) |
| 5 | Episode 7 has no Spanish subtitles | Row unticked, "no subtitles"; the other episodes build |
| 6 | Episodes 1 to 4 built yesterday into deck "Show"; folder opened again with 6 more episodes added | Rows 1 to 4 unticked, "built on 2026-11-28"; rows 5 to 10 ticked |
| 7 | Same as 6, but the deck name changed to "Show 2" | Episodes 1 to 4 unticked, marked "built on 2026-11-28 into deck Show"; 5 to 10 ticked (rule 22a) |
| 13 | One episode mode, deck `SRS Staging::Show S01E01`, video `Show S01E01.mkv` | File `SRS Staging - Show S01E01.apkg`; the record gains Show S01E01 under that deck; the folder opened later with deck "Show" shows that row unticked, "built on <date> into deck SRS Staging::Show S01E01" |
| 8 | Episode 2's subtitle file is empty | Season built without episode 2; end screen: "S01E02: no subtitle lines found"; episode 2 not recorded |
| 9 | `bonus.mp4` with no episode number and no matching subtitles | Listed last, unticked, "no episode number" |
| 10 | Episode 3 was built earlier on its own, as `Show S01E03` in deck "Show" | Built again into deck "Show", its cards are updated in place, not duplicated |
| 11 | Deck name "Show", One deck and one file per episode, episodes `Show S01E01` and `Show S01E02` ticked | Two files, `Show - Show S01E01.apkg` and `Show - Show S01E02.apkg`, each holding its own media and its cards in a deck `Show S01E01` or `Show S01E02` |
| 12 | Same as 11, built again as One deck for the whole show | Same card identities as in 11; the record shows both episodes built into "Show" |
| 13 | Same as 11, with Put episode decks under set to "SRS Staging" | Same two files; the cards are in `SRS Staging::Show S01E01` and `SRS Staging::Show S01E02` |
| 14 | `Show S01E01.mkv` alone, language German, Whisper on | Row ticked, "no subtitles: Whisper will transcribe the audio"; after the build `Show S01E01.whisper.srt` is beside it and its cards are tagged `whisper` |
| 15 | Same folder opened again, Whisper off | Row paired with `Show S01E01.whisper.srt`, "no subtitles: Whisper transcript used" |
| 16 | `Show S01E02.mkv` with `Show S01E02.de.forced.srt` only | Transcribed; the forced file is left as it is |
| 17 | A 45-minute `Show S01E03.mkv` with a twelve-line `Show S01E03.srt` | "subtitles have only 12 lines: Whisper will transcribe the audio" |
| 18 | `Show S01E04.mkv` with `Show S01E04.de.srt` and an old `Show S01E04.whisper.srt` | The `.de.srt` is used; no `whisper` tag |

## 5. Not doing
- Searching sub-folders, or several seasons in one pass.
- Line-by-line review in whole-folder mode (use One episode for that).
- A sub-deck per episode under the show's deck by default (name the show as the parent for that).
- Reading Anki to see what is already there. Trailblazer still never touches Anki directly.
- Downloading subtitles.
- Downloading the Whisper models from inside Trailblazer; the README gives the commands.
- A translation made by Whisper. The transcript is only ever the language being learned.
- Choosing, row by row, to keep sparse subtitles when Whisper is on. Switch Whisper off for the folder instead.

## 6. Inputs and outputs
- **Reads:** the chosen folder's video, audio and subtitle files; embedded text tracks via ffprobe/ffmpeg; `trailblazer_done.json` if present; the Whisper models.
- **Writes:** `<deck name>.apkg` and `trailblazer_done.json` in the season's folder (fallbacks in rules 20 and 23); `<video name>.whisper.srt` beside a video that had to be transcribed.
- **Settings I can change:** deck name, one deck per show or per episode, target and translation language, the shared options in rule 16, which rows are ticked.

## 7. Where it runs
- macOS (also Windows and Linux as now), Python 3.8 or newer, ffmpeg and ffprobe. No new installs, unless Whisper is wanted (rule 37).
- Anki 25.09 or newer to import the file.

## 8. Decisions made

| Decision | Why |
|----------|-----|
| One `.apkg` for the whole season | One double-click to import (owner's choice, 2026-11-28) |
| Pairing list only, no line review | A season is too many lines to review by hand (owner's choice) |
| One deck per show, episodes told apart by tag | Suits Waypoint, which sorts across the deck (owner's choice) |
| One deck per episode is offered as a choice, off by default (2026-11-28) | Owner asked for it; the earlier default stays |
| Per-episode decks come as one file each, and each is a deck of its own, not a sub-deck of the show's (owner's choices, 2026-11-28) | The owner chose separate files, then decks of their own |
| With a deck per episode, the deck name typed in still sets card identity, the record and the start of each file name | Switching the choice must not duplicate cards, and "built on" must work either way |
| Episode decks can be placed under a parent deck (owner's choice, 2026-11-28) | The owner imports an episode a day into a staging deck that Waypoint sorts; without a parent each episode's deck lands outside it |
| Each episode's file is written as soon as that episode is cut, and its clips are cleared from the work folder | A cancelled or failed run keeps what is finished; a long show needs less temporary space |
| A `::` inside an episode label becomes ` - ` in its deck's name | It would otherwise make a sub-deck |
| Built episodes recorded in `trailblazer_done.json` beside the videos | Trailblazer can't read Anki; the record travels with the season (owner's choice) |
| Episode label is the file name, as in single-episode mode | Earlier single-episode imports are updated, not duplicated |
| A failed episode is skipped, not fatal | One bad subtitle file shouldn't cost the whole season |
| The season-finding and pairing logic is kept apart from the web server, with tests | It can be tested without ffmpeg or a browser |
| An unmarked subtitle file can serve as the language being learned (rule 8a) | Many seasons ship one `.srt` per episode with no language in the name |
| Language is read only from the part of a subtitle name after the video's name | A show called "The Spanish Princess" isn't read as Spanish |
| A subtitle that starts with two videos' names goes to the longer one; a name must end at a non-letter | `Show S01E1` never takes `Show S01E10.es.srt` |
| Episode numbers in `E03` form need no letter just before the E | `HEVC` and similar words aren't read as episodes |
| Image-based embedded tracks are never paired | Trailblazer can't read them |
| No version number until Stage 2 | Stage 1 changes nothing a person sees |
| Line counts are shown for subtitle files; embedded tracks say "later" and are counted when built | Reading an embedded track means running ffmpeg on the whole video for every row |
| An episode whose subtitle file has no lines is unticked in the list already, as well as failing at build time if ticked | The problem shows before the build, not after |
| With several audio tracks, the one tagged with the language being learned is used, else the first; the row names it | Dubbed releases often put English first |
| One-episode mode writes to `trailblazer_done.json` too (changed 2026-12-21; it did not before) | The owner builds one episode at a time into a staging deck, and the folder view must know which are done |
| An episode recorded under another deck name starts unticked rather than ticked (changed 2026-12-21) | Building it again under a new deck name makes duplicate cards; the row says where it went, and a tick overrides |
| After a build the list is refreshed, so the episodes just built show "built on" | What the next run will do is visible at once |
| The season's deck file is saved as `<deck name>.apkg` in the season's folder | Rule 20 |
| Whisper runs through whisper.cpp's `whisper-cli`, not mlx-whisper (2026-12-27) | It was already on the owner's Mac, uses the Apple GPU, has voice-activity filtering built in, and is a program Trailblazer calls rather than a Python package it would have to import, so Trailblazer stays one file with no installs of its own |
| Voice-activity filtering is required, not optional | The owner asked for it on; a run without it would quietly be a worse transcript |
| Whisper is asked for one word at a time and Trailblazer cuts the sentences itself | Whisper's own segments are up to thirty seconds long; cutting is then a pure function with tests |
| A transcript file carries no language in its name and is taken as the language being learned | The owner asked for `<same name>.whisper.srt`; a folder is one language |
| A saved transcript is used even when Whisper is switched off | It is a file the owner already has; the switch only governs making new ones |
| "A handful of lines" is fewer than 1.5 a minute, and only for videos of two minutes or more | Dialogue runs at eight to twenty lines a minute; a forced track at well under one. Short clips are too short to judge |
| Whisper is run without its earlier text as context (`-mc 0`) | On ten minutes of test audio large-v3 with context wrote 24 lines that were never spoken, repeats of earlier ones; without it, none |
| large-v3 is the model to use; turbo stays as a choice (2026-12-27) | On the owner's real episode turbo got about one word in twelve differently, and where the two differed large-v3 was the one that read as German far more often. An episode takes a few minutes either way. large-v3 is already the one picked when both are installed |
| The tag is `whisper` | Short, and it sits beside `Trailblazer` and the episode tag |
| A folder that can't be written to fails that episode rather than transcribing into a temporary place | The owner asked for the transcript to be kept for the next run; hours of work should not vanish |
| All transcribing is done before any clips are cut | Transcripts are saved as they finish, so a cancelled run keeps them, and the count of lines is known before cutting starts |

## 9. Open questions
- [ ] An episode built earlier on its own into a different deck is imported again as new cards, because a card's identity includes the deck name. Workaround: untick it. Whether to do more, and what: owner.

## 10. Build stages
- [x] **Stage 1:** Finding and pairing. Functions that take a folder listing and return the episode rows (rules 1 to 12, 21 to 22), with tests for examples 1 to 7 and 9. No interface yet.
- [x] **Stage 2:** Whole-folder mode in the browser: the mode switch, the pairing list, building one season deck with progress, the end screen and the record file (rules 13 to 20, 23). Examples 8 and 10 checked by hand on a made-up season.
- [x] **Stage 3:** The Decks choice: one deck for the whole show, or a deck and a file per episode (rules 13a, 13b, 19; examples 11 and 12).
- [x] **Stage 4:** The Whisper fallback (rules 25 to 37; examples 14 to 18).
- [ ] **Later:** Several seasons in one pass; choosing a different subtitle file for one row from the list.

## 11. How to check it works
- `python3 tests/test_season.py` for the pairing rules, `python3 tests/test_whisper.py` for when a transcript is used and how it is cut.
- A made-up three-episode season (one with embedded subtitles, one with none) built in the browser and imported into a separate test Anki profile.
- Not testable on the build machine: real series files and very large seasons. The owner tries a real season after Stage 2.

## 12. Instructions for Claude
- Read this whole file before writing anything.
- Build only the next unchecked stage, then stop and say what to test.
- If a rule is unclear or two rules conflict, ask before building. For small details not covered here, decide, and record the choice under "Decisions made".
- Check the examples in section 4 against the code and say which pass.
- Say plainly what could not be tested.
- When done, update: status, the stage checkboxes, "Decisions made", and the log.

## 13. Log
- 2026-12-27: Owner built a real German episode of 31 minutes in One episode mode with large-v3, imported it into Anki, and saw the `whisper` tag on the cards. Clip timing was a little off on some cards and good on others; he accepts that and will bury a bad card. He then transcribed the same episode with large-v3-turbo and the two transcripts were compared: 392 lines and 2,492 words from large-v3, 370 and 2,519 from turbo, with 91.6% of the words the same and 142 places differing. There is no checked subtitle to mark them against. Read as German, large-v3 has the sensible wording in most of the places that matter (`ihr Beuteschema` against `hier bei heute Schema`, `gut lügen` against `geblühen`, `Scheine` against `Steine`); turbo has it in a few (`Capoeira-Training`, `erzählst deinem`). Turbo also wrote out two lines of an English song at the end and repeated a name ten times where large-v3 has six. Both stumble on the show's invented names and on slang, and large-v3 spells one name three ways. Decision recorded below: large-v3 is the one to use. Still untested: French and Spanish, Cancel while transcribing, a folder that can't be written to, Whole folder mode on real episodes.
- 2026-12-27: Stage 4 built, version 1.8.0: the Whisper fallback, rules 25 to 37. 21 tests in `tests/test_whisper.py`, 26 in `tests/test_season.py`, 9 in `tests/test_clean.py`, all passing. Tried for real with whisper.cpp 1.9.5 and both models on made-up German episodes (a Mac voice reading a script over a tone and silences): a four-episode folder built from the browser, with one episode with no subtitles, one with two lines in two minutes, one forced-only and one with a real file. Three were transcribed, their transcripts saved beside them and reused on the next scan, their cards tagged `whisper`, the fourth left alone. One episode mode transcribed, loaded and built from the browser. Ten minutes of audio took 13 seconds with large-v3-turbo and 47 with large-v3, with the percentage moving. Found and fixed on the way: word times stretched across a pause (rule 33), and large-v3 repeating itself (rule 29). Also fixed: cancelling a per-episode build after a file was written raised an error instead of keeping the files. Not tested: a real episode with real actors, music and overlapping speech; French and Spanish; Cancel during transcribing; a folder that can't be written to; importing a transcribed deck into Anki; Whisper missing (the greyed tick box was not seen, since everything was installed by then).
- 2026-12-25: Version 1.7.2. Quit closes the tab, at the owner's wish; one line in the page. 35 tests passing. Not tried in Chrome.
- 2026-12-21: Version 1.7.1, rules 22a to 22c. Found on the owner's first one-episode build after the media drive was renamed: the deck file's name carried the episode twice, and nothing was recorded, so the folder view would have offered the episode again. 26 tests passing in `tests/test_season.py`, 9 in `tests/test_clean.py`. Not tested: either fix from the browser, a real build, an unwritable folder.
- 2026-11-28: Owner imported an episode file built with the parent set to the staging deck: the cards landed under it, and Waypoint's reconcile picked them up (its label queue afterwards held 300 cards from that build, 89 of them with one unknown word). Rule 13c confirmed in Anki. Still untested: Cancel part-way, switching the choice on cards already in Anki.
- 2026-11-28: Rule 13c added to 1.7.0: a parent deck for episode decks. 22 tests passing. Built from the browser on the made-up season with the parent set: two files, cards in `SRS Staging::Serie S01E01` and `SRS Staging::Serie 1x02`, the end screen counts the files and hides Download a copy, and the built episodes show "built on" afterwards. Not tested: importing such a file into Anki (the parent is not in the file; Anki is expected to create it or use the one already there), Waypoint sorting across the sub-decks, Cancel part-way.
- 2026-11-28: Owner built a show with One deck and one file per episode from the browser: one file per episode was written, and one was imported into Anki. Noted from the owner's intended use (one episode an evening into a staging deck that Waypoint sorts): a deck named after each episode lands outside the staging deck and has to be moved in by hand. Still untested: Cancel part-way, switching the choice on cards already in Anki.
- 2026-11-28: Stage 3 built, version 1.7.0. First as sub-decks in one file, then changed the same day at the owner's word to one file per episode, each a deck of its own. Tests for the deck names and the packed file in `tests/test_season.py` (21 passing). A made-up season built both ways outside the browser: examples 11 and 12 pass, each episode file holds only its own media, and an episode with empty subtitles was left out and named. The new control was checked in the browser before the change to separate files. Not tested: a per-episode build started from the browser and its end screen, Cancel part-way (rule 19), importing the episode files into Anki, switching the choice on cards already in Anki, Waypoint across separate decks. Next: owner tries a season with a file per episode.
- 2026-11-28: Owner built a whole show (5 seasons, 48 episodes, 26,908 cards, 1.1 GB) into a test profile. Deck checked: every card has audio and a snapshot, no empty or caption lines, IDs unique. Found: two episodes built earlier on their own, under a different deck name, were imported again as new cards (rule 14 only covers the same deck). Noted as a known gap.
- 2026-11-28: Stage 2 built, released as 1.6.0. Tested in the browser on a made-up five-file season and imported into a separate test Anki profile: pairing by name and by number, embedded subtitles and translation, Spanish audio track chosen over English, empty and missing subtitles, no-number file, record written and episodes unticked on the next scan, one deck file. Examples 8 and 10 pass (10 in Anki: 2 added, 2 updated). Not tested: Cancel during a build (rule 19), an unwritable folder (rules 20, 23), a real season. Next: owner tries a real season.
- 2026-11-28: Stage 1 built: `episode_key`, `plan_season`, `record_built` and `built_on` in `trailblazer.py`; 19 tests in `tests/test_season.py`, all passing, covering examples 1 to 7 and 9. Rule 8a added. Next: Stage 2.
- 2026-11-28: Spec written for whole-folder import; four choices settled with the owner. Next: Stage 1.
