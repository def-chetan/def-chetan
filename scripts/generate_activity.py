"""Builds assets/activity.svg (matte area chart of the last 365 days) from the GitHub GraphQL API.
Runs inside GitHub Actions with the built-in GITHUB_TOKEN. No third-party service needed."""
import os, sys, json, datetime as dt, urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "activity.svg")
BLK, PAN, LN = "#0B0B0C", "#151516", "#2B2B2E"
T1, T2, T3, L1, L2 = "#E6E6E8", "#B3B3B8", "#85858B", "#D4D4D8", "#9A9AA0"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
W, H = 880, 250

def fetch(login, token):
    sys.path.insert(0, os.path.dirname(__file__))
    from gh import fetch_calendar
    cal = fetch_calendar(login, token)
    weeks = [(w["firstDay"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    return cal["totalContributions"], weeks

def shell(inner, title_right):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Contribution activity over the last year">'
            f'<style>text{{font-family:{SANS}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="{BLK}" stroke="{LN}"/>'
            f'<text x="28" y="40" font-size="15" font-weight="650" fill="{T1}">Contribution activity</text>'
            f'<text x="{W-28}" y="40" text-anchor="end" font-size="13" fill="{T3}">{title_right}</text>'
            f'<line x1="28" x2="{W-28}" y1="56" y2="56" stroke="{LN}"/>{inner}'
            f'</svg>')

def render(total, weeks):
    x0, x1, top, bot = 64, W - 36, 84, 198
    vals = [v for _, v in weeks]
    mx = max(max(vals), 4)
    step = (x1 - x0) / (len(vals) - 1)
    pts = [(x0 + i * step, bot - (bot - top) * v / mx) for i, v in enumerate(vals)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = d + f" L{pts[-1][0]:.1f} {bot} L{pts[0][0]:.1f} {bot} Z"
    g = "".join(f'<line x1="{x0}" x2="{x1}" y1="{bot-(bot-top)*k/3:.1f}" y2="{bot-(bot-top)*k/3:.1f}" stroke="{LN}" stroke-dasharray="2 5"/>'
                f'<text x="{x0-10}" y="{bot-(bot-top)*k/3+4:.1f}" text-anchor="end" font-size="10.5" fill="{T3}">{round(mx*k/3)}</text>' for k in range(4))
    months, last = "", None
    for i, (day, _) in enumerate(weeks):
        m = dt.date.fromisoformat(day).strftime("%b")
        if m != last and i < len(weeks) - 2:
            months += f'<text x="{pts[i][0]:.1f}" y="{bot+22}" font-size="10.5" fill="{T3}">{m}</text>'
        last = m
    peak = max(range(len(vals)), key=lambda i: vals[i])
    inner = (g + months +
        f'<path d="{area}" fill="{L2}" opacity=".13"><animate attributeName="opacity" values="0;.13;.13;0" keyTimes="0;.3;.9;1" dur="10s" repeatCount="indefinite"/></path>'
        f'<path d="{d}" fill="none" stroke="{L1}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" pathLength="100" stroke-dasharray="100">'
        f'<animate attributeName="stroke-dashoffset" values="100;0;0;100" keyTimes="0;.55;.92;1" dur="10s" repeatCount="indefinite"/></path>'
        f'<circle r="4" fill="{L1}"><animateMotion dur="10s" repeatCount="indefinite" path="{d}" keyPoints="0;1;1" keyTimes="0;.55;1" calcMode="linear"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.55;.57;1" dur="10s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{pts[peak][0]:.1f}" cy="{pts[peak][1]:.1f}" r="3.5" fill="{BLK}" stroke="{L1}" stroke-width="1.6"/>'
        f'<text x="{pts[peak][0]:.1f}" y="{pts[peak][1]-10:.1f}" text-anchor="middle" font-size="10.5" fill="{T2}">{vals[peak]} in a week</text>')
    return shell(inner, f"{total:,} contributions in the last year")

def placeholder():
    inner = f'<text x="{W/2}" y="140" text-anchor="middle" font-size="14" fill="{T3}">Run the "Update activity graph" workflow once to fill this in</text>'
    return shell(inner, "waiting for first run")

if __name__ == "__main__":
    tok, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN")
    if os.environ.get("PLACEHOLDER") or not (tok and login):
        svg = placeholder()
    else:
        svg = render(*fetch(login, tok))
    open(OUT, "w", encoding="utf-8").write(svg)
    print("wrote", os.path.normpath(OUT))
