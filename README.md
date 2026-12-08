# DEV//MUSIC — Studio Pro

A lightweight desktop music player built with Python, Pygame, and VLC.

## Features

- Play MP3, WAV, FLAC, OGG, and M4A files.
- Add multiple tracks to a playlist.
- Search and select tracks.
- Previous, play/pause, and next controls.
- Seek through tracks and adjust volume.
- Shuffle and repeat.
- Synchronized LRC lyrics with current-line highlighting.
- Automatic matching LRC file loading.
- Animated waveform visual effect.
- Keyboard shortcuts.

## Requirements

- Windows
- Python 3
- VLC Media Player
- pygame
- python-vlc

## Installation

Install the Python dependencies:

```powershell
py -m pip install pygame python-vlc
```

Run the application:

```powershell
py DEV_MUSIC_Studio_Pro.py
```

Alternatively, double-click `START_DEV_MUSIC_STUDIO_PRO.bat`.

## Synchronized Lyrics

Place an LRC file beside the audio file using the same filename.

Example:

```text
MySong.mp3
MySong.lrc
```

You can also load lyrics manually using the LOAD LYRICS button.

## Keyboard Shortcuts

| Key | Action |
|---|---|
| Space | Play/Pause |
| Left Arrow | Previous track |
| Right Arrow | Next track |
| Up Arrow | Volume up |
| Down Arrow | Volume down |
| Esc | Exit |

## Important Notes

- The waveform is an animated visual effect, not a real-time audio-frequency analyzer.
- Audio format support depends on VLC.
- Music files are not included.

## License

MIT License. See LICENSE for details.