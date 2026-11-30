"""イマドキ演出キット（会社員シリーズ用）。

ゆるい絵柄はそのまま、見せ方だけ テンポよく・はっきり にする部品集。
  ・カット割り（1.5〜3秒ごと）は story 側で cut 表を作り、ここの部品で各カットを描く
  ・座標は画面そのまま（Cam(540, 960, 1) のとき ワールド座標 ＝ 画面ピクセル）
  ・ズームのパンチ・手ぶれ は punch() / shake() でカメラを動かす

テロップ（telop）：太い角丸ゴシック＋濃い紺のふちどり＋ずらした影。ぽんっと はねて出る。
"""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

from engine import MINCHO, SS, clamp, ease_out, fit_caption, font, lerp, seg

W, H = 1080, 1920
BOLD = "MPLUSRounded1c-ExtraBold.ttf"

# ---- 色（パステル＋はっきりした紺） -----------------------------------------
NAVY = (43, 45, 74)
WHITE = (255, 255, 255)
YELLOW = (255, 224, 102)
PINK = (255, 143, 177)
MINT = (126, 224, 195)
SKY = (143, 211, 255)
LAVENDER = (185, 166, 255)
CORAL = (255, 128, 112)
CREAM = (255, 248, 236)
GLOOM = (92, 74, 140)


# ============================================================================
# 動き
# ============================================================================
def pop_scale(u, dur=0.28):
    """0→1.15→1.0 と はねて出る大きさ。u は出はじめからの秒。"""
    if u <= 0:
        return 0.0
    if u >= dur:
        return 1.0
    k = u / dur
    if k < 0.6:
        return 1.18 * math.sin(k / 0.6 * math.pi / 2)
    return 1.18 - 0.18 * ease_out((k - 0.6) / 0.4)


def shake(t, t0, dur=0.35, amp=18, freq=38):
    """ドンッ の手ぶれ（画面ピクセル）。"""
    u = t - t0
    if u < 0 or u > dur:
        return 0.0, 0.0
    k = (1 - u / dur) ** 2 * amp
    return k * math.sin(u * freq), k * math.cos(u * freq * 1.3)


def punch(t, t0, z0=1.0, z1=1.12, dur=0.18):
    """パンチズーム：一瞬でよって、その位置で止まる。"""
    return lerp(z0, z1, seg(t, t0, t0 + dur, ease_out))


def wobble(t, amp=3.0, speed=9.0):
    """ぷるぷる（角度）。"""
    return amp * math.sin(t * speed)


# ============================================================================
# 背景
# ============================================================================
def fill(fr, top, bottom=None):
    """画面いっぱいの単色／たてグラデーション（base 層・カメラに関係なく全面）。"""
    img = fr.base_img
    if bottom is None:
        img.paste(tuple(top), (0, 0, img.width, img.height))
        return
    g = _grad(tuple(top), tuple(bottom), img.width, img.height)
    img.paste(g, (0, 0))


@lru_cache(maxsize=12)
def _grad(top, bottom, w, h):
    col = Image.new("RGB", (1, 256))
    for y in range(256):
        k = y / 255
        col.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(top, bottom)))
    return col.resize((w, h), Image.BILINEAR)


def dots(fr, color, t=0.0, step=120, r=10, drift=(30, 20)):
    """水玉（ゆっくり流れる）。"""
    d = ImageDraw.Draw(fr.base_img, "RGBA")
    ox, oy = (t * drift[0]) % step, (t * drift[1]) % step
    rr = r * SS
    for j in range(-1, H // step + 2):
        for i in range(-1, W // step + 2):
            x = (i * step + ox + (step / 2 if j % 2 else 0)) * SS
            y = (j * step + oy) * SS
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=tuple(color))


def stripes(fr, color, t=0.0, width=70, speed=60, angle=-30):
    """ななめストライプ（流れる）。"""
    d = ImageDraw.Draw(fr.base_img, "RGBA")
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    L = 3000
    off = (t * speed) % (width * 2)
    for k in range(-30, 30):
        c = k * width * 2 + off
        pts = []
        for s, e in ((c, -L), (c + width, -L), (c + width, L), (c, L)):
            pts.append(((W / 2 + s * ca - e * sa) * SS, (H / 2 + s * sa + e * ca) * SS))
        d.polygon(pts, fill=tuple(color))


def burst(fr, cx, cy, col_a, col_b, t=0.0, n=18, speed=12):
    """放射（サンバースト）背景。"""
    fill(fr, col_a)
    d = ImageDraw.Draw(fr.base_img, "RGBA")
    rot = t * speed
    R = 2600
    for i in range(n):
        a0 = math.radians(rot + i * 360 / n)
        a1 = math.radians(rot + (i + 0.5) * 360 / n)
        d.polygon([(cx * SS, cy * SS), ((cx + R * math.cos(a0)) * SS, (cy + R * math.sin(a0)) * SS),
                   ((cx + R * math.cos(a1)) * SS, (cy + R * math.sin(a1)) * SS)], fill=tuple(col_b))


def stars(fr, t, n=90, seed=3, twinkle=True, color=(255, 250, 230)):
    import random
    rnd = random.Random(seed)
    d = ImageDraw.Draw(fr.base_img, "RGBA")
    for i in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.choice((2, 2, 3, 4, 6))
        a = 150 + 105 * math.sin(t * rnd.uniform(1.5, 4) + i) if twinkle else 255
        if r >= 6:
            _sparkle(d, x * SS, y * SS, r * 3 * SS, color + (int(a),))
        else:
            d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=color + (int(a),))


