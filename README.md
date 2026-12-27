# PathToFluent Trailblazer

Turns a video and its subtitles into an Anki deck. Each subtitle line becomes one card: the scene's snapshot and audio clip on the front, the sentence on the back, with the translation hidden behind a Show translation button.

It runs on your own computer and opens in your browser. Nothing is uploaded.

Status: early, with light hands-on use on macOS.

## Run it

```
python3 trailblazer.py
```

Needs Python 3.8 or newer and ffmpeg (`brew install ffmpeg` on macOS, `winget install ffmpeg` on Windows, your package manager on Linux). No other installs, unless you want videos without subtitles transcribed: see Whisper below.

## Use it

1. **Choose files.** Pick an episode or film, then the subtitles in the language you're learning and, optionally, a translation track. Subtitle files next to the video and text tracks inside it are found for you.
2. **Review.** Press play on any line to hear the clip and see the snapshot. Untick lines you don't want; click text to edit it. Set the extra audio before and after each line here and listen with play; a negative number trims the clip.
3. **Create the deck.** You get one `.apkg` file. Double-click it and Anki imports the cards, audio and images.

Speaker and sound captions such as [door slams] or (MUJER) are removed from the cards unless you turn that option off, and so are sung lines marked ♪. A sentence split across two or three subtitle lines is joined into one card; that is a separate option.

Reads .srt, .vtt and .ass subtitles. Image-based subtitles (most DVD and Blu-ray tracks) can't be read.

## A whole season at once

Choose **Whole folder** at the top and pick the season's folder.

1. Pick the language you're learning and, optionally, the translation language.
2. Trailblazer lists every video in the folder with the subtitles it paired it with: files beside the video that share its name or episode number (`S01E03`, `1x03`, `Episode 3`), or text tracks inside it. Rows with nothing to build, such as missing subtitles or no episode number, start unticked, with the reason shown.
3. Untick anything you don't want and press **Create season deck**. You get one `.apkg` file for the whole season, or one per episode.

Under **Decks**, choose **One deck for the whole show** or **One deck and one file per episode**. The second writes a separate `.apkg` for each episode, with its cards in a deck of its own named after the episode, such as `Show S01E03`. The deck name is then used only to start each file's name. Fill in **Put episode decks under** to have them land beneath a deck you name, such as `Staging::Show S01E03`.

The options are set once for every episode, and there is no line-by-line review in this mode. Episodes already built, in either mode, are noted in `trailblazer_done.json` in the folder and start unticked next time. If a video has several audio tracks, the one in the language you're learning is used. Sub-folders aren't searched.

Importing the same episode again updates its cards instead of duplicating them.

## No subtitles? Whisper

When a video has no usable subtitles in the language you're learning, Trailblazer can transcribe its audio with [Whisper](https://github.com/ggml-org/whisper.cpp) and use that instead. It runs on your own computer; nothing is uploaded.

"No usable subtitles" means none at all, only a forced track (the kind that covers signs and foreign speech), or a file with just a handful of lines. A real subtitle file or track is always preferred.

- In **Whole folder** mode, tick **Transcribe the audio with Whisper** and pick the model. Rows that will be transcribed say so. Transcribing happens first, episode by episode, with the progress shown.
- In **One episode** mode, choose **No subtitles: transcribe the audio with Whisper…** in the subtitles list, set the language, and press Transcribe. The lines then load for review as usual.

The transcript is saved beside the video as `<video name>.whisper.srt` and used again next time, so an episode is only ever transcribed once. Delete the file to have it done again. No existing file is written over. Cards made from a transcript carry the tag `whisper`: the text is Whisper's best hearing, not a checked subtitle, so trust it a little less.

Whisper is told which language to expect, skips silence and music, and its output is cut into sentence-length lines for cards.

To set it up on a Mac:

```
brew install whisper-cpp
mkdir -p ~/.pathtofluent/whisper && cd ~/.pathtofluent/whisper
curl -LO https://huggingface.co/ggml-org/whisper-vad/resolve/main/ggml-silero-v5.1.2.bin
curl -LO https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin
curl -LO https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3.bin
```

The first file is the voice-activity model and is needed. Of the other two you need at least one: `large-v3` (3.1 GB) is the more accurate and the one to prefer; `large-v3-turbo` (1.6 GB) is several times faster and makes more mistakes. To keep the models somewhere else, start Trailblazer with `--whisper-models <folder>`.

## Cards

The note type is `PathToFluent Trailblazer`. Trailblazer fills Sequence, Sentence, Translation, Audio, Snapshot and Source; Notes is yours. The rest are filled in by Waypoint: Unknown Words, Labels, Lemma, Definition, Definition Monolingual and Dictionary Link. The back of the card shows the new word and its definition once Waypoint has supplied them.

If you made cards with an earlier Trailblazer, don't re-import them. In Anki, use Tools > PathToFluent Waypoint > Prepare a note type, which adds the new fields and layout to the cards you already have.

## The PathToFluent tools

| Tool | What it does |
|------|--------------|
| [Trailhead](https://github.com/pathtofluent/trailhead) | One page from which the others are started |
| [Trailblazer](https://github.com/pathtofluent/trailblazer) | Turns a video and its subtitles into an Anki deck |
| [Beeline](https://github.com/pathtofluent/beeline) | Condenses an episode to its spoken lines, as audio |
| [Waypoint](https://github.com/pathtofluent/waypoint) | Sorts sentence cards so the next one has exactly one unknown word |
| [Checkpoint](https://github.com/pathtofluent/checkpoint) | A single Complete button for chapter and lesson cards |
| [Scout](https://github.com/pathtofluent/scout) | Finds Netflix titles by country and original language |
| [Logbook](https://github.com/pathtofluent/logbook) | Logs your time with a language and tracks hours, known words and milestones |

## Licence

GNU AGPL v3 or later. See `LICENSE`.
