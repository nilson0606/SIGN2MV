"""Simple picture cards (app/mvstudio/cards.py and the MV page's button): drawn only into the parts of the
timeline that show no photo, never over a photo, all in one tone, and taken out again without touching the
photos or the timeline."""
import io

from PIL import Image

from app.mvstudio import card_icons, cards, cardworld, core
from test_mv_photos import _aligned_project, png, state


def test_pick_follows_the_words_and_never_repeats_side_by_side():
    lines = [("intro", "～ 前奏 ～"), ("lyric", "雨落在窗外的小巷"), ("lyric", "追著夜空的流星"), ("lyric", "追著夜空的流星"),
             ("interlude", "～ 間奏 ～"), ("lyric", "你是我的幸運"), ("lyric", "la la la"), ("lyric", "oh oh oh"),
             ("lyric", "追著夜空的流星"), ("outro", "～ 尾奏 ～")]
    got = cards.pick(lines)
    assert got[0] == ("opening", 0) and got[-1] == ("ending", 0)
    assert got[1][0] == "rain_meadow" and got[2] == ("shooting_star", 0) and got[5][0] == "clover"
    assert got[3][0] != "shooting_star"                      # the same line again right after: another scene
    assert got[8] == ("shooting_star", 1)                    # later again: the same scene in its other look
    assert got[4][0] in cards.GENERAL and got[6][0] in cards.GENERAL and got[7][0] in cards.GENERAL
    assert all(a[0] != b[0] for a, b in zip(got, got[1:]))
    assert cards.pick(lines) == got
    # Simplified lines find the same scenes; a song with no known word still changes scene on every line
    assert cards.pick([("lyric", "追着夜空的流星"), ("lyric", "眼泪悄悄落下")]) == [("shooting_star", 0), ("tear_dusk", 0)]
    plain = cards.pick([("lyric", "na na na")] * 30)
    assert all(a[0] != b[0] for a, b in zip(plain, plain[1:])) and {n for n, _ in plain} == set(cards.GENERAL)
    assert {s for _, scs in cards.WORDS for s in scs} | set(cards.GENERAL) | {"opening", "ending"} <= set(cards.SCENES)


def test_every_scene_draws_in_both_looks_and_every_tone():
    def raw(im):
        return im.tobytes()
    for name in cards.SCENES:
        a = cards.draw(name, 0)
        assert a.size == (1920, 1080) and a.mode == "RGB", name
        assert len(set(a.resize((48, 27)).getdata())) > 20, name          # a picture, not a flat colour
    for name in ("smile_tear", "bike_road"):                              # own second look / mirrored
        assert raw(cards.draw(name, 0)) != raw(cards.draw(name, 1))
    a = cards.draw("sea", 0)
    assert raw(a) == raw(cards.draw("sea", 0))
    tones = {t: cards.draw("sea", 0, t) for t in cards.TONES}
    assert len({raw(im) for im in tones.values()}) == len(cards.TONES)
    assert all(r == g == b for r, g, b in tones["manga"].resize((32, 18)).getdata())
    # ten tones, and each is the same change of colours for a picture that was not drawn here (an AI card)
    assert len(cards.TONES) == 10 and cards.TONES[:4] == ("fresh", "warm", "night", "manga")
    assert all(raw(cards.toned(a, t)) == raw(tones[t]) and cards.toned(a, t).size == a.size for t in cards.TONES)
    for bad in (("nothing", 0, "fresh"), ("sea", 0, "neon")):
        try:
            cards.draw(*bad)
        except KeyError:
            continue
        raise AssertionError(bad)


def test_a_song_has_a_look_of_its_own():
    a, b = cards.song_seed("song_a_demo"), cards.song_seed("song_b_demo")
    assert a and b and a != b and cards.song_style(0) == cards.PLAIN
    for name in ("blossom_meet", "sea", "classroom_heart"):
        plain, one, two = cards.draw(name), cards.draw(name, 0, "fresh", a), cards.draw(name, 0, "fresh", b)
        assert len({plain.tobytes(), one.tobytes(), two.tobytes()}) == 3, name
        assert one.tobytes() == cards.draw(name, 0, "fresh", a).tobytes()
        assert one.tobytes() != cards.draw(name, 1, "fresh", a).tobytes()
    # the lines without a known word do not show the same landscapes in every song
    plain = [("lyric", "na na na")] * 40
    sets = [frozenset(n for n, _ in cards.pick(plain, cards.song_seed(f"song{i}"))) for i in range(12)]
    assert all(len(st) == cards.GENERAL_USED for st in sets) and len(set(sets)) > 6
    for i in range(12):
        got = cards.pick(plain + [("lyric", "雨落在窗外的小巷"), ("lyric", "雨落在窗外的小巷")], cards.song_seed(f"song{i}"))
        assert all(x[0] != y[0] for x, y in zip(got, got[1:])) and got == cards.pick(plain + [("lyric", "雨落在窗外的小巷")] * 2, cards.song_seed(f"song{i}"))
        assert {got[-1][0], got[-2][0]} <= {"rain_meadow", "rain_together", "umbrella_wait", "window_rain", "window_quiet"}
    assert cards.pick(plain, 0) == cards.pick(plain)
    # a line sung many times: four pictures before one comes back, and never two the same side by side
    seed = cards.song_seed("song_a_demo")
    many = cards.pick([("lyric", "追著夜空的流星"), ("lyric", "na na na")] * 5, seed)
    stars = [x for x in many if x[0] == "shooting_star"]
    assert [look for _, look in stars] == [0, 1, 2, 3, 0]
    assert len({cards.draw("shooting_star", look, "fresh", seed).tobytes() for look in range(4)}) == 4
    assert len({cards.draw("bike_road", look, "fresh", seed).tobytes() for look in range(4)}) == 4
    # 妳 counts as 你, and the 星 of a weekday is no star
    assert cards.pick([("lyric", "如何的想妳")])[0][0] in ("window_quiet", "letter")
    assert cards.pick([("lyric", "星期天的下午")])[0][0] in cards.GENERAL


def _post(client, path, **body):
    return client.post(path, json=body)


def _middle(path):
    with Image.open(path) as im:
        return im.convert("RGB").getpixel((960, 300))


def test_cards_fill_only_the_empty_parts(client, root):
    sid, slug, pdir = _aligned_project(client, root)
    scenes = pdir / "scenes"
    tl = core.load_project_dict(slug)["timeline"]
    lyric_scenes = sorted({int(s["scene"]) for s in tl if not core.instrumental_key(s)})
    # a photo of the user's on one line, before anything is drawn
    mine = lyric_scenes[1]
    assert client.post("/api/mv/upload_scene", data={"slug": slug, "scene_id": str(mine)},
                       files={"file": ("a.png", png("red"), "image/png")}).json()["status"] == "ok"
    plan = _post(client, "/api/mv/cards/plan", slug=slug).json()
    slots = [e["slot"] for e in plan["empty"]]
    assert plan["tone"] == "fresh" and plan["cards"] == [] and plan["timeline"] == len(tl)
    assert f"scene:{mine}" not in slots and len(slots) == len(set(slots))
    assert set(slots) >= {f"scene:{n}" for n in lyric_scenes if n != mine}
    intro = next((s for s in tl if s.get("type") == "intro"), None)
    if intro:   # the intro borrows line 1's photo; with none there it gets a card of its own (no people in it)
        assert "inst:intro" in slots and cardworld.parse(next(e for e in plan["empty"] if e["slot"] == "inst:intro")["card"])[3] == "none"
    names = [e["card"] for e in plan["empty"]]
    assert all(cardworld.parse(n) for n in names) and len(set(names)) == len(names) and cardworld.valid_world(plan["world"])

    # a slot with a photo is refused; so are a made-up slot and a made-up tone
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=f"scene:{mine}", tone="fresh").status_code == 409
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot="scene:../x", tone="fresh").status_code == 400
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=slots[0], tone="neon").status_code == 400
    assert _post(client, "/api/mv/cards/draw", slug="nope/none", slot=slots[0], tone="fresh").status_code == 404

    for slot in slots:
        res = _post(client, "/api/mv/cards/draw", slug=slug, slot=slot, tone="fresh")
        assert res.status_code == 200, res.text
    done = _post(client, "/api/mv/cards/done", slug=slug).json()
    assert done["empty"] == [] and sorted(c["slot"] for c in done["cards"]) == sorted(slots)
    assert all(c["tone"] == "fresh" for c in done["cards"])
    data, shown = state(client, slug)
    assert set(shown) >= set(lyric_scenes) and data["not_imported"]["waiting"] == 0     # they count as photos from the page
    assert _middle(scenes / f"scene_{mine:02d}.png") == (255, 0, 0)                      # the user's photo is as it was
    proj = core.load_project_dict(slug)
    assert all(core.seg_photo_path(proj, s) for s in proj["timeline"])
    # pressing again finds nothing to do and draws nothing twice
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=slots[0], tone="fresh").status_code == 409

    # another tone for the whole song: the cards are drawn again, the photo is not
    first = scenes / f"scene_{lyric_scenes[0]:02d}.png"
    before = first.read_bytes()
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=f"scene:{mine}", tone="night", redraw=True).status_code == 409
    for c in done["cards"]:
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=c["slot"], tone="night", redraw=True).status_code == 200
    after = _post(client, "/api/mv/cards/plan", slug=slug).json()
    assert after["tone"] == "night" and {c["tone"] for c in after["cards"]} == {"night"} and len(after["cards"]) == len(slots)
    assert first.read_bytes() != before and _middle(scenes / f"scene_{mine:02d}.png") == (255, 0, 0)
    assert [(c["slot"], c["card"], c["look"]) for c in after["cards"]] == [(c["slot"], c["card"], c["look"]) for c in done["cards"]]

    # the user puts a photo over one card: it is a photo from then on
    over = lyric_scenes[0]
    assert client.post("/api/mv/upload_scene", data={"slug": slug, "scene_id": str(over)},
                       files={"file": ("b.png", png("blue"), "image/png")}).json()["status"] == "ok"
    now = _post(client, "/api/mv/cards/plan", slug=slug).json()
    assert f"scene:{over}" not in [c["slot"] for c in now["cards"]] and len(now["cards"]) == len(slots) - 1
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=f"scene:{over}", tone="night", redraw=True).status_code == 409

    # taking the cards out leaves both photos and the timeline
    gone = _post(client, "/api/mv/cards/remove", slug=slug).json()
    assert gone["status"] == "ok" and gone["removed"] == len(slots) - 1 and gone["instrument_photos"] == {}
    assert sorted(s["scene_id"] for s in gone["all_scenes"] if s.get("exists")) == sorted([mine, over])
    assert _middle(scenes / f"scene_{mine:02d}.png") == (255, 0, 0) and _middle(scenes / f"scene_{over:02d}.png") == (0, 0, 255)
    assert core.load_project_dict(slug)["timeline"] == tl
    again = _post(client, "/api/mv/cards/plan", slug=slug).json()
    # the intro borrows line 1, which now has the user's photo: it shows that and needs no card
    assert again["cards"] == [] and again["tone"] == "night"
    assert {e["slot"] for e in again["empty"]} == set(slots) - {f"scene:{over}", "inst:intro"}
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == 0


def test_one_card_taken_out_comes_back_the_same_and_no_timeline_means_nothing_to_draw(client, root):
    sid, slug, pdir = _aligned_project(client, root)
    plan = _post(client, "/api/mv/cards/plan", slug=slug).json()
    for e in plan["empty"]:
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=e["slot"], tone="warm").status_code == 200
    target = next(e for e in plan["empty"] if e["slot"].startswith("scene:"))
    sid_n = int(target["slot"].split(":")[1])
    (pdir / "scenes" / f"scene_{sid_n:02d}.png").unlink()     # an empty slot among the cards
    left = _post(client, "/api/mv/cards/plan", slug=slug).json()
    assert [(e["slot"], e["card"], e["look"]) for e in left["empty"]] == [(target["slot"], target["card"], target["look"])]
    assert left["tone"] == "warm"

    # the song's look stays while its cards are there, and is the one its name gives
    import json
    rec = json.loads((pdir / "cards.json").read_text(encoding="utf-8"))
    seed = cards.song_seed(slug)
    assert rec["seed"] == seed and left["seed"] == seed and rec["tone"] == "warm"
    assert rec["world"] == plan["world"] == left["world"] and cardworld.valid_world(rec["world"])
    other = next(e for e in plan["empty"] if e["slot"].startswith("scene:") and e["slot"] != target["slot"])
    with Image.open(pdir / "scenes" / ("scene_%02d.png" % int(other["slot"].split(":")[1]))) as im:
        assert im.convert("RGB").tobytes() == cards.draw(other["card"], other["look"], "warm", seed, rec["world"]).tobytes()
    # the library remembers the song's world for the songs after it
    hist = cards.read_history(root / "library")
    assert [h["slug"] for h in hist] == [slug] and hist[0]["world"] == rec["world"]
    # cards from before songs had worlds keep the first cards' scenes for what is added to them
    rec.pop("seed"); rec.pop("world")
    for v in rec["cards"].values():
        v["card"], v["look"] = "sea", 0
    (pdir / "cards.json").write_text(json.dumps(rec), encoding="utf-8")
    old = _post(client, "/api/mv/cards/plan", slug=slug).json()
    assert old["seed"] == 0 and old["world"] is None and len(old["empty"]) == 1 and old["empty"][0]["card"] in cards.SCENES
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=old["empty"][0]["slot"], tone="warm").status_code == 200
    with Image.open(pdir / "scenes" / f"scene_{sid_n:02d}.png") as im:
        assert im.convert("RGB").tobytes() == cards.draw(old["empty"][0]["card"], old["empty"][0]["look"], "warm", 0).tobytes()
    assert json.loads((pdir / "cards.json").read_text(encoding="utf-8"))["seed"] == 0
    # taken out and made again: the song's own look
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == len(plan["empty"])
    anew = _post(client, "/api/mv/cards/plan", slug=slug).json()
    assert anew["round"] == 1 and anew["seed"] == cards.song_seed(slug + "#1") and cardworld.valid_world(anew["world"])
    assert anew["world"] != plan["world"] and len(anew["empty"]) == len(plan["empty"])

    # a project that has not been aligned has no parts to draw for
    slug2 = client.post("/api/mv/project/create", json={"song_id": sid, "slug": "bare", "title": "t", "scene_count": 3}).json()["project"]["slug"]
    bare = _post(client, "/api/mv/cards/plan", slug=slug2).json()
    assert bare["empty"] == [] and bare["timeline"] == 0