def _sparkle(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25),
               (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=col)


# ============================================================================
# 画面に重ねる効果（overlay 層 = 最終解像度）
# ============================================================================
def focus_lines(fr, t, cx=W / 2, cy=H / 2, n=90, inner=380, color=NAVY, alpha=200, seed=1):
    """集中線（マンガの効果線）。毎フレーム少しずつ ゆらぐ。"""
    import random
    rnd = random.Random(seed + int(t * 12))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    R = 1400
    for i in range(n):
        a = (i + rnd.random() * 0.8) / n * 2 * math.pi
        r0 = inner * rnd.uniform(0.85, 1.35)
        w = rnd.uniform(0.004, 0.012)
        p0 = (cx + r0 * math.cos(a), cy + r0 * math.sin(a))
        p1 = (cx + R * math.cos(a - w), cy + R * math.sin(a - w))
        p2 = (cx + R * math.cos(a + w), cy + R * math.sin(a + w))
        d.polygon([p0, p1, p2], fill=tuple(color) + (alpha,))
    fr.overlay.alpha_composite(lay)


def gloom(fr, strength=1.0, t=0.0):
    """ズーン…（上から紫のかげ＋縦線）。"""
    if strength <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(0, H, 8):
        k = max(0.0, 1 - y / (H * 0.75))
        d.rectangle((0, y, W, y + 8), fill=GLOOM + (int(150 * k * strength),))
    for i, x in enumerate(range(40, W, 64)):
        ln = 260 + 180 * ((i * 53) % 4)
        d.line([(x, 0), (x, ln)], fill=(60, 44, 110, int(160 * strength)), width=7)
    fr.overlay.alpha_composite(lay)


def tint(fr, color, alpha):
    if alpha <= 0:
        return
    fr.overlay.alpha_composite(Image.new("RGBA", (W, H), tuple(color) + (int(alpha),)))


def flash(fr, t, t0, dur=0.16, color=WHITE):
    u = t - t0
    if 0 <= u <= dur:
        tint(fr, color, 255 * (1 - u / dur) ** 1.5)


def vignette(fr, strength=0.35):
    lay = _vignette(int(strength * 100))
    fr.overlay.alpha_composite(lay)


@lru_cache(maxsize=4)
def _vignette(s):
    small = Image.new("L", (54, 96), 0)
    px = small.load()
    for y in range(96):
        for x in range(54):
            dx, dy = (x - 27) / 27, (y - 48) / 48
            px[x, y] = int(min(1, max(0, (dx * dx + dy * dy - 0.45) * 1.2)) * 255 * s / 100)
    m = small.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(30))
    lay = Image.new("RGBA", (W, H), (20, 18, 40, 0))
    lay.putalpha(m)
    return lay


# ============================================================================
# テロップ
# ============================================================================
STYLES = {
    #        文字色   ふち    影（ずらし）
    "white": (WHITE, NAVY, PINK),
    "yellow": (YELLOW, NAVY, CORAL),
    "pink": (PINK, WHITE, NAVY),
    "navy": (NAVY, WHITE, MINT),
    "gloom": ((232, 220, 255), (60, 44, 110), (30, 20, 60)),
    "red": ((255, 92, 92), WHITE, NAVY),
}


