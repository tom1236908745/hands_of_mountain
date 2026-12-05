"""ep15『以心伝心』— くろの背中（仕様は spec.md）。"""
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
from engine import Cam, Caption, Frame, Track, draw_captions, ease_in_out, ease_out, lerp, seg  # noqa: E402

FPS = 30
SIZE = (1080, 1920)
DURATION = 37.2

M = dl.Meadow(1500)
G = M.ground_at
CAT_S, KURO_S = 150, 200
TREE_X = 660
APPLE = (560, 1185)
KURO_X0, KURO_X1 = 820, 585
LINE = (104, 82, 74)

CAM = Track([
    (0.0, (800, 1430, 3.4)), (3.2, (800, 1430, 3.5)),
    (3.8, (650, 1400, 2.2)), (6.8, (650, 1400, 2.2)),
    (7.4, (560, 1380, 2.4)), (13.2, (560, 1380, 2.4)),
    (13.8, (500, 1430, 3.1)), (16.2, (500, 1430, 3.2)),
    (16.8, (600, 1370, 2.25)), (23.4, (600, 1370, 2.25)),
    (24.0, (540, 1430, 2.8)), (27.2, (540, 1430, 2.9)),
    (28.8, (580, 1330, 1.7)), (37.2, (580, 1330, 1.7)),
])

CAPTIONS = [
    Caption(0.3, 3.2, "この黒ねこ、こわい？"),
    Caption(3.8, 6.8, "いつも むすっとして、\nなにも しゃべらない。"),
    Caption(7.4, 10.4, "ことにゃんは、\n木の上の りんごが ほしい。"),
    Caption(10.6, 13.2, "ぴょん！ …とどかない。"),
    Caption(13.8, 16.4, "でも、だれにも 言えなかった。"),
    Caption(16.8, 19.8, "なにも 言ってないのに…", y=0.2),
    Caption(20.0, 23.4, "くろが すっと 背中を かした。", y=0.2),
    Caption(24.0, 27.4, "ことばに しなくても、\nつたわった。"),
] + kit.ending(27.8, "以心伝心", "―― 禅のことば", reading="いしん でんしん",
               after=["ほんとうに だいじなことは、", "ことばに しなくても", "心から 心へ つたわる。"],
               after_t=31.6, end=36.4)

# ことにゃんの とび方（足の位置）
KURO_TOP = 1500 - KURO_S * 0.74


def cat_state(t):
    x0, g0 = 470, G(470)
    hops = [(9.6, (505, G(505))), (10.8, (470, G(470))),            # とどかない×2
            (20.2, (KURO_X1, KURO_TOP)),                             # くろの頭へ
            (21.3, (KURO_X1 - 15, KURO_TOP)),                        # ぴょん（りんごを取る）
            (22.6, (455, G(455)))]                                   # おりる
    x, g, sq = kit.hop_path(t, (x0, g0), hops, dur=0.55, height=60)
    if 21.3 <= t < 21.85:                                            # りんごに とどく高さ
        u = (t - 21.3) / 0.55
        g = KURO_TOP - 95 * math.sin(math.pi * u)
    if 9.6 <= t < 10.15 or 10.8 <= t < 11.35:
        u = ((t - 9.6) if t < 10.2 else (t - 10.8)) / 0.55
        g = G(x) - 110 * math.sin(math.pi * u)
    if t < 7.4:
        e = "normal"
    elif t < 9.6:
        e = "happy" if t < 8.6 else "strain"
    elif t < 13.6:
        e = "strain" if t < 11.4 else "sad"
    elif t < 16.8:
        e = "sad" if t < 15.2 else "thinking"
    elif t < 20.2:
        e = "surprised" if t < 19.0 else "happy"
    elif t < 24.0:
        e = "happy" if t < 21.3 else ("surprised" if t < 22.0 else "happy")
    else:
        e = "happy" if t < 30 else "calm"
    return dict(x=x, g=g, sq=sq, expr=e)


def kuro_state(t):
    if t < 16.8:
        x, g, sq = KURO_X0, G(KURO_X0), 1.0
        e = "blank"
        if 13.8 < t < 16.8:
            e = "thinking" if t > 15.0 else "blank"
    elif t < 18.6:
        x, g, sq = kit.walk(t, 16.8, 18.6, KURO_X0, KURO_X1, G, bounce=5, steps_per_sec=3)
        e = "blank"
    else:
        x, g = KURO_X1, G(KURO_X1)
        # しゃがむ（ことにゃんが乗っているあいだ）
        sq = 1.0 - 0.1 * seg(t, 18.8, 19.4) * (1 - seg(t, 22.6, 23.2))
        if t < 24.0:
            e = "blank" if t < 20.2 else ("strain" if t < 22.6 else "blank")
        elif t < 26.4:
            e = "shy"
        else:
            e = "happy" if t < 30 else "calm"
    return dict(x=x, g=g, sq=sq, expr=e)