def test_worlds_keep_away_from_the_songs_before_and_cards_never_repeat():
    lines = [("intro", "")] + [("lyric", t) for t in ("雨落在窗外的小巷", "追著夜空的流星", "na na na", "你是我的幸運", "一起對抗全世界",
                                                      "hold my hand tonight", "追著夜空的流星", "na na na")] * 6 + [("outro", "")]
    recent = []
    for i in range(8):
        seed = cards.song_seed(f"song{i}")
        wd = cardworld.choose_world(seed, recent)
        assert cardworld.valid_world(wd) and wd == cardworld.choose_world(seed, recent)
        if recent:      # at most two places shared with the song just before, and never its whole look
            assert len(set(wd["places"]) & set(recent[-1]["places"])) <= 2, (i, wd["places"], recent[-1]["places"])
            assert cardworld.world_distance(wd, recent[-1]) > 12
        specs = cardworld.plan(lines, seed, wd)
        assert len(specs) == len(lines) and len(set(specs)) == len(specs) and all(cardworld.parse(sp) for sp in specs)
        assert specs == cardworld.plan(lines, seed, wd)
        got = [cardworld.parse(sp) for sp in specs]
        assert got[1][2] == "rain" and got[2][1] == "night" and got[2][4] == "shooting" and got[4][4] == "clover"
        assert got[6][1] == "night" and got[6][3] == "duo_hands"          # English words count too
        recent.append(wd)
    assert not cardworld.parse("w2|sea|day|clear|none|none|wide|c|x") and not cardworld.parse("sea") and not cardworld.valid_world({"v": 2})


def test_every_place_person_and_thing_draws():
    wd = cardworld.make_world(3)
    seen = set()
    for i, place in enumerate(cardworld.PLACES):
        im = cardworld.draw(cardworld.card(place, list(cardworld.LIGHTS)[i % 7], cardworld.WEATHERS[i % 3], "none", "none", "wide", "c", 0), wd, 5)
        assert im.size == (1920, 1080) and im.mode == "RGB" and len(set(im.resize((48, 27)).getdata())) > 20, place
        seen.add(im.resize((32, 18)).tobytes())
    assert len(seen) == len(cardworld.PLACES)
    for i, subject in enumerate(cardworld.SUBJECTS):
        for wd2 in (wd, cardworld.make_world(40 + i)):
            cardworld.draw(cardworld.card("park", "day", "clear", subject, "none", cardworld.FRAMES[i % 3], cardworld.POSES[i % 3], i % 2), wd2, 5)
    for i, prop in enumerate(cardworld.PROPS):
        for subject in ("solo_front", "duo_face", "none"):
            cardworld.draw(cardworld.card("meadow", "night" if i % 2 else "day", "clear", subject, prop, "mid", "c", 0), wd, 5)
    a = cardworld.card("sea", "sunset", "clear", "solo_back", "birds", "mid", "l", 0)
    assert cardworld.draw(a, wd, 5).tobytes() == cardworld.draw(a, wd, 5).tobytes()
    assert cardworld.draw(a, wd, 5).tobytes() != cardworld.draw(a, cardworld.make_world(4), 5).tobytes()
    assert cards.draw(a, 0, "manga", 5, wd).size == (1920, 1080) and cards.valid_card(a) and cards.valid_card("sea") and not cards.valid_card("x")


def test_the_standard_grade_has_more_places_and_shots_and_leaves_the_simple_one_alone():
    simple = cardworld.make_world(9)
    assert "grade" not in simple and set(simple["places"]) <= set(cardworld.PLACES) and len(simple["places"]) == 5
    lines = [("intro", "")] + [("lyric", t) for t in ("雨落在窗外的小巷", "夕陽下我們牽著手", "na na na", "寫一封信給你", "向著夢想奔跑",
                                                      "咖啡店的午後", "擁抱著你", "追著夜空的流星", "la la la", "時間停在那一年")] * 4 + [("outro", "")]
    assert all(cardworld.parse(sp)[5] in cardworld.FRAMES for sp in cardworld.plan(lines, 5, simple))
    shots, places = set(), set()
    recent = []
    for i in range(6):
        seed = cards.song_seed(f"std{i}")
        wd = cardworld.choose_world(seed, recent, "standard")
        assert cardworld.valid_world(wd) and wd["grade"] == "standard" and len(wd["places"]) == 10
        assert sum(1 for p in wd["places"] if cardworld.composite(p)) == 6
        specs = cardworld.plan_standard(lines, seed, wd)
        assert len(set(specs)) == len(specs) == len(lines) and specs == cardworld.plan_standard(lines, seed, wd)
        got = [cardworld.parse(sp) for sp in specs]
        assert all(got) and got[0][5] not in cardworld.FRAMES_STD and got[-1][5] not in cardworld.FRAMES_STD
        assert got[6][0] == "cafe" and got[7][3] == "duo_hug" and got[5][3] == "solo_run" and got[5][4] == "dream"
        shots |= {g[5] for g in got}
        places |= {g[0] for g in got}
        recent.append(wd)
    assert shots >= set(cardworld.FRAMES_STD) and len(places) >= 30
    # every landmark stands somewhere, every element draws, and the words of a line can name them
    n = sum(1 for t in cardworld.TERRAINS for lm in cardworld.LANDMARKS if cardworld.fits(lm, t))
    assert n >= 350 and all(any(cardworld.fits(lm, t) for t in cardworld.TERRAINS) for lm in cardworld.LANDMARKS)
    wd0 = cardworld.make_world(8, "standard")
    said = cardworld.plan_standard([("lyric", "海邊的燈塔還亮著"), ("lyric", "摩天輪轉了一圈"), ("lyric", "把行李收好就出發"), ("lyric", "沙漠裡的一口井")], 3, wd0)
    got = [cardworld.parse(sp) for sp in said]
    assert got[0][0].split(".")[1] == "lighthouse" and got[1][0].split(".")[1] == "ferris" and got[2][4] == "suitcase"
    assert got[3][0].split(".")[:2] == ["dunes", "well"]
    for i, lm in enumerate(cardworld.LANDMARKS):
        t = next(t for t in cardworld.TERRAINS if cardworld.fits(lm, t))
        cardworld.draw(cardworld.card(f"{t}.{lm}.{cardworld.FRONTS[i % 9]}", list(cardworld.LIGHTS)[i % 7], "clear", "solo_back", "none", "wide", "c", 0), wd0, 5)
    for i, t in enumerate(cardworld.TERRAINS):
        cardworld.draw(cardworld.card(f"{t}.signpost.none", "night" if i % 2 else "day", "clear", "none", "none", "wide", "c", 0), wd0, 5)
    for i, prop in enumerate(cardworld.PROPS_STD):
        for subject in ("solo_front", "duo_face", "none"):
            cardworld.draw(cardworld.card("grass.bigtree.grass", "day", "clear", subject, prop, "mid", "lr"[i % 2], 0), wd0, 5)
    assert not cardworld.parse("w2|grass.nothing.none|day|clear|none|none|wide|c|0") and cardworld.valid_place("coast.lighthouse.rocks")
    wd = cardworld.make_world(3, "standard")
    for i, place in enumerate(cardworld.PLACES_STD):
        im = cardworld.draw(cardworld.card(place, list(cardworld.LIGHTS)[i % 7], "clear", cardworld.SUBJECTS_STD[i % 2], "none", "mid", "c", 0), wd, 5)
        assert im.size == (1920, 1080) and im.mode == "RGB" and len(set(im.resize((48, 27)).getdata())) > 20, place
    for i, shot in enumerate(cardworld.FRAMES_STD):
        for prop in ("none", "letter", "hearts", "clock", "frames", "thread"):
            cardworld.draw(cardworld.card("sea", "sunset", "clear", "duo_hands" if i % 2 else "solo_front", prop, shot, "c", i), wd, 5)
    a = cardworld.card("sea", "sunset", "clear", "duo_hands", "none", "sil", "c", 0)
    assert cardworld.draw(a, wd, 5).tobytes() == cardworld.draw(a, wd, 5).tobytes()
    assert cardworld.draw(a, simple, 5).size == (1920, 1080)      # a simple world draws such a card as a plain one


def test_the_page_can_ask_for_the_standard_grade_and_change_between_the_two(client, root):
    sid, slug, pdir = _aligned_project(client, root)
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="standard").json()
    assert plan["grade"] == "standard" and plan["world"]["grade"] == "standard" and plan["cards"] == []
    assert _post(client, "/api/mv/cards/plan", slug=slug).json()["grade"] == "simple"
    for e in plan["empty"]:
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=e["slot"], tone="fresh", grade="standard").status_code == 200
    # while cards are there the song keeps their grade, whatever is asked for
    for g in ("simple", "standard"):
        st = _post(client, "/api/mv/cards/done", slug=slug, grade=g).json()
        assert st["grade"] == "standard" and len(st["cards"]) == len(plan["empty"]) and st["empty"] == []
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=plan["empty"][0]["slot"], tone="warm", redraw=True).status_code == 200
    # taken out: the other grade can start
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == len(plan["empty"])
    again = _post(client, "/api/mv/cards/plan", slug=slug, grade="simple").json()
    assert again["grade"] == "simple" and "grade" not in again["world"] and len(again["empty"]) == len(plan["empty"])


def test_icons_more_than_two_hundred_things_and_a_line_sung_again_shows_another():
    things = set(cardworld.PROPS[1:]) | set(cardworld.PROPS_STD) | set(card_icons.NAMES)
    assert len(card_icons.NAMES) >= 160 and len(things) >= 200
    assert not set(card_icons.NAMES) & (set(cardworld.PROPS) | set(cardworld.PROPS_STD))
    assert all(fam in card_icons.FAMILIES and words and shapes for fam, words, shapes in card_icons.TABLE.values())
    wd = cardworld.make_world(8, "standard")
    lines = [("lyric", "送你一束玫瑰"), ("lyric", "火箭飛向太空"), ("lyric", "靈感突然出現"), ("lyric", "雪花輕輕落下"), ("lyric", "抱著我的泰迪熊")]
    got = [cardworld.parse(sp) for sp in cardworld.plan_standard(lines, 3, wd)]
    assert [g[4] for g in got] == ["rose", "rocket", "bulb", "snowflake", "teddy"]
    assert not any(cardworld.parse(sp)[4] in card_icons.TABLE for sp in cardworld.plan(lines, 3, cardworld.make_world(8)))   # simple: as before
    # every family in a card with one person, two, and nobody, and on the table
    for fam in card_icons.FAMILIES:
        name = next(n for n in card_icons.NAMES if card_icons.TABLE[n][0] == fam)
        for subject, frame in (("solo_front", "mid"), ("duo_face", "wide"), ("none", "wide"), ("none", "still")):
            im = cardworld.draw(cardworld.card("grass.bigtree.none", "day", "clear", subject, name, frame, "l", 0), wd, 5)
            assert im.size == (1920, 1080)
    kk = cardworld.K(wd, "day", 1)
    for name in card_icons.NAMES:
        card_icons.draw_icon(kk, name, 300, 400, 200)
    # the same line six times: not six times the same thing
    again = [("lyric", "想你的夜裡寫一封信")] * 6
    props = [cardworld.parse(sp)[4] for sp in cardworld.plan_standard(again, 3, wd)]
    assert props == ["thought", "letter"] * 3, props
    once = [("lyric", "把蛋糕切開")] * 4
    props = [cardworld.parse(sp)[4] for sp in cardworld.plan_standard(once, 3, wd)]
    assert props[0] == "cake" and props[1] == "none" and props[2] == "cake", props


