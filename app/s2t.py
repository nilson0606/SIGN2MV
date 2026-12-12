"""Simplified -> Traditional Chinese (Taiwan), for the lyrics Whisper heard ("自動聽寫歌詞").

Whisper writes Mandarin in Simplified, Traditional or a mix of both within one song. The text it heard is
shown to the user as a draft of the lyrics, so it is put into Traditional Chinese the way OpenCC's s2tw
does it: the longest phrase of STPhrases at each place (发 is 發 in 出发 but 髮 in 头发), else the first
choice of STCharacters, then the Taiwan variants (着 -> 著). The data files in app/opencc/ are OpenCC's
own (Apache-2.0, see app/opencc/LICENSE and THIRD_PARTY.md).

A character Whisper already wrote in Traditional is kept as it is; for finding phrases it is read as its
Simplified form (app/t2s_chars.txt), so 頭发 still finds 头发. Text with Japanese kana is left alone
(its kanji are not Simplified Chinese).
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

from . import lyric_align

DATA = Path(__file__).with_name("opencc")

_TABLES: Optional[Tuple[Dict[str, str], Dict[str, str], int, Dict[str, str], Dict[str, str], int]] = None

# OpenCC entries that are wrong far more often than right in lyrics: 别着 -> 彆着 (so 别着急 -> 彆著急), and
# 秘 -> 祕 in every phrase (祕密, 神祕: the Ministry of Education form; lyrics and almost everyone write 秘)
OVERRIDES = {"别着": "別着"}
AFTER = {"祕": "秘"}       # on what the conversion wrote, not on what Whisper already wrote


def _load(name: str) -> Dict[str, str]:
    """key -> first value of an OpenCC dictionary file (key<TAB>value value ...; # comments)."""
    out: Dict[str, str] = {}
    try:
        text = (DATA / name).read_text(encoding="utf-8")
    except OSError:
        return out
    for line in text.splitlines():
        if not line or line.startswith("#") or "\t" not in line:
            continue
        key, values = line.split("\t", 1)
        first = values.split(" ")[0]
        if key and len(first) == len(key):
            out[key] = first
    return out


def _tables():
    global _TABLES
    if _TABLES is None:
        chars, phrases = _load("STCharacters.txt"), {**_load("STPhrases.txt"), **OVERRIDES}
        tw_chars, tw_phrases = _load("TWVariants.txt"), _load("TWVariantsPhrases.txt")
        _TABLES = (chars, phrases, max(map(len, phrases), default=1),
                   tw_chars, tw_phrases, max(map(len, tw_phrases), default=1))
    return _TABLES


def _convert(text: str, chars: Dict[str, str], phrases: Dict[str, str], longest: int) -> str:
    """Forward maximum matching: the longest phrase starting here, else the character on its own.
    Every value is as long as its key, so the result lines up with the input character by character."""
    out = []
    i, n = 0, len(text)
    while i < n:
        for size in range(min(longest, n - i), 1, -1):
            hit = phrases.get(text[i:i + size])
            if hit is not None:
                out.append(hit)
                i += size
                break
        else:
            out.append(chars.get(text[i], text[i]))
            i += 1
    return "".join(out)


def _has_kana(text: str) -> bool:
    return any(0x3040 <= ord(ch) <= 0x30FF for ch in text)


def to_traditional(text: str) -> str:
    text = str(text or "")
    if not text or _has_kana(text):
        return text
    chars, phrases, longest, tw_chars, tw_phrases, tw_longest = _tables()
    t2s = lyric_align._t2s()
    simple = "".join(t2s.get(ch, ch) for ch in text)
    first = "".join(AFTER.get(ch, ch) for ch in _convert(simple, chars, phrases, longest))
    # keep what was already Traditional (or a variant the user may prefer, like 妳), take the rest
    kept = "".join(o if o != s else c for o, s, c in zip(text, simple, first))
    return _convert(kept, tw_chars, tw_phrases, tw_longest)
