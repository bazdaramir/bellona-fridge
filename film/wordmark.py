"""The BELLONA lettering of the site (web/src/mark.ts) as clean outlines: one closed shape per letter, holes inside it. Units: letter height 100, y down."""
GAP = {'BE': 25, 'EL': 21, 'LL': 18, 'LO': 5, 'ON': 21, 'NA': 9}
K = .5522847
def path(x, pts):
    """pts: (x, y) for a line, (x1, y1, x2, y2, x, y) for a curve."""
    o = [dict(type='M', x=x + pts[0][0], y=pts[0][1])]
    for p in [*pts[1:], pts[0]]: o.append(dict(type='L', x=x + p[0], y=p[1]) if len(p) == 2 else dict(type='C', x1=x + p[0], y1=p[1], x2=x + p[2], y2=p[3], x=x + p[4], y=p[5]))
    return o
def bowl(x, y0, y1):
    """Half circle bulging to the right, from (x, y1) up to (x, y0)."""
    r = (y1 - y0) / 2; m = (y0 + y1) / 2; k = K * r; return [(x + k, y1, x + r, m + k, x + r, m), (x + r, m - k, x + k, y0, x, y0)]
def circle(x, r, cx, cy, back=False):
    s = -1 if back else 1; k = K * r; P = lambda a, b: (x + cx + a, cy + s * b); o = [dict(type='M', x=P(r, 0)[0], y=P(r, 0)[1])]
    for a, b, c in ((P(r, k), P(k, r), P(0, r)), (P(-k, r), P(-r, k), P(-r, 0)), (P(-r, -k), P(-k, -r), P(0, -r)), (P(k, -r), P(r, -k), P(r, 0))): o.append(dict(type='C', x1=a[0], y1=a[1], x2=b[0], y2=b[1], x=c[0], y=c[1]))
    return o
def letter(c, x, w):
    a = w / 2; m = 48
    if c == 'L': return 45, path(x, [(0, 0), (w, 0), (w, 100 - w), (45, 100 - w), (45, 100), (0, 100)])
    if c == 'E': return 49, path(x, [(0, 0), (49, 0), (49, w), (w, w), (w, m - a), (43, m - a), (43, m + a), (w, m + a), (w, 100 - w), (49, 100 - w), (49, 100), (0, 100)])
    if c == 'O': return 102, circle(x, 51, 51, 50) + circle(x, 51 - w, 51, 50, True)
    if c == 'N': t = w * 1.24; W = 82; s = 100 / (W - t); return W, path(x, [(0, 0), (t, 0), (W - w, (W - w - t) * s), (W - w, 0), (W, 0), (W, 100), (W - t, 100), (w, w * s), (w, 100), (0, 100)])
    if c == 'A':
        W = 96; t = w * 1.1; s = (W / 2 - t / 2) / 100; h = (W / 2 - t) / s; y = 71; q = lambda v: t + s * (100 - v); u, d = y - a, y + a
        return W, path(x, [(0, 100), (W / 2 - t / 2, 0), (W / 2 + t / 2, 0), (W, 100), (W - t, 100), (W - q(d), d), (q(d), d), (t, 100)]) + path(x, [(q(u), u), (W - q(u), u), (W / 2, 100 - h)])
    if c == 'B':
        p = (m + a) / 2; r = (100 - m + a) / 2; W = 30 + r                    # outer radii of the two bowls; they meet in a small notch at the waist
        out = [(0, 0), (27, 0), (27 + K * p, 0, 27 + p, p - K * p, 27 + p, p), (27 + p, p + (m - p) * .62, 27 + p * .82, m - 3, 27 + p * .62, m), (30 + r * .78, m + 3, 30 + r, m + (100 - r - m) * .42, 30 + r, 100 - r), (30 + r, 100 - r + K * r, 30 + K * r, 100, 30, 100), (0, 100)]
        return W, path(x, out) + path(x, [(w, w), (w, m - a), (27, m - a), *bowl(27, w, m - a)]) + path(x, [(w, m + a), (w, 100 - w), (30, 100 - w), *bowl(30, m + a, 100 - w)])
def cmds(text='BELLONA', w=15., track=13.):
    """-> (path commands, total width)"""
    x = 0; o = []
    for i, c in enumerate(text):
        W, p = letter(c, x, w); o += p; x += W
        if i + 1 < len(text): x += GAP.get(text[i:i + 2], 20) + track
    return o, x