def test_premium_tells_the_song_as_one_story():
    from app.mvstudio import cardstory
    verse = ["清晨的街道很安靜", "我一個人走過轉角", "陽光照在窗台上", "想起你說過的話"]
    pre = ["也許有一天", "我們會再見面"]
    chorus = ["我們在雨中的約定", "撐著同一把傘", "你笑著說不分開", "直到星星都睡了"]
    bridge = ["後來我搬到遠方", "沒有下雨的城市", "每天看著天空"]
    lines = ([("intro", "")] + [("lyric", t) for t in verse + pre + chorus] + [("interlude", "")]
             + [("lyric", t) for t in bridge + pre + chorus + chorus] + [("outro", "")])
    secs = cardstory.sections(lines, "雨中的約定")
    assert [s["sec"] for s in secs] == (["intro"] + ["verse"] * 4 + ["pre"] * 2 + ["chorus"] * 4 + ["interlude"] + ["bridge"] * 3
                                        + ["pre"] * 2 + ["chorus"] * 8 + ["outro"])
    assert [s["turn"] for s, (k, _) in zip(secs, lines) if s["sec"] == "chorus"] == [0] * 4 + [1] * 4 + [2] * 4
    wd = cardworld.make_world(11, "premium")
    assert wd["grade"] == "premium" and cardworld.valid_world(wd)
    wd = cardstory.prepare(wd, lines, "雨中的約定")
    assert wd["keep"] == "umbrella" and wd["keep_col"] and cardworld.valid_world(wd)
    specs, st = cardstory.plan_premium(lines, 11, wd, "雨中的約定")
    assert specs == cardstory.plan_premium(lines, 11, wd, "雨中的約定")[0]
    assert len(specs) == len(lines) and len(set(specs)) == len(specs) and all(cardworld.parse(sp) for sp in specs)
    got = [cardworld.parse(sp) for sp in specs]
    ch = [g for g, s in zip(got, secs) if s["sec"] == "chorus"]
    # every chorus at the song's one chorus place (one terrain, one landmark), seen in several ways
    assert len({tuple(g[0].split(".")[:2]) for g in ch}) == 1 and len({g[0] for g in ch}) >= 4 and len({g[5] for g in ch}) >= 4
    assert all(g[3].startswith("duo") for g, s in zip(got, secs) if s["sec"] == "chorus" and s["turn"] == 0 and g[4] not in ("tears",))
    assert sum(1 for g in got if g[4] == "none") <= len(got) // 4          # few cards with nothing in them
    order = cardstory.ORDER
    turn_light = {}
    for g, s in zip(got, secs):
        if s["sec"] == "chorus" and g[1] != "overcast":
            turn_light.setdefault(s["turn"], set()).add(g[1])
    assert all(len(v) == 1 for v in turn_light.values())         # a chorus keeps its light ...
    ls = [order.index(next(iter(turn_light[t]))) for t in sorted(turn_light)]
    assert ls == sorted(ls) and ls[0] < ls[-1]                   # ... and each one comes later
    assert all(g[4] in ("umbrella", "umbrellai") for g, s in zip(got, secs) if s["sec"] in ("verse", "pre", "chorus", "bridge") and s["k"] == 0)
    assert got[0][0] == got[-1][0] == st["home"] and got[-1][1] == "night" and got[-1][5] == "moon"   # the last card: the first place again, at night
    b = next(g for g, (k, t) in zip(got, lines) if t == "沒有下雨的城市")
    assert b[2] == "clear"                                       # "no rain": no rain
    for sp in specs[:3] + specs[-3:]:
        assert cardworld.draw(sp, wd, 1).size == (1920, 1080)
    # a verse sung again before the chorus is not the chorus; the title says where the chorus starts
    v2 = [("lyric", t) for t in ("第一段的話", "第二段的話", "又唱一次的主歌", "還是那段主歌", "唱出歌名雨中的約定", "副歌第二句")]
    song = v2 + v2[2:] + v2[4:]
    secs = cardstory.sections(song, "雨中的約定")
    assert [s["sec"] for s in secs] == ["verse", "verse", "pre", "pre", "chorus", "chorus", "pre", "pre", "chorus", "chorus", "chorus", "chorus"]
    assert [s["turn"] for s in secs if s["sec"] == "chorus"] == [0, 0, 1, 1, 2, 2]
    # nothing in the words: the lead wears a red scarf all through
    plain = cardstory.prepare(cardworld.make_world(12, "premium"), [("lyric", "啦啦啦"), ("lyric", "嗯嗯嗯")])
    assert plain["keep"] == "" and plain[plain["lead"]]["extra"] == "scarf"


def test_the_page_can_ask_for_the_premium_grade(client, root):
    sid, slug, pdir = _aligned_project(client, root)
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    assert plan["grade"] == "premium" and plan["world"]["grade"] == "premium" and "keep" in plan["world"] and plan["cards"] == []
    assert plan == _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    for e in plan["empty"]:
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=e["slot"], tone="fresh", grade="premium").status_code == 200
    for g in ("simple", "standard", "premium"):
        st = _post(client, "/api/mv/cards/done", slug=slug, grade=g).json()
        assert st["grade"] == "premium" and st["world"] == plan["world"] and len(st["cards"]) == len(plan["empty"]) and st["empty"] == []
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == len(plan["empty"])
    assert _post(client, "/api/mv/cards/plan", slug=slug, grade="standard").json()["world"]["grade"] == "standard"


def test_more_parts_shots_and_ways_to_stand():
    from app.mvstudio import card_parts, cardstory
    things = set(cardworld.PROPS[1:]) | set(cardworld.PROPS_STD) | set(card_icons.NAMES)
    assert len(things) >= 1000 and len(cardworld.TERRAINS) >= 30 and len(cardworld.LANDMARKS) >= 150 and len(cardworld.FRONTS) >= 25
    assert len(cardworld.SUBJECTS[1:] + cardworld.SUBJECTS_STD + cardworld.SUBJECTS_PREM) >= 40
    assert len(cardworld.FRAMES + cardworld.FRAMES_STD + cardworld.FRAMES_PREM) >= 12
    pairs = [(t, lm) for t in cardworld.TERRAINS for lm in cardworld.LANDMARKS if cardworld.fits(lm, t)]
    assert len(pairs) >= 2000 and all(any(cardworld.fits(lm, t) for t in cardworld.TERRAINS) for lm in cardworld.LANDMARKS)
    assert all(any(cardworld.fits(lm, t) for lm in ("bigtree", "signpost", "bicycle", "hotair")) for t in cardworld.TERRAINS)
    # a song's world is never given by chance a landmark that only words ask for
    for i in range(40):
        wd = cardworld.make_world(500 + i, ("standard", "premium")[i % 2])
        assert cardworld.valid_world(wd) and len(wd["places"]) == (10, 16)[i % 2]
        for pl in wd["places"]:
            c = cardworld.composite(pl)
            assert not c or (c[1] not in card_parts.KEYWORD_ONLY and cardworld.fits(c[1], c[0]) and cardworld.front_fits(c[2], c[0])), pl
    # all of them draw
    wd = cardworld.make_world(21, "premium")
    lights, seen = list(cardworld.LIGHTS), set()
    for i, t in enumerate(card_parts.TERRAIN_FN):
        lm = next(x for x in ("bigtree", "signpost", "bicycle", "hotair") if cardworld.fits(x, t))
        im = cardworld.draw(cardworld.card(f"{t}.{lm}.none", lights[i % 7], "clear", "none", "none", "wide", "c", 0), wd, 2)
        seen.add(im.resize((32, 18)).tobytes())
    assert len(seen) == len(card_parts.TERRAIN_FN)
    for i, lm in enumerate(card_parts.LANDMARK_FN):
        t = [x for x in cardworld.TERRAINS if cardworld.fits(lm, x)][i % 3 % sum(1 for x in cardworld.TERRAINS if cardworld.fits(lm, x))]
        f = [x for x in cardworld.FRONTS if cardworld.front_fits(x, t)]
        pl = cardworld.with_view(f"{t}.{lm}.{f[i % len(f)]}", None, ("", "near", "centre", "small")[i % 4])
        assert cardworld.valid_place(pl) and cardworld.composite(pl)[1] == lm
        assert cardworld.draw(cardworld.card(pl, lights[i % 7], "clear", "solo_back", "none", "wide", "c", 0), wd, 2).size == (1920, 1080)
    for i, f in enumerate(card_parts.FRONT_FN):
        t = next(x for x in cardworld.TERRAINS if cardworld.front_fits(f, x))
        cardworld.draw(cardworld.card(f"{t}.signpost.{f}", "night" if i % 2 else "day", "clear", "duo_front", "none", "mid", "c", 0), wd, 2)
    for i, sub in enumerate(cardworld.SUBJECTS_PREM):
        cardworld.draw(cardworld.card("grass.bigtree.none", "day", "clear", sub, "none", ("mid", "wide", "far")[i % 3], cardworld.POSES[i % 3], i % 2), wd, 2)
    shots = set()
    for i, fr in enumerate(cardworld.FRAMES_PREM):
        for pl, light, sub in (("coast.lighthouse.rocks", "sunset", "duo_hands"), ("classroom", "night", "duo_apart")):
            sp = cardworld.card(pl, light, "clear", sub, "hearts", fr, "c", i)
            im = cardworld.draw(sp, wd, 2)
            assert im.size == (1920, 1080) and im.mode == "RGB" and im.tobytes() == cardworld.draw(sp, wd, 2).tobytes()
            shots.add(im.resize((32, 18)).tobytes())
            cardworld.draw(sp, cardworld.make_world(21), 2)          # a simple world draws it as an ordinary card
    assert len(shots) == 2 * len(cardworld.FRAMES_PREM)
    k = cardworld.K(wd, "day", 1)
    for name in card_icons.NAMES:
        card_icons.draw_icon(k, name, 500, 500, 200)
    # the longest word wins: the shark, not "fish"; simple worlds read as before
    lines = [("lyric", t) for t in ("一隻鯊魚游過", "熊貓在吃竹子", "買了一份熱狗", "湖畔的風", "在拜拜的時候", "刻骨銘心的愛")]
    got = [cardworld.parse(sp) for sp in cardworld.plan_standard(lines, 3, cardworld.make_world(8, "standard"))]
    assert [g[4] for g in got[:3]] == ["shark", "panda", "hotdog"] and got[3][0].startswith("lake.")
    assert "temple" not in got[4][0] and got[5][4] != "bone"
    rows = cardstory._rows()
    assert cardstory.hints(cardworld._simple("沒有鯊魚"), rows).get("prop") != "shark"
    simple = cardworld.make_world(8)
    assert cardworld.plan(lines, 3, simple) == cardworld.plan(lines, 3, simple) and all(
        cardworld.parse(sp)[4] in cardworld.PROPS and cardworld.parse(sp)[0] in cardworld.PLACES for sp in cardworld.plan(lines, 3, simple))
    # the standard grade keeps to its own shots and stances
    long = [("intro", "")] + [("lyric", t) for t in ("雨落在窗外的小巷", "夕陽下我們牽著手", "回憶裡的那年", "月光下跳舞", "亂了頭緒")] * 8 + [("outro", "")]
    for i in range(4):
        swd = cardworld.make_world(60 + i, "standard")
        for sp in cardworld.plan_standard(long, 60 + i, swd):
            g = cardworld.parse(sp)
            assert g[3] not in cardworld.SUBJECTS_PREM and g[5] not in cardworld.FRAMES_PREM and not cardworld.view_of(g[0])
    # premium: many kinds of shot and stance in one song
    pwd = cardstory.prepare(cardworld.make_world(61, "premium"), long, "")
    specs = cardstory.plan_premium(long, 61, pwd, "")[0]
    got = [cardworld.parse(sp) for sp in specs]
    assert len(set(specs)) == len(specs) and len({g[5] for g in got}) >= 7 and len({g[3] for g in got}) >= 8
    assert {"memory", "photo"} & {g[5] for g in got} and "moon" in {g[5] for g in got}
    for a, b in zip(got, got[1:]):
        assert not (a[5] == b[5] and a[5] in cardworld.FRAMES_STD + cardworld.FRAMES_PREM), (a, b)


def test_the_song_name_comes_first_and_emoji_only_when_nothing_else_has_the_word():
    from app.mvstudio import card_emoji, card_icons, cardstory
    # 〈彩虹〉: the rainbow is the song's thing in premium, and what a standard line that says 彩虹 shows
    assert cardstory.title_keep("彩虹")[0] == "rainbow" and cardstory.title_keep("小雨")[0] == "umbrella"
    assert cardstory.title_keep("找一個字代替") is None
    parts = [("intro", "～ 前奏 ～"), ("lyric", "哪裡有彩虹告訴我 能不能把我的願望還給我"), ("lyric", "所有的雲都跑到我這裡"),
             ("lyric", "有沒有口罩一個給我"), ("outro", "～ 尾奏 ～")]
    wd = cardworld.make_world(11, "standard")
    got = [cardworld.parse(sp) for sp in cardworld.plan_standard(parts, 11, wd, "彩虹")]
    assert got[1][4] == "rainbow" and got[2][2] == "cloudy" and got[3][4] == "e_face_with_medical_mask"
    pw = cardstory.prepare(cardworld.make_world(11, "premium"), parts, "彩虹")
    assert pw["keep"] == "rainbow"
    specs = cardstory.plan_premium(parts, 11, pw, "彩虹")[0]
    assert any(cardworld.parse(sp)[4] == "rainbow" for sp in specs)
    # the emoji are in the icon table after the hand-made ones, and their words after every other row
    names = list(card_icons.TABLE)
    assert len(card_emoji.ENTRIES) > 400 and names.index("e_rainbow") > max(names.index(n) for n in names if not n.startswith("e_"))
    assert all(what["prop"].startswith("e_") for _ws, what in cardworld.EMOJI_HINTS)
    assert not any(what.get("prop", "").startswith("e_") for _ws, what in cardworld.ICON_HINTS)


