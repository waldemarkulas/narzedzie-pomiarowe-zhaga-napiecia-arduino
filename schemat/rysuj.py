import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fig, ax = plt.subplots(figsize=(13, 9))
ax.set_xlim(0, 130); ax.set_ylim(0, 90); ax.axis("off"); ax.set_aspect("equal")
K = "#1a1a1a"; RED = "#c0392b"; ORG = "#d35400"; BLU = "#2463a8"

def w(pts, c=K):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=1.6, solid_capstyle="round")
def dot(x, y): ax.plot(x, y, "o", color=K, ms=4.5)
def t(x, y, s, size=9, ha="center", va="center", **kw): ax.text(x, y, s, fontsize=size, ha=ha, va=va, **kw)
def box(x, y, wd, h, label="", size=10):
    ax.add_patch(Rectangle((x, y), wd, h, fill=False, lw=1.6, ec=K))
    if label: t(x + wd / 2, y + h / 2, label, size)
def gnd(x, y):
    w([(x, y), (x, y - 1.5)])
    for i, d in enumerate((2.2, 1.4, .6)): w([(x - d, y - 1.5 - i * .9), (x + d, y - 1.5 - i * .9)])

# connector
box(3, 30, 16, 40); t(11, 73, "Zhaga (wtyk)", 10, weight="bold")
for y, s in ((65, "DALI+ (16V)"), (52, "AUX 24V"), (35, "DALI- / GND")): t(11, y, s, 8.5)

# dividers
def divider(x, ytop, color, rt, rb, cap, adc_y):
    dot(x, ytop); w([(x, ytop), (x, ytop - 2)], color); t(x, ytop + 2, "DALI+ (16V)" if color == RED else "AUX 24V", 9.5, color=color, weight="bold"); box(x - 1.5, ytop - 8, 3, 6); t(x - 2.5, ytop - 5, rt, 8.5, "right")
    mid = ytop - 10; w([(x, ytop - 8), (x, mid - 1)]); dot(x, mid)
    box(x - 1.5, mid - 7, 3, 6); t(x - 2.5, mid - 4, rb, 8.5, "right")
    w([(x, mid - 7), (x, mid - 9)]); gnd(x, mid - 9)
    cx = x + 8; w([(x, mid), (cx, mid), (cx, mid - 3)]); dot(cx, mid)
    w([(cx - 2, mid - 3), (cx + 2, mid - 3)]); w([(cx - 2, mid - 4.2), (cx + 2, mid - 4.2)])
    w([(cx, mid - 4.2), (cx, mid - 7)]); gnd(cx, mid - 7); t(cx + 2.8, mid - 5.6, cap, 8, "left")
    w([(cx, mid), (60, mid), (60, adc_y), (66, adc_y)], BLU)

divider(38, 74, RED, "R1\n100k 1%", "R2\n15k 1%", "C1\n100n", 62)
divider(38, 46, ORG, "R3\n100k 1%", "R4\n15k 1%", "C2\n100n", 56)
w([(19, 35), (23, 35)]); gnd(23, 35)

box(66, 48, 18, 20, "ADS1115\n16 bit\nadres 0x48"); t(68, 62, "A0", 8, "left"); t(68, 56, "A1", 8, "left")
box(100, 25, 22, 48, "Arduino\nNano"); t(111, 76, "USB -> izolator USB -> PC", 9.5, weight="bold")
for y, a, n in ((66, "SDA", "A4"), (61, "SCL", "A5"), (56, "VDD", "5V"), (51, "GND, ADDR", "GND")):
    w([(84, y), (100, y)], BLU if a in ("SDA", "SCL") else K); t(92, y + 1.3, a, 8); t(101, y, n, 8, "left")

# button and LEDs
for y, pin, s in ((43, "D2", "START (NO) do GND"), (36, "D8", "330R + LED zielona do GND"), (29, "D9", "330R + LED czerwona do GND")):
    t(101, y, pin, 8, "left"); w([(100, y), (94, y)]); t(93, y, s, 8.5, "right")

# loads
def load(x, color, net, r, q, pin):
    t(x, 21, net, 9.5, color=color, weight="bold"); w([(x, 19.5), (x, 17)], color)
    box(x - 1.5, 11, 3, 6); t(x + 2.5, 14, r, 8.5, "left")
    w([(x, 11), (x, 9)]); box(x - 4, 4, 8, 5, q, 8.5); w([(x, 4), (x, 3)]); gnd(x, 3)
    w([(x - 4, 6.5), (x - 13, 6.5)], BLU); t(x - 14, 6.5, pin + "\nprzez 220R\n+100k do GND", 8, "right")

load(40, RED, "DALI+ (16V)", "R5 1k / 1W", "Q1", "D5")
load(92, ORG, "AUX 24V", "R6 220R / 5W", "Q2", "D6")
t(125, 12, "Q1, Q2: IRLZ44N\nG - z Arduino\nD - rezystor\nS - GND", 8.5, "right")
t(3, 86, "Tester Zhaga / D4i: 16 V i 24 V, wspólny minus", 14, "left", weight="bold")
t(3, 82, "Wszystkie symbole masy to jeden wspólny minus (także GND Arduino).", 9.5, "left")
plt.savefig("schemat.png", dpi=170, bbox_inches="tight"); plt.savefig("schemat.svg", bbox_inches="tight")
