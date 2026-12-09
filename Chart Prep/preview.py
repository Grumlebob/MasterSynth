"""Serve editable charts and prepared Oggs to the local trajectory player."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import webbrowser


PREP = Path(__file__).resolve().parent
ASSET = re.compile(
    r'/(?:charts/[\w-]+\.json|audio/[\w-]+\.ogg|covers/[\w-]+\.png|'
    r'analysis/[\w-]+-(?:beats\.json|bars\.txt|onsets\.csv|peaks\.json|timing\.json)|'
    r'(?:timing|upcoming)\.json|(?:preview|upcoming)\.html)'
)


class PreviewHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = path.split('?', 1)[0]
        if path == '/':
            return str(PREP / 'preview.html')
        if ASSET.fullmatch(path):
            if path.startswith('/charts/'):
                current = PREP / 'dance' / Path(path).name
                if current.is_file():
                    return str(current)
            return str(PREP / path[1:])
        return str(PREP / 'preview.html' / 'missing')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


class PreviewServer(ThreadingHTTPServer):
    request_queue_size = 32


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=0, help='Port to use. The default chooses a free port.')
    parser.add_argument('--no-open', action='store_true')
    parser.add_argument('--upcoming', action='store_true', help='Open the recording prep and timing player.')
    args = parser.parse_args()
    handler = partial(PreviewHandler, directory=PREP)
    with PreviewServer(('127.0.0.1', args.port), handler) as server:
        page = 'upcoming.html' if args.upcoming else ''
        url = f'http://127.0.0.1:{server.server_port}/{page}'
        print(url, flush=True)
        if not args.no_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