def telop(fr, text, t, t0, t1, *, x=0.5, y=0.16, size=110, style="white", rot=0.0, font_name=BOLD,
          pop=True, out=0.12, stroke=None, max_w=W - 120, shadow=10, jitter=0.0):
    """ぽんっと出る太字テロップ。x, y は画面に対する割合（中心）。"""
    u = t - t0
    if u < 0 or t > t1:
        return
    sc = pop_scale(u) if pop else ease_out(clamp(u / 0.15))
    a = 1 - seg(t, t1 - out, t1) if out else 1.0
    if sc <= 0.02 or a <= 0.02:
        return
    fill_c, line_c, sh_c = STYLES[style]
    lines, fs = fit_caption(text, font_name, size, max_w)
    lay = _telop_img(tuple(lines), fs, font_name, fill_c, line_c, sh_c, stroke or max(6, fs // 9), shadow)
    if sc != 1 or rot or jitter:
        r = rot + (math.sin(t * 40) * jitter if jitter else 0)
        lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
        if r:
            lay = lay.rotate(r, resample=Image.BICUBIC, expand=True)
    if a < 1:
        lay = lay.copy()
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    fr.overlay.alpha_composite(lay, (int(W * x - lay.width / 2), int(H * y - lay.height / 2)))


@lru_cache(maxsize=64)
def _telop_img(lines, fs, font_name, fill_c, line_c, sh_c, sw, shadow):
    f = font(font_name, fs)
    lh = int(fs * 1.22)
    tw = int(max(f.getlength(l) for l in lines))
    pad = sw + shadow + 6
    img = Image.new("RGBA", (tw + pad * 2, lh * len(lines) + pad * 2 - (lh - fs)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        lx = pad + (tw - f.getlength(l)) / 2
        ly = pad + i * lh - fs * 0.12
        if shadow:
            d.text((lx + shadow * 0.6, ly + shadow), l, font=f, fill=tuple(sh_c) + (255,), stroke_width=sw,
                   stroke_fill=tuple(sh_c) + (255,))
        d.text((lx, ly), l, font=f, fill=tuple(fill_c) + (255,), stroke_width=sw, stroke_fill=tuple(line_c) + (255,))
    return img


def voice(fr, text, t, t0, t1, *, x=0.5, y=0.78, size=58, color=WHITE, box=NAVY, alpha=225):
    """心の声（角丸の箱に白い字）。下からすっと出る。"""
    u = t - t0
    if u < 0 or t > t1:
        return
    k = ease_out(clamp(u / 0.2))
    a = k * (1 - seg(t, t1 - 0.12, t1))
    lines, fs = fit_caption(text, BOLD, size, W - 200)
    f = font(BOLD, fs)
    lh = fs * 1.25
    tw = max(f.getlength(l) for l in lines)
    th = lh * (len(lines) - 1) + fs
    cx, cy = W * x, H * y + (1 - k) * 30
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    px, py = 40, 26
    d.rounded_rectangle((cx - tw / 2 - px, cy - th / 2 - py, cx + tw / 2 + px, cy + th / 2 + py + 6),
                        radius=40, fill=tuple(box) + (alpha,))
    for i, l in enumerate(lines):
        d.text((cx - f.getlength(l) / 2, cy - th / 2 + i * lh - fs * 0.1), l, font=f, fill=tuple(color) + (255,))
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    fr.overlay.alpha_composite(lay)


def bubble(fr, text, t, t0, t1, *, x, y, size=52, tail=(0, 1)):
    """白い吹き出し（画面座標 x,y が中心。tail は しっぽの向き）。"""
    u = t - t0
    if u < 0 or t > t1:
        return
    sc = pop_scale(u)
    f = font(BOLD, size)
    tw = f.getlength(text)
    bw, bh = tw + size * 1.2, size * 1.9
    lay = Image.new("RGBA", (int(bw + 80), int(bh + 120)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = 40, 20
    box = (ox, oy, ox + bw, oy + bh)
    tx, ty = ox + bw / 2 + tail[0] * bw * 0.25, oy + bh
    d.rounded_rectangle(box, radius=bh / 2, fill=WHITE + (255,), outline=NAVY + (255,), width=6)
    d.polygon([(tx - 22, ty - 6), (tx + 22, ty - 6), (tx + tail[0] * 30, ty + 46)], fill=WHITE + (255,))
    d.line([(tx - 22, ty - 1), (tx + tail[0] * 30, ty + 46), (tx + 22, ty - 1)], fill=NAVY + (255,), width=6)
    d.text((ox + (bw - tw) / 2, oy + (bh - size) / 2 - size * 0.12), text, font=f, fill=NAVY + (255,))
    if sc != 1:
        lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    fr.overlay.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))


def word_card(fr, text, t, t0, t1, *, y=0.4, size=230, color=NAVY, ruby=None, ruby_size=54, slam=True,
              edge=WHITE):
    """ことば（明朝・特大）をドンッと出す。ruby は上に小さく読み。"""
    u = t - t0
    if u < 0 or t > t1:
        return
    sc = (lerp(2.2, 1.0, ease_out(clamp(u / 0.16))) if slam else 1.0)
    a = clamp(u / 0.08) * (1 - seg(t, t1 - 0.15, t1))
    f = font(MINCHO, size)
    tw = f.getlength(text)
    lay = Image.new("RGBA", (int(tw + 80), int(size * 1.6 + (ruby_size * 1.6 if ruby else 0))), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    top = 20
    if ruby:
        rf = font(MINCHO, ruby_size)
        d.text(((lay.width - rf.getlength(ruby)) / 2, top), ruby, font=rf, fill=tuple(color) + (255,))
        top += ruby_size * 1.45
    d.text((40, top), text, font=f, fill=tuple(color) + (255,), stroke_width=4, stroke_fill=tuple(edge) + (255,))
    if sc != 1:
        lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.BILINEAR)
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    fr.overlay.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(H * y - lay.height / 2)))


# ============================================================================
# 小道具（base 層・ワールド座標 = 画面座標）
# ============================================================================
def rrect(cv, x0, y0, x1, y1, r, fill_c, line_c=None, lw=8):
    """角丸の四角（ワールド座標）。"""
    v = cv.view
    a, b = v.pt(x0, y0), v.pt(x1, y1)
    rr = v.s(r)
    if line_c is not None:
        w = v.s(lw)
        cv.d.rounded_rectangle((a[0] - w, a[1] - w, b[0] + w, b[1] + w), radius=rr + w, fill=_c(line_c))
    cv.d.rounded_rectangle((a[0], a[1], b[0], b[1]), radius=rr, fill=_c(fill_c))


def text_at(cv, x, y, s, size, color, font_name=BOLD, anchor="mm"):
    """base 層に文字（ワールド座標・カメラのズームに合わせる）。"""
    v = cv.view
    px, py = v.pt(x, y)
    f = font(font_name, max(4, int(v.s(size))))
    cv.d.text((px, py), s, font=f, fill=_c(color), anchor=anchor)


def _c(col):
    col = tuple(int(v) for v in col)
    return col if len(col) == 4 else col + (255,)


def phone(cv, cx, cy, w, time_s, date_s, *, ring=0.0, card="アラーム", card_sub="スヌーズ", rot=0.0, wall=SKY):
    """スマホのロック画面。ring > 0 で ぶるぶる（アラームのカードが光る）。"""
    h = w * 2.0
    rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.14, (40, 40, 56), NAVY, 10)
    m = w * 0.045
    rrect(cv, cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m, w * 0.11, wall)
    # 壁紙の丸
    cv.circle(cx - w * 0.2, cy + h * 0.2, w * 0.35, (255, 255, 255, 60))
    cv.circle(cx + w * 0.25, cy - h * 0.05, w * 0.22, (255, 255, 255, 50))
    rrect(cv, cx - w * 0.15, cy - h / 2 + m * 1.5, cx + w * 0.15, cy - h / 2 + m * 1.5 + w * 0.07, w * 0.04,
          (30, 30, 44))
    text_at(cv, cx, cy - h * 0.33, date_s, w * 0.07, WHITE)
    text_at(cv, cx, cy - h * 0.22, time_s, w * 0.3, WHITE)
    if card:
        k = 0.5 + 0.5 * math.sin(ring * 30) if ring else 0
        y0 = cy - h * 0.02
        rrect(cv, cx - w * 0.4, y0, cx + w * 0.4, y0 + w * 0.36, w * 0.06, (255, 255, 255, int(215 + 40 * k)))
        cv.circle(cx - w * 0.29, y0 + w * 0.18, w * 0.08, (255, 120, 110))
        text_at(cv, cx - w * 0.29, y0 + w * 0.18, "⏰" if False else "!", w * 0.09, WHITE)
        text_at(cv, cx - w * 0.17, y0 + w * 0.12, card, w * 0.075, NAVY, anchor="lm")
        text_at(cv, cx - w * 0.17, y0 + w * 0.25, card_sub, w * 0.055, (120, 120, 140), anchor="lm")
    rrect(cv, cx - w * 0.2, cy + h / 2 - m * 2.6, cx + w * 0.2, cy + h / 2 - m * 2.6 + w * 0.025, 6, WHITE)


def clock(cv, cx, cy, r, hh, mm, face=CREAM):
    cv.circle(cx, cy, r + 14, NAVY)
    cv.circle(cx, cy, r, face)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        r0 = r * (0.8 if i % 3 else 0.72)
        cv.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r * 0.9 * math.cos(a),
                                                                   cy + r * 0.9 * math.sin(a))], NAVY,
                10 if i % 3 == 0 else 5)
    ah = math.radians((hh % 12 + mm / 60) * 30 - 90)
    am = math.radians(mm * 6 - 90)
    cv.line([(cx, cy), (cx + r * 0.5 * math.cos(ah), cy + r * 0.5 * math.sin(ah))], NAVY, 18)
    cv.line([(cx, cy), (cx + r * 0.78 * math.cos(am), cy + r * 0.78 * math.sin(am))], NAVY, 11)
    cv.circle(cx, cy, 16, CORAL)


