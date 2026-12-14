"""Where the tools find the song data.

ROOT is the repository. Set MASTERSYNTH_ROOT to work on a copy instead: the tests use it to run a
command against an isolated folder.
"""
import os
from pathlib import Path

ROOT = Path(os.environ.get('MASTERSYNTH_ROOT') or Path(__file__).resolve().parents[2])
DATA = ROOT / 'data'    # timing.json, dance/, analysis/, and the local audio/, covers/ and known-good/
SONGS = ROOT / 'Songs'  # one current Master export per song (local)
