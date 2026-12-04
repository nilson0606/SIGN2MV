"""MV render on whole frames (2026-11-29): every picture of every list starts on a whole frame and a transition
draws one picture per frame it covers.

Nilson saw transitions jump at 30 fps (the whole picture) and judder a little at 60 fps. At 60 fps 16 pictures
covered the 24 frames of a 0.4 s transition, so every third frame repeated the one before. At 30 fps the lists
gave seconds (0.0333 for one frame, holds of any length), so now and then two transition pictures landed on one
frame and one was lost. Checked here on a song with many lines at uneven times, with and without motion."""
import json
import subprocess

import numpy as np
import pytest
from PIL import Image

from app.mvstudio import core
from test_lyric_align import CHORUS, VERSE, _song_with_audio, sing
from test_mv_motion import png_bytes, textured

W, H = 480, 270


def test_transition_pictures_and_frame_bounds():
    assert core.transition_steps(0.4, 60) == 24 and core.transition_steps(0.4, 30) == 12
    assert core.transition_steps(0.4) == 24
    durs = [1.37, 2.81, 0.93, 3.333, 2.05]
    for fps in (30, 60):
        b = core.frame_bounds(durs, 0.4, fps)
        assert b[0][0] == 0 and all(b[i][2] == b[i + 1][0] for i in range(len(b) - 1))
        assert all(fte - fhe == round(0.4 * fps) for _, fhe, fte in b[:-1]) and b[-1][1] == b[-1][2]
        assert all(fhe > fhs for fhs, fhe, _ in b)
        assert abs(b[-1][2] / fps - sum(durs)) <= 0.5 / fps                        # no drift over the song
        lv = core.frame_bounds(durs, 0.4, fps, transitions=False)
        assert all(fhe == fte for _, fhe, fte in lv) and abs(lv[-1][2] / fps - sum(durs)) <= 0.5 / fps


