"""Shared helpers for the DIP Grafik-generator tests.

Starts a local web server for the repo root and opens index.html in headless
Google Chrome (Chrome, not Chromium: Chromium has no H.264 encoder).
"""
import contextlib, functools, http.server, os, shutil, socketserver, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'tests' / 'out'


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@contextlib.contextmanager
def server():
    h = functools.partial(_Quiet, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(('127.0.0.1', 0), h) as s:
        threading.Thread(target=s.serve_forever, daemon=True).start()
        yield f'http://127.0.0.1:{s.server_address[1]}/index.html'
        s.shutdown()


def chrome_path():
    for c in [os.environ.get('CHROME'), '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable',
              '/opt/google/chrome/chrome']:
        if c and Path(c).exists():
            return c
    return None


@contextlib.contextmanager
def page():
    OUT.mkdir(parents=True, exist_ok=True)
    with server() as url, sync_playwright() as p:
        exe = chrome_path()
        kw = dict(args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        b = p.chromium.launch(executable_path=exe, **kw) if exe else p.chromium.launch(channel='chrome', **kw)
        pg = b.new_page(viewport={'width': 1500, 'height': 1200}, accept_downloads=True)
        pg.errors = []
        pg.on('pageerror', lambda e: pg.errors.append(str(e)))
        pg.goto(url)
        pg.wait_for_function('window.__dip!==undefined', timeout=30000)
        time.sleep(1)
        try:
            yield pg
        finally:
            b.close()


def run(pg, button, timeout=600000):
    """Click an export button and wait until that export (not an earlier one) is finished."""
    pg.evaluate("document.getElementById('save').hidden=true;document.getElementById('status').classList.remove('err')")
    pg.click(button)
    return wait_done(pg, timeout)


def wait_done(pg, timeout=600000):
    pg.wait_for_function("document.getElementById('save').hidden===false||"
                         "document.getElementById('status').classList.contains('err')", timeout=timeout)
    st = pg.inner_text('#status')
    if pg.evaluate("document.getElementById('status').classList.contains('err')"):
        raise AssertionError('Eksport fejlede: ' + st)
    return st


def save(pg, path):
    with pg.expect_download() as d:
        pg.click('#save')
    d.value.save_as(str(path))
    return Path(path)


def have(tool):
    return shutil.which(tool) is not None
