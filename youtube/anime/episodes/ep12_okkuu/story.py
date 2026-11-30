"""ep12『億劫』— 月曜の朝が 億劫なワケ（会社員シリーズ 試作。仕様は spec.md）。

1.5〜3秒ごとに カットを切りかえる「イマドキ」構成。座標は画面そのまま（Cam(540,960,1)）。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANIME = HERE.parent.parent
sys.path[:0] = [str(HERE), str(ANIME), str(ANIME / "cast")]

import neko  # noqa: E402
import pace  # noqa: E402
import pop as P  # noqa: E402
from engine import MINCHO, Cam, Frame, clamp, ease_in_out, ease_out, lerp, seg  # noqa: E402

FPS = 30
SIZE = (1080, 1920)
DURATION = 33.0 + pace.EXTRA     # 用語の説明だけ ゆっくり（pace.py）
CAPTIONS = []          # 字幕は pop.telop で各カットの中に描く


def frame(t, zoom=1.0, cx=540, cy=960, sh=(0, 0)):
    return Frame(SIZE, Cam(cx - sh[0] / zoom, cy - sh[1] / zoom, zoom))


def blink(t, every=2.7, off=0.0):
    return ((t + off) % every) < 0.12


# ---------------------------------------------------------------- 各カット
def c_phone(t, u, loop=False):
    """月曜 7:00。アラームが鳴る。"""
    z = P.punch(u, 0.0, 1.0, 1.06)
    fr = frame(t, z)
    P.fill(fr, P.PINK, (255, 186, 206))
    P.dots(fr, (255, 255, 255, 80), t)
    cv = fr.base()
    ring = u < 1.45 or loop
    jx = 9 * math.sin(t * 70) if ring else 0
    P.phone(cv, 540 + jx, 1080, 520, "7:00", "11月30日 月曜日", ring=t if ring else 0,
            card="アラーム" if ring else "スヌーズ中…", card_sub="仕事の日" if ring else "あと5分")
    if not loop and 1.15 < u < 1.75:                                  # 肉球で ぽちっ
        k = math.sin(seg(u, 1.15, 1.75, ease_in_out) * math.pi)
        y = lerp(2000, 1180, k)
        cv.ellipse(540, y + 160, 120, 170, P.NAVY)
        cv.ellipse(540, y + 160, 108, 158, (255, 250, 242))
        for dx, dy in ((-50, -70), (0, -95), (50, -70)):
            cv.circle(540 + dx, y + dy + 60, 22, (248, 168, 160))
        cv.ellipse(540, y + 40, 52, 40, (248, 168, 160))
    if not loop:
        P.telop(fr, "月曜の朝。", t, -0.3, 2.0, y=0.13, size=150, out=0)   # 最初のコマから見える
    else:
        P.flash(fr, t, 32.5, 0.12)
        P.telop(fr, "月曜の朝。", t, 32.55, 33.0, y=0.13, size=150, out=0)
    return fr


def c_bed(t, u):
    """ふとんから 出られない。"""
    z = lerp(1.0, 1.07, seg(u, 0, 2))
    fr = frame(t, z, cy=1000)
    P.fill(fr, P.LAVENDER, (214, 200, 255))
    P.stripes(fr, (255, 255, 255, 40), t)
    cv = fr.base()
    P.rrect(cv, 170, 560, 910, 980, 90, P.WHITE, P.NAVY, 10)              # まくら
    expr = "sleepy" if u < 0.9 else "tired"
    neko.draw(fr, 540, 1420, 800, expr, blink=False, squash=1 + 0.02 * math.sin(t * 3))
    P.futon(cv, 540, 1820, 940, 900, t)
    P.voice(fr, "あと 5分だけ…", t, 2.25, 4.0, y=0.84, size=64)
    return fr


def c_snooze(t, u):
    """スヌーズ 4回。"""
    i = min(3, int(u / 0.5))
    v = u - i * 0.5
    z = P.punch(v, 0.0, 1.0, 1.05, 0.12)
    fr = frame(t, z, sh=P.shake(v, 0, 0.18, 10))
    bg = [P.MINT, P.YELLOW, P.SKY, P.CORAL][i]
    P.burst(fr, 540, 1080, bg, tuple(min(255, c + 30) for c in bg), t, speed=30)
    cv = fr.base()
    P.phone(cv, 540 + 8 * math.sin(t * 70), 1120, 520, f"7:{5 * (i + 1):02d}", "11月30日 月曜日", ring=t,
            card="スヌーズ", card_sub=f"{i + 1}回目")
    P.telop(fr, f"スヌーズ {i + 1}回目", t, 4.0 + i * 0.5, 4.0 + i * 0.5 + 0.5, y=0.13, size=120,
            style="red" if i == 3 else "white", jitter=2.5 if i == 3 else 0, out=0)
    return fr


def c_door(t, u):
    """玄関のドアが 重い。"""
    z = lerp(1.0, 1.12, seg(u, 0, 2.5, ease_out))
    sh = P.shake(t, 7.1, 0.5, 22)
    fr = frame(t, z, cy=1080, sh=sh)
    P.fill(fr, (236, 230, 244), (206, 196, 226))
    cv = fr.base()
    cv.poly([(0, 1560), (1080, 1560), (1080, 2000), (0, 2000)], (190, 176, 160))
    P.door(cv, 540, 1560, 500, 960, aura=seg(u, 0.6, 1.2), t=t)
    neko.draw(fr, 540, 1760, 440, "tired", item="tie", blink=blink(t))
    P.gloom(fr, seg(t, 6.9, 7.2), t)
    P.voice(fr, "会社… 行かなきゃ…", t, 6.15, 7.1, y=0.86, size=60)
    P.telop(fr, "億劫〜〜〜", t, 7.1, 8.5, y=0.17, size=180, style="gloom", jitter=1.5, out=0)
    return fr


def c_desk(t, u):
    """出社。メール 128件。"""
    sh = P.shake(t, 9.2, 0.4, 20)
    fr = frame(t, P.punch(t, 9.2, 1.0, 1.1, 0.12), cy=1100, sh=sh)
    P.office(fr, t, desk_y=1460, with_desk=False)
    cv = fr.base()
    expr = "gaan" if t >= 9.2 else "tired"
    neko.draw(fr, 520, 1500, 580, expr, item="tie", blink=blink(t) and expr == "tired")
    P.desk(cv, 1460)
    P.paper_stack(cv, 150, 1460, 220, 24)
    P.laptop(cv, 900, 1470, 300, back=True)
    P.mug(cv, 720, 1462, 0.9)
    P.notice(fr, "メール", "未読 128件", "おはようございます（至急）…", t, 8.65, 10.5, y=150)
    if t >= 9.2:
        P.focus_lines(fr, t, 540, 1000, inner=430, alpha=120)
    P.telop(fr, "128件…", t, 9.2, 10.5, y=0.33, size=150, style="red", out=0)
    return fr


def c_clock(t, u):
    """まだ 9時15分。"""
    fr = frame(t, lerp(1.0, 1.05, seg(u, 0, 2)))
    P.fill(fr, (186, 214, 240), (150, 176, 214))
    cv = fr.base()
    P.clock(cv, 540, 820, 300, 9, 15)
    sec = int(u * 2) * 6                                      # 秒針（ゆっくり）
    a = math.radians(sec - 90)
    cv.line([(540, 820), (540 + 270 * math.cos(a), 820 + 270 * math.sin(a))], P.CORAL, 6)
    neko.draw(fr, 540, 1900, 520, "tired", item="tie", blink=blink(t, off=1))
    P.tint(fr, (40, 60, 120), 40)
    P.telop(fr, "まだ 9時15分…", t, 10.6, 12.5, y=0.1, size=110, out=0)
    P.voice(fr, "1日が 長すぎる…", t, 11.4, 12.5, y=0.6, size=60)
    return fr


def c_question(t, u):
    """そもそも「億劫」って なに？"""
    fr = frame(t, P.punch(u, 0, 1.0, 1.06, 0.14))
    P.burst(fr, 540, 1250, P.YELLOW, (255, 238, 160), t, speed=20)
    neko.draw(fr, 540, 1800, 780, "thinking", item="tie_book", blink=blink(t))
    P.flash(fr, t, 12.5)
    P.telop(fr, "そもそも", t, 12.55, 14.0, y=0.1, size=90, style="navy", out=0)
    P.telop(fr, "「億劫」って なに？", t, 12.8, 14.0, y=0.19, size=110, out=0)
    return fr


def space_bg(fr, t):
    P.fill(fr, (26, 26, 62), (70, 56, 120))
    P.stars(fr, t, n=110)


def c_word(t, u):
    """億劫（おっこう）＝ もとは仏教のことば。"""
    fr = frame(t, 1.0, sh=P.shake(t, 14.0, 0.4, 26))
    space_bg(fr, t)
    P.galaxy(fr, t, cy=760, R=460)
    P.flash(fr, t, 14.0, 0.2)
    P.word_card(fr, "億劫", t, 14.0, 16.5, y=0.38, size=280, color=P.CREAM, edge=P.NAVY, ruby="おっこう",
                ruby_size=60)
    P.telop(fr, "もとは 仏教のことば", t, 14.8, 16.5, y=0.64, size=86, style="yellow", out=0)
    return fr


def c_kou(t, u):
    """劫 ＝ とてつもなく 長い時間。"""
    fr = frame(t, lerp(1.0, 1.08, seg(u, 0, 2.5)))
    space_bg(fr, t)
    P.galaxy(fr, t * 2, cy=780, R=520)
    P.word_card(fr, "劫", t, 16.5, 19.0, y=0.36, size=320, color=P.CREAM, edge=P.NAVY, ruby="こう", ruby_size=60)
    P.telop(fr, "＝ とてつもなく\n長い時間", t, 17.2, 19.0, y=0.66, size=96, style="yellow", out=0)
    return fr


# ---- 盤石劫（ばんじゃくこう）のたとえ
def tennyo_x(t):
    """天女ことにゃんが 右から左へ 岩の上を とんでいく位置（いないときは None）。"""
    if 19.2 <= t < 21.2:
        return lerp(1350, -300, seg(t, 19.2, 21.2, ease_in_out)), 0
    if 21.2 <= t < 22.6:
        k = (t - 21.2) / 0.28                                  # はやまわし（5往復）
        i = int(k)
        return (lerp(1350, -300, k - i) if i % 2 == 0 else lerp(-300, 1350, k - i)), i + 1
    return None, 0


YEARS = ["100年", "200年", "500年", "1000年", "5000年", "1万年"]


def c_rock(t, u):
    fr = frame(t, 1.0, cy=960)
    P.fill(fr, (255, 226, 236), (196, 224, 255))
    cv = fr.base()
    for cx, cy, s in ((200, 420, 1.0), (840, 300, 0.8), (700, 640, 0.6)):          # 雲
        x = cx + 20 * math.sin(t * 0.5 + cx)
        for dx, dy, r in ((-60, 10, 60), (0, -20, 80), (70, 10, 62)):
            cv.circle(x + dx * s, cy + dy * s, r * s, (255, 255, 255, 230))
    wear = seg(t, 21.2, 22.6)
    P.rock(cv, 540, 1940, 1000, 700, wear)
    x, n = tennyo_x(t)
    if x is not None:
        y = 1240 + 24 * math.sin(t * 4)
        left = n % 2 == 0                                         # 左へ進む
        P.hagoromo(cv, x, y - 200, t, 1.0, trail=1 if left else -1)
        neko.draw(fr, x, y, 400, "calm", flip=left)
        if abs(x - 540) < 160:                                    # なでた所が きらっ
            P._sparkle(cv.d, x * 2, 1250 * 2, 90, (255, 255, 255, 240))
    if t < 21.2:
        P.telop(fr, "100年に 1回", t, 19.05, 21.2, y=0.11, size=110, out=0)
        P.voice(fr, "天女が 羽衣で 岩を なでる", t, 19.5, 21.2, y=0.22, size=62)
    elif t < 22.6:
        _, n = tennyo_x(t)
        P.telop(fr, YEARS[min(len(YEARS) - 1, n)] + "…", t, 21.0, 22.6, y=0.11, size=120, style="yellow",
                pop=False, out=0)
        P.voice(fr, "岩が すり減って なくなっても…", t, 21.25, 22.6, y=0.22, size=62)
    else:
        P.tint(fr, P.NAVY, 60)
        P.telop(fr, "まだ 1劫は\nおわらない", t, 22.6, 23.5, y=0.3, size=130, style="pink", out=0)
    return fr


def c_oku(t, u):
    """その 1億倍が「億劫」。"""
    fr = frame(t, P.punch(u, 0, 1.0, 1.05, 0.12), sh=P.shake(t, 23.5, 0.4, 26))
    P.burst(fr, 540, 900, P.PINK, (255, 178, 206), t, speed=26)
    neko.draw(fr, 540, 1920, 620, "surprised", item="tie", blink=False)
    P.flash(fr, t, 23.5, 0.16)
    P.telop(fr, "×1億", t, 23.5, 25.5, y=0.27, size=260, style="yellow", out=0)
    P.telop(fr, "その 1億倍が「億劫」", t, 24.1, 25.5, y=0.45, size=92, out=0)
    return fr


def c_back(t, u):
    """会社にもどる。くろ先輩の コーヒー。"""
    fr = frame(t, lerp(1.0, 1.04, seg(u, 0, 3)), cy=1080)
    P.office(fr, t, desk_y=1460, with_desk=False, window=False)
    cv = fr.base()
    P.clock(cv, 540, 560, 150, 9, 16)
    kx = lerp(1350, 800, seg(t, 26.7, 27.2, ease_out))
    if t > 26.6:
        neko.draw(fr, kx, 1500, 600, "blank" if t < 27.5 else "shy", item="tie", palette="kuro", flip=True,
                  blink=blink(t, off=0.6))
    expr = "tired" if t < 27.5 else "happy"
    neko.draw(fr, 330, 1500, 540, expr, item="tie", blink=blink(t) and expr == "tired")
    P.desk(cv, 1460)
    P.laptop(cv, 60, 1470, 280, back=True)
    if t >= 27.2:
        dy = -60 * (1 - seg(t, 27.2, 27.4, ease_out))
        P.mug(cv, 575, 1462 + dy, 1.0, col=P.YELLOW, steam_t=t)
    P.voice(fr, "そりゃ 長く感じる わけだ…", t, 25.6, 26.9, y=0.12, size=62)
    P.bubble(fr, "おつかれ", t, 27.35, 28.5, x=800, y=860, size=54, tail=(1, 1))
    return fr


def c_end(t, u):
    """むすび：億劫（おっくう）"""
    fr = frame(t, 1.0)
    P.fill(fr, (255, 248, 236), (255, 232, 214))
    P.dots(fr, (126, 224, 195, 90), t, step=140, r=12)
    neko.draw(fr, 540, 1790, 600, "happy" if u < 2.5 else "calm", item="tie_book", blink=blink(t))
    P.word_card(fr, "億劫", t, 28.5, 32.5, y=0.17, size=220, color=P.NAVY, ruby="おっくう", ruby_size=54,
                slam=False)
    P.voice(fr, "もとは 仏教で「とてつもなく 長い時間」", t, 28.9, 32.5, y=0.32, size=50)
    P.telop(fr, "月曜の朝は、\nほぼ 億劫。", t, 29.4, 32.5, y=0.47, size=104, style="white", out=0)
    return fr


CUTS = [
    (0.0, 2.0, c_phone), (2.0, 4.0, c_bed), (4.0, 6.0, c_snooze), (6.0, 8.5, c_door),
    (8.5, 10.5, c_desk), (10.5, 12.5, c_clock), (12.5, 14.0, c_question), (14.0, 16.5, c_word),
    (16.5, 19.0, c_kou), (19.0, 23.5, c_rock), (23.5, 25.5, c_oku), (25.5, 28.5, c_back),
    (28.5, 32.5, c_end),
]


def render(t):
    return render_story(pace.to_story(t))


def render_story(t):
    if t >= 32.5:                                   # 最後の0.5秒：最初のアラームにもどる（ループ）
        return P.compose(c_phone(t, t - 32.5, loop=True))
    for t0, t1, fn in CUTS:
        if t0 <= t < t1:
            return P.compose(fn(t, t - t0))
    return P.compose(c_end(t, t - 28.5))
