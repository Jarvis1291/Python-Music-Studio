"""Small, side-effect-free helpers used by DEV//MUSIC Studio Pro."""
import re
from pathlib import Path

_LRC_TIMESTAMP = re.compile(r"\[(\d{1,2}):(\d{2})(?:[.:](\d{1,3}))?\]")

def parse_lrc(path):
    parsed = []
    try:
        lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError, TypeError, ValueError):
        return []

    for line in lines:
        stamps = _LRC_TIMESTAMP.findall(line)
        lyric = re.sub(r"\[[^\]]+\]", "", line).strip()
        if not lyric:
            continue
        for minute, second, fraction in stamps:
            seconds = int(second)
            if seconds >= 60:
                continue
            fraction_value = int(fraction) / (10 ** len(fraction)) if fraction else 0.0
            parsed.append((int(minute) * 60 + seconds + fraction_value, lyric))
    return sorted(parsed, key=lambda item: item[0])

def active_lyric_index(lyrics, position):
    found = -1
    for index, (stamp, _line) in enumerate(lyrics):
        if position >= stamp:
            found = index
        else:
            break
    return found

def fmt_time(milliseconds):
    total = max(0, int(milliseconds / 1000))
    return f"{total // 60:02}:{total % 60:02}"