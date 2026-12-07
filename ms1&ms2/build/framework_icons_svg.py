"""Proposed-framework figure with icons: Phase 1 (top), Phase 2 router (bottom left), Phase 3 collector (bottom right).
Follows the step-by-step explanation: training steps 1-5, router steps 1-6, collector = records in -> AI detector -> attack / normal."""
import sys, math

W, H = 1200, 570
NAVY, CORAL, TEAL, GREEN, GREY = "#14213D", "#C8553D", "#2A7F8E", "#2E7D32", "#5B6B7F"
TINT, ICE, MINT, LINE, SKY = "#FBE5DF", "#E8EEF5", "#E3F1F2", "#D9D6CC", "#CFE3F5"
o = []
A = o.append

def rect(x, y, w, h, fill="#fff", stroke=NAVY, sw=1.4, rx=6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

def text(x, y, s, size=12, color=NAVY, weight=400, anchor="start", italic=False, rotate=None):
    st = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ""
    A(f'<text x="{x}" y="{y}" font-family="Carlito" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}"{st}{tr}>{s}</text>')

def path(d, color=NAVY, sw=1.6, fill="none", dash=None, marker=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#{marker})"' if marker else ""
    A(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{ds}{mk}/>')

def num(cx, cy, n, color, r=11):
    A(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')
    text(cx, cy + 4.5, str(n), 13, "#fff", 700, "middle")

# ---------------- icons (x, y = top-left, s = size) ----------------
def i_monitor(x, y, s, c=NAVY):
    rect(x, y, s, s * 0.66, SKY, c, 1.4, 2); rect(x + s * 0.06, y + s * 0.07, s * 0.88, s * 0.5, "#6FA8DC", c, 0.8, 1)
    path(f"M{x+s*0.5} {y+s*0.66} V{y+s*0.8} M{x+s*0.28} {y+s*0.82} H{x+s*0.72}", c, 1.6)

def i_laptop(x, y, s, c=NAVY):
    rect(x + s * 0.12, y, s * 0.76, s * 0.52, SKY, c, 1.3, 2); rect(x + s * 0.17, y + s * 0.05, s * 0.66, s * 0.42, "#6FA8DC", c, 0.6, 1)
    path(f"M{x} {y+s*0.62} H{x+s} L{x+s*0.9} {y+s*0.52} H{x+s*0.1} Z", c, 1.3, "#BFC8D4")

def i_db(x, y, w, h, c=NAVY, fill=SKY):
    ry = w * 0.16
    path(f"M{x} {y+ry} V{y+h-ry} A{w/2} {ry} 0 0 0 {x+w} {y+h-ry} V{y+ry}", c, 1.3, fill)
    A(f'<ellipse cx="{x+w/2}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="#fff" stroke="{c}" stroke-width="1.3"/>')
    path(f"M{x} {y+h/2} A{w/2} {ry} 0 0 0 {x+w} {y+h/2}", c, 0.9)

def i_router(x, y, w, c=CORAL):
    h = w * 0.42; ry = w * 0.16
    path(f"M{x} {y+ry} V{y+h} A{w/2} {ry} 0 0 0 {x+w} {y+h} V{y+ry}", c, 1.3, "#F3B9A9")
    A(f'<ellipse cx="{x+w/2}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="#FBE5DF" stroke="{c}" stroke-width="1.3"/>')
    cx, cy = x + w / 2, y + ry
    for dx, dy in [(1, 0.35), (-1, -0.35), (0.55, -0.6), (-0.55, 0.6)]:
        ex, ey = cx + dx * w * 0.34, cy + dy * ry * 1.25
        path(f"M{cx+dx*w*0.08} {cy+dy*ry*0.3} L{ex} {ey}", c, 1.4, marker="ahc")

def i_server(x, y, w, h, c=TEAL):
    rect(x, y, w, h, "#D5EBEE", c, 1.3, 2)
    for k in range(3):
        yy = y + 4 + k * (h - 6) / 3
        rect(x + 3, yy, w - 6, (h - 6) / 3 - 2, "#fff", c, 0.8, 1)
        A(f'<circle cx="{x+w-7}" cy="{yy+(h-6)/6-1}" r="1.6" fill="{GREEN}"/>')

def i_grid(x, y, w, h, c=NAVY, hl=None):
    rect(x, y, w, h, "#fff", c, 1.3, 2)
    rows, cols = 4, 4
    for r in range(rows):
        for k in range(cols):
            f = hl if (hl and r == 1) else ("#fff" if r else c)
            A(f'<rect x="{x+k*w/cols}" y="{y+r*h/rows}" width="{w/cols}" height="{h/rows}" fill="{f}" stroke="{c}" stroke-width="0.7"/>')

def i_sigma(x, y, s, c=NAVY):
    rect(x, y, s, s, "#fff", c, 1.4, 6); text(x + s / 2, y + s * 0.74, "Σ", s * 0.7, c, 700, "middle")

def i_hash(x, y, s, c=CORAL):
    rect(x, y, s, s, "#fff", c, 1.4, 6); text(x + s / 2, y + s * 0.76, "#", s * 0.72, c, 700, "middle")

def i_nn(x, y, s, c=TEAL):
    L = [[0.2, 0.5, 0.8], [0.15, 0.38, 0.62, 0.85], [0.5]]
    pts = [[(x + s * (0.12 + 0.38 * li), y + s * v) for v in lay] for li, lay in enumerate(L)]
    for a, b in [(0, 1), (1, 2)]:
        for p in pts[a]:
            for q in pts[b]:
                path(f"M{p[0]} {p[1]} L{q[0]} {q[1]}", c, 0.6)
    for lay in pts:
        for p in lay:
            A(f'<circle cx="{p[0]}" cy="{p[1]}" r="{s*0.075}" fill="#fff" stroke="{c}" stroke-width="1.3"/>')

def i_lock(x, y, s, c=CORAL):
    path(f"M{x+s*0.28} {y+s*0.45} V{y+s*0.28} A{s*0.22} {s*0.22} 0 0 1 {x+s*0.72} {y+s*0.28} V{y+s*0.45}", c, 2.2)
    rect(x + s * 0.15, y + s * 0.45, s * 0.7, s * 0.5, TINT, c, 1.4, 3)
    A(f'<circle cx="{x+s/2}" cy="{y+s*0.68}" r="{s*0.07}" fill="{c}"/>')

def i_envelope(x, y, w, h, c=NAVY):
    rect(x, y, w, h, "#fff", c, 1.3, 2); path(f"M{x} {y} L{x+w/2} {y+h*0.55} L{x+w} {y}", c, 1.2)

def i_tag(x, y, w, h, c=NAVY):
    path(f"M{x} {y} H{x+w*0.72} L{x+w} {y+h/2} L{x+w*0.72} {y+h} H{x} Z", c, 1.4, "#fff")
    A(f'<circle cx="{x+w*0.72}" cy="{y+h/2}" r="{h*0.1}" fill="{c}"/>')
    for k in range(3):
        path(f"M{x+w*0.1} {y+h*(0.28+k*0.22)} H{x+w*0.55}", c, 1.2)

def i_slots(x, y, w, h, c=NAVY):
    n = 5
    for k in range(n):
        f = CORAL if k == 2 else "#fff"
        A(f'<rect x="{x}" y="{y+k*h/n}" width="{w}" height="{h/n-1.5}" rx="1.5" fill="{f}" stroke="{c}" stroke-width="1"/>')

def i_clock(x, y, s, c=NAVY):
    A(f'<circle cx="{x+s/2}" cy="{y+s/2}" r="{s/2-1}" fill="#fff" stroke="{c}" stroke-width="1.6"/>')
    path(f"M{x+s/2} {y+s*0.2} V{y+s/2} L{x+s*0.72} {y+s*0.62}", c, 1.8)

def i_inbox(x, y, s, c=TEAL):
    for k in range(3):
        rect(x + k * 3, y + s * 0.15 + k * s * 0.22, s * 0.8, s * 0.34, "#fff", c, 1.1, 2)
        path(f"M{x+k*3+s*0.1} {y+s*0.32+k*s*0.22} H{x+k*3+s*0.6}", c, 0.9)

def i_bars(x, y, s, c=TEAL):
    for k, hh in enumerate([0.95, 0.25, 0.15]):
        A(f'<rect x="{x+k*s*0.32}" y="{y+s*(1-hh)}" width="{s*0.24}" height="{s*hh}" fill="{CORAL if k == 0 else c}"/>')
    path(f"M{x-2} {y+s} H{x+s}", NAVY, 1.2)

def i_gauge(x, y, s, c=TEAL):
    path(f"M{x} {y+s*0.75} A{s/2} {s/2} 0 0 1 {x+s} {y+s*0.75}", c, 3)
    path(f"M{x+s/2} {y+s*0.75} L{x+s*0.82} {y+s*0.35}", CORAL, 2.2)
    A(f'<circle cx="{x+s/2}" cy="{y+s*0.75}" r="2.5" fill="{NAVY}"/>')

def i_alert(x, y, s, c=CORAL):
    path(f"M{x+s/2} {y+2} L{x+s} {y+s-2} H{x} Z", c, 1.6, TINT)
    text(x + s / 2, y + s * 0.85, "!", s * 0.55, c, 700, "middle")

def i_check(x, y, s, c=GREY):
    rect(x + s * 0.12, y + s * 0.08, s * 0.76, s * 0.88, "#fff", c, 1.3, 3)
    path(f"M{x+s*0.3} {y+s*0.55} L{x+s*0.45} {y+s*0.72} L{x+s*0.72} {y+s*0.35}", GREEN, 2.2)

# ---------------- canvas ----------------
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*2}" height="{H*2}" viewBox="0 0 {W} {H}">')
A('<defs>'
  f'<marker id="ah" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7 z" fill="{NAVY}"/></marker>'
  f'<marker id="ahc" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7 z" fill="{CORAL}"/></marker>'
  f'<marker id="ahg" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7 z" fill="{GREEN}"/></marker>'
  f'<marker id="aht" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7 z" fill="{TEAL}"/></marker>'
  '</defs>')
A(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

def header(x, y, w, color, n, title, sub, icon, left=False):
    rect(x, y, w, 32, color, color, 1, 6)
    A(f'<rect x="{x}" y="{y+20}" width="{w}" height="12" fill="{color}"/>')
    icon(x + 10, y + 3)
    text(x + 50, y + 22, f"PHASE {n} · {title}", 15, "#fff", 700)
    text(x + 200 if left else x + w - 12, y + 21, sub, 12.5, "#fff", 400, "start" if left else "end", True)

# ================= Phase 1: training =================
rect(8, 8, 1184, 206, "#F5F7FA", NAVY, 1.4, 8)
header(8, 8, 1184, NAVY, 1, "TRAINING", "once, offline, on a computer, before deployment", lambda x, y: i_laptop(x, y + 1, 30))
cw, cg, cy, ch = 216, 21, 50, 122
cx = lambda i: 18 + i * (cw + cg)
P1 = [
    ("Dataset: match labels", lambda x, y: (i_db(x, y, 20, 34), i_db(x + 22, y + 6, 20, 34, NAVY, "#FFE9B3")),
     ["from the dataset", "(e.g. CIC-IDS2017):", "packets file + label file,", "matched by connection"], "→ attack / normal"),
    ("Random code table", lambda x, y: i_grid(x, y + 4, 42, 34),
     ["kind = size · time · flag", "3 × 2 × 3 = 18 kinds,", "8 random numbers each", "e.g. small · short · SYN:"], "3, 2, 4, 0, 1, 5, 2, 3"),
    ("Encode", lambda x, y: i_sigma(x + 2, y + 2, 38),
     ["the router's steps 2–5:", "hash · kind · look up · add,", "in software, with the", "current (changing) table"], "→ 1 record per connection"),
    ("Guess and compare", lambda x, y: i_nn(x, y, 42),
     ["detector scores each", "record (0–100%), then", "compares with its label", "→ error"], "40% but label attack → ✗"),
    ("Adjust, repeat, freeze", lambda x, y: i_lock(x + 2, y, 40),
     ["change all numbers a little", "to reduce the error; repeat", "until it stops falling,", "then freeze"], "SYN: 9, 0, 0, 1, 0, 0, 0, 0"),
]
for i, (t, ic, lines, ex) in enumerate(P1):
    x = cx(i); hl = i == 4
    rect(x, cy, cw, ch, TINT if hl else "#fff", CORAL if hl else NAVY, 1.5 if hl else 1.2, 7)
    num(x + 17, cy + 17, i + 1, CORAL if hl else NAVY)
    text(x + 34, cy + 22, t, 14, CORAL if hl else NAVY, 700)
    ic(x + 8, cy + 50)
    for j, l in enumerate(lines):
        text(x + 58, cy + 46 + j * 15, l, 11.5, GREY if l.startswith("e.g.") else NAVY, 400, "start", l.startswith("e.g."))
    text(x + 58, cy + 46 + 4 * 15 + 2, ex, 11.5, CORAL, 700)
    if i < 4:
        path(f"M{x+cw+2} {cy+ch/2} H{x+cw+cg-3}", NAVY, 1.6, marker="ah")
# loop 5 -> 3
lx0, lx1, ly = cx(4) + 40, cx(2) + cw / 2, cy + ch + 12
path(f"M{lx0} {cy+ch} V{ly} H{lx1} V{cy+ch+4}", CORAL, 1.8, marker="ahc")
text((lx0 + lx1) / 2, ly + 15, "adjust the table and the detector a little, repeat thousands of times", 12.5, CORAL, 700, "middle")

# ================= Phase 2: router =================
PY = 264; PH = 570 - PY - 6
rect(8, PY, 784, PH, "#FDF6F3", CORAL, 1.4, 8)
header(8, PY, 784, CORAL, 2, "ROUTER", "live, every packet · packets forwarded unchanged · learns nothing", lambda x, y: i_router(x, y + 2, 30, "#fff"), True)
bw, bg, by, bh = 142, 10, PY + 40, 148
bx = lambda i: 18 + i * (bw + bg)
n_, g_, b_, c_, i_ = "n", "g", "b", "c", "i"
P2 = [
    ("Packet arrives", lambda x, y: i_envelope(x - 16, y + 2, 32, 22),
     [("sender (address : port)", g_), ("10.0.0.5 : 51000", b_), ("receiver (address : port)", g_), ("93.184.216.34 : 443", b_), ("60 B · 2 ms · SYN", c_), ("(size · time · flag)", i_)]),
    ("Hash → slot", lambda x, y: i_hash(x - 13, y, 26),
     [("sender + receiver", n_), ("(address : port)", n_), ("→ CRC32 ÷ 1,000", n_), ("slot 57", c_), ("replies: same slot", i_)]),
    ("Classify → kind", lambda x, y: i_tag(x - 20, y + 2, 40, 22),
     [("size: 60 B → small", n_), ("time: 2 ms → short", n_), ("flag: SYN → SYN", n_), ("small · short · SYN", c_), ("= 1 of 18 kinds", i_)]),
    ("Look up", lambda x, y: i_grid(x - 18, y, 36, 26, CORAL, "#F6C3B5"),
     [("the kind's row in the", n_), ("frozen table:", n_), ("small · short · SYN →", n_), ("9, 0, 0, 1, 0, 0, 0, 0", c_)]),
    ("Add → record", lambda x, y: i_slots(x - 16, y, 32, 27),
     [("slot 57's record", n_), ("+ the row, count + 1", n_), ("9, 0, 0, 1, 0, 0, 0, 0", c_), ("count 1", i_)]),
]
ST = {"n": (11.5, NAVY, 400, False), "g": (10.5, GREY, 400, False), "b": (11.5, NAVY, 700, False), "c": (11.5, CORAL, 700, False), "i": (10.5, GREY, 400, True)}
for i, (t, ic, lines) in enumerate(P2):
    x = bx(i); mid = x + bw / 2; hl = i == 3
    rect(x, by, bw, bh, TINT if hl else "#fff", CORAL if hl else NAVY, 1.5 if hl else 1.2, 7)
    num(x + 15, by + 16, i + 1, CORAL)
    text(x + 30, by + 21, t, 13.5, CORAL if hl else NAVY, 700)
    ic(mid, by + 30)
    for j, (l, st) in enumerate(lines):
        sz, col, wt, it = ST[st]
        text(mid, by + 72 + j * 14.2, l, sz, col, wt, "middle", it)
    if i < 4:
        path(f"M{x+bw+1} {by+bh/2} H{x+bw+bg-2}", NAVY, 1.6, marker="ah")
# repeat loop 5 -> 1
ry2 = by + bh + 11
path(f"M{bx(4)+bw/2} {by+bh} V{ry2} H{bx(0)+bw/2} V{by+bh+4}", NAVY, 1.4, marker="ah")
text((bx(0) + bx(4) + bw) / 2, ry2 + 14, "repeat steps 1–5 for every packet  ·  steps 2–5 = the encoding, same as training step 3", 12.5, NAVY, 700, "middle")
# step 6 strip
sy = ry2 + 21; sh = PY + PH - sy - 9
rect(18, sy, 764, sh, "#fff", NAVY, 1.2, 7)
num(33, sy + 17, 6, CORAL)
i_clock(48, sy + 6, 22)
text(78, sy + 22, "Every 5 s: send all records to the collector, then empty the slots", 13.5, NAVY, 700)
text(78, sy + 41, "attacker, new port per SYN:", 12, GREY, 400, "start", True)
text(240, sy + 41, "500 × 9, 0, 0, 1, 0, 0, 0, 0 · count 1 → 93.184.216.34", 12, CORAL, 700)
text(78, sy + 58, "web visit:", 12, GREY, 400, "start", True)
text(240, sy + 58, "1 × 9, 50, 245, 1, 100, 49, 0, 0 · count 100 → 142.250.1.1", 12, NAVY, 700)
text(772, sy + 22, "every packet counted", 12, GREEN, 700, "end")

# ================= Phase 3: collector (simple: records in -> AI detector -> decision) =================
QX = 808
rect(QX, PY, 384, PH, "#F2F8F9", TEAL, 1.4, 8)
header(QX, PY, 384, TEAL, 3, "COLLECTOR", "a server · live, every 5 s", lambda x, y: i_server(x + 6, y + 1, 20, 28, "#fff"))
# records arrive
ra_y, ra_h = PY + 42, 52
rect(QX + 10, ra_y, 364, ra_h, "#fff", LINE, 1, 6)
i_inbox(QX + 22, ra_y + 11, 30)
text(QX + 66, ra_y + 22, "Records arrive", 14, NAVY, 700)
text(QX + 66, ra_y + 40, "501 records: 500 from the attack + 1 web visit", 12, NAVY)
# AI detector
ad_y, ad_h = ra_y + ra_h + 16, 104
path(f"M{QX+192} {ra_y+ra_h} V{ad_y-3}", TEAL, 1.6, marker="aht")
rect(QX + 10, ad_y, 364, ad_h, MINT, TEAL, 2, 8)
i_nn(QX + 22, ad_y + 22, 56)
text(QX + 94, ad_y + 34, "AI detector (frozen)", 15.5, TEAL, 700)
text(QX + 94, ad_y + 58, "reads each record's numbers", 12.5, NAVY)
text(QX + 94, ad_y + 80, "→ decides: attack or normal", 12.5, NAVY, 700)
# decision
dc_y = ad_y + ad_h + 16; dc_h = PY + PH - 8 - dc_y; dw = 177
for k, (t, l1, l2, col, fill) in enumerate([
        ("Attack", "alert: 93.184.216.34 under", "SYN flood from 10.0.0.5", CORAL, TINT),
        ("Normal", "the web visit", "no alert", GREEN, "#E8F3EA")]):
    x = QX + 10 + k * (dw + 10)
    path(f"M{x+dw/2} {ad_y+ad_h} V{dc_y-3}", col, 1.6, marker="ahc" if k == 0 else "ahg")
    rect(x, dc_y, dw, dc_h, fill, col, 1.5, 7)
    text(x + dw / 2, dc_y + 21, t, 14.5, col, 700, "middle")
    text(x + dw / 2, dc_y + 39, l1, 11.5, NAVY, 400, "middle")
    text(x + dw / 2, dc_y + 54, l2, 11.5, NAVY, 400, "middle")

# records: router step 6 -> collector
path(f"M782 {sy+sh/2} H800 V{ra_y+ra_h/2} H{QX+8}", NAVY, 2, marker="ah")

# ================= same encoding: training step 3 = router steps 2-5 (dotted) =================
ex_ = cx(2) + 22
path(f"M{ex_} {cy+ch} V{PY-3}", NAVY, 1.6, dash="2 3", marker="ah")
text(ex_ - 8, 244, "same steps as router 2–5", 12.5, NAVY, 700, "end", True)

# ================= deployment (dashed) =================
tx, dx = cx(4) + 100, cx(4) + 186
lane = 232
path(f"M{tx} {cy+ch} V{lane} H{bx(3)+bw/2} V{by-3}", CORAL, 1.8, dash="6 4", marker="ahc")
text((bx(3) + bw / 2 + tx) / 2, lane - 5, "frozen table → used in router step 4", 12.5, CORAL, 700, "middle")
path(f"M{dx} {cy+ch} V{lane+8} H1187 V{ad_y + ad_h/2} H{QX+376}", CORAL, 1.8, dash="6 4", marker="ahc")
text(dx - 8, lane + 21, "frozen detector → the collector's AI detector", 12.5, CORAL, 700, "end")

A("</svg>")
svg = "\n".join(o)
if "--paper" in sys.argv:  # same figure, with the manuscript's terms
    for x, y in [("Random code table", "Random type table"), ("code table", "type table"), ("kinds", "types"), ("kind", "type"),
                 ("by connection", "by flow"), ("per connection", "per flow")]:
        svg = svg.replace(x, y)
open(sys.argv[1], "w").write(svg)
