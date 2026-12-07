"""ep15『金輪際』の音（曲もこの中で作る：マリンバ＋かるいリズム・テンポ120）。"""
from audio import Mix

DURATION = 26.0
FADE_OUT = 0.05          # 最後は最初の場面につながる（ループ）
B = 0.5


def beat_drums(m, t0, t1, clap=True, vel=1.0):
    t, i = t0, 0
    while t < t1 - 1e-6:
        if i % 2 == 0:
            m.kick(t, 0.3 * vel)
        if clap and i % 4 == 2:
            m.clap(t, 0.12 * vel)
        m.hat(t + B / 2, 0.04 * vel)
        t += B
        i += 1


def groove(m, t0, t1, prog, vel=0.42):
    t, k = t0, 0
    while t < t1 - 1e-6:
        bass, upper = prog[k % len(prog)].split()
        for j in range(4):
            tt = t + j * B
            if tt >= t1:
                break
            m.music_box(bass, tt, vel=vel * 0.9, decay=0.5, pan=-0.25)
            for n in upper.split("+"):
                m.music_box(n, tt + B / 2, vel=vel * 0.45, decay=0.4, pan=0.3)
        t += 4 * B
        k += 1


def melody(m, t0, score, vel=0.45):
    t = t0
    for tok in score.split():
        n, d = tok.split(":")
        if n != "-":
            m.music_box(n, t, vel=vel, decay=0.9, pan=0.1)
        t += float(d) * B


def build() -> Mix:
    m = Mix(DURATION, seed=16)
    night = ["A2 C4+E4", "F2 A3+C4"]
    bright = ["C3 E4+G4", "A2 C4+E4", "F2 A3+C4", "G2 B3+D4"]

    # 0〜2：残業 3日目（しょんぼり）
    groove(m, 0.0, 2.0, night, vel=0.32)
    for i in range(4):
        m.tick(i * 0.5, vel=0.1, hi=i % 2 == 0)
    # 2〜4.5：金輪際、残業しない！！
    m.impact(2.0, vel=0.32)
    m.impact(2.5, vel=0.3)
    groove(m, 2.0, 4.5, bright, vel=0.45)
    beat_drums(m, 2.0, 4.5)
    melody(m, 2.5, "C6:0.5 C6:0.5 G5:0.5 C6:1.5")
    # 4.5〜6：そもそも？
    m.scratch(4.45, vel=0.2)
    t = 4.9
    for n in ("C5", "E5", "G5", "C6", "E6"):
        m.music_box(n, t, vel=0.28, decay=0.4)
        t += 0.2
    # 6〜14.5：地面の下へ（ひゅーっと もぐる → ゆったり）
    m.whoosh(6.0, 1.2, vel=0.14, up=False)
    slow = [("A2", "A3 C4 E4 A4"), ("F2", "F3 A3 C4 F4"), ("C3", "C4 E4 G4 C5"), ("G2", "G3 B3 D4 G4")]
    t, k = 6.0, 0
    while t < 14.4:
        bass, arp = slow[k % 4]
        m.music_box(bass, t, vel=0.5, decay=1.2)
        for j, n in enumerate(arp.split() * 2):
            m.music_box(n, t + j * B / 2, vel=0.25, decay=0.8, pan=0.3 if j % 2 else -0.3)
        t += 4 * B
        k += 1
    for i, n in enumerate(("E5", "D5", "C5", "B4", "A4")):   # 下へ 下へ
        m.music_box(n, 6.3 + i * 0.6, vel=0.22, decay=0.8)
    m.impact(11.4, vel=0.32)
    m.shimmer(11.4, dur=1.4, vel=0.14)
    m.pop(11.8, vel=0.16, note="G6")
    # 14.5〜20.5：くろ先輩 → 帰り道
    m.whoosh(14.45, 0.2)
    m.whoosh(14.95, 0.35, vel=0.12)
    m.pop(16.0, vel=0.15, note="E6")
    m.notes([(17.2, "C6"), (17.35, "E6"), (17.5, "G6")], vel=0.22, decay=0.7)
    groove(m, 16.0, 25.5, bright, vel=0.4)
    beat_drums(m, 18.5, 25.0, clap=False, vel=0.7)
    melody(m, 18.5, "E5:0.5 G5:0.5 C6:1 B5:0.5 G5:0.5 E5:1 F5:0.5 A5:0.5 G5:1 E5:0.5 D5:0.5 C5:2")
    # 20.5〜25.5：むすび
    m.whoosh(20.4, 0.2)
    m.pop(21.6, vel=0.15, note="G5")
    for n in ("C3", "C4", "E4", "G4", "C5"):
        m.music_box(n, 25.0, vel=0.32, decay=1.0)
    # 25.5〜：最初につながる
    m.tick(25.5, vel=0.12)
    m.tick(25.8, vel=0.1, hi=False)
    return m
