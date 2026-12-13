"""The words the MV workspace writes into a timeline by itself (app/mvstudio/markers.py): English in an English
project, the same Chinese as always in a Chinese one, and card lines recognised in either language when the
lyrics are pasted back."""
from app.mvstudio import align, core, markers

LINES = ["Walking down the empty road tonight", "I can hear the river calling out my name",
         "Don't you know I'm waiting here for you", "Hold on, hold on, we're almost home"]


def test_words_by_language():
    assert markers.intro_text("Song", "en") == "～ Intro · Song ～"
    assert markers.outro_text("Song", "en") == "～ Outro · Song · Thank you for listening ～"
    assert markers.interlude_text("en") == "～ Interlude ～"
    assert markers.untitled("en") == "Untitled"
    assert markers.placeholder_line(3, "en") == "Line 03 (click to edit the text and timing)"
    assert markers.bridge_line(1, "en") == "(Interlude / instrumental part 1 · replace with the lyric)"
    # Chinese: exactly the words projects always had
    assert markers.intro_text("歌") == "～ 前奏 · 歌 ～"
    assert markers.outro_text("歌", "zh") == "～ 尾奏 · 歌 感謝聆聽 ～"
    assert markers.interlude_text(None) == "～ 間奏 ～"
    assert markers.placeholder_line(3) == "第 03 段歌詞（可直接點擊修改文字與微調時間）"
    assert markers.placeholder_scene(3) == "第 03 段分鏡字幕（可在此輸入歌詞或微調時間）"
    assert markers.bridge_line(2) == "（間奏／器樂旋律段落 2 · 可直接改為對應歌詞）"


def test_card_lines_recognised_in_both_languages():
    for text, role in [("～ Interlude ～", "interlude"), ("～ interlude 2 ～", "interlude"), ("～ 間奏 ～", "interlude"),
                       ("～ 间奏 ～", "interlude"), ("～ Intro ～", "intro"), ("～ Intro · Song ～", "intro"),
                       ("～ 前奏 ～", "intro"), ("～ Outro ～", "outro"), ("～ 尾奏 · 歌 感謝聆聽 ～", "outro")]:
        assert markers.has_word(text, role), (text, role)
    # an English word inside a title is not a card word
    assert not markers.has_word("～ Outro · Intro Song · Thank you for listening ～", "intro")
    assert not markers.has_word("～ Intro · The Interlude ～", "interlude")
    assert not markers.has_word("Interludes are nice", "interlude")
    assert core.is_kept_instrumental_line({"type": "lyric", "text": "～ Interlude ～"})
    assert core.is_kept_instrumental_line({"type": "lyric", "text": "～ 間奏 ～"})
    assert not core.is_kept_instrumental_line({"type": "lyric", "text": LINES[0]})


def _cards(tl):
    return {s["type"]: s["text"] for s in tl if s["type"] in ("intro", "outro")}


def test_english_project_aligns_and_realigns_with_english_cards():
    pairs = [(1, LINES[0]), (2, LINES[1]), (3, "～ Interlude ～"), (4, LINES[2]), (5, LINES[3])]
    tl = align.align_timeline_with_anchors_and_whisper(existing_timeline=[], line_pairs=pairs, w_segs=[],
                                                       total_dur=120.0, title="Road", target_scene_count=5, lang="en")
    assert _cards(tl) == {"intro": "～ Intro · Road ～", "outro": "～ Outro · Road · Thank you for listening ～"}
    iv = [s for s in tl if s["text"] == "～ Interlude ～"]
    assert len(iv) == 1 and iv[0]["type"] == "interlude"
    assert not any(ch in s["text"] for s in tl for ch in "前尾間奏")

    # the lyrics box gets the lines back (as the page exports them) and the timeline is aligned again
    kept = [(s["scene"], s["text"]) for s in tl
            if (s["type"] == "lyric" and not s["text"].startswith("～")) or core.is_kept_instrumental_line(s)
            or s["type"] == "interlude"]
    again = align.align_timeline_with_anchors_and_whisper(existing_timeline=tl, line_pairs=kept, w_segs=[],
                                                          total_dur=120.0, title="Road", target_scene_count=5, lang="en")
    assert _cards(again) == _cards(tl)
    assert [s["type"] for s in again] == [s["type"] for s in tl]


