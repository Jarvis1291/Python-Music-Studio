import os
import sys
import time
import math
import random
import re
from pathlib import Path

# DEV//MUSIC Studio Pro
# Requirements: pygame, python-vlc, and VLC Media Player.

VLC_PATHS = [
    r"C:\Program Files\VideoLAN\VLC",
    r"C:\Program Files (x86)\VideoLAN\VLC",
]
for candidate in VLC_PATHS:
    if os.path.isdir(candidate):
        if hasattr(os, "add_dll_directory"):
            try:
                os.add_dll_directory(candidate)
            except OSError:
                pass
        os.environ["PATH"] = candidate + os.pathsep + os.environ.get("PATH", "")
        break

try:
    import pygame
    import vlc
except ImportError as exc:
    raise SystemExit(
        f"Missing Python package: {exc}\n"
        "Open PowerShell and run: py -m pip install pygame python-vlc"
    )

import tkinter as tk
from tkinter import filedialog, messagebox

pygame.init()
pygame.display.set_caption("DEV//MUSIC — Studio Pro")
screen = pygame.display.set_mode((1180, 760), pygame.RESIZABLE)
clock = pygame.time.Clock()
pygame.mouse.set_visible(True)

# Palette
BG = (7, 11, 19)
PANEL = (15, 22, 34)
PANEL_2 = (19, 29, 43)
EDGE = (34, 54, 72)
WHITE = (232, 241, 248)
MUTED = (127, 149, 166)
CYAN = (49, 215, 244)
GREEN = (65, 239, 165)
PURPLE = (178, 116, 255)
RED = (255, 105, 125)

FONT = pygame.font.SysFont("Segoe UI", 16)
SMALL = pygame.font.SysFont("Segoe UI", 12)
MED = pygame.font.SysFont("Segoe UI Semibold", 19)
BIG = pygame.font.SysFont("Segoe UI Semibold", 29)
HUGE = pygame.font.SysFont("Segoe UI Semibold", 36)

ROOT = Path(__file__).resolve().parent
PLAYLIST = []
current = -1
lyrics = []
playing = False
volume = 72
shuffle = False
repeat = False
search_text = ""
search_focused = False
playlist_scroll = 0
lyric_scroll = 0
notice = "Add music to build your library"
notice_until = 0
last_auto_next = 0
visual_phase = 0.0
hitboxes = {}
rng = random.Random()

try:
    vlc_instance = vlc.Instance("--no-video", "--quiet")
    player = vlc_instance.media_player_new()
except Exception as exc:
    raise SystemExit(
        "VLC could not start. Install VLC Media Player (64-bit) and python-vlc.\n"
        + str(exc)
    )


def set_notice(message, seconds=3):
    global notice, notice_until
    notice = message
    notice_until = time.time() + seconds


def text(surface, value, x, y, color=WHITE, font=FONT):
    image = font.render(str(value), True, color)
    surface.blit(image, (int(x), int(y)))
    return image.get_rect(topleft=(int(x), int(y)))


def fit_text(value, font, max_width):
    value = str(value)
    if font.size(value)[0] <= max_width:
        return value
    while value and font.size(value + "…")[0] > max_width:
        value = value[:-1]
    return value + "…"


