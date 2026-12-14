"""Freeze a published chart: python -m mastersynth mark-final <id> "<reason>"

A final timeline records the date and the reason (usually "played on the headset and liked"). Recraft then
leaves it alone, and --publish refuses any change the player would meet. Mark a chart final only after
publishing it.
"""
import argparse
import datetime
import json

from mastersynth.shared.paths import DATA


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id')
    parser.add_argument('reason')
    args = parser.parse_args()
    path = DATA / 'dance' / f'{args.id}.timeline.json'
    timeline = json.loads(path.read_text(encoding='utf-8-sig'))
    marked = {'videoId': timeline['videoId'],
              'final': {'date': datetime.date.today().isoformat(), 'reason': args.reason}}
    marked.update({key: value for key, value in timeline.items() if key not in marked})
    path.write_text(json.dumps(marked, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(args.id, 'final:', args.reason)


if __name__ == '__main__':
    main()
