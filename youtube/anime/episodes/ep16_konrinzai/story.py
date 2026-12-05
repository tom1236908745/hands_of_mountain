"""ep16『金輪際』— 金輪際、残業しない！（会社員シリーズ・25秒版。仕様は spec.md）。"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANIME = HERE.parent.parent
sys.path[:0] = [str(ANIME), str(ANIME / "cast")]

import neko  # noqa: E402
import pop as P  # noqa: E402
from engine import Cam, Frame, ease_in_out, ease_out, lerp, seg  # noqa: E402

FPS = 30
SIZE = (1080, 1920)
DURATION = 26.0
CAPTIONS = []
NIGHT_WALL = (78, 84, 128)


def frame(zoom=1.0, cx=540, cy=960, sh=(0, 0)):
    return Frame(SIZE, Cam(cx - sh[0] / zoom, cy - sh[1] / zoom, zoom))


def blink(t, every=2.7, off=0.0):
    return ((t + off) % every) < 0.12


def night_office(fr, t, desk_y=1460, clock_hm=(22, 0)):
    cv = fr.base()
    P.fill(fr, (150, 160, 200), (118, 126, 172))
    P.rrect(cv, 100, 330, 760, 1000, 20, (36, 42, 84), P.NAVY, 10)                 # 夜の窓
    for i, (bx, bw, bh) in enumerate(((140, 150, 420), (300, 110, 560), (420, 170, 360), (600, 140, 500))):
        cv.poly([(bx, 1000), (bx, 1000 - bh), (bx + bw, 1000 - bh), (bx + bw, 1000)], (56, 64, 110))
        for wy in range(int(1000 - bh + 30), 980, 60):
            for k, wx in enumerate(range(int(bx + 20), int(bx + bw - 20), 44)):
                if (wx * 7 + wy * 3 + k) % 5 < 2:
                    cv.poly([(wx, wy), (wx + 22, wy), (wx + 22, wy + 28), (wx, wy + 28)], (255, 226, 140))
    cv.circle(660, 430, 46, (255, 246, 210))
    cv.line([(430, 330), (430, 1000)], P.NAVY, 10)
    P.clock(cv, 920, 640, 100, *clock_hm)
    cv.poly([(0, desk_y + 40), (1080, desk_y + 40), (1080, 1920), (0, 1920)], (110, 112, 150))
    return cv


# ---------------------------------------------------------------- カット
def c_night(t, u, loop=False):
    fr = frame(lerp(1.0, 1.05, seg(u, 0, 2)), cy=1060)
    cv = night_office(fr, t)
    neko.draw(fr, 540, 1500, 580, "tired", item="tie", blink=blink(t))
    P.desk(cv, 1460)
    P.paper_stack(cv, 160, 1460, 220, 26)
    P.laptop(cv, 880, 1470, 300, back=True)
    P.mug(cv, 720, 1462, 0.9)
    P.tint(fr, (20, 20, 60), 50)
    if loop:
        P.flash(fr, t, 25.5, 0.12)
        P.telop(fr, "残業 3日目。", t, 25.2, 26.0, y=0.12, size=140, out=0)
    else:
        P.telop(fr, "残業 3日目。", t, -0.3, 2.0, y=0.12, size=140, out=0)
    return fr


def c_vow(t, u):
    fr = frame(P.punch(u, 0, 1.0, 1.08, 0.14), sh=P.shake(t, 2.5, 0.45, 26))
    P.burst(fr, 540, 1250, P.CORAL, (255, 160, 140), t, speed=30)
    neko.draw(fr, 540, 1880, 760, "angry", item="tie")
    P.flash(fr, t, 2.0, 0.12)
    P.focus_lines(fr, t, 540, 1300, inner=520, alpha=110, color=P.WHITE)
    P.telop(fr, "金輪際、", t, 2.05, 4.5, y=0.12, size=130, out=0)
    P.telop(fr, "残業しない！！", t, 2.5, 4.5, y=0.23, size=140, style="yellow", jitter=1.5, out=0)
    return fr


def c_question(t, u):
    fr = frame(P.punch(u, 0, 1.0, 1.05, 0.14))
    P.burst(fr, 540, 1250, P.YELLOW, (255, 238, 160), t, speed=20)
    neko.draw(fr, 540, 1800, 760, "thinking", item="tie")
    P.telop(fr, "…そもそも", t, 4.55, 6.0, y=0.1, size=90, style="navy", out=0)
    P.telop(fr, "「金輪際」って？", t, 4.75, 6.0, y=0.19, size=120, out=0)
    return fr


# 断面図（ワールド座標の y：地面 0 → 金輪 900 → 水輪 1900 → 風輪 2700）
LAYERS = [(0, 900, (176, 132, 96), "大地"), (900, 1900, (236, 196, 92), "金輪（こんりん）"),
          (1900, 2700, (120, 176, 224), "水輪（すいりん）"), (2700, 3600, (210, 222, 240), "風輪（ふうりん）")]
EDGE = 1900          # 金輪の いちばん底 ＝ 金輪際


def c_dive(t, u):
    cy = lerp(500, EDGE - 250, seg(u, 0.3, 4.4, ease_in_out))
    fr = Frame(SIZE, Cam(540, cy, 1.0))
    cv = fr.base()
    P.fill(fr, (26, 26, 62), (60, 50, 110))
    for y0, y1, col, name in LAYERS:
        cv.poly([(-100, y0), (1180, y0), (1180, y1), (-100, y1)], col)
        cv.line([(-100, y0), (1180, y0)], P.NAVY, 8)
        for i in range(10):                                      # もよう
            x = (i * 131) % 1080
            y = y0 + 80 + (i * 97) % max(1, (y1 - y0 - 160))
            cv.circle(x, y, 14, tuple(max(0, c - 26) for c in col))
        P.rrect(cv, 330, y0 + 60, 750, y0 + 150, 40, (255, 255, 255, 230), P.NAVY, 5)
        P.text_at(cv, 540, y0 + 105, name, 48, P.NAVY)
    # 地面の上：小さな会社のビル
    cv.poly([(380, 0), (380, -300), (700, -300), (700, 0)], (200, 208, 232))
    for wy in range(-270, -20, 60):
        for wx in range(410, 680, 60):
            cv.poly([(wx, wy), (wx + 30, wy), (wx + 30, wy + 34), (wx, wy + 34)], (255, 226, 140))
    cv.poly([(-100, -400), (1180, -400), (1180, 0), (-100, 0)], (40, 44, 96, 0))
    # 金輪際（光る線）
    k = 0.6 + 0.4 * math.sin(t * 8)
    if u > 3.8:
        cv.line([(-100, EDGE), (1180, EDGE)], (255, 250, 200), 18 + 8 * k)
        cv.line([(-100, EDGE), (1180, EDGE)], (255, 120, 90), 8)
    P.voice(fr, "仏教の世界では、大地の下に\n金輪・水輪・風輪が ある", t, 6.2, 9.6, y=0.93, size=50)
    P.telop(fr, "金輪の いちばん底が…", t, 9.8, 11.4, y=0.3, size=96, out=0)
    P.word_card(fr, "金輪際", t, 11.4, 14.5, y=0.42, size=200, color=P.CREAM, edge=P.NAVY, ruby="こんりんざい",
                ruby_size=50, )
    P.telop(fr, "ここ！", t, 11.8, 14.5, x=0.84, y=0.585, size=70, style="red", out=0)
    P.voice(fr, "底の底まで → 「とことん・絶対に」", t, 12.4, 14.5, y=0.93, size=52)
    return fr


def c_kuro(t, u):
    fr = frame(lerp(1.0, 1.04, seg(u, 0, 4)), cy=1060)
    cv = night_office(fr, t, clock_hm=(22, 30))
    kx = lerp(1350, 800, seg(t, 15.0, 15.5, ease_out))
    neko.draw(fr, kx, 1500, 600, "blank" if t < 16.6 else "shy", item="tie", palette="kuro", flip=True,
              blink=blink(t, off=0.6))
    e = "tired" if t < 16.0 else ("pien" if t < 17.2 else "happy")
    neko.draw(fr, 330, 1500, 540, e, item="tie", blink=blink(t) and e == "tired")
    P.desk(cv, 1460)
    P.laptop(cv, 60, 1470, 280, back=True)
    P.voice(fr, "金輪際…とは いかないけど", t, 14.6, 15.9, y=0.4, size=56)
    P.bubble(fr, "きょうは もう 帰ろう", t, 16.0, 18.4, x=720, y=1060, size=50, tail=(1, 1))
    return fr


def c_walk(t, u):
    fr = frame(1.0)
    cv = fr.base()
    P.fill(fr, (30, 34, 82), (98, 84, 150))
    P.stars(fr, t, n=60)
    cv.circle(820, 380, 80, (255, 246, 210))
    for i, (bx, bw, bh) in enumerate(((-40, 220, 600), (190, 160, 760), (360, 240, 520), (610, 180, 680),
                                      (800, 300, 560))):
        cv.poly([(bx, 1560), (bx, 1560 - bh), (bx + bw, 1560 - bh), (bx + bw, 1560)], (54, 58, 112))
        for wy in range(int(1560 - bh + 40), 1520, 70):
            for k, wx in enumerate(range(int(bx + 24), int(bx + bw - 24), 50)):
                if (wx * 5 + wy + k) % 4 == 0:
                    cv.poly([(wx, wy), (wx + 24, wy), (wx + 24, wy + 30), (wx, wy + 30)], (255, 226, 140))
    cv.poly([(0, 1560), (1080, 1560), (1080, 1920), (0, 1920)], (88, 92, 130))
    x = lerp(260, 560, seg(u, 0, 2.0))
    step = abs(math.sin(u * 9)) * 12
    neko.draw(fr, x + 260, 1760 - step, 420, "calm", item="tie", palette="kuro")
    neko.draw(fr, x, 1760 - abs(math.sin(u * 9 + 1)) * 12, 340, "happy", item="tie")
    P.voice(fr, "ふたりで、帰り道。", t, 18.6, 20.5, y=0.3, size=60)
    return fr


def c_end(t, u):
    fr = frame(1.0)
    P.fill(fr, (255, 248, 236), (255, 232, 214))
    P.dots(fr, (126, 224, 195, 90), t, step=140, r=12)
    neko.draw(fr, 540, 1790, 600, "happy" if u < 2.5 else "calm", item="tie_book", blink=blink(t))
    P.word_card(fr, "金輪際", t, 20.5, 25.5, y=0.16, size=190, color=P.NAVY, ruby="こんりんざい", ruby_size=50,
                slam=False)
    P.voice(fr, "もとは 仏教で「大地の いちばん底」", t, 20.8, 25.5, y=0.3, size=50)
    P.telop(fr, "残業が、金輪際\nなくなりますように。", t, 21.6, 25.5, y=0.45, size=92, out=0)
    return fr


CUTS = [(0.0, 2.0, c_night), (2.0, 4.5, c_vow), (4.5, 6.0, c_question), (6.0, 14.5, c_dive),
        (14.5, 18.5, c_kuro), (18.5, 20.5, c_walk), (20.5, 25.5, c_end)]


def render(t):
    if t >= 25.5:
        return P.compose(c_night(t, t - 25.5, loop=True))
    for t0, t1, fn in CUTS:
        if t0 <= t < t1:
            return P.compose(fn(t, t - t0))
    return P.compose(c_end(t, t - 20.5))
