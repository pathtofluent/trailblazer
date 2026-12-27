# Changelog

## 1.8.0 (2026-12-27)
- New: a video with no usable subtitles can have its audio transcribed by Whisper, on your own computer, and the transcript used as its subtitles. "No usable subtitles" means none in the language you're learning, only a forced track, or a file with a handful of lines (fewer than 1.5 a minute).
- The transcript is saved beside the video as `<video name>.whisper.srt` and used again on later runs. No existing file is written over. Delete the transcript to have the episode transcribed again.
- Whisper is told the language you chose, skips silence and music, and its output is cut into sentence-length lines.
- Cards made from a transcript carry the tag `whisper`.
- Whole folder mode: a tick box and a choice of model; transcribing is done first, with the episode and percentage shown. One episode mode: "No subtitles: transcribe the audio with Whisper…" in the subtitles list.
- Needs `whisper-cli` (whisper.cpp), a speech model and the voice-activity model; the README has the commands. Without them Trailblazer works as before.
- When an episode has both a full subtitle track and a forced one in the same language, the full one is now always chosen. Before, the first in alphabetical order won, which could be the forced one.
- Fixed: cancelling a one-file-per-episode build after the first file was written showed an error. The files already written are now kept and recorded, as intended.

## 1.7.2 (2026-12-25)
- **Quit** now closes the tab as well as stopping Trailblazer. If the browser will not let a page close its own tab, the "has stopped" message stays, as before.

## 1.7.1 (2026-12-21)
- One episode mode now notes the episode in `trailblazer_done.json` in the video's folder, as Whole folder mode does.
- In Whole folder mode, an episode already built into a different deck starts unticked and says which: "built on 2026-12-21 into deck SRS Staging::Show S01E01". Before, it started ticked and building it made duplicate cards. Tick it to build it anyway.
- A deck file's name no longer repeats the episode. A deck named `SRS Staging::Show S01E01` is saved as `SRS Staging - Show S01E01.apkg`, not `SRS Staging - Show S01E01 - Show S01E01.apkg`.

## 1.7.0 (2026-11-28)
- Whole folder mode has a new **Decks** choice: **One deck for the whole show**, as before, or **One deck and one file per episode**. The second writes a file for each episode, `<deck name> - <episode>.apkg`, with its cards in a deck of its own named after the episode (`Show S01E03`). The choice is remembered.
- **Put episode decks under** names a parent deck for the episode decks, so they land as `SRS Staging::Show S01E03` rather than at the top level. Empty by default.
- With a file per episode, each file is written as soon as its episode is done. Cancelling keeps the files already finished and records them.
- A card is the same card under either choice, so building a show again the other way updates its cards rather than duplicating them.

## 1.6.0 (2026-11-28)
- New: **Whole folder** mode. Point Trailblazer at a season's folder and it pairs every video with its subtitles and translation, by file name or episode number (`S01E03`, `1x03`, `Episode 3`), using subtitle files beside the videos or text tracks inside them. Check the list, untick what you don't want, and get one deck file for the whole season.
- Episodes already built are recorded in `trailblazer_done.json` in the season's folder and start unticked next time. Tick one to build it again.
- An episode that fails is left out and named on the end screen; the rest are still built.
- When a video has several audio tracks, the one tagged with the language you're learning is used.
- Clean-up, joining, timing and audio options are set once for the whole season. There is no line-by-line review in this mode; use One episode for that.
- Cards are labelled with the video's file name, as in One episode mode, so an episode built earlier on its own is updated rather than duplicated when built again into the same deck.

## 1.5.0 (2026-11-28)
- A sung line marked with ♪ is now dropped whole. Before, only the note signs were removed and the lyric stayed as a card. Part of the existing clean-up option.
- New option, on by default: a sentence the subtitles split across two or three lines becomes one card with one clip. Lines are joined only when the earlier one stops without closing punctuation, the next starts in lower case, the pause is under a second and the whole is under twelve seconds. Dialogue lines starting with a dash are left alone.
- Re-importing an episode made with an earlier version adds the joined cards; the old second halves stay in Anki until removed by hand.

## 1.4.2 (2026-11-27)
- "Extra audio before / after" moved up beside the list of lines, where the ▶ preview uses it, so clip length can be set by ear before the deck is made.
- Either value may now be negative, which trims the clip. Useful when subtitles appear early and the clip catches the end of the previous line.
- Defaults changed from 250 / 250 ms to 0 / 400 ms.

## 1.4.1 (2026-11-27)
- The clean-up option now also removes speaker and sound captions in capitals inside round brackets, such as (MUJER) or (SOLLOZANDO), from the middle of a spoken line. Before, only a line that was nothing but a bracket was dropped. Brackets holding lower-case text are kept. Applies to both the sentence and the translation.

## 1.4.0 (2026-11-26)
- Cards gain four fields for Waypoint to fill: Lemma, Definition, Definition Monolingual and Dictionary Link. The back shows the new word with its definition, in your language or the one you're learning depending on a Waypoint tag.

## 1.3.0 (2026-11-26)
- Renamed from SubDeck. The note type is now called "PathToFluent Trailblazer" (same note type as before, so existing cards are unaffected).

## 1.2 (2026-11-21)
- Cards carry Unknown Words and Labels fields; the back shows the new word.

## 1.1 (2026-11-21)
- Front shows snapshot and audio only; sentence and hidden translation moved to the back.

## 1.0 (2026-11-21)
- First version.

## Known gaps
- The Whisper fallback (1.8.0) has been used on one real German episode in One episode mode, with both models, and imported into Anki. French and Spanish, Whole folder mode on real episodes, Cancel while transcribing, and a folder that can't be written to are untried.
- Whisper mishears invented names and slang, and can spell one name several ways in an episode. large-v3 does better than large-v3-turbo; neither is a checked subtitle.
- A transcript's times come from Whisper's own word timing, which is rougher than a subtitle file's. Around pauses a clip can start up to a second early.
- With Whisper on, an episode whose subtitles are judged too sparse is always transcribed; there is no way to keep the sparse file for one row.
- Quit closing the tab (1.7.2) has not been tried in Chrome itself. A browser refuses when the tab has been used to visit other pages first.
- A card's identity includes its deck name. An episode built into one deck and later into another is imported as new cards, not updated. From 1.7.1 such episodes start unticked if Trailblazer recorded the earlier build; episodes built before 1.7.1 in One episode mode are not in the record.
- The 1.7.1 changes are covered by tests but have not been tried from the browser.
- One deck and one file per episode is confirmed in Anki, with the episode's deck under a parent and Waypoint picking the cards up. Cancelling part-way is untested.
- Cancel during a whole-folder build, and a season folder that can't be written to, are untested.
