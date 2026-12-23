"""Screenshots of the web demo for the user manual, in English and in Chinese.

Starts its own copies of webapp/server.py and webapp_zh/server.py on spare
ports, drives each page through the same states with Playwright and writes
JPEGs to research/figures/user_manual/en/ and .../zh/. Run with the Python that
has Playwright (C:/Python314/python.exe):

    C:/Python314/python.exe scripts/shoot_manual_screens.py [en|zh]

Every screen is a real state of the demo; nothing is retouched. The script
finds controls by id rather than by their text, so one script drives both
languages.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "figures", "user_manual")
SERVERS = {"en": ("webapp/server.py", "8511"), "zh": ("webapp_zh/server.py", "8512")}


def wait_up(url, secs=60):
    t = time.time()
    while time.time() - t < secs:
        try:
            urllib.request.urlopen(url, timeout=2)
            return
        except Exception:
            time.sleep(0.5)
    raise SystemExit("server did not start: " + url)


def board_click(pg, col, row):
    """Click a board point by its column and row as drawn on screen."""
    pg.evaluate("""([c,r]) => { const g=document.getElementById('grid')||document.querySelector('.grid');
        const b=g.getBoundingClientRect(), x=b.left+b.width/9*(c+.5), y=b.top+b.height/10*(r+.5);
        (document.elementFromPoint(x,y)||g).dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:x,clientY:y})); }""",
                [col, row])


def run(lang):
    script, port = SERVERS[lang]
    url = "http://127.0.0.1:%s/" % port
    out = os.path.join(OUT, lang)
    os.makedirs(out, exist_ok=True)

    def shot(pg, name, sel=None):
        # sel crops to one dialog or panel: in the manual two editions sit side by
        # side at half the page width, where a whole screen is too small to read
        clip = None
        if sel:
            bb = pg.locator(sel).first.bounding_box()
            pad = 10
            x, y = max(0, bb["x"] - pad), max(0, bb["y"] - pad)
            clip = {"x": x, "y": y, "width": min(1440 - x, bb["width"] + 2 * pad),
                    "height": min(900 - y, bb["height"] + 2 * pad)}
        # JPEG only: it is what the Word manual embeds, and two dozen full-size
        # PNGs would make the manual (and the repository) ~40 MB
        pg.screenshot(path=os.path.join(out, name + ".jpg"), type="jpeg", quality=82, clip=clip)
        print(lang, "wrote", name)

    env = dict(os.environ, PORT=port, PYTHONIOENCODING="utf-8")  # the zh server prints Chinese
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, script)], env=env, cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wait_up(url)
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
            pg.goto(url)
            pg.evaluate("() => localStorage.clear()")
            pg.goto(url)
            pg.wait_for_timeout(3000)
            shot(pg, "01_landing")

            pg.click("#startBtn")
            pg.wait_for_selector("#roster.show", timeout=60000)
            pg.wait_for_timeout(1500)
            shot(pg, "02_choose_opponent")

            # the Copyist: the imitation network, quick to answer
            pg.evaluate("""() => { const c=[...document.querySelectorAll('.rcard')]
                .find(e=>/copyist|抄谱人/i.test(e.textContent)); c.click(); }""")
            pg.wait_for_timeout(800)
            shot(pg, "03_play_setup", ".rail > .panel")

            # who you are at the board
            pg.click(".fighter.me")
            pg.wait_for_timeout(1200)
            shot(pg, "04_profile", "#youDlg")
            pg.click("#youCancel")
            pg.wait_for_timeout(400)

            # a game: two moves of yours, so the Last move box holds yours and the reply
            pg.click("#humanStartBtn")
            pg.wait_for_function("() => document.getElementById('app').classList.contains('inplay')",
                                 timeout=60000)
            pg.wait_for_timeout(2500)
            board_click(pg, 7, 7)
            pg.wait_for_timeout(300)
            board_click(pg, 4, 7)          # cannon to the centre file
            pg.wait_for_function("() => !awaitingMove && document.querySelectorAll('#moveNote .nent').length===2",
                                 timeout=60000)
            pg.wait_for_timeout(600)
            board_click(pg, 7, 9)
            pg.wait_for_timeout(300)
            board_click(pg, 6, 7)          # horse out
            pg.wait_for_function("() => !awaitingMove && game.frames.length>=5", timeout=60000)
            pg.wait_for_timeout(1200)
            shot(pg, "05_playing")

            # resign, to show the game-over card and the review
            pg.click("#resignBtn")
            pg.wait_for_timeout(300)
            pg.click("#resignBtn")
            pg.wait_for_selector("#gover.show", timeout=30000)
            pg.wait_for_timeout(1500)
            shot(pg, "06_resigned", "#gover")
            pg.evaluate("() => { const c=document.getElementById('goClose'); c && c.click(); }")
            pg.wait_for_timeout(600)

            # AI against AI: the engine against the imitation network
            pg.click("#modeWatchBtn")
            pg.wait_for_timeout(800)
            pg.evaluate("""() => { const set=(id,v)=>{const s=document.getElementById(id);s.value=v;
                s.dispatchEvent(new Event('change',{bubbles:true}))};
                set('redSel','Pikafish MAX'); set('blackSel','IL (human)'); }""")
            pg.wait_for_timeout(600)
            shot(pg, "07_watch_setup", ".rail > .panel")
            pg.click("#playBtn")
            pg.wait_for_function("document.querySelector('#reviewLine .rvgrid')", timeout=300000)
            pg.wait_for_timeout(1500)
            shot(pg, "08_watch_game_over", "#gover")
            pg.evaluate("() => { const c=document.getElementById('goClose'); c && c.click(); }")
            pg.wait_for_timeout(600)
            n = pg.evaluate("() => document.querySelectorAll('#moveList button').length")
            pg.mouse.click(5, 890)
            for _ in range(max(1, int(n * 0.45))):
                pg.keyboard.press("ArrowLeft")
                pg.wait_for_timeout(40)
            pg.wait_for_timeout(1200)
            shot(pg, "09_review")

            # compare the same position across agents
            pg.evaluate("() => document.getElementById('compareBtn').click()")
            pg.wait_for_timeout(1200)
            shot(pg, "10_compare_pick", "#comparePanel")
            pg.evaluate("() => document.getElementById('cmpGo').click()")
            pg.wait_for_function("() => document.querySelectorAll('#compareBody .cmprow').length>=4",
                                 timeout=180000)
            pg.wait_for_timeout(3000)
            shot(pg, "11_compare_result")
            pg.evaluate("() => document.getElementById('cmpClose').click()")
            pg.wait_for_timeout(500)

            # the help dialog
            pg.click("#helpBtn")
            pg.wait_for_timeout(900)
            shot(pg, "12_help", "#helpDlg")
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    for lang in (sys.argv[1:] or ["en", "zh"]):
        run(lang)