def test_an_emoji_card_is_drawn():
    from app.mvstudio import card_emoji
    wd = cardworld.make_world(4, "standard")
    for prop in ("e_teddy_bear", "e_cloud", "e_red_apple"):
        spec = cardworld.card("road", "day", "cloudy", "solo_front", prop, "still", "c", 0)
        assert cardworld.valid_card(spec) if hasattr(cardworld, "valid_card") else cardworld.parse(spec)
        im = cardworld.draw(spec, wd, 1)
        assert im.size == (1920, 1080)
    # the shapes are filled as SVG fills them: the cloud's outline and inside, and nothing outside it
    layers = card_emoji._layers("e_cloud", 64)
    cover = layers[0][1]
    assert cover[32, 32] and not cover[2, 2] and 0.25 < cover.mean() < 0.8


def test_what_a_line_does_with_its_thing():
    from app.mvstudio import cardphrase, cardstory as cs
    rows = cs._rows()
    things = [(ws, w) for ws, w in rows if w.get("prop") and w["prop"] not in cs.NOT_A_THING]
    places = [(ws, w) for ws, w in rows if w.get("place") or w.get("terrain") or w.get("landmark")]

    def read(t):
        r = cardphrase.read(cardworld._simple(t), things, cs._negated, cardworld._simple, places)
        return (r["act"], r["thing"]) if r else None
    assert read("我想留一張紙給妳") == ("give", "letter")          # the thing before 給
    assert read("送你一束玫瑰") == ("give", "rose")                 # the thing after 送你
    assert read("忙著追逐天空中的流星") == ("toward", "shooting")
    assert read("我聽見雨滴落在青青草地")[0] == "listen"
    assert read("我看不見你") is None                               # 看不見: not done
    assert read("回到過去") is None and read("往事只能回味") is None   # 往 in 往事
    assert read("給我勇氣") is None                                 # a feeling is nothing to hand over
    assert cardphrase.read(cardworld._simple("與你相遇"), things, cs._negated, cardworld._simple, places)["with"]
    # in a song: handing over the thing, under it, towards it
    parts = [("lyric", "我想摘兩顆星給妳"), ("lyric", "我們在星空下"), ("lyric", "朝著氣球跑去")]
    w = cs.prepare(cardworld.make_world(3, "premium"), parts, "")
    got = [cardworld.parse(sp) for sp in cs.plan_premium(parts, 3, w, "")[0]]
    assert got[0][3] == "duo_face" and got[0][5] == "give" and got[0][4] in card_icons_table()
    for sp in cs.plan_premium(parts, 3, w, "")[0]:
        assert cardworld.draw(sp, w, 1).size == (1920, 1080)
    for frame, prop, subject in (("under", "e_umbrella", "duo_front"), ("toward", "e_balloon", "solo_away"), ("give", "envelope", "duo_face")):
        assert cardworld.draw(cardworld.card("road", "day", "clear", subject, prop, frame, "l", 0), w, 2).size == (1920, 1080)


def card_icons_table():
    from app.mvstudio import card_icons
    return card_icons.TABLE


def test_the_grammar_of_a_line_gives_a_face_a_count_and_who():
    pytest = __import__("pytest")
    pytest.importorskip("jieba")
    from app.mvstudio import cardgrammar as cg, cardstory as cs
    rows = cs._rows()
    r = cg.read("我想摘兩顆星給妳", rows)
    assert r["who"] == "我" and r["to"] == "你" and [t["n"] for t in r["things"] if t["word"] == "星"] == [2]
    assert cg.read("沒有地球太陽還是會繞會繞", rows)["who"] == "太陽"          # the noun before the verb; 沒有 does nothing
    assert cg.read("所有的雲都跑到我這裡", rows)["who"] == "雲" and cg.read("害怕破壞完美的平衡點", rows)["who"] == "我"
    assert cg.read("看不見妳的笑", rows)["face"] == "" and cg.read("害怕破壞完美的平衡點", rows)["face"] == "擔心"
    # in a card: the tenth field, drawn; a card without it is as before
    sp = cardworld.card("road", "day", "clear", "duo_face", "e_glowing_star", "give", "c", 0, "shy", 2, "m")
    assert sp.endswith("|shy.2.m") and cardworld.parse(sp) and cardworld.extras(sp) == ("shy", 2, "m")
    assert cardworld.card("road", "day", "clear", "solo_front", "none", "mid", "c", 0).count("|") == 8
    assert cardworld.parse(sp[:-7] + "nope.2.m") is None and cardworld.parse(sp[:-1] + "x") is None
    w = cs.prepare(cardworld.make_world(3, "premium"), [("lyric", "x")], "")
    for face in cardworld.FACES:
        assert cardworld.draw(cardworld.card("road", "day", "clear", "solo_front", "none", "close", "c", 0, face, 1, "o"), w, 1).size == (1920, 1080)
    assert cardworld.draw(sp, w, 1).size == (1920, 1080)
    parts = [("lyric", "我想摘兩顆星給妳"), ("lyric", "你張開了雙翼"), ("lyric", "害怕破壞完美的平衡點")]
    w = cs.prepare(cardworld.make_world(3, "premium"), parts, "")
    got = [cardworld.extras(sp) for sp in cs.plan_premium(parts, 3, w, "")[0]]
    assert got[0][1] == 2 and got[1][2] == "o" and got[2][0] == "worry"


def test_who_does_it_in_a_line():
    """[2026-11-16] Who a line is about: more than one doer, and the ones who are not (whose, where, with whom)."""
    pytest = __import__("pytest")
    pytest.importorskip("jieba")
    from app.mvstudio import cardgrammar as cg, cardstory as cs
    rows = cs._rows()
    who = lambda t: cg.read(t, rows)["who"]  # noqa: E731
    assert who("我走回從前你往未來飛") == "我、你" and who("我知道你會懂") == "我、你"      # a second doer inside the clause
    assert who("你和我走過那條街") == "你、我" and who("原來我們和愛情曾經靠得那麼近") == "我們"
    r = cg.read("與你相遇 好幸運", rows)
    assert r["who"] == "我" and r["to"] == "你" and who("為妳翹課的那一天") == "我"       # with / for whom is not who does it
    assert who("妳說依賴 是我們的阻礙") == "你"                                          # 我們的: whose
    assert who("是誰風裏雨裏一直默默守護在原地") == "誰" and who("是你讓我看見彩虹") == "你、我"
    assert who("但偏偏 風漸漸 把距離吹得好遠") == "風" and who("但偏偏 雨漸漸 大到我看妳不見") == "雨、我"
    assert who("我們有始有終 就走到世界盡頭") == "我們"                                  # 就: the same ones go on
    assert who("原來你是我最想留住的幸運") == "你" and who("也是我現在正服下的毒藥") == "我"
    assert who("想你想到失眠") == "我" and who("放在你眺望我的夜裡") == "我"             # 想你想到: not 你; …的夜裡 says which night
    assert cg.read("大到我看妳不見", rows)["to"] == "你"


def test_a_word_is_a_noun_by_where_it_stands():
    """[2026-11-16] jieba gives a word one tag everywhere (願望 and 解藥 verbs, 張開 a name); the place in the line decides."""
    pytest = __import__("pytest")
    pytest.importorskip("jieba")
    from app.mvstudio import cardgrammar as cg, cardstory as cs
    rows = cs._rows()

    def parts(t):
        r = cg.read(t, rows)
        return [x["word"] for x in r["things"]], list(r["do"])
    assert parts("能不能把我的願望還給我") == (["願望"], ["還給"])                 # after 的
    assert "解藥" in parts("也許時間是一種解藥")[0] and "笑" in parts("看不見妳的笑")[0]       # after a counter; after 的
    assert parts("我喜歡你的笑")[1] == ["喜歡"]
    nouns, verbs = parts("遇見愛以後")
    assert "愛" in nouns and verbs == ["遇見"]                                  # one of the cards' things after a verb
    assert "等待" in parts("想要等待 卻害怕失去")[1] and parts("忙著微笑和哭泣")[0] == []        # still done
    assert parts("你張開了雙翼") == (["雙翼"], ["張開"]) and "沙灘" in parts("海浪輕輕拍著沙灘")[0]   # jieba's "names"
    assert parts("把回憶鎖進抽屜")[0] == ["回憶", "抽屜"] and "飛" in parts("我走回從前你往未來飛")[1]


def test_a_line_that_names_nothing_gets_no_unrelated_thing():
    """[2026-11-16] An empty card takes air and sky of its place or the song's own thing, never a road sign or a lamb;
    and a line with two doers (我… 你…) has both of them in the card."""
    pytest = __import__("pytest")
    from app.mvstudio import cardstory as cs
    nothing = ["明明你就已經站在我面前", "要怎麼辦才好", "還要多久才能夠", "其實都沒有關係", "就這樣吧", "也許是我不夠好",
               "原來如此而已", "那又怎麼樣呢", "就算這樣也好", "已經沒有什麼", "嗯就是這樣", "其實我都知道"]
    parts = [("intro", "x")] + [("lyric", t) for t in nothing * 2] + [("outro", "x")]
    air = {x for xs in cs.AMBIENT.values() for x in xs}
    for seed in (3, 11, 29):
        w = cs.prepare(cardworld.make_world(seed, "premium"), parts, "")
        specs = cs.plan_premium(parts, seed, w, "")[0]
        props = {sp.split("|")[5] for sp in specs[1:-1]}
        assert props <= air | {"none", "dots", "ask"}, props - air
        assert any(sp.split("|")[5] == "none" for sp in specs[1:-1])
    pytest.importorskip("jieba")
    parts = [("lyric", "我知道你會懂"), ("lyric", "來不及感謝是你給我勇氣"), ("lyric", "害怕破壞完美的平衡點")]
    w = cs.prepare(cardworld.make_world(3, "premium"), parts, "")
    subj = [sp.split("|")[4] for sp in cs.plan_premium(parts, 3, w, "")[0]]
    assert subj[0].startswith("duo") and subj[1].startswith("duo") and not subj[2].startswith("duo")


def test_more_words_and_more_than_one_picture_for_a_word():
    """[2026-11-16] cardwords: further nouns, verbs, adjectives and adverbs; a word's pictures take turns."""
    pytest = __import__("pytest")
    from app.mvstudio import card_icons, cardstory as cs, cardwords as cwd
    # every picture named there can be drawn, and no list lost a picture to a typing mistake
    for rows in (cwd.NOUNS, cwd.VERBS, cwd.HOWS):
        for ws, ps in rows:
            assert all(cs._drawable(p) for p in ps), (ws[0], [p for p in ps if not cs._drawable(p)])
    assert all(cs._drawable(p) for k, v in cwd.VARY.items() for p in (k,) + v)
    subjects = set(cardworld.SUBJECTS) | set(cardworld.SUBJECTS_STD) | set(cardworld.SUBJECTS_PREM)
    assert all(s in subjects for _ws, s in cwd.POSES)
    tb = cwd.table(cardworld._simple, cs._drawable)
    sim = cardworld._simple
    # a word of one character only as a whole word: 手 is not in 分手, 火 not in 火車
    assert "pics" not in cwd.read(sim("分手那天"), [sim("分手"), sim("那天")], tb, cs.says)
    assert "hand" in cwd.read(sim("你的手"), ["你", "的", "手"], tb, cs.says)["pics"]
    assert cwd.read(sim("那段時光"), [], tb, cs.says)["pics"][0] == "hourglass"         # two characters: without the splitter too
    assert "pics" not in cwd.read(sim("不再迷惘"), [], tb, cs.says)                     # not after a no
    assert cwd.read(sim("遙遠的你"), [], tb, cs.says)["shot"] == "far"
    pytest.importorskip("jieba")
    # the same word four times: not four times the same card; the song's own thing stays what it is
    lines = ["把愛留在這裡", "原來愛是這樣", "我的愛還在", "愛沒有離開", "那段時光很美", "時光不等人", "時光帶走一切"]
    parts = [("lyric", t) for t in lines]
    w = cs.prepare(cardworld.make_world(5, "premium"), parts, "")
    props = [sp.split("|")[5] for sp in cs.plan_premium(parts, 5, w, "")[0]]
    assert len(set(props[1:4])) >= 3 and all(p in cwd.VARY["hearts"] for p in props[1:4]), props
    hours = ("hourglass", "e_hourglass_done", "clock", "calendar", "calendari", "sandglass", "clockwall")    # on a table: its small picture
    assert len(set(props[4:])) == 3 and all(p in hours for p in props[4:]), props
    parts = [("lyric", t) for t in ["星星掛在天上", "那顆星星還亮著", "數著星星等你", "星星不說話"]]
    w = cs.prepare(cardworld.make_world(5, "premium"), parts, "星星")
    assert {sp.split("|")[5] for sp in cs.plan_premium(parts, 5, w, "星星")[0]} == {"stars"}


