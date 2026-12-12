"""「自動聽寫歌詞」 (2026-12-12): what Whisper heard, as a draft of the lyrics in Traditional Chinese
(app/s2t.py, app/quick_lyrics.heard_lines, POST /api/songs/{id}/quickmv/lyrics/heard).
The phrases below are made up for the test; they are not from any song."""
import json

from app import quick_lyrics, s2t
from test_lyric_align import _song_with_audio


def test_simplified_to_traditional_by_phrase():
    cases = {
        "我的头发": "我的頭髮", "明天出发": "明天出發", "以后再说": "以後再說", "皇后": "皇后",
        "干杯": "乾杯", "干净的心里": "乾淨的心裡", "一只猫": "一隻貓", "台风来了": "颱風來了",
        "一碗面条": "一碗麵條", "我睡着了": "我睡著了", "别着急": "別著急", "你的秘密": "你的秘密",
    }
    for simple, want in cases.items():
        assert s2t.to_traditional(simple) == want, simple
    # mixed scripts: what is already Traditional stays, and still gives the phrase its meaning
    assert s2t.to_traditional("頭发") == "頭髮"
    assert s2t.to_traditional("萬里长城") == "萬里長城"          # (OpenCC alone: 萬裡)
    assert s2t.to_traditional("妳的温柔") == "妳的溫柔"
    assert s2t.to_traditional("已經是繁體") == "已經是繁體"
    # letters, digits and Japanese are left alone
    assert s2t.to_traditional("Hello 2 you 我爱你") == "Hello 2 you 我愛你"
    assert s2t.to_traditional("恋爱の歌") == "恋爱の歌"


def test_heard_lines():
    segs = [
        {"start": 9.0, "end": 11.0, "text": " 明天出发， "},
        {"start": 2.0, "end": 4.0, "text": "我的头发   很长。"},
        {"start": 5.0, "end": 6.0, "text": " ， "},
        [12.0, 13.0, "一只猫"],
        "junk",
    ]
    assert quick_lyrics.heard_lines(segs) == ["我的頭髮 很長", "明天出發", "一隻貓"]
    assert quick_lyrics.heard_lines([]) == []
    # a song with kana is shown as heard (its kanji are not Simplified Chinese)
    jp = [{"start": 0, "end": 1, "text": "恋の歌"}, {"start": 1, "end": 2, "text": "爱"}]
    assert quick_lyrics.heard_lines(jp) == ["恋の歌", "爱"]


def test_heard_route(client, root, monkeypatch):
    from app import stems as stems_mod
    sid, song_dir = _song_with_audio(client, root, 20)
    url = f"/api/songs/{sid}/quickmv/lyrics/heard"
    # not heard yet: the same Whisper job as the timing (one per song)
    monkeypatch.setattr(stems_mod, "plan", lambda *a, **k: ([], {"vocals": "stems/v.wav", "voice": "stems/v.wav"}))
    first = client.post(url).json()
    assert first["job"]["kind"] == "quickmv_whisper"
    spec = client.app.state.jobs._jobs[first["job"]["id"]].spec
    wf = song_dir / "quickmv" / "lyrics" / "whisper.json"
    assert spec.input["w_json"] == str(wf) and spec.input["used"] == "vocals"
    client.app.state.jobs.stop(wait_s=5)

    wf.parent.mkdir(parents=True, exist_ok=True)
    wf.write_text(json.dumps({"segments": [{"start": 3.0, "end": 5.0, "text": "以后再说"},
                                           {"start": 1.0, "end": 2.5, "text": "干杯"}]}), encoding="utf-8")
    got = client.post(url).json()
    assert got == {"text": "乾杯\n以後再說", "lines": 2}
    assert client.get(f"/api/songs/{sid}/quickmv/lyrics?source=original").json()["whisper_ready"] is True
    # nothing sung: no lines (the page says so)
    wf.write_text(json.dumps({"segments": []}), encoding="utf-8")
    assert client.post(url).json() == {"text": "", "lines": 0}


def test_heard_route_without_audio(client):
    sid = client.post("/api/songs", json={"title": "no audio"}).json()["song_id"]
    assert client.post(f"/api/songs/{sid}/quickmv/lyrics/heard").json()["error"] == "song_has_no_audio"
