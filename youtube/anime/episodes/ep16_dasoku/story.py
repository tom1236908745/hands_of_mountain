"""ep16『蛇足』— ヘビの絵きょうそう（仕様は spec.md）。"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANIME = HERE.parent.parent
sys.path[:0] = [str(ANIME), str(ANIME / "cast")]

import daylight as dl  # noqa: E402
import kit  # noqa: E402
import neko  # noqa: E402
import pop as P  # noqa: E402
from engine import (Cam, Caption, Frame, Track, bezier, draw_captions, ease_in_out, ease_out, lerp,  # noqa: E402
                    seg)

FPS = 30
SIZE = (1080, 1920)
DURATION = 37.0

M = dl.Meadow(1500)
G = M.ground_at
CAT_S, KURO_S = 150, 200
CAT_X, KURO_X, STUMP_X = 405, 695, 550
LINE = (104, 82, 74)
INK = (60, 52, 56)

# 寄りの絵（紙のアップ）を出す区間
INSERTS = [(6.8, 9.8, "cat"), (15.0, 18.0, "cat"), (18.0, 20.4, "kuro")]
CAT_DONE, KURO_DONE = (6.9, 9.2), (18.0, 19.4)
LEGS = [15.3, 15.9, 16.5, 17.1]
TAKE, SHARE = (22.4, 23.0), (25.4, 26.1)

CAM = Track([
    (0.0, (545, 1440, 2.3)), (3.4, (545, 1440, 2.3)),
    (4.0, (545, 1450, 2.5)), (9.8, (545, 1450, 2.5)),
    (10.0, (545, 1440, 2.3)), (11.6, (545, 1440, 2.3)),
    (12.2, (380, 1450, 3.2)), (15.0, (380, 1450, 3.3)),
    (20.4, (545, 1450, 2.4)), (24.4, (545, 1450, 2.5)),
    (25.0, (545, 1440, 2.3)), (27.0, (545, 1440, 2.3)),
    (28.6, (555, 1330, 1.7)), (37.0, (555, 1330, 1.7)),
])

CAPTIONS = [
    Caption(0.4, 3.4, "おだんごを かけて、\nヘビの絵 きょうそう！"),
    Caption(3.6, 6.6, "先に かけたほうが 食べられる。"),
    Caption(7.0, 9.8, "ことにゃん、あっというまに 完成！"),
    Caption(12.0, 15.0, "まだ 時間が ある。\n足も かいちゃおう。"),
    Caption(15.2, 18.0, "ちょこ、ちょこ、ちょこ…"),
    Caption(18.2, 20.4, "そのあいだに、くろも 完成。"),
    Caption(22.8, 24.6, "おだんごは、くろのもの。"),
    Caption(24.8, 27.2, "…いっしょに 食べよ。"),
] + kit.ending(27.4, "蛇足", "―― 『戦国策』斉策", reading="だそく",
               after=["よけいな ひと手間で、", "せっかくの 勝ちを", "のがしてしまう。"],
               after_t=31.2, end=36.2)


def insert_at(t):
    for a, b, who in INSERTS:
        if a <= t < b:
            return who
    return None


# ---------------------------------------------------------------- 絵
SNAKE = bezier((230, 1290), (120, 900), (900, 1150), (820, 760), n=60)
SNAKE_K = bezier((250, 1270), (500, 1000), (560, 1200), (820, 800), n=60)


def snake(cv, pts, u, legs=0, wob=0.0, sx=1.0, ox=0.0, oy=0.0, w=34):
    """紙にかいたヘビ。u = かけた割合、legs = 足の本数。"""
    if u <= 0:
        return
    n = max(2, int(len(pts) * min(1, u)))
    P2 = [(ox + x * sx + math.sin(i * 0.9) * wob, oy + y * sx) for i, (x, y) in enumerate(pts[:n])]
    cv.line(P2, INK, w * sx)
    cv.line(P2, (150, 190, 120), (w - 14) * sx)
    for i in range(3, n - 4, 6):                                       # しま模様
        x, y = P2[i]
        cv.circle(x, y, 5 * sx, (110, 150, 90))
    if u >= 1:
        hx, hy = P2[-1]
        cv.ellipse(hx + 14 * sx, hy - 10 * sx, 40 * sx, 30 * sx, INK, rot=-30)
        cv.ellipse(hx + 14 * sx, hy - 10 * sx, 32 * sx, 23 * sx, (150, 190, 120), rot=-30)
        cv.circle(hx + 24 * sx, hy - 22 * sx, 7 * sx, INK)
        cv.line([(hx + 46 * sx, hy - 26 * sx), (hx + 74 * sx, hy - 40 * sx), (hx + 84 * sx, hy - 32 * sx)],
                (220, 90, 90), 5 * sx)
    for k in range(legs):                                              # 足（ちょこん）
        i = [14, 24, 36, 46][k]
        x, y = P2[min(i, n - 1)]
        side = 1 if k % 2 == 0 else -1
        fx, fy = x + 18 * sx * side, y + 56 * sx
        cv.line([(x, y), (fx, fy)], INK, 9 * sx)
        cv.ellipse(fx + 8 * sx * side, fy + 4 * sx, 14 * sx, 8 * sx, INK)


def cat_snake_u(t):
    return seg(t, *CAT_DONE, ease_in_out)


def kuro_snake_u(t):
    return seg(t, *KURO_DONE, ease_in_out) if t >= KURO_DONE[0] else 0.25 * seg(t, 3.6, 18.0)


def cat_legs(t):
    return sum(1 for a in LEGS if t >= a)


def render_insert(t, who):
    fr = Frame(SIZE, Cam(540, 960, 1.0 + 0.03 * seg(t, 6.8, 20.4)))
    fr.light_cap = 1.25
    cv = fr.base()
    P.fill(fr, (132, 184, 116), (112, 166, 100))
    rnd = [(i * 137 % 1080, i * 211 % 1920) for i in range(60)]
    for x, y in rnd:
        cv.poly([(x - 6, y), (x + 6, y), (x + 2, y - 30)], (160, 206, 132))
    cv.poly([(140 + 10, 470), (960, 440), (980, 1500), (120, 1520)], (0, 0, 0, 40))  # 影
    cv.poly([(130, 450), (950, 420), (960, 1480), (110, 1500)], (252, 248, 238))
    tag = "ことにゃんの 絵" if who == "cat" else "くろの 絵"
    P.rrect(cv, 380, 480, 700, 560, 30, (255, 255, 255), LINE, 5)
    P.text_at(cv, 540, 520, tag, 40, LINE)
    if who == "cat":
        u, legs, pts = cat_snake_u(t), cat_legs(t), SNAKE
        busy = t < CAT_DONE[1] or any(a - 0.3 < t < a + 0.2 for a in LEGS)
    else:
        u, legs, pts = kuro_snake_u(t), 0, SNAKE_K
        busy = t < KURO_DONE[1]
    snake(cv, pts, u, legs)
    if busy:                                                           # 筆
        n = max(2, int(len(pts) * min(1, u)))
        bx, by = pts[n - 1]
        if who == "cat" and t >= LEGS[0] - 0.3:
            k = min(3, cat_legs(t + 0.3) - 1)
            i = [14, 24, 36, 46][max(0, k)]
            bx, by = pts[i][0] + 18, pts[i][1] + 56
        bx += 6 * math.sin(t * 30)
        cv.line([(bx, by), (bx + 120, by - 260)], LINE, 22)
        cv.line([(bx, by), (bx + 120, by - 260)], (214, 178, 120), 14)
        cv.ellipse(bx + 6, by - 14, 16, 30, INK, rot=25)
    if who == "cat" and t >= 9.2 and t < 9.8:
        P._sparkle(cv.d, 900 * 2, 640 * 2, 70, (255, 230, 120, 255))
    draw_captions(fr, CAPTIONS, t)
    from PIL import Image
    return Image.fromarray(fr.compose())


def dango(cv, x, y, s=1.0, rot=0.0):
    """三色だんご（串）。x, y = 串の下はし。"""
    a = math.radians(rot - 90)
    dx, dy = math.cos(a), math.sin(a)
    cv.line([(x, y), (x + dx * 120 * s, y + dy * 120 * s)], (214, 178, 120), 6 * s)
    for k, col in enumerate(((150, 200, 130), (255, 250, 240), (250, 170, 190))):
        cx, cy = x + dx * (32 + k * 30) * s, y + dy * (32 + k * 30) * s
        cv.circle(cx, cy, 18 * s, LINE)
        cv.circle(cx, cy, 15 * s, col)


def paper_small(cv, x, g, who, t):
    """座っている前に置いた紙（遠目）。"""
    y = g + 34
    cv.poly([(x - 70, y - 14), (x + 70, y - 14), (x + 84, y + 26), (x - 84, y + 26)], LINE)
    cv.poly([(x - 66, y - 11), (x + 66, y - 11), (x + 79, y + 23), (x - 79, y + 23)], (252, 248, 238))
    pts = SNAKE if who == "cat" else SNAKE_K
    u = cat_snake_u(t) if who == "cat" else kuro_snake_u(t)
    legs = cat_legs(t) if who == "cat" else 0
    if u > 0:                                                          # 遠目は くねっと線だけ
        n = max(2, int(14 * min(1, u)))
        pts2 = [(x - 50 + i * 7.5, y + 4 + 7 * math.sin(i * 0.9)) for i in range(n)]
        cv.line(pts2, (110, 150, 90), 5)
        for k in range(legs):
            px, py = pts2[min(len(pts2) - 1, 3 + k * 3)]
            cv.line([(px, py), (px + 2, py + 8)], INK, 3)


def cat_state(t):
    if t < 3.6:
        e = "happy"
    elif t < 9.4:
        e = "strain"
    elif t < 12.0:
        e = "wink" if (t % 1.2) < 0.8 else "happy"
    elif t < 15.0:
        e = "thinking"
    elif t < 20.4:
        e = "happy"
    elif t < 22.4:
        e = "surprised"
    elif t < 25.4:
        e = "gaan" if t < 23.6 else "pien"
    else:
        e = "happy" if t < 30 else "calm"
    bob = 4 * math.sin(t * 9) if 3.6 < t < 9.2 else 0
    return dict(x=CAT_X, g=G(CAT_X) - abs(bob), expr=e)


def kuro_state(t):
    if t < 3.6:
        e = "blank"
    elif t < 19.4:
        e = "strain"
    elif t < 22.4:
        e = "blank"
    elif t < 24.6:
        e = "happy" if t < 23.4 else "thinking"
    elif t < 26.2:
        e = "shy"
    else:
        e = "happy" if t < 30 else "calm"
    bob = 4 * math.sin(t * 7) if 3.6 < t < 19.4 else 0
    return dict(x=KURO_X, g=G(KURO_X) - abs(bob), expr=e)


def dango_state(t, cs, ks):
    """だんごの位置。切り株の上 → くろ → 半分ずつ。"""
    base = (STUMP_X - 10, G(STUMP_X) - 70)
    if t < TAKE[0]:
        return [(base, 0.0, 1.0)]
    kh = (ks["x"] - 95, ks["g"] - 20)
    if t < TAKE[1]:
        u = seg(t, *TAKE, ease_in_out)
        return [((lerp(base[0], kh[0], u), lerp(base[1], kh[1], u) - 80 * math.sin(math.pi * u)), -30 * u, 1.0)]
    if t < SHARE[0]:
        return [(kh, -30, 1.0)]
    u = seg(t, *SHARE, ease_in_out)                                    # 切り株に もどして ふたりで
    return [((lerp(kh[0], base[0], u), lerp(kh[1], base[1], u) - 80 * math.sin(math.pi * u)), -30 * (1 - u), 1.0)]


def render(t):
    who = insert_at(t)
    if who:
        return render_insert(t, who)
    th = dl.THEMES["day"]
    cx, cy, z = CAM(t)
    fr = Frame(SIZE, Cam(cx, cy, z))
    fr.light_cap = 1.25
    fr.fade = seg(t, 36.2, 37.0)
    dl.sky(fr, th)
    dl.sun(fr, 860, 430)
    dl.clouds(fr, t, th)
    dl.trees(fr, t, th)
    bv = fr.base()
    M.draw(bv, t, th)
    cs, ks = cat_state(t), kuro_state(t)
    dl.stump(bv, STUMP_X, G(STUMP_X), 110, 60, th)
    bv.ellipse(STUMP_X, G(STUMP_X) - 62, 50, 12, (255, 255, 255))
    neko.shadow(bv, ks["x"], G(ks["x"]), KURO_S, alpha=60)
    neko.draw(fr, ks["x"], ks["g"], KURO_S, ks["expr"], palette="kuro", flip=True)
    neko.shadow(bv, cs["x"], G(cs["x"]), CAT_S, alpha=60)
    neko.draw(fr, cs["x"], cs["g"], CAT_S, cs["expr"])
    for (x, y), rot, s in dango_state(t, cs, ks):
        dango(bv, x, y, 0.8 * s, rot)
    paper_small(bv, CAT_X, G(CAT_X), "cat", t)
    paper_small(bv, KURO_X, G(KURO_X), "kuro", t)
    dl.grass(fr, t, th)
    draw_captions(fr, CAPTIONS, t)
    from PIL import Image
    img = Image.fromarray(fr.compose())
    for t0, t1, text, wx, wy, dx in ((0.5, 3.0, "よーい…", CAT_X, CAT_S, -30),
                                     (20.7, 22.6, "ヘビに 足は ないよ", KURO_X, KURO_S, -60)):
        if t0 <= t <= t1:
            a = seg(t, t0, t0 + 0.2) * (1 - seg(t, t1 - 0.2, t1))
            img = kit.speech_bubble(img, (cx, cy, z), SIZE, wx, G(wx) - wy * 0.75, text, alpha=a, fsize=40, dx=dx)
    return img
