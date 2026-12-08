import os
import sys
import time
import random
import math
import re
from pathlib import Path

# Help python-vlc locate the Windows VLC installation
VLC_PATHS = [
    r"C:\Program Files\VideoLAN\VLC",
    r"C:\Program Files (x86)\VideoLAN\VLC"
]

for path in VLC_PATHS:
    if os.path.isdir(path):
        try:
            os.add_dll_directory(path)
        except (AttributeError, OSError):
            pass
        os.environ["PATH"] = path + os.pathsep + os.environ["PATH"]
        break

import pygame
import vlc
import tkinter as tk
from tkinter import filedialog

pygame.init()

WIDTH, HEIGHT = 1100, 720
FPS = 30

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DEV//MUSIC - Hybrid Music Studio")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("Consolas", 17)
SMALL = pygame.font.SysFont("Consolas", 13)
BIG = pygame.font.SysFont("Consolas", 30, bold=True)
TITLE = pygame.font.SysFont("Consolas", 22, bold=True)

BG = (7, 11, 17)
PANEL = (13, 20, 29)
WHITE = (225, 238, 245)
MUTED = (112, 139, 155)
GREEN = (40, 255, 145)
CYAN = (30, 205, 255)
PURPLE = (185, 90, 255)

ACCENTS = [GREEN, CYAN, PURPLE]
ROOT = Path(__file__).parent
PLAYLIST = []
current = -1
lyrics = []
lyric_offset = 0
playing = False
volume = 75
last_lyric = -1
started = False

try:
    player = vlc.Instance("--no-video").media_player_new()
except Exception as exc:
    raise SystemExit(
        "Could not initialize VLC. Check that VLC Media Player "
        "is installed correctly.\n" + str(exc)
    )

def accent():
    return ACCENTS[int(time.time() / 5) % len(ACCENTS)]

def draw_text(text, x, y, color=WHITE, font=FONT):
    image = font.render(str(text), True, color)
    screen.blit(image, (x, y))

# Matrix-style code rain
columns = 75
drops = [random.randint(-HEIGHT, 0) for _ in range(columns)]
symbols = "01{}[]<>/\\#$@"

def draw_code_rain():
    for i, drop in enumerate(drops):
        x = i * 15
        y = drop
        char = random.choice(symbols)
        color = random.choice([GREEN, CYAN, PURPLE])
        draw_text(char, x, y, color, SMALL)
        drops[i] += random.randint(4, 10)
        if drops[i] > HEIGHT:
            drops[i] = random.randint(-250, -20)

def parse_lrc(path):
    result = []
    try:
        for line in path.read_text(
            encoding="utf-8-sig"
        ).splitlines():
            match = re.match(
                r"\[(\d+):(\d+(?:\.\d+)?)\](.*)", line
            )
            if match:
                seconds = int(match.group(1)) * 60
                seconds += float(match.group(2))
                result.append((seconds, match.group(3).strip()))
    except Exception:
        pass
    return sorted(result)

def load_song(path):
    global current, lyrics, last_lyric, playing, started

    try:
        media = player.get_media()
        player.stop()

        media = player.get_instance().media_new(str(path))
        player.set_media(media)
        player.audio_set_volume(volume)
        player.play()

        current = PLAYLIST.index(path)
        playing = True
        started = True
        last_lyric = -1

        lrc = path.with_suffix(".lrc")
        lyrics = parse_lrc(lrc) if lrc.exists() else []

    except Exception as exc:
        print("Playback error:", exc)
        playing = False

def add_songs():
    global PLAYLIST
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    files = filedialog.askopenfilenames(
        title="Select your music",
        filetypes=[
            ("Audio files", "*.mp3 *.wav *.flac *.ogg *.m4a"),
            ("All files", "*.*")
        ]
    )
    root.destroy()

    for item in files:
        path = Path(item)
        if path not in PLAYLIST:
            PLAYLIST.append(path)

def next_song():
    if PLAYLIST:
        load_song(PLAYLIST[(current + 1) % len(PLAYLIST)])

def previous_song():
    if PLAYLIST:
        if current > 0:
            load_song(PLAYLIST[current - 1])
        elif current == 0:
            load_song(PLAYLIST[0])

def toggle_play():
    global playing
    if current < 0:
        if PLAYLIST:
            load_song(PLAYLIST[0])
        return

    if player.is_playing():
        player.pause()
        playing = False
    else:
        player.play()
        playing = True

def format_time(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60:02}:{seconds % 60:02}"

def draw_button(rect, label, color):
    pygame.draw.rect(screen, PANEL, rect, border_radius=7)
    pygame.draw.rect(screen, color, rect, 1, border_radius=7)
    image = FONT.render(label, True, color)
    screen.blit(image, image.get_rect(center=rect.center))

def draw_visualizer():
    color = accent()
    for i in range(44):
        height = random.randint(5, 45) if playing else 5
        x = 375 + i * 12
        pygame.draw.rect(
            screen, color,
            (x, 530 - height, 7, height),
            border_radius=2
        )

