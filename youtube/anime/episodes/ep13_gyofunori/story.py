"""ep13『漁夫の利』— 取りあいの魚（仕様は spec.md）。"""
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
DURATION = 35.6

M = dl.Meadow(1500)
G = M.ground_at
CAT_S, KURO_S, KIT_S = 150, 200, 95
FISH_X = 545
SLIP = 15.6                    # 魚が つるんと ぬける

CAM = Track([
    (0.0, (545, 1440, 2.3)), (2.6, (545, 1440, 2.3)),
    (3.4, (548, 1450, 3.3)), (11.6, (548, 1450, 3.6)),
    (12.4, (450, 1460, 2.5)), (15.4, (470, 1460, 2.5)),
    (16.2, (600, 1440, 2.3)), (21.6, (760, 1440, 2.3)),
    (22.6, (550, 1460, 2.3)), (25.6, (550, 1460, 2.4)),
    (27.4, (555, 1330, 1.7)), (35.6, (555, 1330, 1.7)),
])

CAPTIONS = [
    Caption(0.5, 3.4, "川べりで、大きな魚が ぴょん！"),
    Caption(3.8, 7.4, "ことにゃんと くろ、\n同時に つかまえた。"),
    Caption(8.2, 11.6, "ひっぱって、ひっぱって…\nどっちも ゆずらない。"),
    Caption(12.2, 15.4, "そのとき、そーっと\n近づく 子ねこ。"),
    Caption(15.8, 18.6, "つるん！"),
    Caption(19.0, 22.4, "魚は、子ねこの あみに すぽっ。"),
    Caption(22.8, 25.4, "ふたりは、顔を 見あわせた。"),
] + kit.ending(25.8, "漁夫の利", "―― 『戦国策』燕策", reading="ぎょふの り",
               after=["ふたりが 争っているあいだに、", "べつの だれかが", "まるごと 持っていく。"],
               after_t=29.8, end=34.8)


# ---------------------------------------------------------------- 動き
def tug(t):
    """ひっぱりあいの ゆれ（-1〜1）。"""
    return math.sin(t * 7.5) * seg(t, 4.6, 5.2) * (1 - seg(t, SLIP - 0.1, SLIP))


def cat_state(t):
    x, g, sq, rot = 330, G(330), 1.0, 0.0
    if t < 2.4:
        expr = "normal" if t < 1.3 else "surprised"
    elif t < 4.6:
        u = seg(t, 3.2, 4.4, ease_out)
        x = lerp(330, 468, u)
        g = G(x) - 50 * math.sin(math.pi * u)
        expr = "surprised" if t < 3.2 else "strain"
    elif t < SLIP:
        x = 468 - 10 * tug(t)
        g = G(x)
        expr = "strain" if (t % 1.6) < 1.0 else "angry"
        sq = 1.0 - 0.04 * abs(tug(t))
        rot = -6 * abs(tug(t))
    elif t < 22.6:                                         # しりもち
        u = seg(t, SLIP, SLIP + 0.5, ease_out)
        x = lerp(468, 385, u)
        g = G(x)
        rot = -18 * (1 - seg(t, SLIP + 0.5, SLIP + 1.6))
        sq = 0.86 + 0.14 * seg(t, SLIP + 0.4, SLIP + 0.9)
        expr = "surprised" if t < 19.0 else "blank"
    else:
        x = 385
        g = G(x)
        expr = "thinking" if t < 23.6 else ("shy" if t < 24.6 else "happy")
    return dict(x=x, g=g, sq=sq, rot=rot, expr=expr)


def kuro_state(t):
    x, g, sq, rot = 760, G(760), 1.0, 0.0
    if t < 2.4:
        expr = "blank" if t < 1.3 else "surprised"
    elif t < 4.6:
        u = seg(t, 3.2, 4.4, ease_out)
        x = lerp(760, 628, u)
        g = G(x) - 40 * math.sin(math.pi * u)
        expr = "surprised" if t < 3.2 else "angry"
    elif t < SLIP:
        x = 628 - 10 * tug(t)
        g = G(x)
        expr = "angry" if (t % 1.8) < 1.1 else "strain"
        sq = 1.0 - 0.04 * abs(tug(t))
        rot = 6 * abs(tug(t))
    elif t < 22.6:
        u = seg(t, SLIP, SLIP + 0.5, ease_out)
        x = lerp(628, 715, u)
        g = G(x)
        rot = 18 * (1 - seg(t, SLIP + 0.5, SLIP + 1.6))
        sq = 0.86 + 0.14 * seg(t, SLIP + 0.4, SLIP + 0.9)
        expr = "surprised" if t < 19.0 else "blank"
    else:
        x = 715
        g = G(x)
        expr = "blank" if t < 23.8 else ("shy" if t < 24.8 else "happy")
    return dict(x=x, g=g, sq=sq, rot=rot, expr=expr)