def mug(cv, x, y, s=1.0, col=WHITE, steam_t=None):
    """マグカップ（底の中心 x,y）。"""
    w, h = 70 * s, 84 * s
    cv.ellipse(x + w * 0.55, y - h * 0.5, 26 * s, 22 * s, NAVY)
    cv.ellipse(x + w * 0.55, y - h * 0.5, 15 * s, 11 * s, (0, 0, 0, 0))
    rrect(cv, x - w / 2, y - h, x + w / 2, y, 14 * s, col, NAVY, 6 * s)
    cv.ellipse(x, y - h, w / 2 - 4 * s, 9 * s, (120, 80, 60))
    if steam_t is not None:
        for k in (-1, 1):
            pts = [(x + k * 14 * s + 8 * s * math.sin(steam_t * 3 + i * 0.7 + k), y - h - 16 * s - i * 12 * s)
                   for i in range(6)]
            cv.line(pts, (255, 255, 255, 170), 6 * s)


def laptop(cv, cx, by, w, screen_text=None, badge=None, back=False):
    """ノートパソコン（by = 台の下）。back=True で 裏から（ふたの背面）。"""
    h = w * 0.62
    if back:
        rrect(cv, cx - w / 2, by - h, cx + w / 2, by, 18, (200, 206, 220), NAVY, 8)
        cv.circle(cx, by - h / 2, w * 0.06, (235, 238, 245))
        return
    rrect(cv, cx - w / 2, by - h, cx + w / 2, by - 16, 16, (60, 64, 84), NAVY, 8)
    rrect(cv, cx - w / 2 + 16, by - h + 16, cx + w / 2 - 16, by - 32, 8, (236, 244, 255))
    if screen_text:
        text_at(cv, cx, by - h / 2 - 8, screen_text, w * 0.09, NAVY)
    if badge:
        cv.circle(cx + w / 2 - 30, by - h + 30, 44, (255, 84, 84))
        text_at(cv, cx + w / 2 - 30, by - h + 30, badge, 40, WHITE)
    rrect(cv, cx - w * 0.6, by - 18, cx + w * 0.6, by + 6, 10, (180, 186, 200), NAVY, 6)


