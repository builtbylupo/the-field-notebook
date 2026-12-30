#!/usr/bin/env python3
"""Open every page in a real browser and fail on what only a browser can see.

Three things: a page that scrolls sideways, a link or line of text squashed
into a column too thin to read, and a page whose script throws an error. Each page loads at phone, tablet and desktop widths, then every demo
button gets clicked once and the page is measured again.

    python3 scripts/browser-check.py           needs Chrome or Chromium
    python3 scripts/browser-check.py FOLDER    check another copy of the site

It serves the folder on this computer, opens the pages in frames, and lets
Chrome report back. Python 3 standard library only, no npm.
"""

import functools
import http.server
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading

WIDTHS = [320, 390, 760, 1200]
TIMEOUT = 240
CHROMES = (
    os.environ.get("CHROME", ""),
    "google-chrome",
    "chromium",
    "chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)

# Goes at the top of every page, so an error during load is caught too.
SPY = b"""<script>window.__errors=[];addEventListener('error',e=>{if(e.message)__errors.push(e.message)});
addEventListener('unhandledrejection',e=>__errors.push(String(e.reason)));</script>"""

HARNESS = """<!doctype html><meta charset="utf-8"><title>check</title><body><script>
const pages = %s, widths = %s, bad = [], wait = ms => new Promise(r => setTimeout(r, ms));
let done = 0;
async function check(page) {
  const frame = document.createElement('iframe');
  frame.style = 'border:0;height:900px;width:' + widths[0] + 'px';
  const loaded = new Promise(r => frame.onload = r);
  frame.src = '/' + page;
  document.body.append(frame);
  await Promise.race([loaded, wait(20000).then(() => bad.push(page + ': took over 20 seconds to load'))]);
  const doc = frame.contentDocument, win = frame.contentWindow;
  if (!doc || !win.__errors) { bad.push(page + ': did not load'); frame.remove(); return; }
  const measure = async when => {
    for (const w of widths) {
      frame.style.width = w + 'px';
      await wait(60);
      const over = doc.documentElement.scrollWidth - doc.documentElement.clientWidth;
      if (over > 0) bad.push(`${page}: scrolls sideways by ${over}px on a ${w}px screen${when}`);
      const thin = [...doc.querySelectorAll('li a, li, p, h2, h3')].filter(e => {
        const box = e.getBoundingClientRect();
        return e.textContent.trim().length > 25 && box.width > 0 && box.width < 75 && box.height > 90
          && win.getComputedStyle(e).display !== 'inline';
      });
      if (thin.length) bad.push(`${page}: ${thin.length} lines squashed into a thin column on a ${w}px screen, first: ${thin[0].textContent.trim().slice(0, 40)}`);
    }
  };
  await measure('');
  const buttons = [...doc.querySelectorAll('.demo button')];
  for (const b of buttons) { b.click(); await wait(20); }
  if (buttons.length) { await wait(300); await measure(' after using the demo'); }
  for (const e of new Set(win.__errors)) bad.push(page + ': script error: ' + e);
  frame.remove();
  done++;
}
(async () => {
  const queue = [...pages];
  await Promise.all([1, 2, 3, 4].map(async () => { while (queue.length) await check(queue.shift()); }));
  await fetch('/__result', { method: 'POST', body: JSON.stringify({ done, bad }) });
})();
</script>"""


def pages(root):
    found = ["index.html"] if (root / "index.html").exists() else []
    found += sorted(p.relative_to(root).as_posix() for p in root.glob("20*/*.html"))
    return found


class Handler(http.server.SimpleHTTPRequestHandler):
    names, result, finished = [], {}, threading.Event()

    def log_message(self, *args):
        pass

    def send(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        name = self.path.lstrip("/")
        if name == "__check":
            self.send((HARNESS % (json.dumps(self.names), json.dumps(WIDTHS))).encode())
        elif name in self.names:
            page = pathlib.Path(self.directory, name).read_bytes()
            self.send(page.replace(b"<head>", b"<head>" + SPY, 1))
        else:
            super().do_GET()

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        Handler.result = json.loads(body)
        self.send(b"ok")
        Handler.finished.set()


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parents[1]).resolve()
    chrome = next((shutil.which(c) for c in CHROMES if c and shutil.which(c)), None)
    if not chrome:
        print("browser check needs Chrome or Chromium. Set CHROME to its path.")
        return 2
    Handler.names = pages(root)
    if not Handler.names:
        print(f"no pages found in {root}")
        return 2

    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Handler, directory=str(root))
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        command = [chrome, "--headless=new", "--hide-scrollbars", "--disable-gpu", "--no-first-run",
                   "--window-size=1400,1000", f"--user-data-dir={profile}"]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            command.append("--no-sandbox")  # Chrome refuses to start as root without it
        command.append(f"http://127.0.0.1:{server.server_port}/__check")
        browser = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        finished = Handler.finished.wait(TIMEOUT)
        browser.terminate()
        browser.wait(20)
    server.shutdown()

    if not finished:
        print(f"browser check did not finish in {TIMEOUT} seconds")
        return 1
    bad, done = sorted(set(Handler.result["bad"])), Handler.result["done"]
    if bad or done != len(Handler.names):
        print("\n".join(bad))
        print(f"browser check failed ({done} of {len(Handler.names)} pages measured)")
        return 1
    print(f"browser check ok ({done} pages at {', '.join(map(str, WIDTHS))}px)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
