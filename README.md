# DEV//MUSIC — Studio Pro

A desktop music player built with Python, Pygame, and VLC.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)
[![Python Checks](https://github.com/Jarvis1291/Python-Music-Studio/actions/workflows/python-check.yml/badge.svg)](https://github.com/Jarvis1291/Python-Music-Studio/actions/workflows/python-check.yml)

## Features

- Play MP3, WAV, FLAC, OGG, and M4A audio.
- Add multiple local audio tracks.
- Search and select tracks.
- Play, pause, next, and previous controls.
- Seek through audio and adjust volume.
- Shuffle and repeat modes.
- Synchronized LRC lyrics.
- Automatic matching LRC file loading.
- Animated waveform visual effect.
- Keyboard shortcuts.

## Requirements

- Windows 10 or later.
- Python 3.10 or later (64-bit recommended).
- VLC Media Player (64-bit).
- Python packages listed in `requirements.txt`.

## Installation

### 1. Install VLC

Install VLC Media Player from:

https://www.videolan.org/vlc/

### 2. Install Python

Download Python from:

https://www.python.org/downloads/

Make sure Python is available in PATH.

### 3. Download the project

Clone the repository:

```powershell
git clone https://github.com/Jarvis1291/Python-Music-Studio.git
cd Python-Music-Studio
```

### 4. Install dependencies

```powershell
py -m pip install -r requirements.txt
```

### 5. Run the application

```powershell
py DEV_MUSIC_Studio_Pro.py
```

Alternatively, double-click:

`START_DEV_MUSIC_STUDIO_PRO.bat`

## Synchronized Lyrics

Place an LRC file beside its matching audio file.

Example:

```text
MySong.mp3
MySong.lrc
```

You can also load an LRC file manually using the LOAD LYRICS button.

## Keyboard Shortcuts

| Key | Action |
|---|---|
| Space | Play/Pause |
| Left Arrow | Previous track |
| Right Arrow | Next track |
| Up Arrow | Increase volume |
| Down Arrow | Decrease volume |
| Esc | Exit |

## Troubleshooting

**Missing Python package**

```powershell
py -m pip install -r requirements.txt
```

**VLC could not start**

Install the desktop version of VLC. Check that VLC and Python use compatible architectures (preferably both 64-bit).

**Audio does not play**

Check that the audio file is supported and can be opened by VLC.

**Lyrics are not appearing**

Check that the LRC file has timestamped lyrics and the same filename as the audio file.

## Important Notes

- The waveform is an animated visual effect, not a real-time audio-frequency analyzer.
- Audio format support depends on VLC and its available codecs.
- Music files are not included in this repository.
- This project has not yet been packaged as a standalone Windows executable.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