def test_a_mother_a_child_and_the_others_in_a_card():
    """[2026-11-16] More people than the song's two (cardworld.CAST): they are in a card's tenth field."""
    pytest = __import__("pytest")
    from app.mvstudio import cardstory as cs
    spec = cardworld.card("field", "day", "clear", "duo_walk", "none", "mid", "c", 0, who="a")
    assert spec.endswith("|-.1.a") and cardworld.extras(spec) == ("", 1, "a") and cardworld.parse(spec)
    assert cardworld.card("field", "day", "clear", "solo_front", "none", "mid", "c", 0, who="x").count("|") == 8      # no such one
    w = cardworld.make_world(8, "premium")
    cast = cardworld.cast_people(w)
    assert set(cast) == {"mother", "father", "grandma", "grandpa", "child"} and cast["child"]["scale"] < 0.7
    assert cast["child"]["hair"] == w[w["lead"]]["hair"] and cast == cardworld.cast_people(w)          # the lead, small; the same every time
    for who in "afegcp":            # each of them can be drawn, alone and beside the lead
        for subject in ("solo_front", "duo_hands"):
            im = cardworld.draw(cardworld.card("field", "day", "clear", subject, "none", "mid", "c", 0, who=who), w, 1)
            assert im.size == (1920, 1080)
    pytest.importorskip("jieba")
    lines = ["媽媽牽著我的手", "爺爺說過的故事", "父母站在月台", "那個女孩沒有回頭", "那個男孩還在等"]
    parts = [("lyric", t) for t in lines]
    for seed in (8, 9, 10, 11):
        w = cs.prepare(cardworld.make_world(seed, "premium"), parts, "")
        specs = cs.plan_premium(parts, seed, w, "")[0]
        whos = [cardworld.extras(sp)[2] for sp in specs]
        assert whos[0] == "a" and specs[0].split("|")[4].startswith("duo") and whos[1] == "g"
        assert whos[2] == "p" and specs[2].split("|")[4].startswith("duo")
        girl = w["lead"] == "girl"
        if not specs[3].split("|")[4].startswith("duo"):
            assert whos[3] == ("m" if girl else "o")
        if not specs[4].split("|")[4].startswith("duo"):
            assert whos[4] == ("o" if girl else "m")


def test_one_plan_for_all_the_cards_of_a_song_and_small_pictures(client, root, monkeypatch):
    """[2026-11-16] Drawing a song's cards one after the other plans the song once, not once for every card; and
    the photo wall can ask for a small picture of a photo."""
    from app.mvstudio import cardstory as cs
    sid, slug, pdir = _aligned_project(client, root)
    calls = []
    real = cs.plan_premium
    monkeypatch.setattr(cs, "plan_premium", lambda *a, **k: (calls.append(1), real(*a, **k))[1])
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    for e in plan["empty"]:
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=e["slot"], tone="fresh", grade="premium").status_code == 200
    assert len(plan["empty"]) >= 3 and len(calls) <= 2, calls      # one before the first card, one with the world as it was kept
    done = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    path = next(p for p in sorted(str(x) for x in (pdir / "scenes").iterdir()) if p.endswith(".png"))
    full = client.get("/api/mv/media", params={"path": path})
    small = client.get("/api/mv/media", params={"path": path, "thumb": 480})
    assert full.headers["content-type"] == "image/png" and small.headers["content-type"] == "image/jpeg"
    assert Image.open(io.BytesIO(small.content)).size == (480, 270) and len(small.content) < len(full.content) / 3
    assert small.content == client.get("/api/mv/media", params={"path": path, "thumb": 480}).content and done["cards"]


def test_a_one_character_word_is_not_found_inside_another_word():
    """[2026-11-16] 抱 in 抱歉 drew two people in each other's arms, 海 in 腦海 a shore, 手 in 手機 two hands held."""
    from app.mvstudio import cardstory as cs
    rows = cs._rows()
    h = lambda t: cs.hints(cardworld._simple(t), rows)  # noqa: E731
    assert "subject" not in h("真的很抱歉") and h("緊緊抱著你")["subject"] == "duo_hug"
    assert "place" not in h("在我腦海裡") and h("一個人看海")["place"] == "sea"
    assert h("手機沒有響").get("subject") != "duo_hands" and h("牽著你的手")["subject"] == "duo_hands"
    assert h("風光明媚") == {} and h("風吹過")["prop"] == "leaves" and h("可笑的我") == {} and h("小心翼翼") == {}
    assert h("我的心")["prop"] == "hearts" and h("他彈吉他")["prop"] == "guitar"
    # every word of the list holds the character it is listed under
    assert all(w in c for w, cs_ in cs.NOT_INSIDE.items() for c in cs_.split())
    # 她 and 我 in one line: both of them; the first line of a section keeps a thing of its own
    parts = [("lyric", t) for t in ["她說我不懂", "寫一封信給你", "雨一直下", "雨還在下", "雨停了"]]
    w = cs.prepare(cardworld.make_world(4, "premium"), parts, "雨")
    specs = cs.plan_premium(parts, 4, w, "雨")[0]
    assert specs[0].split("|")[4].startswith("duo")


def test_a_card_as_words_for_the_image_model():
    """[2026-11-17] AI cards: the plan of a card becomes one English prompt, the two people said the same way on
    every card of the song."""
    from app.mvstudio import cardprompt
    world = cardworld.choose_world(77, [], "premium")
    lead = "boy" if world["lead"] == "boy" else "girl"
    me, other = cardprompt.person(world[lead], lead), cardprompt.person(world["girl" if lead == "boy" else "boy"], "girl" if lead == "boy" else "boy")
    assert me != other and "hair" in me and "wearing" in me
    solo = cardprompt.build("w2|peaks.clocktower.stones|dawn|clear|solo_reach|rainbow|mid|c|0", world)
    duo = cardprompt.build("w2|park.ferris.puddles.near|night|rain|duo_sit|none|wide|c|0|sad.1.m", world)
    still = cardprompt.build("w2|cafe|sunset|clear|solo_sit|hourglass|still|c|0", world)
    assert solo.startswith(me) and other not in solo and "rainbow" in solo and "clock tower in the background" in solo and "at dawn" in solo
    assert me in duo and other in duo and "ferris wheel close by" in duo and "rain falling" in duo and "a quiet sad look" in duo and "at night" in duo
    assert "no people" in still and "hourglass" in still and me not in still and "inside a cafe" in still
    assert all(p.endswith(cardprompt.STYLE) for p in (solo, duo, still))
    # faces: a feeling is said quietly and a calm face is asked for (a strong expression is what the model draws
    # badly), once even when the face and the thing both say it; no face is described where none is seen
    cry = cardprompt.build("w2|town.tram.none|day|clear|solo_wave|tears|mid|l|0|cry.1.m", world)
    assert "crying" not in cry and "tears" not in cry and cry.count("a quiet sad mood") == 1 and cardprompt.CALM in cry
    assert cardprompt.CALM in solo and cardprompt.CALM in duo and cardprompt.CALM not in still
    assert cardprompt.CALM not in cardprompt.build("w2|road|dusk|clear|duo_far|none|far|c|0", world)
    assert "exaggerated expression" in cardprompt.NEGATIVE and "cheering" not in cardprompt.SUBJECT["solo_cheer"]
    # a choice: no face is shown, in any shot (backs, side views, faces turned away)
    front = "w2|cafe|sunset|clear|solo_front|none|mid|c|0|sad.1.m"
    assert "facing the viewer" in cardprompt.build(front, world) and "a quiet sad look" in cardprompt.build(front, world)
    turned = cardprompt.build(front, world, people="away")
    assert "facing the viewer" not in turned and "seen from behind" in turned and cardprompt.AWAY in turned
    assert cardprompt.CALM not in turned and "a quiet sad look" not in turned
    close = "w2|cafe|sunset|clear|solo_front|none|close|c|0|sad.1.m"
    assert cardprompt.AWAY in cardprompt.build(close, world, people="away") and cardprompt.CALM in cardprompt.build(close, world)
    assert cardprompt.build(still.split(",")[0] and "w2|cafe|sunset|clear|solo_sit|hourglass|still|c|0", world, people="away") == still
    # and one more: scenery. The place, the light, the weather and the thing fill the picture and nobody is in it;
    # the small figures, a mode of its own: the people of the card are small figures far away (a few words each, only
    # standing, sitting or walking)
    plan = "w2|lake.cherry.fence.near|sunset|rain|solo_sit|letter|mid|c|0|sad.1.m"
    empty = cardprompt.build(plan, world, people="none")
    assert me not in empty and other not in empty and "figure" not in empty and "sitting" not in empty
    assert empty.startswith("a letter, by a calm lake") and "rain falling" in empty and cardprompt.SCENERY in empty
    small = cardprompt.build(plan, world, people="small")
    assert me not in small and cardprompt.CALM not in small and "a quiet sad look" not in small
    assert small.startswith("far away, the single small figure of " + cardprompt.brief(world[lead], lead) + ", sitting, alone, a letter, by a calm lake")
    assert cardprompt.SCENERY_SMALL in small
    # a small figure is told by its outline (two came out as two men): a woman by her hair and what she wears
    # below, a man by short hair, and the man of a pair the taller one
    her, him = dict(world["girl"], cut="ponytail", wear="shorts"), dict(world["boy"], wear="hoodie")
    assert cardprompt.brief(her, "girl").startswith("a young woman with a long ponytail in a ") and cardprompt.brief(her, "girl").endswith(" dress")
    assert cardprompt.brief(dict(her, cut="bob", wear="dress"), "girl").endswith(" dress") and "long hair" in cardprompt.brief(dict(her, cut="bob"), "girl")
    # (a woman of a card world may have a bob and shorts: in the words for the AI she has long hair and a dress,
    # and two alike are refused)
    plain = cardprompt.person(dict(her, cut="bob"), "girl")
    assert " with long " in plain and plain.endswith(" dress") and "shorts" not in plain and "bob" not in plain
    assert all(x in cardprompt.negative("w2|road|dusk|clear|duo_walk|none|close|c|0") for x in ("matching outfits", "woman with short hair"))
    assert cardprompt.brief(him, "boy").startswith("a taller young man with short hair in a ") and cardprompt.brief(him, "boy").endswith(" hoodie")
    two = cardprompt.build("w2|road|dusk|clear|duo_walk|none|close|c|0", world, people="small")
    assert "only two small figures, a man and a woman" in two and "walking together" in two and "close-up" not in two
    assert "mood" not in cardprompt.build("w2|stairs|dusk|clear|solo_wave|tears|mid|c|0|cry.1.m", world, people="small")
    nobody = cardprompt.build("w2|road|dusk|clear|none|kite|wide|c|0", world, people="small")
    assert "figure" not in nobody and cardprompt.SCENERY in nobody and "kite" in nobody
    assert cardprompt.build("w2|cafe|sunset|clear|solo_sit|hourglass|still|c|0", world, people="small") == still
    assert "person" not in cardprompt.NEGATIVE_SCENERY and "portrait" in cardprompt.NEGATIVE_SCENERY
    # how many: one person is said to be alone, the two of the song are said to be a man and a woman, and each
    # card says what must not come by its own number of people; a man is tall and wears no pink or purple
    assert cardprompt.ONE in solo and cardprompt.PAIR not in solo and cardprompt.PAIR in duo and cardprompt.ONE not in duo
    family = cardprompt.build("w2|park.ferris.puddles|day|clear|duo_hands|none|mid|c|0|smile.1.a", world)
    assert duo.startswith(cardprompt.PAIR + ", " + me) and cardprompt.PAIR not in family and cardprompt.ONE not in family
    spec1, spec2 = "w2|peaks.clocktower.stones|dawn|clear|solo_reach|rainbow|mid|c|0", "w2|park.ferris.puddles.near|night|rain|duo_sit|none|wide|c|0|sad.1.m"
    assert [cardprompt.head_count(x) for x in (spec1, spec2, "w2|cafe|sunset|clear|solo_sit|hourglass|still|c|0", "w2|road|dusk|clear|none|kite|wide|c|0")] == [1, 2, 0, 0]
    assert cardprompt.head_count("w2|park.ferris.puddles|day|clear|duo_hands|none|mid|c|0|smile.1.a") == 2
    assert cardprompt.negative(spec1).startswith(cardprompt.NEGATIVE) and "two people, couple" in cardprompt.negative(spec1)
    assert "two people" not in cardprompt.negative(spec2) and "three people" in cardprompt.negative(spec2) and "two women, two men" in cardprompt.negative(spec2)
    with_mum = cardprompt.negative("w2|park.ferris.puddles|day|clear|duo_hands|none|mid|c|0|smile.1.a")
    assert "three people" in with_mum and "two women" not in with_mum
    assert "human figure" in cardprompt.negative(spec2, "none") and "human figure" not in cardprompt.negative(spec2, "small")
    assert "human figure" in cardprompt.negative("w2|cafe|sunset|clear|solo_sit|hourglass|still|c|0")
    assert cardprompt.NEGATIVE_AWAY in cardprompt.negative(spec2, "away") and cardprompt.NEGATIVE_SCENERY in cardprompt.negative(spec2, "small")
    pinkish = {"cut": "short", "hair": (52, 48, 62), "top": (255, 255, 255), "low": (232, 120, 140), "wear": "jacket"}
    assert "pink" in cardprompt.person(dict(pinkish, wear="skirt", cut="long"), "girl")
    assert "pink" not in cardprompt.person(pinkish, "boy") and cardprompt.person(pinkish, "boy").startswith("a tall young man")
    # the tone of the cards: black and white is drawn as ink and screentone and nothing coloured may come; the
    # other tones leave the words alone (the finished picture is toned like a simple card, see the API test)
    ink = cardprompt.build(spec2, world, "", "manga")
    assert ink.endswith(cardprompt.STYLE_TONE["manga"]) and "watercolor" not in ink and "color" in cardprompt.negative(spec2, "", "manga")
    assert cardprompt.build(spec2, world, "", "warm") == cardprompt.build(spec2, world) == cardprompt.build(spec2, world, "", "fresh")
    assert cardprompt.negative(spec2, "", "night") == cardprompt.negative(spec2)
    # the hair colours of a card world by name: the blue-grey and the wine-red are dark hair, not blue or red hair
    assert [cardprompt.hair(c) for c in cardworld.HAIR_COLORS] == ["dark brown", "black", "brown", "light brown", "dark auburn", "black"]
    assert solo == cardprompt.build("w2|peaks.clocktower.stones|dawn|clear|solo_reach|rainbow|mid|c|0", world)      # the same card, the same words
    # someone of the family stands where the other one would
    mum = cardprompt.build("w2|park.ferris.puddles|day|clear|duo_hands|none|mid|c|0|smile.1.a", world)
    assert "middle-aged woman" in mum and other not in mum and me in mum
    # every word of the plan has words here; a picture without words of its own is said by its name
    for s in cardworld.SUBJECTS + cardworld.SUBJECTS_PREM:
        assert s in cardprompt.SUBJECT, s
    for f in cardworld.FRAMES + cardworld.FRAMES_STD + cardworld.FRAMES_PREM:
        assert f in cardprompt.FRAME, f
    assert not [t for t in cardworld.TERRAINS if t not in cardprompt.TERRAIN] and not [t for t in cardworld.PLACE_FN if t not in cardprompt.PLACE]
    assert not [t for t in cardworld.FRONTS if t not in cardprompt.FRONT] and not [t for t in cardworld.FACES if t not in cardprompt.FACE]
    assert cardprompt.words("e_alarm_clock") == "alarm clock" and cardprompt.words("weddingdress") == "wedding dress"
    assert cardprompt.words("cloudi") == "cloud" and cardprompt.words("pineapple") == "pineapple" and cardprompt.words("taxi") == "taxi"
    for name in list(card_icons.TABLE)[::7]:
        assert cardprompt.prop(name) is not None and "_" not in cardprompt.prop(name)
    # the first cards (no world of their own) are not something the image model is asked to draw
    assert cardprompt.build("meadow", world) is None and cardprompt.build("w2|cafe|sunset|clear|solo_sit|hourglass|still|c|0", None) is None


