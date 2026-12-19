"""Screenshots of the web demo for the project document, taken headless.

Starts its own copy of webapp/server.py on a spare port, drives the page with
Playwright and writes PNGs to research/figures/project_doc/screens/. Run with
the Python that has Playwright and Plotly (C:/Python314/python.exe):

    C:/Python314/python.exe scripts/shoot_demo_screens.py

Every screen is a real state of the demo; nothing is retouched.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "figures", "project_doc", "screens")
PORT = "8507"
URL = "http://127.0.0.1:%s/" % PORT


def wait_up(url, secs=30):
    t = time.time()
    while time.time() - t < secs:
        try:
            urllib.request.urlopen(url, timeout=2)
            return
        except Exception:
            time.sleep(0.5)
    raise SystemExit("server did not start")


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + ".png"))
    print("wrote", name)


def enter(pg):
    pg.goto(URL)
    pg.wait_for_timeout(2500)
    shot(pg, "01_landing")
    pg.get_by_role("button", name="Oh yeah? Game on").click()
    pg.wait_for_timeout(1800)
    shot(pg, "02_loading")
    pg.wait_for_function("document.querySelector('.matchup') && document.querySelector('.matchup').offsetHeight>0",
                         timeout=30000)
    pg.wait_for_timeout(1200)


def main():
    os.makedirs(OUT, exist_ok=True)
    env = dict(os.environ, PORT=PORT)
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "webapp", "server.py")], env=env,
                           cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wait_up(URL)
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
            enter(pg)

            # the roster dialog
            # the roster opens by itself once the loading screen is done
            if not pg.query_selector("#roster.show"):
                pg.click("#fighterBlack")
            pg.wait_for_selector("#roster.show")
            pg.wait_for_timeout(900)
            shot(pg, "03_choose_opponent")
            pg.evaluate("""() => { const r=document.getElementById('roster');
                [r,...r.querySelectorAll('*')].forEach(e=>{ if(e.scrollHeight>e.clientHeight+20) e.scrollTop=e.scrollHeight; }); }""")
            pg.wait_for_timeout(600)
            shot(pg, "03b_experiment_bots")
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(500)

            # play setup against the Copyist
            pg.evaluate("""() => { const c=[...document.querySelectorAll('[role=radio]')]
                .find(e=>e.textContent.includes('Copyist')); c && c.click(); }""")
            pg.wait_for_timeout(500)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(500)
            shot(pg, "04_play_setup")

            # AI against AI: the engine against the imitation network
            pg.evaluate("""() => [...document.querySelectorAll('[role=tab]')]
                .find(t=>t.textContent.includes('AI vs AI')).click()""")
            pg.wait_for_timeout(600)
            pg.evaluate("""() => { const set=(id,v)=>{const s=document.getElementById(id);s.value=v;
                s.dispatchEvent(new Event('change',{bubbles:true}))};
                set('redSel','Pikafish MAX'); set('blackSel','IL (human)'); }""")
            pg.wait_for_timeout(500)
            pg.evaluate("""() => [...document.querySelectorAll('button')]
                .find(b=>/PLAY GAME/.test(b.textContent)&&b.offsetParent).click()""")
            pg.wait_for_function("document.querySelector('#reviewLine .rvgrid')", timeout=240000)
            pg.wait_for_timeout(1500)
            shot(pg, "06_game_over")
            pg.evaluate("() => { const c=document.getElementById('goClose'); c && c.click(); }")
            pg.wait_for_timeout(600)
            # step back through the game with the arrow keys, as a person would,
            # so the move's mark, the badge and the curve's cursor all show
            n = pg.evaluate("() => document.querySelectorAll('#moveList button').length")
            pg.mouse.click(5, 890)
            for _ in range(max(1, int(n * 0.45))):
                pg.keyboard.press("ArrowLeft")
                pg.wait_for_timeout(40)
            pg.wait_for_timeout(1200)
            shot(pg, "05_ai_vs_ai_review")

            # compare the same position across agents
            pg.evaluate("() => document.getElementById('compareBtn').click()")
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const b=[...document.querySelectorAll('button')]
                .find(x=>x.offsetParent&&/^(Compare|Run|Ask)/i.test(x.textContent.trim())&&x.id!=='compareBtn');
                b && b.click(); }""")
            pg.wait_for_timeout(25000)
            shot(pg, "07_compare")
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