def paper_stack(cv, x, by, w, n, t=0.0):
    """書類の山。"""
    for i in range(n):
        dx = 6 * math.sin(i * 1.7)
        y = by - i * 16
        rrect(cv, x - w / 2 + dx, y - 14, x + w / 2 + dx, y, 3, WHITE if i % 2 else (246, 246, 240), NAVY, 3)


def compose(fr):
    """ライティングなしで そのままの色で合成（パステルの色を にごらせない）。"""
    img = fr.base_img.reduce(SS).convert("RGBA")
    img.alpha_composite(fr.overlay)
    if fr.fade > 0:
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * fr.fade))))
    return img.convert("RGB")


def desk(cv, desk_y):
    rrect(cv, -40, desk_y, W + 40, desk_y + 60, 10, (236, 214, 186), NAVY, 8)
    cv.poly([(-40, desk_y + 68), (W + 40, desk_y + 68), (W + 40, H + 40), (-40, H + 40)], (226, 200, 170))


def office(fr, t=0.0, wall=(214, 232, 246), floor=(196, 206, 222), desk_y=1500, window=True, plant=True,
           with_desk=True):
    """オフィス（壁・窓のビル街・机）。机の天板の y を返す。"""
    cv = fr.base()
    fill(fr, wall)
    if window:
        rrect(cv, 120, 260, 960, 980, 20, (170, 214, 245), NAVY, 10)
        for i, (bx, bw, bh) in enumerate(((160, 160, 420), (330, 120, 560), (460, 190, 360), (660, 140, 500),
                                          (810, 120, 300))):
            cv.poly([(bx, 980), (bx, 980 - bh), (bx + bw, 980 - bh), (bx + bw, 980)], (150, 180, 214))
            for wy in range(int(980 - bh + 30), 960, 60):
                for wx in range(int(bx + 20), int(bx + bw - 20), 44):
                    cv.poly([(wx, wy), (wx + 22, wy), (wx + 22, wy + 28), (wx, wy + 28)], (205, 228, 246))
        cv.line([(540, 260), (540, 980)], NAVY, 10)
        cv.line([(120, 620), (960, 620)], NAVY, 8)
    cv.poly([(0, desk_y + 40), (W, desk_y + 40), (W, H), (0, H)], floor)
    if plant:
        rrect(cv, 880, desk_y - 150, 1000, desk_y + 10, 18, CORAL, NAVY, 6)
        for k in range(5):
            a = math.radians(-140 + k * 25)
            cv.ellipse(940 + 70 * math.cos(a), desk_y - 170 + 60 * math.sin(a), 46, 22, (110, 190, 140),
                       rot=math.degrees(a))
    if with_desk:
        desk(cv, desk_y)
    return desk_y