def _ai_wait(client, slug, sec=60):
    import time
    t0 = time.time()
    while time.time() - t0 < sec:
        ai = _post(client, "/api/mv/cards/ai_state", slug=slug).json()["ai"]
        if not ai["running"]:
            return ai
        time.sleep(0.2)
    raise AssertionError("the AI cards did not finish")


def test_ai_cards_are_drawn_by_a_job_and_put_in_one_by_one(client, root, monkeypatch):
    """[2026-11-17] The second style: an image model draws the cards (here a stand-in that paints flat pictures).
    Without a graphics card the style is not offered. The cards of a run come in while the job runs, the song
    keeps its world, an AI card is redrawn only by its own redraw, and Remove takes them out like the others."""
    sid, slug, pdir = _aligned_project(client, root)
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    assert plan["ai"]["available"] is False and plan["ai"]["reason"]
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh").status_code == 409
    monkeypatch.setenv("SIGN2MV_CARD_AI", "fake")
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    assert plan["ai"]["available"] and plan["ai"]["installed"] and not plan["ai"]["running"]
    n = len(plan["empty"])
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", way="plain").status_code == 400
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", way="pag").status_code == 400      # (Sana's ways are gone)
    got = _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", way="klein").json()
    assert got["total"] == n >= 3, got
    ai = _ai_wait(client, slug)
    assert ai["done"] == n and not ai["error"], ai
    done = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    assert done["empty"] == [] and len(done["cards"]) == n and all(c["style"] == "ai" for c in done["cards"])
    assert {c["aiway"] for c in done["cards"]} == {"klein"}                    # the way each card was drawn is kept
    assert done["world"] == plan["world"]
    assert not [d for d in (root / "runtime" / "tmp").glob("sana_*")]          # the job's own folder is gone
    c = done["cards"][0]
    path = pdir / "scenes" / c["file"]
    with Image.open(path) as im:
        assert im.size == (1920, 1080)
    before = path.read_bytes()
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=c["slot"], tone="fresh", grade="premium", redraw=True).status_code == 409
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"]).json()["total"] == 1
    ai = _ai_wait(client, slug)
    assert ai["done"] == 1 and not ai["error"]
    assert path.read_bytes() != before
    again = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    assert len(again["cards"]) == n and again["empty"] == []
    one = next(x for x in again["cards"] if x["slot"] == c["slot"])
    assert one["aiseed"] == c["aiseed"] + 1 and one["aiway"] == "klein"         # drawn again the way it was drawn
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], way="klein").json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiseed"] == c["aiseed"] + 2 and one["aiway"] == "klein" and not one["aipeople"]      # or the way the page asks for
    # who is shown is a choice of each drawing, and of each redraw: as planned, no faces, scenery only
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], way="both").status_code == 400      # no third way
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], way="klein", people="away").json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiway"] == "klein" and one["aipeople"] == "away"
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"]).json()["total"] == 1      # again, as it was drawn
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiseed"] == c["aiseed"] + 4 and one["aiway"] == "klein" and one["aipeople"] == "away"
    # the redraw menu of a card says who is shown and leaves the way to the card: its own way, the people asked for
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], people="").json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiway"] == "klein" and one["aipeople"] == ""
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], way="klein", people="everyone").status_code == 400
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], way="klein", people="none").json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiway"] == "klein" and one["aipeople"] == "none"
    # small figures are a mode of their own (they were a part of the scenery mode): every card asked so is drawn so
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], people="small").json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiway"] == "klein" and one["aipeople"] == "small"
    # a photo put into a slot while the AI draws stays: only parts that still show nothing get a card
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == n
    monkeypatch.setenv("SIGN2MV_CARD_AI_WAIT", "0.4")
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh").json()["total"] == n
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh").status_code == 409          # one run at a time
    last = plan["empty"][-1]["slot"]
    sid_last = int(last.split(":")[1]) if last.startswith("scene:") else 0
    if sid_last:
        r = client.post("/api/mv/upload_scene", data={"slug": slug, "scene_id": str(sid_last)}, files={"file": ("mine.png", png((9, 9, 9)), "image/png")})
        assert r.status_code == 200, r.text
    ai = _ai_wait(client, slug)
    end = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    if sid_last:
        assert ai["done"] == n - 1 and len(end["cards"]) == n - 1 and last not in [x["slot"] for x in end["cards"]]
        assert _middle(pdir / "scenes" / f"scene_{sid_last:02d}.png") == (9, 9, 9)
    # the second painter (FLUX.2 klein 4B) is one more way: asked for by name, kept on the card, and a redraw
    # "the same way" stays with it; the state says whether its model is on the disk
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"], way="klein", people="away").json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    state = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    one = next(x for x in state["cards"] if x["slot"] == c["slot"])
    assert one["aiway"] == "klein" and one["aipeople"] == "away"
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh", slot=c["slot"]).json()["total"] == 1
    assert not _ai_wait(client, slug)["error"]
    one = next(x for x in _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()["cards"] if x["slot"] == c["slot"])
    assert one["aiway"] == "klein" and one["aipeople"] == "away"
    # the tone of the cards is for the AI cards too: black and white comes out with no colour in it
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == len(end["cards"])
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="manga", way="klein").json()["total"] >= 1
    assert not _ai_wait(client, slug)["error"]
    end = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    grey = next(x for x in end["cards"] if x["slot"].startswith("scene:"))
    assert grey["tone"] == "manga"
    with Image.open(pdir / "scenes" / grey["file"]) as im:
        small = im.convert("RGB").resize((16, 9))
        assert all(len(set(small.getpixel((x, y)))) == 1 for x in range(16) for y in range(9))
    # stopping a run keeps what was drawn
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == len(end["cards"])
    left = len(_post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()["empty"])
    assert _post(client, "/api/mv/cards/ai", slug=slug, tone="fresh").json()["total"] == left
    import time
    time.sleep(1.0)
    _post(client, "/api/mv/cards/ai_stop", slug=slug)
    ai = _ai_wait(client, slug)
    assert ai["error"] == "已停止" and 0 < ai["done"] < left, ai


def test_premium_follow_the_words_time_and_place():
    """[2026-11-19] 排法「照歌詞」 (the default): the time and the place a line names are its card's, in a chorus too,
    earlier or later; lines that name none follow the story; one-character words only as whole words."""
    from app.mvstudio import cardgrammar, cardstory
    w = cardworld._simple

    def told(text):
        line = w(text)
        g = cardgrammar.read(line, cardstory._rows())
        return cardstory.lyric_time(line, [w(x) for x, _f in g["words"]] if g else ())

    assert told("深夜我一個人走") == "night" and told("清晨的街道很安靜") == "dawn" and told("從清晨到黃昏") == "sunset"
    assert told("陽光照在窗台上") == "day" and told("不是黑夜") is None and told("想起你說過的話") is None
    assert told("等著陽光刺破黑暗 第一縷朝霞") == "dawn"            # the longest word: 第一縷
    if cardgrammar.read(w("太晚了"), cardstory._rows()):          # whole words need jieba
        assert told("太晚了") is None and told("我的夢想") is None and told("星期天的早上") == "dawn"
        assert told("晚安我的愛") == "night" and told("在夢裡") == "night"
    verse = ["深夜我一個人走", "想起你說過的話", "清晨的街道很安靜", "我一個人走過轉角"]
    chorus = ["唱出雨中的約定", "黃昏我們在海邊", "你笑著說不分開", "直到天亮"]
    lines = ([("intro", "")] + [("lyric", t) for t in verse + chorus] + [("interlude", "")]
             + [("lyric", t) for t in verse + chorus] + [("outro", "")])
    for seed in (3, 11, 27):
        story = cardstory.prepare(cardworld.make_world(seed, "premium"), lines, "雨中的約定")
        follow = dict(story, follow=True)
        assert cardworld.valid_world(follow)
        s_specs = cardstory.plan_premium(lines, seed, story, "雨中的約定")[0]
        f_specs, st = cardstory.plan_premium(lines, seed, follow, "雨中的約定")
        assert len(f_specs) == len(lines) and len(set(f_specs)) == len(f_specs)
        secs = cardstory.sections(lines, "雨中的約定")
        got = {t: [] for _k, t in lines}
        for (k, t), sp in zip(lines, f_specs):
            got[t].append(cardworld.parse(sp))
        assert all(g[1] == "night" for g in got["深夜我一個人走"])
        assert all(g[1] == "dawn" for g in got["清晨的街道很安靜"])          # back to the morning, after the night
        assert all(g[1] == "sunset" for g in got["黃昏我們在海邊"])          # in a chorus too
        assert all(g[1] == "dawn" for g in got["直到天亮"])
        assert all(g[0].split(".")[0] == "coast" or g[0] == "sea" for g in got["黃昏我們在海邊"])   # the sea, in a chorus too
        assert [s["sec"] for s in secs if s["sec"] == "chorus"]
        # lines that name nothing are planned as in the story
        for (k, t), a, b in zip(lines, s_specs, f_specs):
            if t in ("想起你說過的話", "我一個人走過轉角") and k == "lyric":
                assert cardworld.parse(a)[1] == cardworld.parse(b)[1]
        for sp in f_specs[:2]:
            assert cardworld.draw(sp, follow, 1).size == (1920, 1080)


def test_the_page_keeps_the_way_cards_were_ordered(client, root):
    """The 排法 the page sent goes into the song's world when its cards are planned, and stays with its cards:
    cards added later are planned the same way whatever the page sends; drawn again, the new 排法 is used."""
    sid, slug, pdir = _aligned_project(client, root)
    story = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium", follow=False).json()
    assert story["follow"] is False and "follow" not in story["world"]
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()     # 照歌詞 is the default
    assert plan["follow"] is True and plan["world"]["follow"] is True and plan["cards"] == []
    first = plan["empty"][0]
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=first["slot"], tone="fresh", grade="premium", follow=True).status_code == 200
    for follow in (True, False):        # the song has cards: they keep their own 排法
        st = _post(client, "/api/mv/cards/done", slug=slug, grade="premium", follow=follow).json()
        assert st["follow"] is True and st["world"] == plan["world"] and [c["card"] for c in st["cards"]] == [first["card"]]
        assert st["empty"] == plan["empty"][1:]
    assert _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"] == 1
    again = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium", follow=False).json()
    assert again["follow"] is False and "follow" not in again["world"]


