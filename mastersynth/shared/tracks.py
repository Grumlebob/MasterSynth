"""The recordings manifest, data/timing.json: one entry per prepared Ogg, with its grid and package name."""
from hashlib import sha256
import json
import shutil

from mastersynth.shared.paths import DATA


def manifest():
    return json.loads((DATA / 'timing.json').read_text(encoding='utf-8-sig'))


def tracks(ids=()):
    """Every track in manifest order, or the given video ids in the given order."""
    available = manifest()['tracks']
    by_id = {track['videoId']: track for track in available}
    return [by_id[video_id] for video_id in ids] if ids else available


def manifest_track(video_id):
    for track in manifest()['tracks']:
        if track['videoId'] == video_id:
            return track
    raise SystemExit(f'{video_id} is not in data/timing.json')


def checked_audio(track):
    """The prepared Ogg's path, after checking it is the exact recording the chart was timed against."""
    path = DATA / track['audio']
    if sha256(path.read_bytes()).hexdigest() != track['sha256']:
        raise ValueError(f'Prepared Ogg SHA-256 mismatch: {path}')
    return path


def ffmpeg():
    executable = shutil.which('ffmpeg')
    if executable:
        return executable
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError as error:
        raise RuntimeError('Install FFmpeg or imageio-ffmpeg.') from error
    return get_ffmpeg_exe()