def futon(cv, cx, cy, w, h, t=0.0):
    """かけぶとん（上から見たところ・チェック柄）。"""
    rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 70, (255, 214, 214), NAVY, 10)
    for i in range(1, 6):
        x = cx - w / 2 + w * i / 6
        cv.line([(x, cy - h / 2 + 30), (x, cy + h / 2 - 30)], (255, 190, 196), 16)
    for j in range(1, 5):
        y = cy - h / 2 + h * j / 5
        cv.line([(cx - w / 2 + 30, y), (cx + w / 2 - 30, y)], (255, 190, 196), 16)
    rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 90, 60, WHITE, NAVY, 8)


def door(cv, cx, by, w, h, aura=0.0, t=0.0):
    """玄関のドア（by = 床）。aura で ずもも… と黒いオーラ。"""
    if aura > 0:
        for k in range(6, 0, -1):
            g = 12 * k + 10 * math.sin(t * 6 + k)
            rrect(cv, cx - w / 2 - g, by - h - g, cx + w / 2 + g, by, 30 + g, (70, 50, 110, int(36 * aura)))
    rrect(cv, cx - w / 2 - 30, by - h - 30, cx + w / 2 + 30, by, 12, (236, 230, 220), NAVY, 10)
    rrect(cv, cx - w / 2, by - h, cx + w / 2, by, 8, (150, 110, 90), NAVY, 8)
    for yy in (0.18, 0.55):
        rrect(cv, cx - w / 2 + 50, by - h + h * yy, cx + w / 2 - 50, by - h + h * (yy + 0.3), 8, (170, 128, 104),
              (120, 86, 70), 5)
    cv.circle(cx + w / 2 - 60, by - h * 0.48, 22, YELLOW)
    cv.circle(cx + w / 2 - 60, by - h * 0.48, 22 * 0.55, (230, 190, 70))


def rock(cv, cx, by, w, h, wear=0.0):
    """大きな岩山（盤石劫のたとえ）。wear 0〜1 で少し すり減る。"""
    k = 1 - 0.06 * wear
    pts = [(cx - w / 2, by), (cx - w * 0.42, by - h * 0.55 * k), (cx - w * 0.22, by - h * 0.86 * k),
           (cx + w * 0.02, by - h * k), (cx + w * 0.25, by - h * 0.82 * k), (cx + w * 0.44, by - h * 0.5 * k),
           (cx + w / 2, by)]
    cv.poly(pts, NAVY)
    inner = [(x + (cx - x) * 0.03, y + (by - y) * 0.03 + 8) for x, y in pts]
    cv.poly(inner, (176, 170, 190))
    cv.poly([(cx - w * 0.22, by - h * 0.86 * k + 30), (cx + w * 0.02, by - h * k + 30),
             (cx + w * 0.12, by - h * 0.6 * k), (cx - w * 0.1, by - h * 0.5 * k)], (206, 200, 218))
    for i in range(7):
        x = cx - w * 0.35 + i * w * 0.11
        y = by - h * (0.2 + 0.25 * ((i * 37) % 5) / 5)
        cv.line([(x, y), (x + 40, y + 26), (x + 20, y + 60)], (140, 134, 156), 6)