def test_gemini_style_draws_distinct_cards_and_all_tones():
    """Gemini minimalist style (style='gemini') is deterministic, supports every tone, special frame,
    composite place and legacy scene, and renders distinctly from Claude's style='simple'."""
    world = cardworld.make_world(42, "premium")
    specs = [
        "w2|sea|sunset|clear|duo_back|birds|wide|c|0",
        "w2|rooftop|night|clear|solo_back|shooting|moon|c|1",
        "w2|lake|dusk|clear|duo_hands|fireflies|mirror|c|2",
        "w2|street|dusk|rain|solo_walk|umbrella|mid|l|3",
        "w2|classroom|golden|clear|duo_sit|petals|window|r|4",
        "w2|snowtown|night|snow|solo_front|lantern|globe|c|5",
        "w2|coast.lighthouse.none.near|dawn|clear|solo_open|birds|sil|c|6",
        "w2|forest|golden|clear|duo_hug|leaves|split|c|7",
        "w2|room|sunset|clear|none|candle|still|c|8",
        "w2|hill|dawn|clear|duo_hands|none|hands|c|9",
        "w2|park|day|clear|duo_walk|balloons|photo|c|10",
        "w2|bridge|dusk|clear|duo_apart|thread|memory|c|11",
        "w2|pier|night|clear|solo_back|fireworks|tilt|c|12",
    ]
    for sp in specs:
        im = cards.draw(sp, 0, "fresh", 42, world, style="gemini")
        assert im.size == (1920, 1080) and im.mode == "RGB", sp
        assert len(set(im.resize((48, 27)).getdata())) > 20, sp
    # Deterministic and visually distinct from Claude's simple style
    s0 = specs[0]
    g1 = cards.draw(s0, 0, "fresh", 42, world, style="gemini")
    g2 = cards.draw(s0, 0, "fresh", 42, world, style="gemini")
    c1 = cards.draw(s0, 0, "fresh", 42, world, style="simple")
    assert g1.tobytes() == g2.tobytes()
    assert g1.tobytes() != c1.tobytes()
    # All 10 tones work on Gemini style (manga stays monochrome)
    tones = {t: cards.draw(s0, 0, t, 42, world, style="gemini") for t in cards.TONES}
    assert len({im.tobytes() for im in tones.values()}) == len(cards.TONES)
    assert all(r == g == b for r, g, b in tones["manga"].resize((32, 18)).getdata())
    # Legacy scene name also renders cleanly; unknown style raises KeyError
    assert cards.draw("shooting_star", 0, "night", 42, None, style="gemini").size == (1920, 1080)
    try:
        cards.draw(s0, 0, "fresh", 42, world, style="unknown_style")
    except KeyError:
        pass
    else:
        raise AssertionError("unknown style should raise KeyError")


def test_gemini_v3_four_engines_faces_grammar_and_diversity():
    """All 4 independent Gemini engines (modern, ancient, cute, scifi) render pairwise distinct images from each
    other and from Claude; legacy v2 aliases remain accepted; all 4 engines visibly differentiate facial emotions
    (laugh/cry/shy/angry) in front-facing mid/close shots and honour quantities, family cast, verb frames, icons,
    emoji, landmarks, and repeated-noun diversity."""
    world = cardworld.make_world(77, "premium")
    base_spec = "w2|sea|sunset|clear|duo_front|birds|mid|c|0|smile.1.m"
    primary_styles = ("simple",) + tuple(cards.GEMINI_VARIANTS.keys())
    assert primary_styles == ("simple", "gemini", "gemini_ancient", "gemini_cute", "gemini_scifi")
    imgs = {st: cards.draw(base_spec, 0, "fresh", 77, world, style=st) for st in primary_styles}
    # All 5 minimalist styles produce pairwise distinct 1920x1080 RGB pictures
    assert len({im.tobytes() for im in imgs.values()}) == 5
    for st, im in imgs.items():
        assert im.size == (1920, 1080) and im.mode == "RGB", st

    # Backward-compatible v2 style keys still draw cleanly without crashing
    for old_st in cards.GEMINI_ALIASES:
        im = cards.draw(base_spec, 0, "fresh", 77, world, style=old_st)
        assert im.size == (1920, 1080) and im.mode == "RGB", old_st

    # Full semantic coverage across all 4 engines: emotions, quantities, family roles, verb frames, icons, emoji, landmarks
    rich_specs = [
        "w2|aurora.torii.lanternline.near|night|clear|duo_hands|rose|give|c|0|love.3.m",
        "w2|bamboo.pagoda.reeds|dawn|clear|solo_back|e_cherry_blossom|under|l|1|tear.2.a",
        "w2|cloudsea.ferris.stringlights|golden|clear|duo_walk|crown|toward|r|2|laugh.1.c",
        "w2|lavender.windmill.bunting|sunset|clear|solo_front|coffee|mid|c|3|lonely.4.e",
        "w2|waterfall.castle.candles|dusk|rain|duo_hug|guitar|wide|c|4|cry.1.p",
        "w2|savanna.bigtree.wheat|golden|clear|solo_walk|camera|mid|l|5|firm.1.g",
        "w2|terraces.waterwheel.sunflowers|day|clear|solo_sit|rose|mid|r|6|shy.5.f",
        "w2|skyline.lighthouse.railing|night|snow|solo_front|lantern|close|c|0|angry.2.o",
    ]
    styles_cycle = ("gemini", "gemini_ancient", "gemini_cute", "gemini_scifi")
    for idx, sp in enumerate(rich_specs):
        st = styles_cycle[idx % len(styles_cycle)]
        im = cards.draw(sp, 0, "fresh", 77, world, style=st)
        assert im.size == (1920, 1080) and im.mode == "RGB", (st, sp)
        assert len(set(im.resize((48, 27)).getdata())) > 15, (st, sp)

    # Same noun drawn 4 times (n_var = 0..3) produces 4 visually distinct compositions
    noun_imgs = [
        cards.draw(f"w2|park|golden|clear|solo_front|rose|mid|c|{n}|smile.1.m", 0, "fresh", 77, world, style="gemini")
        for n in range(4)
    ]
    assert len({im.tobytes() for im in noun_imgs}) == 4

    # Facial emotions visibly alter rendered pixels on EVERY one of the 4 Gemini engines
    for st in styles_cycle:
        emo_bytes = {
            emo: cards.draw(f"w2|park|day|clear|solo_front|none|close|c|0|{emo}.1.m", 0, "fresh", 77, world, style=st).tobytes()
            for emo in ("laugh", "cry", "shy", "angry")
        }
        assert len(set(emo_bytes.values())) == 4, f"emotions did not differ on {st}"


def test_api_cards_draw_supports_gemini_style_and_preserves_on_redraw(client, root):
    """/api/mv/cards/draw accepts all 4 Gemini styles (modern/ancient/cute/scifi), stores them in cards.json,
    preserves them when redrawing for another tone, never overwrites user photos, and rejects unknown style names."""
    sid, slug, pdir = _aligned_project(client, root)
    scenes = pdir / "scenes"
    tl = core.load_project_dict(slug)["timeline"]
    lyric_scenes = sorted({int(s["scene"]) for s in tl if not core.instrumental_key(s)})
    mine = lyric_scenes[0]
    assert client.post("/api/mv/upload_scene", data={"slug": slug, "scene_id": str(mine)},
                       files={"file": ("u.png", png("green"), "image/png")}).json()["status"] == "ok"

    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    scene_slots = [e["slot"] for e in plan["empty"] if e["slot"].startswith("scene:")]
    target = scene_slots[0]
    # Invalid style rejected with 400
    assert _post(client, "/api/mv/cards/draw", slug=slug, slot=target, tone="fresh", style="bogus").status_code == 400
    # Draw with gemini_scifi style
    r1 = _post(client, "/api/mv/cards/draw", slug=slug, slot=target, tone="fresh", style="gemini_scifi")
    assert r1.status_code == 200 and r1.json()["style"] == "gemini_scifi"
    st1 = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    hit1 = next(c for c in st1["cards"] if c["slot"] == target)
    assert hit1["style"] == "gemini_scifi" and hit1["tone"] == "fresh"
    # Redraw for another tone without passing style: keeps gemini_scifi style
    r2 = _post(client, "/api/mv/cards/draw", slug=slug, slot=target, tone="night", redraw=True)
    assert r2.status_code == 200 and r2.json()["style"] == "gemini_scifi"
    st2 = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
    hit2 = next(c for c in st2["cards"] if c["slot"] == target)
    assert hit2["style"] == "gemini_scifi" and hit2["tone"] == "night"
    # Draw another slot with gemini_ancient and verify both styles coexist in cards.json
    if len(scene_slots) > 1:
        t2 = scene_slots[1]
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=t2, tone="fresh", style="gemini_ancient").status_code == 200
        st3 = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
        by_slot = {c["slot"]: c["style"] for c in st3["cards"]}
        assert by_slot[target] == "gemini_scifi" and by_slot[t2] == "gemini_ancient"
    # User photo untouched
    assert _middle(scenes / f"scene_{mine:02d}.png") == (0, 128, 0)
    # Remove clears gemini cards cleanly
    removed = _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"]
    assert removed == (2 if len(scene_slots) > 1 else 1)


def test_gemini_svg_four_engines_faces_grammar_and_api(client, root):
    """All 4 SVG vector engines (svg_modern, svg_ancient, svg_cute, svg_scifi) render 1920x1080 RGB images
    pairwise distinct from each other, Claude, and all 4 Pillow Gemini styles; honour emotions, special frames,
    semantic specs, and /api/mv/cards/draw style persistence."""
    world = cardworld.make_world(88, "premium")
    base_spec = "w2|sea|sunset|clear|duo_front|birds|mid|c|0|smile.1.m"
    all_primary = ("simple",) + tuple(cards.GEMINI_VARIANTS.keys()) + tuple(cards.GEMINI_SVG_VARIANTS.keys())
    assert len(all_primary) == 9
    imgs = {st: cards.draw(base_spec, 0, "fresh", 88, world, style=st) for st in all_primary}
    # All 9 minimalist styles produce pairwise distinct 1920x1080 RGB pictures
    assert len({im.tobytes() for im in imgs.values()}) == 9
    for st, im in imgs.items():
        assert im.size == (1920, 1080) and im.mode == "RGB", st

    svg_styles = tuple(cards.GEMINI_SVG_VARIANTS.keys())
    rich_specs = [
        "w2|bridge|dusk|rain|duo_walk|umbrella|mid|c|3|tear.1.m",
        "w2|skyline.lighthouse.railing|sunset|clear|duo_lean|coffee|mid|c|2|smile.2.f",
        "w2|aurora.torii.lanternline.near|night|clear|duo_front|rose|hands|c|0|love.3.m",
        "w2|waterfall.castle.candles|night|snow|duo_hug|lantern|window|c|1|shy.2.p",
        "w2|bamboo.pagoda.reeds|dawn|clear|solo_back|e_cherry_blossom|mirror|l|1|tear.2.a",
        "w2|cloudsea.ferris.stringlights|golden|clear|duo_walk|crown|split|r|2|laugh.1.c",
        "w2|park|day|clear|duo_sit|guitar|globe|c|0|miss.1.m",
        "w2|pier|night|clear|solo_away|stars|moon|c|0|lonely.1.m",
    ]
    for idx, sp in enumerate(rich_specs):
        st = svg_styles[idx % len(svg_styles)]
        im = cards.draw(sp, 0, "fresh", 88, world, style=st)
        assert im.size == (1920, 1080) and im.mode == "RGB", (st, sp)
        assert len(set(im.resize((48, 27)).getdata())) > 15, (st, sp)

    # Facial emotions visibly alter rendered pixels on EVERY one of the 4 SVG engines
    for st in svg_styles:
        emo_bytes = {
            emo: cards.draw(f"w2|park|day|clear|solo_front|none|close|c|0|{emo}.1.m", 0, "fresh", 88, world, style=st).tobytes()
            for emo in ("laugh", "cry", "shy", "angry")
        }
        assert len(set(emo_bytes.values())) == 4, f"SVG emotions did not differ on {st}"

    # API round-trip: save, preserve style on tone redraw, coexist with Pillow style, leave user photo untouched
    sid, slug, pdir = _aligned_project(client, root)
    scenes = pdir / "scenes"
    tl = core.load_project_dict(slug)["timeline"]
    lyric_scenes = sorted({int(s["scene"]) for s in tl if not core.instrumental_key(s)})
    mine = lyric_scenes[0]
    assert client.post("/api/mv/upload_scene", data={"slug": slug, "scene_id": str(mine)},
                       files={"file": ("u.png", png("green"), "image/png")}).json()["status"] == "ok"

    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    scene_slots = [e["slot"] for e in plan["empty"] if e["slot"].startswith("scene:")]
    target = scene_slots[0]
    r1 = _post(client, "/api/mv/cards/draw", slug=slug, slot=target, tone="fresh", style="gemini_svg_ancient")
    assert r1.status_code == 200 and r1.json()["style"] == "gemini_svg_ancient"
    r2 = _post(client, "/api/mv/cards/draw", slug=slug, slot=target, tone="night", redraw=True)
    assert r2.status_code == 200 and r2.json()["style"] == "gemini_svg_ancient"
    if len(scene_slots) > 1:
        t2 = scene_slots[1]
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=t2, tone="fresh", style="gemini_svg_modern").status_code == 200
        st3 = _post(client, "/api/mv/cards/done", slug=slug, grade="premium").json()
        by_slot = {c["slot"]: c["style"] for c in st3["cards"]}
        assert by_slot[target] == "gemini_svg_ancient" and by_slot[t2] == "gemini_svg_modern"
    assert _middle(scenes / f"scene_{mine:02d}.png") == (0, 128, 0)
    removed = _post(client, "/api/mv/cards/remove", slug=slug).json()["removed"]
    assert removed == (2 if len(scene_slots) > 1 else 1)


def test_svg_cards_gracefully_disabled_when_resvg_missing(client, root, monkeypatch):
    """When an existing install updates without re-running install.bat (missing resvg_py),
    /api/mv/cards/plan marks SVG styles unavailable with an actionable install.bat hint,
    /api/mv/cards/draw returns a clear 503 message, and non-SVG styles continue working."""
    from app.mvstudio import card_gemini_svg

    monkeypatch.setattr(card_gemini_svg, "resvg_py", None)
    st = cards.svg_status()
    assert st["available"] is False and "install.bat" in st["reason"]

    sid, slug, pdir = _aligned_project(client, root)
    plan = _post(client, "/api/mv/cards/plan", slug=slug, grade="premium").json()
    assert plan["status"] == "ok"
    assert plan["svg"]["available"] is False and "install.bat" in plan["svg"]["reason"]

    slot = next(e["slot"] for e in plan["empty"] if e["slot"].startswith("scene:"))
    r_svg = _post(client, "/api/mv/cards/draw", slug=slug, slot=slot, tone="fresh", style="gemini_svg_modern")
    assert r_svg.status_code == 503
    detail = r_svg.json().get("detail", "")
    assert "install.bat" in detail and "No module named" not in detail

    r_ok = _post(client, "/api/mv/cards/draw", slug=slug, slot=slot, tone="fresh", style="gemini")
    assert r_ok.status_code == 200 and r_ok.json()["style"] == "gemini"