def kitten_state(t):
    """そーっと近づいて（あみを持つ）、魚をとって 走っていく。"""
    if t < 12.0:
        return None
    if t < 15.4:
        x, g, sq = kit.walk(t, 12.0, 15.4, -120, FISH_X - 20, G, bounce=4, steps_per_sec=2.2)
        return dict(x=x, g=g, sq=sq, expr="wink" if t > 13.5 else "normal", net_up=0.0)
    if t < 18.4:
        return dict(x=FISH_X - 20, g=G(FISH_X - 20), sq=1.0, expr="surprised" if t < 17.2 else "happy",
                    net_up=seg(t, SLIP, SLIP + 0.4, ease_out))
    x, g, sq = kit.walk(t, 18.4, 21.8, FISH_X - 20, 1300, G, bounce=12, steps_per_sec=5)
    return dict(x=x, g=g, sq=sq, expr="happy", net_up=1.0)


def net_pos(ks):
    """あみの輪の中心（ワールド座標）。"""
    k = ks["net_up"]
    return ks["x"] + lerp(55, 40, k), ks["g"] - lerp(110, 200, k)


def fish_pos(t, cs, ks_, kit_s):
    """魚の位置・角度・ぴちぴち。"""
    if t < 1.2:
        return FISH_X, 1445, 0, 0.0, False          # 川の中（見えない）
    if t < 2.4:                                                           # ぴょん
        u = seg(t, 1.2, 2.4)
        return FISH_X, lerp(1445, G(FISH_X) - 22, u) - 300 * math.sin(math.pi * u), u * 400, 1.0, True
    if t < SLIP:
        y = G(FISH_X) - 22 - (lerp(0, 38, seg(t, 3.4, 4.4)))
        return FISH_X + 10 * tug(t) * 0, y, 0, 0.6 + 0.4 * (t < 4.6), True
    if kit_s and t < 18.4:                                                # 空へ → あみへ
        nx, ny = net_pos(kit_s)
        u = seg(t, SLIP, SLIP + 1.4, ease_in_out)
        x0, y0 = FISH_X, G(FISH_X) - 84
        return lerp(x0, nx, u), lerp(y0, ny, u) - 320 * math.sin(math.pi * u), u * 720, 1.0, True
    if kit_s:
        nx, ny = net_pos(kit_s)
        return nx, ny, 0, 1.0, True
    return 0, 0, 0, 0, False


def fish(cv, x, y, s, rot, wiggle, t):
    """ぷっくりした青い魚。"""
    w = math.sin(t * 18) * 12 * wiggle
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(lx, ly):
        return x + (lx * cr - ly * sr) * s, y + (lx * sr + ly * cr) * s
    line = (104, 82, 74)
    tail = [P(-46, 0), P(-78, -26 + w * 0.6), P(-74, 26 + w * 0.6)]
    cv.poly([P(-50, 0), P(-84, -30 + w * 0.6), P(-80, 30 + w * 0.6)], line)
    cv.poly(tail, (120, 170, 214))
    body = [P(52 * math.cos(a), 26 * math.sin(a)) for a in (i / 30 * 2 * math.pi for i in range(30))]
    cv.poly([P(56 * math.cos(a), 30 * math.sin(a)) for a in (i / 30 * 2 * math.pi for i in range(30))], line)
    cv.poly(body, (150, 196, 232))
    cv.poly([P(52 * math.cos(a), 12 + 14 * math.sin(a)) for a in (i / 20 * math.pi for i in range(21))],
            (230, 240, 250))
    ex, ey = P(28, -6)
    cv.circle(ex, ey, 7 * s, line)
    cv.circle(ex - 2 * s, ey - 2 * s, 2.5 * s, (255, 255, 255))