def panel(rect, color=PANEL, radius=16, border=EDGE):
    pygame.draw.rect(screen, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(screen, border, rect, 1, border_radius=radius)


def button(key, rect, label, color=CYAN, fill=PANEL_2, font=SMALL):
    hitboxes[key] = pygame.Rect(rect)
    hovered = hitboxes[key].collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(screen, fill if not hovered else (28, 43, 59), rect, border_radius=9)
    pygame.draw.rect(screen, color if hovered else EDGE, rect, 1, border_radius=9)
    image = font.render(label, True, color if hovered else WHITE)
    screen.blit(image, image.get_rect(center=pygame.Rect(rect).center))


def open_dialog(multiple=True, filetypes=None, title="Choose audio"):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        if multiple:
            result = filedialog.askopenfilenames(
                title=title,
                filetypes=filetypes or [("Audio files", "*.mp3 *.wav *.flac *.ogg *.m4a"), ("All files", "*.*")]
            )
        else:
            result = filedialog.askopenfilename(
                title=title,
                filetypes=filetypes or [("LRC lyrics", "*.lrc"), ("Text files", "*.txt"), ("All files", "*.*")]
            )
    finally:
        root.destroy()
    return result


def parse_lrc(path):
    parsed = []
    try:
        for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
            stamps = re.findall(r"\[(\d{1,2}):(\d{2})(?:[.:](\d{1,3}))?\]", line)
            lyric = re.sub(r"\[[^\]]+\]", "", line).strip()
            if not lyric:
                continue
            for minute, second, fraction in stamps:
                frac = float("0." + fraction) if fraction else 0.0
                parsed.append((int(minute) * 60 + int(second) + frac, lyric))
    except (OSError, UnicodeError):
        return []
    return sorted(parsed, key=lambda item: item[0])


def load_lyrics_for_song(path):
    global lyrics, lyric_scroll
    lrc = Path(path).with_suffix(".lrc")
    lyrics = parse_lrc(lrc) if lrc.exists() else []
    lyric_scroll = 0
    if lyrics:
        set_notice(f"Loaded {len(lyrics)} lyric cues")
    else:
        set_notice("No matching .lrc file — use LOAD LYRICS")


def add_songs():
    files = open_dialog()
    if not files:
        return
    added = 0
    for item in files:
        path = Path(item)
        if path.exists() and path not in PLAYLIST:
            PLAYLIST.append(path)
            added += 1
    set_notice(f"Added {added} track(s)")
    if current < 0 and PLAYLIST:
        load_song(0)


def add_lyrics():
    global lyrics, lyric_scroll
    if current < 0:
        set_notice("Choose a song first")
        return
    chosen = open_dialog(multiple=False, title="Choose synchronized LRC lyrics")
    if not chosen:
        return
    lyrics = parse_lrc(chosen)
    lyric_scroll = 0
    if lyrics:
        set_notice(f"Loaded {len(lyrics)} lyric cues")
    else:
        set_notice("No timestamped lines found in that file")


def load_song(index, autoplay=True):
    global current, playing, lyrics, lyric_scroll, last_auto_next
    if not PLAYLIST:
        return
    index %= len(PLAYLIST)
    path = PLAYLIST[index]
    try:
        player.stop()
        media = vlc_instance.media_new(str(path))
        player.set_media(media)
        player.audio_set_volume(volume)
        current = index
        load_lyrics_for_song(path)
        if autoplay:
            player.play()
            playing = True
        else:
            playing = False
        last_auto_next = time.time()
    except Exception as exc:
        playing = False
        set_notice(f"Playback error: {exc}")


def toggle_play():
    global playing
    if current < 0:
        if PLAYLIST:
            load_song(0)
        else:
            add_songs()
        return
    if player.is_playing():
        player.pause()
        playing = False
    else:
        state = player.get_state()
        if state == vlc.State.Ended:
            player.stop()
            player.set_time(0)
        player.play()
        playing = True


def next_song():
    if not PLAYLIST:
        return
    if shuffle and len(PLAYLIST) > 1:
        choices = [i for i in range(len(PLAYLIST)) if i != current]
        load_song(rng.choice(choices))
    else:
        load_song((current + 1) % len(PLAYLIST))


def previous_song():
    if not PLAYLIST:
        return
    if player.get_time() > 4000:
        player.set_time(0)
    else:
        load_song((current - 1) % len(PLAYLIST))


def seek_to_x(x, bar):
    length = player.get_length()
    if length > 0 and bar.width > 0:
        ratio = max(0.0, min(1.0, (x - bar.x) / bar.width))
        player.set_time(int(length * ratio))


def fmt_time(ms):
    total = max(0, int(ms / 1000))
    return f"{total // 60:02}:{total % 60:02}"


def active_lyric_index(position):
    found = -1
    for i, (stamp, _) in enumerate(lyrics):
        if position >= stamp:
            found = i
        else:
            break
    return found


def draw_background(w, h):
    screen.fill(BG)
    # Quiet animated vertical code traces; intentionally subdued behind panels.
    for i in range(28):
        x = (i * 47 + int(time.time() * (8 + i % 4))) % max(w, 1)
        y = (i * 83 + int(time.time() * (17 + i % 5))) % max(h, 1)
        pygame.draw.line(screen, (13, 28, 38), (x, y), (x, min(h, y + 35)), 1)


def draw_wave(rect, active):
    global visual_phase
    visual_phase += 0.08 if active else 0.025
    mid = rect.centery
    points = []
    for x in range(rect.left, rect.right, 5):
        t = (x - rect.left) / max(1, rect.width)
        amp = (10 + 13 * abs(math.sin(t * 9 + visual_phase))) if active else 3
        y = mid + math.sin(t * 20 + visual_phase) * amp
        points.append((x, int(y)))
    if len(points) > 1:
        pygame.draw.lines(screen, CYAN, False, points, 2)
        for x, y in points[::8]:
            pygame.draw.circle(screen, PURPLE, (x, y), 2)


def draw():
    global hitboxes
    hitboxes = {}
    w, h = screen.get_size()
    draw_background(w, h)
    margin = 22
    header = pygame.Rect(margin, 18, w - margin * 2, 70)
    panel(header, (12, 19, 30), 15)
    text(screen, "DEV//MUSIC", 42, 30, CYAN, BIG)
    text(screen, "STUDIO PRO", 245, 44, MUTED, SMALL)
    pygame.draw.circle(screen, GREEN, (w - 165, 53), 5)
    text(screen, "AUDIO ENGINE READY", w - 150, 44, GREEN, SMALL)

    left_w = max(270, int(w * 0.285))
    left = pygame.Rect(margin, 104, left_w, h - 126)
    right = pygame.Rect(left.right + 16, 104, w - left.right - margin - 16, h - 126)
    panel(left)
    panel(right)

    # Library
    text(screen, "YOUR LIBRARY", left.x + 20, left.y + 18, WHITE, MED)
    text(screen, f"{len(PLAYLIST)} TRACKS", left.x + 20, left.y + 48, MUTED, SMALL)
    button("add", (left.right - 112, left.y + 17, 92, 34), "+ ADD", GREEN)
    search_rect = pygame.Rect(left.x + 18, left.y + 75, left.width - 36, 36)
    pygame.draw.rect(screen, PANEL_2, search_rect, border_radius=8)
    pygame.draw.rect(screen, EDGE, search_rect, 1, border_radius=8)
    text(screen, "⌕  " + (search_text if search_text else "Search your music..."), search_rect.x + 11, search_rect.y + 9, MUTED if not search_text else WHITE, SMALL)
    hitboxes["search"] = search_rect

    list_top = left.y + 125
    list_bottom = left.bottom - 74
    visible = [i for i, p in enumerate(PLAYLIST) if search_text.lower() in p.name.lower()]
    max_rows = max(1, (list_bottom - list_top) // 49)
    max_scroll = max(0, len(visible) - max_rows)
    global playlist_scroll
    playlist_scroll = min(playlist_scroll, max_scroll)
    for row, index in enumerate(visible[playlist_scroll:playlist_scroll + max_rows]):
        y = list_top + row * 49
        r = pygame.Rect(left.x + 12, y, left.width - 24, 42)
        selected = index == current
        pygame.draw.rect(screen, (23, 43, 55) if selected else PANEL_2, r, border_radius=9)
        if selected:
            pygame.draw.rect(screen, CYAN, r, 1, border_radius=9)
        text(screen, "♫" if selected else "♪", r.x + 11, r.y + 11, CYAN if selected else MUTED, FONT)
        text(screen, fit_text(PLAYLIST[index].stem, FONT, r.width - 58), r.x + 37, r.y + 6, WHITE if selected else MUTED, SMALL)
        text(screen, "NOW PLAYING" if selected else "LOCAL FILE", r.x + 37, r.y + 23, CYAN if selected else (85, 106, 122), SMALL)
        hitboxes[f"track_{index}"] = r
    if not visible:
        text(screen, "No matching tracks", left.x + 22, list_top + 15, MUTED, SMALL)
    button("lyrics", (left.x + 16, left.bottom - 55, left.width - 32, 36), "LOAD LYRICS (.LRC)", PURPLE)

    # Main player
    inner_x = right.x + 26
    inner_w = right.width - 52
    current_name = PLAYLIST[current].stem if 0 <= current < len(PLAYLIST) else "Nothing playing"
    text(screen, "NOW PLAYING", inner_x, right.y + 20, CYAN, SMALL)
    text(screen, fit_text(current_name, HUGE, inner_w - 10), inner_x, right.y + 43, WHITE, HUGE)
    text(screen, "LOCAL VLC PLAYBACK  •  MP3 / WAV / FLAC / OGG / M4A", inner_x, right.y + 91, MUTED, SMALL)

    # Visualizer card
    visual = pygame.Rect(inner_x, right.y + 122, inner_w, 92)
    panel(visual, (11, 18, 29), 12, EDGE)
    draw_wave(visual.inflate(-24, -18), playing)
    text(screen, "LIVE VISUAL", visual.x + 13, visual.y + 9, MUTED, SMALL)

    # Lyrics card
    lyric_card = pygame.Rect(inner_x, right.y + 230, inner_w, max(130, int((right.height - 400) * 0.72)))
    panel(lyric_card, (11, 18, 29), 12, EDGE)
    text(screen, "LYRICS", lyric_card.x + 17, lyric_card.y + 13, PURPLE, SMALL)
    pos_s = max(0, player.get_time() / 1000)
    active = active_lyric_index(pos_s)
    if lyrics:
        start = max(0, active - 1 - lyric_scroll)
        end = min(len(lyrics), start + 4)
        for idx in range(start, end):
            stamp, line = lyrics[idx]
            is_active = idx == active
            color = CYAN if is_active else (151, 169, 184)
            font = MED if is_active else FONT
            line_y = lyric_card.y + 44 + (idx - start) * 31
            text(screen, fit_text(line, font, lyric_card.width - 42), lyric_card.x + 20, line_y, color, font)
        if active < 0:
            text(screen, "Lyrics will appear when the first timestamp is reached.", lyric_card.x + 20, lyric_card.y + 57, MUTED, SMALL)
    else:
        text(screen, "No synchronized lyrics loaded.", lyric_card.x + 20, lyric_card.y + 55, WHITE, FONT)
        text(screen, "Place a same-name .lrc beside the audio, or use LOAD LYRICS.", lyric_card.x + 20, lyric_card.y + 82, MUTED, SMALL)

    # Transport section pinned to bottom
    transport_y = right.bottom - 128
    pygame.draw.line(screen, EDGE, (inner_x, transport_y), (right.right - 26, transport_y), 1)
    length = max(0, player.get_length())
    pos = max(0, player.get_time())
    text(screen, fmt_time(pos), inner_x, transport_y + 12, WHITE, SMALL)
    text(screen, fmt_time(length), right.right - 72, transport_y + 12, MUTED, SMALL)
    bar = pygame.Rect(inner_x, transport_y + 34, inner_w, 6)
    pygame.draw.rect(screen, (48, 64, 79), bar, border_radius=4)
    ratio = min(1.0, pos / length) if length else 0
    fill = pygame.Rect(bar.x, bar.y, int(bar.width * ratio), bar.height)
    if fill.width:
        pygame.draw.rect(screen, CYAN, fill, border_radius=4)
    pygame.draw.circle(screen, WHITE, (bar.x + int(bar.width * ratio), bar.centery), 5)
    hitboxes["seek"] = pygame.Rect(bar.x, bar.y - 10, bar.width, 26)

    controls_y = transport_y + 57
    button("prev", (inner_x, controls_y, 45, 34), "◀", CYAN)
    button("play", (inner_x + 56, controls_y - 3, 88, 40), "Ⅱ  PAUSE" if playing else "▶  PLAY", GREEN, font=SMALL)
    button("next", (inner_x + 155, controls_y, 45, 34), "▶", PURPLE)
    button("shuffle", (inner_x + 218, controls_y, 74, 34), "SHUFFLE" if shuffle else "SHUFFLE", GREEN if shuffle else MUTED)
    button("repeat", (inner_x + 300, controls_y, 66, 34), "REPEAT" if repeat else "REPEAT", PURPLE if repeat else MUTED)

    vol_x = inner_x + 385
    text(screen, f"VOL {volume}%", vol_x, controls_y + 9, MUTED, SMALL)
    vol_bar = pygame.Rect(vol_x + 66, controls_y + 14, max(55, inner_w - (vol_x - inner_x) - 75), 5)
    pygame.draw.rect(screen, (48, 64, 79), vol_bar, border_radius=3)
    pygame.draw.rect(screen, GREEN, (vol_bar.x, vol_bar.y, int(vol_bar.width * volume / 100), 5), border_radius=3)
    hitboxes["volume"] = pygame.Rect(vol_bar.x, vol_bar.y - 10, vol_bar.width, 25)

    # Footer status
    status = notice if time.time() < notice_until else ("Playing" if playing else "Ready")
    text(screen, status, right.x + 27, right.bottom - 27, GREEN if playing else MUTED, SMALL)
    text(screen, "SPACE PLAY/PAUSE   ←/→ TRACK   ↑/↓ VOLUME   ESC EXIT", right.right - 390, right.bottom - 27, MUTED, SMALL)


def handle_click(pos):
    global volume, shuffle, repeat, playlist_scroll, search_focused
    x, y = pos
    for key, rect in hitboxes.items():
        if not rect.collidepoint(pos):
            continue
        if key == "add":
            add_songs()
        elif key == "lyrics":
            add_lyrics()
        elif key == "prev":
            previous_song()
        elif key == "play":
            toggle_play()
        elif key == "next":
            next_song()
        elif key == "shuffle":
            shuffle = not shuffle
            set_notice("Shuffle " + ("enabled" if shuffle else "disabled"))
        elif key == "repeat":
            repeat = not repeat
            set_notice("Repeat " + ("enabled" if repeat else "disabled"))
        elif key == "seek":
            seek_to_x(x, rect)
        elif key == "volume":
            volume = max(0, min(100, int((x - rect.x) / max(1, rect.width) * 100)))
            player.audio_set_volume(volume)
        elif key == "search":
            search_focused = True
        elif key.startswith("track_"):
            load_song(int(key.split("_", 1)[1]))
        return


def main():
    global screen, playing, volume, search_text, playlist_scroll, search_focused
    running = True
    while running:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((max(900, event.w), max(650, event.h)), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if not hitboxes.get("search", pygame.Rect(0, 0, 0, 0)).collidepoint(event.pos):
                        search_focused = False
                    handle_click(event.pos)
                elif event.button == 4:
                    playlist_scroll = max(0, playlist_scroll - 1)
                elif event.button == 5:
                    playlist_scroll += 1
            elif event.type == pygame.MOUSEWHEEL:
                playlist_scroll = max(0, playlist_scroll - event.y)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    toggle_play()
                elif event.key == pygame.K_RIGHT:
                    next_song()
                elif event.key == pygame.K_LEFT:
                    previous_song()
                elif event.key == pygame.K_UP:
                    volume = min(100, volume + 5)
                    player.audio_set_volume(volume)
                elif event.key == pygame.K_DOWN:
                    volume = max(0, volume - 5)
                    player.audio_set_volume(volume)
                elif event.key == pygame.K_BACKSPACE:
                    search_text = search_text[:-1]
                    playlist_scroll = 0
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.unicode and event.unicode.isprintable() and event.key not in (pygame.K_RETURN, pygame.K_TAB):
                    # Typing filters the library only while the search field is focused.
                    if search_focused:
                        search_text += event.unicode
                        playlist_scroll = 0

        if current >= 0:
            state = player.get_state()
            if state == vlc.State.Ended and playing:
                if repeat:
                    player.stop()
                    player.play()
                else:
                    next_song()
            elif state == vlc.State.Error:
                playing = False
                set_notice("VLC could not decode this audio file")

        draw()
        pygame.display.flip()

    player.stop()
    pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        try:
            player.stop()
            pygame.quit()
        except Exception:
            pass
        print("DEV//MUSIC error:", exc)
        input("Press ENTER to close...")
