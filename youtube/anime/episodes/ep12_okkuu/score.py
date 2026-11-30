"""ep12『億劫』の音（曲もこの中で作る：マリンバ＋かるいリズム・テンポ120＝1拍0.5秒。カットの切りかえは拍の頭）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace  # noqa: E402
from audio import Mix  # noqa: E402

DURATION = 33.0 + pace.EXTRA
FADE_OUT = 0.05          # 最後はアラームで最初につながる（ループ）ので フェードしない
B = 0.5                  # 1拍


def beat_drums(m, t0, t1, kick=True, clap=True, hats=True, vel=1.0):
    t, i = t0, 0
    while t < t1 - 1e-6:
        if kick and i % 2 == 0:
            m.kick(t, 0.32 * vel)
        if clap and i % 4 == 2:
            m.clap(t, 0.13 * vel)
        if hats:
            m.hat(t + B / 2, 0.045 * vel)
        t += B
        i += 1


def groove(m, t0, t1, prog, vel=0.45):
    """ベース（表）＋ 和音（裏）を 1小節2秒ずつ。prog = ["C3 E4+G4", ...]"""
    t, k = t0, 0
    while t < t1 - 1e-6:
        bass, upper = prog[k % len(prog)].split()
        for j in range(4):
            tt = t + j * B
            if tt >= t1:
                break
            m.music_box(bass, tt, vel=vel * 0.9,
                        decay=0.5, pan=-0.25)
            for n in upper.split("+"):
                m.music_box(n, tt + B / 2, vel=vel * 0.45, decay=0.4, pan=0.3)
        t += 4 * B
        k += 1


def melody(m, t0, score, vel=0.5):
    t = t0
    for tok in score.split():
        n, d = tok.split(":")
        if n != "-":
            m.music_box(n, t, vel=vel, decay=0.9, pan=0.1)
        t += float(d) * B
    return t


def roll(m, note, t0, t1, vel=0.2, step=0.07):
    """マリンバのトレモロ（のばす音のかわり）。"""
    t = t0
    while t < t1:
        m.music_box(note, t, vel=vel, decay=0.6, pan=0.0)
        t += step


class PacedMix(Mix):
    """書いてある秒（story 時間）を 動画の秒に直して鳴らす（音そのものは のばさない）。"""

    def _add(self, bus, t, stereo):
        super()._add(bus, pace.to_out(t), stereo)


def build() -> Mix:
    m = PacedMix(DURATION, seed=12)
    bright = ["C3 E4+G4", "A2 C4+E4", "F2 A3+C4", "G2 B3+D4"]

    # ---- 0〜6秒：月曜の朝（明るいけど あわただしい）
    m.alarm(0.0, 1.45, vel=0.13)
    m.pop(1.45, vel=0.14, note="G5")                                  # ぽちっ
    groove(m, 0.0, 6.0, bright)
    beat_drums(m, 0.0, 6.0)
    melody(m, 0.0, "E5:0.5 G5:0.5 C6:1 B5:0.5 G5:0.5 E5:1 A5:0.5 F5:0.5 A5:1 G5:2 "
                   "E5:0.5 G5:0.5 C6:1 D6:0.5 C6:0.5 B5:1 C6:2")
    m.whoosh(1.85, 0.2)
    for i in range(4):                                                # スヌーズ
        m.pop(4.0 + i * 0.5, vel=0.16, note=["C6", "D6", "E6", "G6"][i])
        m.whoosh(3.9 + i * 0.5, 0.12, vel=0.1)

    # ---- 6〜8.5：玄関（ずーん）
    groove(m, 6.0, 7.0, ["F2 A3+C4"], vel=0.35)
    beat_drums(m, 6.0, 7.0, clap=False, vel=0.7)
    m.impact(7.1, vel=0.32)
    melody(m, 7.1, "G4:0.5 F#4:0.5 F4:0.5 E4:1.5", vel=0.5)            # しょんぼり下がる
    m.music_box("C3", 7.1, vel=0.5, decay=1.2)

    # ---- 8.5〜10.5：出社・メール
    m.whoosh(8.4, 0.2)
    groove(m, 8.5, 10.5, ["A2 C4+E4", "F2 A3+C4"], vel=0.38)
    beat_drums(m, 8.5, 9.2, clap=False, vel=0.8)
    m.ding(8.65, vel=0.2)
    m.impact(9.2, vel=0.3)
    for n in ("B3", "D4", "F4", "Ab4"):                                # ガーン（減和音）
        m.music_box(n, 9.2, vel=0.4, decay=1.2)

    # ---- 10.5〜12.5：時計（チクタク）
    for i in range(4):
        m.tick(10.5 + i * 0.5, vel=0.14, hi=i % 2 == 0)
    for i in range(4):
        m.music_box(["E4", "D4", "C4", "B3"][i], 10.5 + i * 0.5, vel=0.18, decay=0.6)
    m.tick(12.0, vel=0.12)

    # ---- 12.5〜14：そもそも？（キュッ → 盛りあがり）
    m.scratch(12.45, vel=0.22)
    m.pop(12.8, vel=0.16, note="E6")
    t = 12.9
    for n in ("C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6"):
        m.music_box(n, t, vel=0.3, decay=0.4)
        t += 0.13
    m.whoosh(13.6, 0.4, vel=0.18)

    # ---- 14〜23.5：仏教のことば（宇宙・ゆったり）
    m.impact(14.0, vel=0.32)
    m.shimmer(14.0, dur=2.0, vel=0.16)
    slow = [("A2", "A3 C4 E4 A4"), ("F2", "F3 A3 C4 F4"), ("C3", "C4 E4 G4 C5"), ("G2", "G3 B3 D4 G4")]
    t, k = 14.0, 0
    while t < 22.6:
        bass, arp = slow[k % 4]
        m.music_box(bass, t, vel=0.5, decay=1.2)
        for j, n in enumerate(arp.split() * 2):
            m.music_box(n, t + j * B / 2, vel=0.26, decay=0.8, pan=0.3 if j % 2 else -0.3)
        t += 4 * B
        k += 1
    roll(m, "E5", 14.4, 16.4, vel=0.1)
    m.shimmer(16.5, dur=1.6, vel=0.14)
    roll(m, "A5", 16.9, 18.9, vel=0.1)
    m.whoosh(19.3, 0.9, vel=0.12)                                      # 天女が とぶ
    m.shimmer(19.9, dur=0.8, vel=0.16)
    for i in range(5):                                                 # はやまわし
        m.whoosh(21.2 + i * 0.28, 0.2, vel=0.1)
        m.music_box(["A5", "C6", "E6", "A6", "C7"][i], 21.25 + i * 0.28, vel=0.15, decay=0.5)
    m.impact(22.6, vel=0.35)
    m.music_box("A2", 22.6, vel=0.45, decay=1.5)
    roll(m, "E4", 22.6, 23.4, vel=0.08)

    # ---- 23.5〜28.5：×1億 → 会社にもどる（明るく）
    m.impact(23.5, vel=0.32)
    m.shimmer(23.5, dur=1.2, vel=0.15)
    groove(m, 23.5, 32.5, bright)
    beat_drums(m, 23.5, 25.5)
    beat_drums(m, 25.5, 28.5, clap=False, vel=0.7)
    melody(m, 23.5, "C6:0.5 G5:0.5 E5:0.5 G5:0.5 C6:2")
    m.whoosh(25.4, 0.2)
    m.whoosh(26.65, 0.35, vel=0.12)                                    # くろ先輩
    m.boing(27.25, vel=0.12)                                           # コトッ
    m.pop(27.35, vel=0.16, note="E6")
    m.notes([(27.55, "C6"), (27.7, "E6"), (27.85, "G6")], vel=0.25, decay=0.7)

    # ---- 28.5〜32.5：むすび
    m.whoosh(28.4, 0.2)
    beat_drums(m, 28.5, 32.0, vel=0.8)
    melody(m, 28.5, "E5:0.5 G5:0.5 C6:1 B5:0.5 G5:0.5 E5:1 F5:0.5 A5:0.5 G5:1 E5:0.5 D5:0.5 C5:2", vel=0.45)
    m.pop(29.4, vel=0.15, note="G5")
    for n in ("C3", "C4", "E4", "G4", "C5"):
        m.music_box(n, 32.0, vel=0.35, decay=1.0)

    # ---- 32.5〜：もう一度 アラーム（最初につながる）
    m.alarm(32.5, 33.0, vel=0.13)
    return m
