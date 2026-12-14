"""Shared test inputs: the songs the tests lean on, and readers for timelines and the local history archive.

The tests run against the real catalog in data/, so they also need the local audio, covers and history.zip.
"""
import json
from pathlib import Path
from zipfile import ZipFile

from mastersynth.moves import dance_moves
from mastersynth.shared.paths import DATA

REPOSITORY = Path(__file__).resolve().parents[2]
UNDER_CONTROL = 'E2oArmXzPfo'
BLKKK = 'q604eed4ad0'
WHINE_DAT = 'vLim2Uxn5DM'
BEGGIN = 'zrFI2gJSuwA'  # the first chart rebuilt against the reference-calibrated size, rail and peak gates
GOOBA = 'pPw_izFr5PA'  # rebuilt with rail figures after "pair after pair is flow, not dance moves" (2026-12-09)
TOO_EASY = 'zOVkU-P3SyA'  # played and liked as it is: keeps its pair steps through gateWaivers
WATER = '6IePXKswTmU'  # played and liked as it is


def dance_timeline(video_id):
    return json.loads((DATA / 'dance' / f'{video_id}.timeline.json').read_text(encoding='utf-8-sig'))


def historical_file(member):
    with ZipFile(DATA / 'history.zip') as archive:
        return archive.read(member)


def rendered(name, repeat=2, bpm=120):
    """A move repeated back to back, as timed notes."""
    notes, walls, crouches = [], [], []
    for index in range(repeat):
        placed = dance_moves.place(name, index * dance_moves.MOVES[name]['beats'])
        for out, extra in zip((notes, walls, crouches), placed):
            out.extend(extra)
    return dance_moves.to_seconds(notes, walls, crouches, bpm, 0)[0]