def test_chinese_project_unchanged():
    pairs = [(1, "清晨的窗外有鳥在唱"), (2, "～ 間奏 ～"), (3, "陽光慢慢爬上舊書桌")]
    tl = align.align_timeline_with_anchors_and_whisper(existing_timeline=[], line_pairs=pairs, w_segs=[],
                                                       total_dur=100.0, title="歌", target_scene_count=3)
    assert _cards(tl) == {"intro": "～ 前奏 · 歌 ～", "outro": "～ 尾奏 · 歌 感謝聆聽 ～"}
    assert [s["type"] for s in tl if s["text"] == "～ 間奏 ～"] == ["interlude"]


def test_fallback_and_whisper_only_timelines_in_english():
    tl = align.build_guaranteed_fallback_timeline([], 120.0, -0.7, "", 3, lang="en")
    assert _cards(tl) == {"intro": "～ Intro · Untitled ～", "outro": "～ Outro · Untitled · Thank you for listening ～"}
    assert [s["text"] for s in tl if s["type"] == "lyric"] == [markers.placeholder_line(n, "en") for n in (1, 2, 3)]
    zh = align.build_guaranteed_fallback_timeline([], 120.0, -0.7, "", 3)
    assert _cards(zh)["intro"] == "～ 前奏 · 精選金曲 ～"
    assert zh[1]["text"] == "第 01 段歌詞（可直接點擊修改文字與微調時間）"

    segs = [{"start": 10.0 + 6 * i, "end": 14.0 + 6 * i, "text": LINES[i], "words": []} for i in range(4)]
    auto = align.auto_generate_timeline_from_whisper_only(segs, 120.0, -0.7, 2.5, "Road", 6, lang="en")
    assert _cards(auto) == {"intro": "～ Intro · Road ～", "outro": "～ Outro · Road · Thank you for listening ～"}
    assert not any(ch in s["text"] for s in auto for ch in "前尾間奏段")


def test_english_project_through_the_page_requests(client):
    """An English-interface project: the lyrics pasted, the timeline's cards in English, then the lyrics box
    as the page writes it back ("[Scene NN] ～ Intro ～" …) pasted again: same cards, the interlude kept."""
    client.put("/api/settings", json={"language": "en"})
    sid = client.post("/api/songs", json={"title": "road"}).json()["song_id"]
    proj = client.post("/api/mv/project/create", json={"song_id": sid, "slug": "en", "title": "Road",
                                                        "scene_count": 0}).json()["project"]
    assert proj["credit_lang"] == "en"
    text = "\n".join(LINES[:2] + ["～ Interlude ～"] + LINES[2:])
    res = client.post("/api/mv/paste_lyrics", json={"slug": proj["slug"], "lyrics_text": text, "mode": "lrc_or_even"})
    tl = res.json()["project"]["timeline"]
    assert res.status_code == 200 and _cards(tl) == {"intro": "～ Intro · Road ～",
                                                     "outro": "～ Outro · Road · Thank you for listening ～"}
    assert [s["type"] for s in tl if s["text"] == "～ Interlude ～"] == ["interlude"]

    def box_line(s):   # web/mv/index.html exportLyricsToBox('scene_tag')
        tag = f"[Scene {int(s['scene']):02d}] "
        if s["type"] in ("intro", "outro"):
            return tag + ("～ Intro ～" if s["type"] == "intro" else "～ Outro ～")
        return tag + s["text"]
    again = client.post("/api/mv/paste_lyrics", json={"slug": proj["slug"], "mode": "lrc_or_even",
                                                      "lyrics_text": "\n".join(box_line(s) for s in tl)}).json()
    tl2 = again["project"]["timeline"]
    assert _cards(tl2) == _cards(tl) and [s["type"] for s in tl2] == [s["type"] for s in tl]
    assert [s["text"] for s in tl2 if s["type"] == "lyric"] == LINES

    added = client.post("/api/mv/interlude/add", json={"slug": proj["slug"], "project": again["project"],
                                                       "start": tl2[2]["start"], "end": tl2[2]["start"] + 3}).json()
    assert any(s.get("user") and s["text"] == "～ Interlude ～" for s in added["project"]["timeline"])