def hagoromo(cv, x, y, t, s=1.0, col=(255, 206, 228), trail=1):
    """天女の羽衣：頭の上を ふわっと通って、進む向きの反対へ たなびく2本の帯。
    x, y = 頭の上あたり。trail = 1 で右へ（左へ飛ぶとき）、-1 で左へ。"""
    arc = [(x + math.cos(math.radians(a)) * 190 * s, y + 40 * s - math.sin(math.radians(a)) * 70 * s)
           for a in range(200, -21, -20)]
    cv.line(arc, NAVY, 40 * s)
    cv.line(arc, col, 28 * s)
    for k, ph in ((0, 0.0), (1, 1.4)):
        x0, y0 = arc[0] if trail < 0 else arc[-1]
        pts = []
        for i in range(12):
            u = i / 11
            pts.append((x0 + trail * u * 300 * s, y0 + k * 60 * s + u * 90 * s
                        + math.sin(t * 6 + u * 5 + ph) * 30 * s * u))
        cv.line(pts, NAVY, 34 * s)
        cv.line(pts, col, 22 * s)


def notice(fr, app, title, body, t, t0, t1, *, y=170, icon_col=(90, 150, 255)):
    """スマホの通知バナー（上からすべりこむ）。"""
    u = t - t0
    if u < 0 or t > t1:
        return
    k = ease_out(clamp(u / 0.22))
    a = 1 - seg(t, t1 - 0.15, t1)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, x1 = 60, W - 60
    y0 = y - 260 * (1 - k)
    hgt = 210
    d.rounded_rectangle((x0 + 6, y0 + 10, x1 + 6, y0 + hgt + 10), radius=46, fill=(20, 20, 50, 70))
    d.rounded_rectangle((x0, y0, x1, y0 + hgt), radius=46, fill=(255, 255, 255, 245), outline=NAVY + (255,),
                        width=6)
    d.rounded_rectangle((x0 + 34, y0 + 40, x0 + 154, y0 + 160), radius=30, fill=tuple(icon_col) + (255,))
    d.rectangle((x0 + 58, y0 + 74, x0 + 130, y0 + 126), outline=WHITE + (255,), width=7)
    d.line([(x0 + 58, y0 + 76), (x0 + 94, y0 + 104), (x0 + 130, y0 + 76)], fill=WHITE + (255,), width=7)
    d.text((x0 + 186, y0 + 34), app, font=font(BOLD, 34), fill=(130, 130, 150, 255))
    d.text((x0 + 186, y0 + 78), title, font=font(BOLD, 54), fill=NAVY + (255,))
    d.text((x0 + 186, y0 + 146), body, font=font(BOLD, 36), fill=(110, 110, 130, 255))
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    fr.overlay.alpha_composite(lay)


def galaxy(fr, t, cx=W / 2, cy=H * 0.42, arms=3, n=70, R=520):
    """うずまき銀河（ゆっくり回る）。"""
    d = ImageDraw.Draw(fr.base_img, "RGBA")
    for a in range(arms):
        for i in range(n):
            u = i / n
            th = a * 2 * math.pi / arms + u * 4.2 + t * 0.6
            r = 30 + u * R
            x, y = cx + r * math.cos(th), cy + r * math.sin(th) * 0.55
            rr = (1 - u) * 22 + 4
            col = (255, 220 - int(80 * u), 240, int(200 * (1 - u) + 30))
            d.ellipse(((x - rr) * SS, (y - rr) * SS, (x + rr) * SS, (y + rr) * SS), fill=col)
    for k in range(6, 0, -1):
        rr = 30 + k * 18
        d.ellipse(((cx - rr) * SS, (cy - rr * 0.7) * SS, (cx + rr) * SS, (cy + rr * 0.7) * SS),
                  fill=(255, 240, 220, 26))