def draw_terminal():
    color = accent()
    lines = [
        "> initializing DEV//MUSIC engine",
        "> loading hybrid visual interface",
        "> code_rain.exe ........ RUNNING",
        "> terminal_stream ...... ACTIVE",
        "> audio_engine ......... " +
          ("PLAYING" if playing else "IDLE"),
        "> lyrics_sync .......... " +
          ("ACTIVE" if lyrics else "WAITING FOR LRC"),
    ]

    for i, line in enumerate(lines):
        draw_text(line, 32, 390 + i * 24, color, SMALL)

def draw_interface():
    screen.fill(BG)

    # Background code rain
    draw_code_rain()

    # Dark translucent-style panels
    pygame.draw.rect(screen, PANEL, (20, 20, 1060, 670),
                     border_radius=12)

    color = accent()

    draw_text("DEV//MUSIC", 40, 35, color, BIG)
    draw_text("HYBRID AUDIO ENVIRONMENT", 285, 47, MUTED, SMALL)
    draw_text("SYSTEM ONLINE", 900, 47, GREEN, SMALL)

    pygame.draw.line(screen, color, (40, 82), (1060, 82), 1)

    # Left playlist
    pygame.draw.rect(screen, BG, (35, 105, 285, 535),
                     border_radius=8)
    draw_text("MUSIC LIBRARY", 50, 120, CYAN, TITLE)
    draw_text("LOCAL AUDIO FILES", 50, 151, MUTED, SMALL)

    draw_button(pygame.Rect(50, 185, 245, 38), "+ ADD SONGS", GREEN)

    for i, song in enumerate(PLAYLIST[:15]):
        y = 245 + i * 28
        selected = i == current
        draw_text(
            ("▶ " if selected else "  ") + song.name[:25],
            52, y, color if selected else WHITE, SMALL
        )

    # Main player
    pygame.draw.rect(screen, BG, (340, 105, 720, 535),
                     border_radius=8)

    draw_text("NOW PLAYING", 375, 125, CYAN, SMALL)

    name = PLAYLIST[current].stem if current >= 0 else "NO SONG LOADED"
    draw_text(name[:35], 375, 160, WHITE, BIG)

    draw_text(
        "VLC AUDIO ENGINE",
        375, 202, GREEN, SMALL
    )

    # Lyrics
    draw_text("LYRICS // LIVE SYNC", 375, 265, color, TITLE)

    if lyrics:
        position = player.get_time() / 1000
        active = -1
        for i, (stamp, text) in enumerate(lyrics):
            if position >= stamp:
                active = i

        for i in range(max(0, active - 2), min(len(lyrics), active + 4)):
            stamp, text = lyrics[i]
            lyric_color = GREEN if i == active else MUTED
            draw_text(text[:60], 380, 315 + (i-active)*35,
                      lyric_color, FONT)
    else:
        draw_text("No synchronized lyrics loaded.", 380, 320, MUTED)
        draw_text("Add a matching .lrc file beside your song.", 
                  380, 350, CYAN, SMALL)

    # Terminal
    draw_terminal()

    # Visualizer
    draw_visualizer()

    # Progress
    position = max(0, player.get_time() / 1000)
    length = max(0, player.get_length() / 1000)

    draw_text(
        format_time(position) + " / " + format_time(length),
        375, 555, WHITE, SMALL
    )

    pygame.draw.rect(screen, MUTED, (375, 580, 640, 5),
                     border_radius=3)

    progress = min(1, position / length) if length else 0
    pygame.draw.rect(screen, color,
                     (375, 580, int(640 * progress), 5),
                     border_radius=3)

    # Playback controls
    draw_button(pygame.Rect(375, 600, 95, 38), "PREVIOUS", CYAN)
    draw_button(pygame.Rect(485, 600, 95, 38),
                "PAUSE" if playing else "PLAY", GREEN)
    draw_button(pygame.Rect(595, 600, 95, 38), "NEXT", PURPLE)
    draw_text("VOL " + str(volume), 730, 610, WHITE, SMALL)
    draw_text("- / +", 840, 610, CYAN, SMALL)

def main():
    global volume, playing

    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos

                if 50 <= x <= 295 and 185 <= y <= 223:
                    add_songs()

                elif 375 <= x <= 470 and 600 <= y <= 638:
                    previous_song()

                elif 485 <= x <= 580 and 600 <= y <= 638:
                    toggle_play()

                elif 595 <= x <= 690 and 600 <= y <= 638:
                    next_song()

                elif 730 <= x <= 860 and 600 <= y <= 645:
                    volume = min(100, volume + 5)
                    player.audio_set_volume(volume)

                elif event.key if False else False:
                    pass

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    toggle_play()
                elif event.key == pygame.K_RIGHT:
                    next_song()
                elif event.key == pygame.K_LEFT:
                    previous_song()
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_UP:
                    volume = min(100, volume + 5)
                    player.audio_set_volume(volume)
                elif event.key == pygame.K_DOWN:
                    volume = max(0, volume - 5)
                    player.audio_set_volume(volume)

        if current >= 0 and not player.is_playing():
            if playing and player.get_state() == vlc.State.Ended:
                next_song()
            elif player.get_state() == vlc.State.Error:
                playing = False

        draw_interface()
        pygame.display.flip()

    player.stop()
    pygame.quit()

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        pygame.quit()
        print("Application error:", error)
        input("Press ENTER to exit...")