@pytest.mark.parametrize("fps", [30, 60])
def test_text_layer_goes_on_the_moving_photo_of_the_same_frame(tmp_path, fps):
    """[2026-11-29] With motion the text layer (text and vignette) is a stream of its own, put on the moving
    photos by overlay. Out of photo_chain's concat the frames came a fraction of a microsecond early at 30 fps,
    so overlay took the text layer's frame before: the first frame of each transition had the vignette twice
    (darker) and the first frame after it none (a white flash). Here through core.motion_head, as rendered."""
    import random
    w, h = 64, 36
    Image.new("RGB", (w, h), (200, 200, 200)).save(tmp_path / "hold.png")
    Image.new("RGB", (w, h), (60, 60, 60)).save(tmp_path / "tr.png")
    Image.new("RGBA", (w, h), (0, 0, 255, 255)).save(tmp_path / "text.png")
    Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(tmp_path / "empty.png")
    random.seed(1)
    rate = core.rate_line(fps)
    b = core.frame_bounds([random.uniform(1.2, 4.0) for _ in range(30)], 0.4, fps)
    pl, tl, pieces = [], [], []
    for fhs, fhe, fte in b:
        pl.append(f"file 'hold.png'\n{rate}duration {(fhe - fhs) / fps:.6f}\n")
        tl.append(f"file 'text.png'\n{rate}duration {(fhe - fhs) / fps:.6f}\n")
        pieces.append((fhs, fhe, ("zoomin", 0, fhs, max(1, fte - fhs - 1))))
        if fte > fhe:
            pl += [f"file 'tr.png'\n{rate}duration {1 / fps:.6f}\n"] * (fte - fhe)
            tl.append(f"file 'empty.png'\n{rate}duration {(fte - fhe) / fps:.6f}\n")
            pieces.append((fhe, fte, None))
    pl.append(f"file 'hold.png'\n{rate}")
    tl.append(f"file 'text.png'\n{rate}")
    (tmp_path / "p.txt").write_text("".join(pl), encoding="utf-8")
    (tmp_path / "t.txt").write_text("".join(tl), encoding="utf-8")
    flt = core.motion_head(pieces, 0.2, True, fps, 1, w, h) + ";[v0]format=rgb24[o]"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", "p.txt", "-f", "concat", "-safe", "0", "-i", "t.txt",
                          "-filter_complex", flt, "-map", "[o]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True, cwd=tmp_path).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    assert len(fr) >= b[-1][2]
    wrong = []
    for fhs, fhe, fte in b[:-1]:
        for f in range(fhe - 2, fte + 2):
            px = fr[f][h // 2, w // 2]
            if (px[2] > 150 and px[0] < 100) != (f < fhe or f >= fte):
                wrong.append((f, f - fhe, px.tolist()))
    assert not wrong, wrong[:6]


def _project(client, root):
    secs = 66
    sid, song_dir = _song_with_audio(client, root, secs)
    slug = client.post("/api/mv/project/create", json={"song_id": sid, "slug": "demo", "title": "t", "scene_count": 3}).json()["project"]["slug"]
    pdir = song_dir / "mv" / "demo"
    lines, starts, words = sing([VERSE, CHORUS, VERSE, CHORUS, VERSE, CHORUS], t0=1.37, gap=0.29, between=0.83, per_char=0.173)
    (pdir / "whisper.json").write_text(json.dumps({
        "pipeline": "vocals_v1", "duration": float(secs), "lead_requested": False,
        "audio_file": str(song_dir / "source" / "audio.wav"),
        "segments": [{"start": words[0]["start"], "end": words[-1]["end"], "text": "x", "words": words}]}), encoding="utf-8")
    res = client.post("/api/mv/paste_lyrics", json={"slug": slug, "lyrics_text": "\n".join(lines), "mode": "whisper_align"}).json()
    assert res["status"] == "ok" and len(res["project"]["timeline"]) >= 25
    for n in (1, 2, 3):
        client.post("/api/mv/upload_scene", data={"slug": slug, "scene_id": str(n)},
                    files={"file": (f"{n}.png", png_bytes(textured(n)), "image/png")})
    return slug, pdir


def _pts(lst):
    out = subprocess.run(["ffprobe", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-show_entries", "packet=pts",
                          "-of", "json"], capture_output=True, text=True, check=True).stdout
    return [int(p["pts"]) for p in json.loads(out)["packets"]]


def _listed(lst, fps):
    """(file, first frame, frames) of each picture of a concat list, from its durations; each must be whole frames."""
    out, at = [], 0
    for block in lst.read_text(encoding="utf-8").split("file '")[1:]:
        name = block.split("'")[0]
        n = None
        if "duration" in block:
            n = float(block.split("duration")[1]) * fps
            assert abs(n - round(n)) < 1e-3, (name, n)
            n = int(round(n))
        out.append((name, at, n))
        at += n or 0
    return out


def _gray(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("L").resize((W, H), Image.BILINEAR), np.float32)


@pytest.mark.parametrize("fps,motion_on", [(30, False), (60, False), (30, True), (60, True)])
def test_every_transition_picture_is_one_frame_of_its_own(client, root, monkeypatch, fps, motion_on):
    from pathlib import Path
    font_candidates = [
        *sorted(Path("/usr/share/fonts/opentype/noto").glob("NotoSansCJK-Regular.ttc")),
        Path(r"C:\Windows\Fonts\msjh.ttc"),
        Path(r"C:\Windows\Fonts\msyh.ttc"),
    ]
    cjk_font = next((p for p in font_candidates if p.exists()), None)
    if not cjk_font:
        pytest.skip("no CJK font in this environment")
    monkeypatch.setenv("SIGN2MV_MV_FONT", str(cjk_font))
    core._font.cache_clear()
    monkeypatch.setenv("SIGN2MV_FORCE_CPU", "1")
    slug, pdir = _project(client, root)
    proj = client.get(f"/api/mv/project/{slug}").json()["project"]
    proj.update(transition_mode="fixed", transition_style="slideleft", render_fps=fps, render_height=720,
                motion_enabled=motion_on, motion_mode="fixed", motion_style="pan_lr", motion_amount="strong")
    client.post("/api/mv/project/save", json=proj)
    p = core.load_project_dict(slug)
    out = core.execute_mv_render_pipeline(p)
    assert out["status"] == "ok"
    frames = pdir / "frames"
    tag = "mtrans_" if motion_on else "trans_"

    # the photo list: every picture on its own whole frame, where ffmpeg puts it too
    pics = _listed(frames / "concat.txt", fps)
    assert _pts(frames / "concat.txt") == [at for _, at, _ in pics]
    trans = [(name, at, n) for name, at, n in pics if Path(name).name.startswith(tag)]
    assert trans and all(n == 1 for _, _, n in trans)
    groups = {}
    for name, at, _ in trans:
        groups.setdefault(Path(name).name.split("_")[1], []).append(at)
    assert len(groups) >= 24
    for g in groups.values():
        assert len(g) == round(0.4 * fps) and g == list(range(g[0], g[0] + len(g)))

    # the gold strip changes with the pictures: it is empty exactly on the transition frames
    kl = _listed(frames / "karaoke_concat.txt", fps)
    assert _pts(frames / "karaoke_concat.txt") == [at for _, at, _ in kl]
    empty_frames = set()
    for name, at, n in kl:
        if name.endswith("k_empty.png") and n:
            empty_frames.update(range(at, at + n))
    tr_frames = {at for _, at, _ in trans}
    assert tr_frames <= empty_frames

    # the video: each transition picture is the frame it was listed for (not the one before or after)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", out["output_mv"], "-vf", f"scale={W}:{H}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    vid = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    band = (slice(H * 260 // 1080, H * 800 // 1080), slice(W * 100 // 1920, W * 1820 // 1920))
    tl = p["timeline"]
    checked = 0
    for key, g in groups.items():
        i = int(key)
        if tl[i].get("scene") == tl[i + 1].get("scene"):
            continue                                       # same photo: only the text fades
        names = [f"{tag}{key}_{k:02d}.png" for k in range(1, len(g) + 1)]
        imgs = [_gray(frames / nm) for nm in names]
        for k in range(1, len(g) - 1):
            errs = [np.abs(vid[g[k]][band] - imgs[j][band]).mean() for j in (k - 1, k, k + 1)]
            assert errs[1] < min(errs[0], errs[2]), (key, k, [round(e, 2) for e in errs])
        # every transition picture as bright as drawn, the first and the last too (with motion the text layer
        # once came a frame late there: darker first frame, white flash after the last)
        for k in range(len(g)):
            assert abs(vid[g[k]].mean() - imgs[k].mean()) < 2.5, (key, k, round(float(vid[g[k]].mean() - imgs[k].mean()), 1))
        for f, nb in ((g[0] - 1, g[0] - 2), (g[-1] + 1, g[-1] + 2)):
            assert abs(vid[f].mean() - vid[nb].mean()) < 2.5, (key, f - g[0], round(float(vid[f].mean() - vid[nb].mean()), 1))
        moves = [np.abs(vid[f + 1][band] - vid[f][band]).mean() for f in range(g[1], g[-2])]
        assert min(moves) > 0.3, (key, [round(m, 2) for m in moves])            # no frame repeats the one before
        checked += 1
    assert checked >= 10
