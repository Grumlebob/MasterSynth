"""Play a song's current preview chart (data/dance/<id>.json) against its recording in the browser.

    python -m mastersynth preview                 open the player on a free port
    python -m mastersynth preview --port 58271 --no-open
"""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import webbrowser

from mastersynth.shared.paths import DATA

PAGE = Path(__file__).with_name('preview.html')
ASSET = re.compile(r'/(?:dance/[\w-]+\.json|audio/[\w-]+\.ogg|timing\.json)')


class PreviewHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = path.split('?', 1)[0]
        if path in ('/', '/preview.html'):
            return str(PAGE)
        if ASSET.fullmatch(path):
            return str(DATA / path[1:])
        return str(PAGE / 'missing')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


class PreviewServer(ThreadingHTTPServer):
    request_queue_size = 32


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--port', type=int, default=0, help='Port to use. The default chooses a free port.')
    parser.add_argument('--no-open', action='store_true', help='Print the address without opening a browser.')
    args = parser.parse_args()
    handler = partial(PreviewHandler, directory=DATA)
    with PreviewServer(('127.0.0.1', args.port), handler) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url, flush=True)
        if not args.no_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