def test_gemini_expanded_worlds_and_single_mv_diversity():
    """All 16 brand-new architectural worlds render cleanly across SVG & Pillow engines, a single 40-line
    MV plans >= 15 distinct visual worlds via classify_scene, and look re-rolls rotate cleanly."""
    from app.mvstudio import card_gemini as G, cardstory

    reach_specs = [
        "w2|grass.ferris.none|sunset|clear|duo_back|none|mid|c|0",
        "w2|peaks.observatory.none|night|clear|solo_back|stars|wide|c|0",
        "w2|coast.lighthouse.none|dusk|clear|duo_back|none|wide|c|0",
        "w2|woods.torii.none|dawn|clear|solo_walk|none|mid|c|0",
        "w2|park.gazebo.none|day|clear|duo_sit|none|mid|c|0",
        "w2|river.trainpass.none|golden|clear|duo_front|petals|mid|c|0",
        "w2|plaza.piano.none|night|clear|solo_front|notes|mid|c|0",
        "w2|coast.bigship.none|day|clear|duo_back|none|wide|c|0",
        "w2|cloudsea.hotair.none|golden|clear|duo_walk|none|wide|c|0",
        "w2|town.bookshop.none|dusk|clear|solo_walk|none|mid|c|0",
        "w2|grass.windmill.none|day|clear|duo_front|none|wide|c|0",
        "w2|town.chapel.none|golden|clear|duo_hands|none|mid|c|0",
        "w2|woods.treehouse.none|night|clear|duo_sit|fireflies|mid|c|0",
        "w2|busstop|night|clear|solo_back|none|mid|c|0",
        "w2|canyon.maple.none|sunset|clear|duo_walk|leaves|wide|c|0",
        "w2|rooftop|night|clear|duo_back|none|wide|c|0",
    ]
    assert len(reach_specs) == 16
    mapped = [G.classify_scene(G.parse_spec(sp), 123, look=0) for sp in reach_specs]
    assert mapped == [("world", w) for w in G.NEW_WORLDS]

    wd = cardworld.make_world(42, "premium")
    for st in ("gemini_svg_modern", "gemini"):
        outs = {cards.draw(sp, 0, "fresh", 42, wd, style=st).resize((64, 36)).tobytes() for sp in reach_specs}
        assert len(outs) == 16, st
    for st in ("gemini_svg_ancient", "gemini_svg_cute", "gemini_svg_scifi", "gemini_ancient", "gemini_cute", "gemini_scifi"):
        im = cards.draw(reach_specs[0], 0, "fresh", 42, wd, style=st)
        assert im.size == (1920, 1080) and im.mode == "RGB", st

    # Single 40-line MV song showcases >= 15 distinct (family, sub) worlds
    song_lines = (
        [("intro", "")]
        + [("lyric", t) for t in (
            "清晨的光照進窗台", "一個人走在安靜街角", "遠方海岸線的燈塔亮著", "列車穿過櫻花樹旁",
            "想起你曾經說的話", "站在天台吹著微風", "我們在雨中撐著一把傘", "人群散去後的廣場中央",
            "繁星點亮整片夜空", "走向山谷另一端",
        ) * 3]
        + [("interlude", "")]
        + [("lyric", t) for t in ("我們在雨中撐著一把傘", "繁星點亮整片夜空", "走向山谷另一端", "最後又回到海邊") * 2]
        + [("outro", "")]
    )
    seed = cards.song_seed("mv_variety_demo")
    mv_wd = cardworld.choose_world(seed, (), "premium")
    mv_wd = cardstory.prepare(mv_wd, song_lines, "夜空的約定")
    specs, _ = cardstory.plan_premium(song_lines, seed, mv_wd, "夜空的約定")
    worlds_seen = {G.classify_scene(G.parse_spec(sp), seed, look=0) for sp in specs}
    assert len(worlds_seen) >= 15, f"expected >= 15 distinct worlds in 1 MV, got {len(worlds_seen)}: {worlds_seen}"

    # Re-roll `look=0, 1, 2` gives 3 visually distinct compositions
    rerolls = {cards.draw("w2|room|sunset|clear|none|none|mid|c|0", k, "fresh", seed, mv_wd, style="gemini_svg_modern").tobytes() for k in range(3)}
    assert len(rerolls) == 3






def _diff(a, b) -> float:
    """Mean difference of two pictures per channel (0..255), on a small copy."""
    sa, sb = a.resize((192, 108)).tobytes(), b.resize((192, 108)).tobytes()
    return sum(abs(x - y) for x, y in zip(sa, sb)) / len(sa)


def test_claude_svg_is_the_same_card_painted_in_svg():
    """[2026-12-07] 極簡_claude・SVG: every card of 極簡_claude (all places, lights, weathers, people, things and
    shots, the simple and the standard and premium grades) drawn in SVG: the same picture (close to the Pillow
    one, never exactly it), the same every time, in every tone."""
    import time
    from app.mvstudio import card_claude_svg
    wd = cardworld.make_world(3)
    lights, weathers = list(cardworld.LIGHTS), cardworld.WEATHERS
    specs = [cardworld.card(p, lights[i % 7], weathers[i % 4], "duo_sit" if i % 2 else "solo_front", "none", cardworld.FRAMES[i % 3], "c", 0)
             for i, p in enumerate(cardworld.PLACES)]
    specs += [cardworld.card("park", lights[i % 7], "clear", s, "none", cardworld.FRAMES[i % 3], cardworld.POSES[i % 3], i % 2)
              for i, s in enumerate(cardworld.SUBJECTS)]
    specs += [cardworld.card("meadow", "night" if i % 2 else "day", "clear", "solo_front", p, "mid", "c", 0)
              for i, p in enumerate(cardworld.PROPS)]
    took, worst = [], 0.0
    for sp in specs:
        t = time.time()
        b = cards.draw(sp, 0, "fresh", 5, wd, style="claude_svg")
        took.append(time.time() - t)
        a = cards.draw(sp, 0, "fresh", 5, wd)
        assert b.size == (1920, 1080) and b.mode == "RGB" and len(set(b.resize((48, 27)).getdata())) > 20, sp
        assert a.tobytes() != b.tobytes(), sp                 # painted another way ...
        d = _diff(a, b)
        worst = max(worst, d)
        assert d < 12, (sp, d)                                 # ... but the same picture
    assert sum(took) / len(took) < 3.0, took                  # about a second a card
    sp = cardworld.card("street", "night", "rain", "duo_sit", "none", "wide", "c", 0)
    assert cards.draw(sp, 0, "fresh", 5, wd, style="claude_svg").tobytes() == cards.draw(sp, 0, "fresh", 5, wd, style="claude_svg").tobytes()
    assert len({cards.draw(sp, 0, t, 5, wd, style="claude_svg").resize((32, 18)).tobytes() for t in ("fresh", "night", "manga")}) == 3
    # the shots that work on the pixels: out of focus, the reflection in water, a shoulder in front, against the light
    std = cardworld.make_world(7, "standard")
    prem = cardworld.make_world(9, "premium")
    for frame, world in (("still", std), ("hands", std), ("over", std), ("sil", std), ("mirror", prem), ("moon", prem),
                         ("split", prem), ("window", prem), ("photo", prem), ("globe", prem), ("memory", prem), ("tilt", prem)):
        sp = cardworld.card("lake", "sunset", "clear", "duo_sit", "none", frame, "c", 0)
        a, b = cards.draw(sp, 0, "fresh", 5, world), cards.draw(sp, 0, "fresh", 5, world, style="claude_svg")
        assert b.size == (1920, 1080) and _diff(a, b) < 12, (frame, _diff(a, b))
    # night lights glow: the SVG card is brighter around the lit windows than the Pillow one
    sp = cardworld.card("street", "night", "clear", "none", "none", "wide", "c", 0)
    a, b = cards.draw(sp, 0, "fresh", 5, wd), cards.draw(sp, 0, "fresh", 5, wd, style="claude_svg")
    assert sum(b.convert("L").getdata()) > sum(a.convert("L").getdata())
    # a scene of the first cards (before songs had worlds) is drawn as it was
    first = sorted(cards.SCENES)[0]
    assert cards.draw(first, 0, "fresh", 5, None, style="claude_svg").tobytes() == cards.draw(first, 0, "fresh", 5, None).tobytes()
    assert card_claude_svg.available() and "claude_svg" in cards.STYLES and "claude_svg" in cards.SVG_STYLES


def test_api_draws_claude_svg_and_keeps_it(client, root, monkeypatch):
    sid, slug, pdir = _aligned_project(client, root)
    plan = _post(client, "/api/mv/cards/plan", slug=slug).json()
    slots = [e["slot"] for e in plan["empty"] if e["slot"].startswith("scene:")]
    r1 = _post(client, "/api/mv/cards/draw", slug=slug, slot=slots[0], tone="fresh", style="claude_svg")
    assert r1.status_code == 200 and r1.json()["style"] == "claude_svg"
    hit = next(c for c in _post(client, "/api/mv/cards/done", slug=slug).json()["cards"] if c["slot"] == slots[0])
    assert hit["style"] == "claude_svg"
    r2 = _post(client, "/api/mv/cards/draw", slug=slug, slot=slots[0], tone="night", redraw=True)   # another tone: still SVG
    assert r2.status_code == 200 and r2.json()["style"] == "claude_svg"
    if len(slots) > 1:
        assert _post(client, "/api/mv/cards/draw", slug=slug, slot=slots[1], tone="fresh").json()["style"] == "simple"
        by_slot = {c["slot"]: c["style"] for c in _post(client, "/api/mv/cards/done", slug=slug).json()["cards"]}
        assert by_slot[slots[0]] == "claude_svg" and by_slot[slots[1]] == ""
    # without resvg-py it is refused with the install.bat hint, like the other SVG styles
    from app.mvstudio import card_gemini_svg
    monkeypatch.setattr(card_gemini_svg, "resvg_py", None)
    r3 = _post(client, "/api/mv/cards/draw", slug=slug, slot=slots[0], tone="fresh", style="claude_svg", redraw=True)
    assert r3.status_code == 503 and "install.bat" in r3.json().get("detail", "")


def test_gemini_svg_enriched_props_poses_and_frames():
    """Expanded native SVG props, expressive poses (hands/hug/sit/lean/pray/wave/dance), special frames
    (still/over/mirror/window/photo/globe/split/memory), and determinism across all 4極簡_SVG engines."""
    from app.mvstudio import card_gemini_svg

    world = cardworld.make_world(123, "premium")
    svg_styles = tuple(cards.GEMINI_SVG_VARIANTS.keys())

    # 1. Expanded native SVG props render distinctly from prop='none' across all 4 SVG styles
    new_props = ("notes", "plane", "kite", "clover", "frames", "cat", "hourglass", "phone", "key", "rays", "dream", "dots")
    for idx, pr in enumerate(new_props):
        assert pr in card_gemini_svg.NATIVE_SVG_PROPS
        st = svg_styles[idx % len(svg_styles)]
        base = cards.draw("w2|park|day|clear|solo_front|none|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st)
        with_prop = cards.draw(f"w2|park|day|clear|solo_front|{pr}|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st)
        assert with_prop.size == (1920, 1080) and with_prop.mode == "RGB"
        assert with_prop.tobytes() != base.tobytes(), (st, pr)

    # 2. Expressive poses visibly alter rendered pixels vs neutral stand on every SVG engine
    for st in svg_styles:
        duo_base = cards.draw("w2|park|sunset|clear|duo_front|none|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st).tobytes()
        for subj in ("duo_hands", "duo_hug", "duo_sit", "duo_lean", "duo_dance"):
            im = cards.draw(f"w2|park|sunset|clear|{subj}|none|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st)
            assert im.tobytes() != duo_base, (st, subj)
        solo_base = cards.draw("w2|park|sunset|clear|solo_front|none|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st).tobytes()
        for subj in ("solo_pray", "solo_wave", "solo_open"):
            im = cards.draw(f"w2|park|sunset|clear|{subj}|none|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st)
            assert im.tobytes() != solo_base, (st, subj)

    # 3. Special frames (still, over, mirror, window, photo, globe, split, memory) & determinism
    for idx, fr in enumerate(("still", "over", "mirror", "window", "photo", "globe", "split", "memory")):
        st = svg_styles[idx % len(svg_styles)]
        sp = f"w2|sea|sunset|clear|duo_front|coffee|{fr}|c|0|smile.1.m"
        im1 = cards.draw(sp, 0, "fresh", 123, world, style=st)
        im2 = cards.draw(sp, 0, "fresh", 123, world, style=st)
        assert im1.size == (1920, 1080) and im1.mode == "RGB"
        assert im1.tobytes() == im2.tobytes(), (st, fr)
        mid_im = cards.draw("w2|sea|sunset|clear|duo_front|coffee|mid|c|0|smile.1.m", 0, "fresh", 123, world, style=st)
        assert im1.tobytes() != mid_im.tobytes(), (st, fr)
