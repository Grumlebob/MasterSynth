"""Add a recording and start its chart.

    python -m mastersynth new-song <audio file> --id ID --artist ARTIST --title TITLE --bpm BPM --anchor SECONDS
                                   [--cover IMAGE] [--source URL] [--explicit]

The ID names every file of the song; a YouTube video id works well. The anchor is the time in seconds of a
downbeat (beat 1 of bar 0), usually the first strong one. Find the tempo and the anchor first, for example by
tapping them in the Synth Riders editor, then confirm them with the grid-drift line this command prints.

It writes, under data/:

* audio/<id>.ogg: the audio as the Ogg Vorbis the game plays (44.1 kHz stereo, 192 kb/s);
* covers/<id>.png: the cover at 300 x 300, when --cover is given (the package otherwise gets a plain cover);
* a new track in timing.json, with the Ogg's duration and SHA-256 and the package name in Songs/;
* analysis/<id>-beats.json and -bars.txt (the beat grid and a readable onset tab), -peaks.json (the standout
  peaks the chart must answer) and -hits.json (the strong kick and snare hits it should land on);
* dance/<id>.timeline.json: a starter with one placeholder move per bar, so build and preview work at once.

Replace the placeholders, hook first: see docs/crafting-a-song.md.
"""
import argparse
from hashlib import sha256
import json
import math
import re
import subprocess

from mastersynth.music import music_peaks
from mastersynth.package.pack_synth import vorbis_info
from mastersynth.prepare import song_analysis
from mastersynth.shared.paths import DATA
from mastersynth.shared.tracks import ffmpeg, manifest

# One pass of this move per bar, mirrored every other bar: two grounded hits that rock the body and short
# answers in between. It joins itself either way round, so every bar can be replaced on its own.
PLACEHOLDER = 'bass_pocket'


def encode_audio(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source), '-vn',
                    '-map_metadata', '-1', '-ac', '2', '-ar', '44100', '-c:a', 'libvorbis', '-b:a', '192k',
                    str(target)], check=True)


def encode_cover(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source), '-frames:v', '1',
                    '-vf', 'scale=300:300:force_original_aspect_ratio=increase,crop=300:300',
                    str(target)], check=True)


def package_name(artist, title):
    return re.sub(r'[<>:"/\\|?*]', '', f'{artist} - {title} (Master).synth')


def starter_timeline(video_id, bpm, anchor, duration):
    bar_seconds = 4 * 60 / bpm
    bars = math.floor((duration - 1 - anchor) / bar_seconds)
    if bars < 4:
        raise SystemExit('The recording has fewer than four whole bars after the anchor.')
    moves = [{'bar': bar, 'beat': 1, 'move': PLACEHOLDER, 'mirror': bar % 2 == 1,
              'why': 'placeholder: replace with a move the music asks for'} for bar in range(bars)]
    return {'videoId': video_id, 'bpm': bpm, 'anchor': anchor, 'feel': 'straight',
            'stretch': 1.33, 'bounce': 2.5,
            'sections': [{'bar': 0, 'beat': 1, 'name': 'First downbeat'}],
            'moves': moves, 'accents': [], 'musicalCues': []}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('audio', type=argparse.FileType('rb'), help='Any audio file FFmpeg can read.')
    parser.add_argument('--id', required=True, help='Letters, digits, - and _ only.')
    parser.add_argument('--artist', required=True)
    parser.add_argument('--title', required=True)
    parser.add_argument('--bpm', type=float, required=True)
    parser.add_argument('--anchor', type=float, required=True, help='Seconds to a downbeat: beat 1 of bar 0.')
    parser.add_argument('--cover', help='An image for the song list; it is cropped square.')
    parser.add_argument('--source', help='Where the recording came from, such as its video URL.')
    parser.add_argument('--explicit', action='store_true', help='Mark the song explicit in the game.')
    args = parser.parse_args()
    args.audio.close()
    video_id = args.id
    if not re.fullmatch(r'[A-Za-z0-9_-]+', video_id):
        parser.error('--id may only hold letters, digits, - and _')
    if not 20 <= args.bpm <= 400 or args.anchor < 0:
        parser.error('--bpm must be 20-400 and --anchor at least 0')
    data = manifest()
    if any(track['videoId'] == video_id for track in data['tracks']):
        parser.error(f'{video_id} is already in data/timing.json')
    audio = DATA / 'audio' / f'{video_id}.ogg'
    timeline_path = DATA / 'dance' / f'{video_id}.timeline.json'
    for path in (audio, timeline_path):
        if path.exists():
            parser.error(f'{path} already exists')

    encode_audio(args.audio.name, audio)
    ogg = audio.read_bytes()
    duration = round(vorbis_info(ogg)[0], 6)
    if args.anchor >= duration:
        parser.error('--anchor lies past the end of the recording')
    if args.cover:
        encode_cover(args.cover, DATA / 'covers' / f'{video_id}.png')
    track = {
        'videoId': video_id, 'source': args.source, 'artist': args.artist, 'title': args.title,
        'audio': f'audio/{video_id}.ogg', 'output': f'Songs/{package_name(args.artist, args.title)}',
        'durationSeconds': duration, 'sourceDurationSeconds': duration, 'sourceStartCutSeconds': 0,
        'sha256': sha256(ogg).hexdigest(), 'bpm': args.bpm, 'beatAnchorSeconds': args.anchor,
        'explicit': True if args.explicit else None,
        'landmarks': [{'seconds': args.anchor, 'cue': 'First downbeat'}],
    }
    data['tracks'].append(track)
    (DATA / 'timing.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Added {video_id}: {args.artist} - {args.title}, {duration:.1f} s, {args.bpm} BPM, anchor {args.anchor} s')

    song_analysis.analyse(video_id, args.bpm, args.anchor)
    peaks = music_peaks.candidates(video_id, track)
    hits = music_peaks.strong_hits(video_id, track)
    print(f'{len(music_peaks.required(peaks, 0, duration))} standout peaks to answer, {len(hits)} strong hits')

    timeline = starter_timeline(video_id, args.bpm, args.anchor, duration)
    timeline_path.parent.mkdir(parents=True, exist_ok=True)
    timeline_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'Wrote {timeline_path} with {len(timeline["moves"])} placeholder bars. Next:')
    print(f'  python -m mastersynth build {video_id}            build the preview chart and see the gates')
    print('  python -m mastersynth preview                     play it against the recording')
    print(f'  python -m mastersynth build {video_id} --fit 0    larger moves that fit bar 0')


if __name__ == '__main__':
    main()
