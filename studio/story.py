"""Shared paths, voice cast and timing types for the active Hẻm Hay Cười films."""
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'build'
VOICES = BUILD / 'voices'
WEB = ROOT / 'docs'
VIDEO = ROOT / 'video'
SLUG = 'retired'
FPS = 24
SR = 48000

class Line(NamedTuple):
    key: str
    actor: str
    words: str
    gap: float
    speed: int = 0
    pitch: int = 0
    spoken: str = ''

# Retired episode dialogue is excluded from the active production sources.
LINES = []
CAST = {'mit': ('Mít', 'vi-VN-NamMinhNeural'), 'mo': ('Mơ', 'vi-VN-HoaiMyNeural')}
INTRO = 2.66
OUTRO = 3.50
