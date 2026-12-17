"""Builds assets/snake.svg from your real contribution calendar (or a decorative placeholder)."""
import os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from snake_lib import snake_group
from gh import fetch_calendar

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "snake.svg")
BLK, LN = "#0B0B0C", "#2B2B2E"
IDX = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

def levels_from(cal):
    cols = []
    for w in cal["weeks"]:
        col = [None] * 7
        for d in w["contributionDays"]: col[d["weekday"]] = IDX[d["contributionLevel"]]
        cols.append(col)
    return cols

def placeholder():
    rnd = random.Random(5)
    def lv():
        u = rnd.random()
        return 0 if u < .55 else 1 if u < .78 else 2 if u < .9 else 3 if u < .97 else 4
    return [[lv() for _ in range(7)] for _ in range(53)]

def render(levels):
    pad, size, gap = 20, 11, 4
    el, w, h = snake_group(levels, size=size, gap=gap, T=26.0, D=22.0, n_seg=6, lag=0.16)
    W, H = w + 2 * pad, h + 2 * pad
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" role="img" aria-label="Contribution snake animation">'
            f'<style>@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<rect x=".5" y=".5" width="{W-1:.0f}" height="{H-1:.0f}" rx="18" fill="{BLK}" stroke="{LN}"/>'
            f'<g transform="translate({pad} {pad})">{el}</g></svg>')

if __name__ == "__main__":
    tok, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN")
    levels = levels_from(fetch_calendar(login, tok)) if (tok and login and not os.environ.get("PLACEHOLDER")) else placeholder()
    open(OUT, "w", encoding="utf-8").write(render(levels))
    print("wrote", os.path.normpath(OUT))