def net(cv, ks, has_fish):
    nx, ny = net_pos(ks)
    line = (104, 82, 74)
    cv.line([(ks["x"] + 18, ks["g"] - 40), (nx - 22, ny + 26)], line, 9)
    cv.line([(ks["x"] + 18, ks["g"] - 40), (nx - 22, ny + 26)], (214, 178, 120), 5)
    for k in range(9):
        a = k / 8 * math.pi
        cv.line([(nx + 38 * math.cos(a + math.pi), ny), (nx + 20 * math.cos(a + math.pi), ny + 44)],
                (255, 255, 255, 150), 2)
    cv.ellipse(nx, ny, 40, 14, (0, 0, 0, 0))
    pts = [(nx + 40 * math.cos(a), ny + 14 * math.sin(a)) for a in (i / 30 * 2 * math.pi for i in range(31))]
    cv.line(pts, line, 6)


def river(cv, t):
    """奥を流れる川（地面のすぐ向こう）。"""
    cv.poly([(-500, 1405), (1700, 1405), (1700, 1490), (-500, 1490)], (126, 186, 222))
    for i in range(14):
        x = (i * 160 + t * 40) % 2000 - 300
        cv.line([(x, 1418 + (i % 3) * 18), (x + 60, 1418 + (i % 3) * 18)], (214, 236, 248), 5)
    cv.poly([(-500, 1396), (1700, 1396), (1700, 1408), (-500, 1408)], (118, 168, 112))


def render(t):
    th = dl.THEMES["day"]
    cx, cy, z = CAM(t)
    fr = Frame(SIZE, Cam(cx, cy, z))
    fr.light_cap = 1.25
    fr.fade = seg(t, 34.8, 35.6)

    dl.sky(fr, th)
    dl.sun(fr, 860, 430)
    dl.clouds(fr, t, th)
    dl.trees(fr, t, th)
    bv = fr.base()
    river(bv, t)
    if 1.0 < t < 1.6:                                    # 水しぶき
        k = seg(t, 1.0, 1.6)
        for i in range(6):
            a = math.radians(200 + i * 28)
            bv.circle(FISH_X + 70 * k * math.cos(a), 1440 + 60 * k * math.sin(a), 10 * (1 - k) + 2,
                      (236, 248, 255))
    M.draw(bv, t, th)

    cs, ks, kt = cat_state(t), kuro_state(t), kitten_state(t)
    fx, fy, frot, fw, fvis = fish_pos(t, cs, ks, kt)
    if kt:
        neko.shadow(bv, kt["x"], G(kt["x"]), KIT_S, alpha=50)
        neko.draw(fr, kt["x"], kt["g"], KIT_S, kt["expr"], palette="kitten", squash=kt["sq"])
    neko.shadow(bv, ks["x"], G(ks["x"]), KURO_S, alpha=60)
    neko.draw(fr, ks["x"], ks["g"], KURO_S, ks["expr"], palette="kuro", squash=ks["sq"], rot=ks["rot"], flip=True)
    neko.shadow(bv, cs["x"], G(cs["x"]), CAT_S, alpha=60)
    neko.draw(fr, cs["x"], cs["g"], CAT_S, cs["expr"], squash=cs["sq"], rot=cs["rot"])
    if fvis:
        fish(bv, fx, fy, 0.72, frot, fw, t)
    if kt:
        net(bv, kt, fvis and t > SLIP + 1.4)
    dl.grass(fr, t, th)
    draw_captions(fr, CAPTIONS, t)
    from PIL import Image
    img = Image.fromarray(fr.compose())
    cam = (cx, cy, z)
    for t0, t1, who, text, wx, dx in ((5.0, 7.0, cs, "ぼくの！", -40, -40), (6.4, 8.2, ks, "おれのだ！", 40, 50)):
        if t0 <= t <= t1:
            a = seg(t, t0, t0 + 0.2) * (1 - seg(t, t1 - 0.2, t1))
            s = CAT_S if who is cs else KURO_S
            img = kit.speech_bubble(img, cam, SIZE, who["x"] + wx * 0.3, who["g"] - s * 0.75, text, alpha=a,
                                    fsize=40, dx=dx)
    return img