def apple(cv, x, y, s=1.0, half=0):
    """りんご。half=1/-1 で 半分（切り口が見える）。"""
    if half:
        cv.ellipse(x, y, 26 * s, 28 * s, LINE)
        cv.ellipse(x, y, 22 * s, 24 * s, (255, 246, 220))
        cv.ellipse(x - half * 18 * s, y, 8 * s, 24 * s, (226, 80, 80))
        cv.circle(x + half * 2 * s, y + 2 * s, 3 * s, LINE)
        return
    cv.circle(x, y, 30 * s, LINE)
    cv.circle(x, y, 26 * s, (232, 86, 84))
    cv.circle(x - 9 * s, y - 9 * s, 7 * s, (255, 160, 150))
    cv.line([(x, y - 26 * s), (x + 4 * s, y - 42 * s)], LINE, 5 * s)
    cv.ellipse(x + 16 * s, y - 38 * s, 13 * s, 6 * s, (120, 180, 110), rot=-25)


def tree(cv, t):
    cv.poly([(TREE_X - 34, 1505), (TREE_X + 34, 1505), (TREE_X + 22, 1120), (TREE_X - 22, 1120)], (140, 100, 72))
    cv.line([(TREE_X - 10, 1180), (APPLE[0] + 10, APPLE[1] - 40)], (140, 100, 72), 18)   # 枝
    for dx, dy, r, col in ((-120, -40, 150, (96, 158, 104)), (90, -70, 170, (104, 168, 110)),
                           (0, -160, 180, (112, 178, 116)), (-40, -60, 120, (126, 188, 124))):
        cv.circle(TREE_X + dx, 1080 + dy, r, col)
    for x, y in ((TREE_X + 70, 970), (TREE_X - 80, 900), (TREE_X + 140, 1060)):
        apple(cv, x, y, 0.8)


def apple_pos(t, cs, ks):
    """りんごの位置と形（None は描かない）。"""
    if t < 21.55:
        return [(APPLE[0], APPLE[1] + 3 * math.sin(t * 2), 0)]
    if t < 23.2:                                                       # ことにゃんが かかえて おりる
        return [(cs["x"] + 30, cs["g"] - CAT_S * 0.45, 0)]
    if t < 24.6:
        return [(cs["x"] + 62, G(cs["x"] + 62) - 30, 0)]
    # はんぶんこ
    u = seg(t, 24.8, 25.6, ease_in_out)
    a = (cs["x"] + 62, G(cs["x"] + 62) - 30)
    b = (ks["x"] - 110, G(ks["x"] - 110) - 30)
    return [(a[0] - 8, a[1], -1), (lerp(a[0] + 8, b[0], u), lerp(a[1], b[1], u) - 70 * math.sin(math.pi * u), 1)]


def render(t):
    th = dl.THEMES["day"]
    cx, cy, z = CAM(t)
    fr = Frame(SIZE, Cam(cx, cy, z))
    fr.light_cap = 1.25
    fr.fade = seg(t, 36.4, 37.2)
    dl.sky(fr, th)
    dl.sun(fr, 300, 420)
    dl.clouds(fr, t, th)
    dl.trees(fr, t, th)
    bv = fr.base()
    M.draw(bv, t, th)
    tree(bv, t)
    cs, ks = cat_state(t), kuro_state(t)
    neko.shadow(bv, ks["x"], G(ks["x"]), KURO_S, alpha=60)
    neko.draw(fr, ks["x"], ks["g"], KURO_S, ks["expr"], palette="kuro", flip=True, squash=ks["sq"])
    neko.shadow(bv, cs["x"], G(cs["x"]), CAT_S, alpha=50 if cs["g"] > 1450 else 25)
    neko.draw(fr, cs["x"], cs["g"], CAT_S, cs["expr"], squash=cs["sq"])
    for x, y, half in apple_pos(t, cs, ks):
        apple(bv, x, y, 0.85, half)
    dl.grass(fr, t, th)
    draw_captions(fr, CAPTIONS, t)
    from PIL import Image
    return Image.fromarray(fr.compose())
