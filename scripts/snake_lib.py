"""Matte contribution-grid snake, drawn as plain SVG + SMIL (no third-party service)."""
LV = ["#1B1B1D", "#2E2E31", "#4A4A4F", "#77777D", "#B3B3B8"]
BODY = ["#F2F2F4", "#DEDEE2", "#C8C8CE", "#B0B0B7", "#97979E", "#7E7E85", "#66666B"]

def snake_group(levels, size=12, gap=4, T=26.0, D=22.0, n_seg=6, lag=0.16):
    """levels[col][row] -> 0..4 or None. Returns (svg_elements, width, height)."""
    cols = len(levels); rows = max(len(c) for c in levels); p = size + gap; rx = round(size * 0.27, 1)
    cx = lambda c: c * p + size / 2
    cy = lambda r: r * p + size / 2
    pts = []
    for c in range(cols):
        sr, er = (0, rows - 1) if c % 2 == 0 else (rows - 1, 0)
        pts += [(cx(c), cy(sr)), (cx(c), cy(er))]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    L = cols * rows * p - p
    out = []
    for c in range(cols):
        for r in range(rows):
            lv = levels[c][r] if r < len(levels[c]) else None
            if lv is None: continue
            col = LV[lv]
            if lv == 0:
                out.append(f'<rect x="{c*p}" y="{r*p}" width="{size}" height="{size}" rx="{rx}" fill="{col}"/>')
                continue
            dist = c * rows * p + (r * p if c % 2 == 0 else (rows - 1 - r) * p)
            a = D * dist / L / T
            out.append(f'<rect x="{c*p}" y="{r*p}" width="{size}" height="{size}" rx="{rx}" fill="{col}">'
                       f'<animate attributeName="fill" values="{col};{col};{LV[0]};{LV[0]};{col}" keyTimes="0;{a:.4f};{a+0.0008:.4f};0.985;1" dur="{T}s" repeatCount="indefinite"/></rect>')
    seg = []
    for k in range(n_seg, -1, -1):
        s = size - k * 0.5; lg = k * lag
        seg.append(f'<rect x="{-s/2:.1f}" y="{-s/2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{rx}" fill="{BODY[k]}">'
                   f'<animateMotion dur="{T}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" keyTimes="0;{lg/T:.4f};{(D+lg)/T:.4f};1" calcMode="linear"/></rect>')
    end = (D + n_seg * lag) / T
    out.append(f'<g><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{end:.4f};{end+0.5/T:.4f};0.992;1" dur="{T}s" repeatCount="indefinite"/>{"".join(seg)}</g>')
    return "".join(out), cols * p - gap, rows * p - gap
