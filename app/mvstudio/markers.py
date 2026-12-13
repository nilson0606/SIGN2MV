"""Words the MV workspace writes into a project's timeline by itself (the intro, outro and interlude cards and
the filler lines of an unfinished timeline), in the project's language ("zh" or "en", the project's
credit_lang), and how to tell which card a "～ … ～" line is, whichever language it was written in.

Chinese projects get exactly the words they always had. English words are only recognised at the start of a
line ("～ Intro", "～ Outro", "～ Interlude"), so a song title that happens to contain one of them does not
turn a line into a card.
"""
from __future__ import annotations

import re

_EN_WORD = {role: re.compile(rf"^～\s*{role}\b", re.IGNORECASE) for role in ("intro", "outro", "interlude")}
_ZH_WORDS = {"intro": ("前奏",), "outro": ("尾奏",), "interlude": ("間奏", "间奏")}


def _en(lang: str | None) -> bool:
    return lang == "en"


def has_word(text: str, role: str) -> bool:
    """True if the line names that card (role: intro, outro or interlude) in Chinese or English. Callers check
    the leading ～ themselves where they need it, as they always did."""
    t = str(text or "").strip()
    return any(w in t for w in _ZH_WORDS[role]) or bool(_EN_WORD[role].match(t))


def intro_text(title: str, lang: str | None = "zh") -> str:
    return f"～ Intro · {title} ～" if _en(lang) else f"～ 前奏 · {title} ～"


def outro_text(title: str, lang: str | None = "zh") -> str:
    return f"～ Outro · {title} · Thank you for listening ～" if _en(lang) else f"～ 尾奏 · {title} 感謝聆聽 ～"


def interlude_text(lang: str | None = "zh") -> str:
    return "～ Interlude ～" if _en(lang) else "～ 間奏 ～"


def untitled(lang: str | None = "zh") -> str:
    return "Untitled" if _en(lang) else "精選金曲"


def placeholder_line(n: int, lang: str | None = "zh") -> str:
    """A line of the fallback timeline for a photo that has no lyric yet."""
    return f"Line {n:02d} (click to edit the text and timing)" if _en(lang) else f"第 {n:02d} 段歌詞（可直接點擊修改文字與微調時間）"


def placeholder_scene(n: int, lang: str | None = "zh") -> str:
    """A line added so that every photo gets a time slot."""
    return (f"Scene {n:02d} (type the lyric here or adjust the timing)" if _en(lang)
            else f"第 {n:02d} 段分鏡字幕（可在此輸入歌詞或微調時間）")


def numbered_line(n: int, lang: str | None = "zh") -> str:
    return f"Line {n:02d}" if _en(lang) else f"第 {n:02d} 段歌詞"


def bridge_line(n: int, lang: str | None = "zh") -> str:
    """A line for a long instrumental part when the timeline is made from Whisper alone."""
    return (f"(Interlude / instrumental part {n} · replace with the lyric)" if _en(lang)
            else f"（間奏／器樂旋律段落 {n} · 可直接改為對應歌詞）")
