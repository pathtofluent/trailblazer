"""Tests for Trailblazer's Whisper fallback: when it is used, and how a transcript is cut into cards.
No ffmpeg, Whisper or Anki needed.
Run:  python3 tests/test_whisper.py
Rule numbers refer to section 3 of SPEC.md."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import trailblazer as tb


def words(text, start=0, each=300, gap=50, pauses=None):
    """Words `each` ms long, `gap` ms apart; pauses = {word index: extra ms before it}."""
    out, t = [], start
    for i, w in enumerate(text.split()):
        t += (pauses or {}).get(i, 0)
        out.append({"start": t, "end": t + each, "text": " " + w})
        t += each + gap
    return out


def row(rows, video):
    return next(r for r in rows if r["video"] == video)


def test_rule_25_no_subtitles_means_a_transcript_when_whisper_is_on():
    rows = tb.plan_season(["Show S01E01.mkv"], {}, "de", "", whisper=True)
    r = rows[0]
    assert r["target"] == {"kind": "whisper", "name": "Whisper (made when built)", "src": "whisper:new"}
    assert r["ticked"] and r["notes"] == ["no subtitles: Whisper will transcribe the audio"]


def test_rule_25_without_whisper_the_row_is_as_before():
    r = tb.plan_season(["Show S01E01.mkv"], {}, "de", "")[0]
    assert r["target"] is None and not r["ticked"] and r["notes"] == ["no subtitles"]


def test_rule_27_a_real_subtitle_file_always_wins():
    files = ["Show S01E01.mkv", "Show S01E01.de.srt", "Show S01E01.whisper.srt"]
    r = tb.plan_season(files, {}, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "file:Show S01E01.de.srt" and r["notes"] == []
    files = ["Show S01E01.mkv", "Show S01E01.srt", "Show S01E01.whisper.srt"]      # unmarked, rule 8a
    r = tb.plan_season(files, {}, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "file:Show S01E01.srt"
    emb = {"Show S01E01.mkv": [{"n": 0, "lang": "ger", "text": True}]}
    r = tb.plan_season(["Show S01E01.mkv"], emb, "de", "", whisper=True)[0]
    assert r["target"]["kind"] == "embedded"


def test_rule_30_a_saved_transcript_is_reused_even_with_whisper_off():
    files = ["Show S01E01.mkv", "Show S01E01.whisper.srt"]
    for on in (True, False):
        r = tb.plan_season(files, {}, "de", "", whisper=on)[0]
        assert r["target"] == {"kind": "whisper", "name": "Show S01E01.whisper.srt",
                               "src": "file:Show S01E01.whisper.srt"}
        assert r["ticked"] and r["notes"] == ["no subtitles: Whisper transcript used"]


def test_a_transcript_is_never_the_translation_nor_another_episodes_subtitles():
    files = ["Show S01E01.mkv", "Show S01E02.mkv", "Show S01E01.whisper.srt", "Show S01E02.de.srt"]
    rows = tb.plan_season(files, {}, "de", "en", whisper=False)
    assert row(rows, "Show S01E01.mkv")["trans"] is None
    assert row(rows, "Show S01E02.mkv")["target"]["src"] == "file:Show S01E02.de.srt"
    rows = tb.plan_season(["Show S01E02.mkv", "Show S01E01.whisper.srt"], {}, "de", "")
    assert rows[0]["target"] is None                      # same show, another episode: not taken


def test_rule_26_a_forced_file_gives_way_to_a_transcript():
    files = ["Show S01E01.mkv", "Show S01E01.de.forced.srt"]
    r = tb.plan_season(files, {}, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "whisper:new"
    assert r["notes"][0] == "only forced subtitles: Whisper will transcribe the audio"
    r = tb.plan_season(files, {}, "de", "")[0]            # Whisper off: the forced file is all there is
    assert r["target"]["src"] == "file:Show S01E01.de.forced.srt" and r["target"]["forced"]


def test_rule_26_a_full_track_is_chosen_before_a_forced_one():
    files = ["Show S01E01.mkv", "Show S01E01.de.forced.srt", "Show S01E01.de.srt"]
    r = tb.plan_season(files, {}, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "file:Show S01E01.de.srt" and "forced" not in r["target"]
    emb = {"Show S01E01.mkv": [{"n": 0, "lang": "ger", "text": True, "forced": True},
                               {"n": 1, "lang": "ger", "text": True}]}
    r = tb.plan_season(["Show S01E01.mkv"], emb, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "emb:1"
    r = tb.plan_season(["Show S01E01.mkv"], {"Show S01E01.mkv": emb["Show S01E01.mkv"][:1]}, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "whisper:new"


def test_a_show_called_forced_is_not_a_forced_track():
    files = ["Forced S01E01.mkv", "Forced S01E01.de.srt"]
    r = tb.plan_season(files, {}, "de", "", whisper=True)[0]
    assert r["target"]["src"] == "file:Forced S01E01.de.srt"


def test_rule_26_a_handful_of_lines_is_not_a_dialogue_track():
    assert tb.thin_subs(12, 45 * 60)                      # twelve lines in an episode
    assert not tb.thin_subs(400, 45 * 60)
    assert not tb.thin_subs(68, 45 * 60) and tb.thin_subs(67, 45 * 60)
    assert not tb.thin_subs(3, 40)                        # a short clip is never judged
    assert not tb.thin_subs(0, 0)                         # length unknown


def test_rule_32_cues_end_at_sentence_ends():
    cues = tb.whisper_cues(words("Ich habe keine Ahnung. Was machst du hier? Komm!"))
    assert [c["text"] for c in cues] == ["Ich habe keine Ahnung.", "Was machst du hier?", "Komm!"]
    assert cues[0]["start"] == 0 and cues[0]["end"] == 1350 and cues[1]["start"] == 1400


def test_rule_32_ordinals_abbreviations_and_initials_do_not_end_a_cue():
    for text in ("Am 3. Mai kommt Dr. Weber zurück.", "Das ist z.B. sehr gut.", "El Sr. García llegó ayer."):
        assert [c["text"] for c in tb.whisper_cues(words(text))] == [text]


def test_rule_32_a_long_pause_ends_a_cue():
    cues = tb.whisper_cues(words("Ich weiß nicht ob das stimmt", pauses={3: 2000}))
    assert [c["text"] for c in cues] == ["Ich weiß nicht", "ob das stimmt"]


def test_rule_32_a_long_sentence_is_cut_at_a_comma():
    text = ("Ich wollte dir eigentlich schon gestern sagen, dass wir morgen früh sehr zeitig "
            "losfahren müssen, weil der Zug nach Hamburg diesmal schon um sechs Uhr abfährt.")
    cues = tb.whisper_cues(words(text))
    assert len(cues) >= 2 and " ".join(c["text"] for c in cues) == text
    assert all(c["text"].endswith(",") for c in cues[:-1])
    assert all(len(c["text"]) <= tb.CUE_MAX_CHARS and c["end"] - c["start"] <= tb.CUE_MAX_MS for c in cues)


def test_rule_32_with_no_comma_a_long_run_is_cut_at_its_longest_pause():
    text = " ".join(["wort"] * 40)
    cues = tb.whisper_cues(words(text, pauses={17: 900}))
    assert len(cues) >= 2 and sum(len(c["text"].split()) for c in cues) == 40
    assert any(len(c["text"].split()) == 17 for c in cues[:1]) or cues[0]["text"].count("wort") <= 17
    assert all(c["end"] - c["start"] <= tb.CUE_MAX_MS for c in cues)


def test_rule_29_invented_lines_are_dropped():
    cues = tb.whisper_cues(words("Untertitel der Amara.org-Community") + words("Hallo zusammen.", start=9000)
                           + words("[Musik]", start=20000) + words("*lacht*", start=30000)
                           + words("Sous-titres réalisés par la communauté d'Amara.org", start=40000)
                           + words("...", start=50000))
    assert [c["text"] for c in cues] == ["Hallo zusammen."]


def test_rule_33_a_pause_whisper_hid_inside_a_word_is_taken_out_of_the_cue():
    # Times as whisper.cpp gave them around six seconds of silence that began at 28.9 s.
    raw = [(27860, 28830, "vernünftig."), (28830, 29020, "Wir"), (29020, 35450, "sollten"),
           (35450, 35770, "aber"), (35770, 36080, "vorher.")]
    cues = tb.whisper_cues([{"start": a, "end": b, "text": " " + t} for a, b, t in raw])
    assert [c["text"] for c in cues] == ["vernünftig.", "Wir sollten aber vorher."]
    assert cues[0]["end"] == 28830 and 34000 <= cues[1]["start"] <= 35000 and cues[1]["end"] == 36080


def test_rule_33_a_real_pause_in_mid_sentence_splits_the_cue_instead():
    raw = [(1000, 1400, "Ich"), (1400, 1900, "glaube,"), (1900, 2300, "dass"), (2300, 9000, "wir"),
           (9000, 9400, "gehen.")]
    cues = tb.whisper_cues([{"start": a, "end": b, "text": " " + t} for a, b, t in raw])
    assert [c["text"] for c in cues] == ["Ich glaube, dass", "wir gehen."]
    assert cues[0]["end"] == 2300 and cues[1]["start"] == 9000 - 250 - 90 * 3


def test_rule_33_a_pause_spread_over_two_words_is_taken_out_as_well():
    raw = [(74850, 75680, "vernünftig."), (75680, 75880, "Wir"), (75880, 79890, "sollten"),
           (79890, 82600, "aber"), (82600, 83000, "vorher.")]
    cues = tb.whisper_cues([{"start": a, "end": b, "text": " " + t} for a, b, t in raw])
    assert [c["text"] for c in cues] == ["vernünftig.", "Wir sollten aber vorher."]
    assert 80500 <= cues[1]["start"] <= 82000 and cues[1]["end"] == 83000


def test_the_srt_written_reads_back_the_same():
    cues = tb.whisper_cues(words("Über die Brücke fährt er nie. ¿Qué haces aquí?", start=3723004))
    text = tb.whisper_srt(cues)
    assert text.startswith("1\n01:02:03,004 --> ")
    assert tb.parse_subs(text, ".srt") == cues


def test_words_are_read_from_whisper_json():
    data = {"transcription": [{"offsets": {"from": 500, "to": 900}, "text": " Guten"},
                              {"offsets": {"from": 900, "to": 1400}, "text": " Morgen."},
                              {"offsets": {"from": 1400, "to": 1400}, "text": " "}]}
    assert tb.whisper_cues(tb.whisper_words(data)) == [{"start": 500, "end": 1400, "text": "Guten Morgen."}]


def test_whisper_file_names():
    assert tb.is_whisper_file("Show S01E01.whisper.srt") and tb.is_whisper_file("x.WHISPER.SRT")
    assert not tb.is_whisper_file("Show S01E01.de.srt") and not tb.is_whisper_file("Whisper S01E01.srt")
    assert tb.whisper_target("Show", ["Show.mkv"], False) is None


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("ok    ", name)
        except Exception as e:
            failed += 1
            print("FAILED", name, repr(e))
    print("%d passed, %d failed" % (len(tests) - failed, failed))
    sys.exit(1 if failed else 0)
