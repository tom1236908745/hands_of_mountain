"""ep14『蛇足』の効果音（曲は meta.yaml の music:）。"""
from audio import Mix

DURATION = 37.0


def scribble(m, t0, t1, vel=0.05):
    t = t0
    while t < t1:
        m.whoosh(t, 0.09, vel=vel)
        t += 0.13


def build() -> Mix:
    m = Mix(DURATION, seed=14)
    m.birds(0, 36, vel=0.03)
    m.pop(3.6, vel=0.18, note="C6")                     # どん！
    scribble(m, 3.7, 6.6, vel=0.04)
    scribble(m, 6.9, 9.2, vel=0.07)                     # ことにゃん かきかき
    m.shimmer(9.2, dur=0.8, vel=0.12)                    # 完成きらっ
    m.notes([(9.25, "C6"), (9.4, "E6"), (9.55, "G6")], vel=0.2, decay=0.6)
    for i, t in enumerate((15.3, 15.9, 16.5, 17.1)):    # ちょこ ちょこ
        m.pop(t, vel=0.15, note=["E6", "F6", "G6", "A6"][i])
    scribble(m, 18.0, 19.4, vel=0.07)                    # くろ かきかき
    m.notes([(19.4, "G5"), (19.55, "C6")], vel=0.2, decay=0.6)
    m.pop(20.8, vel=0.12, note="A5")                     # 「ヘビに足は…」
    m.whoosh(22.4, 0.5, vel=0.1)                         # だんご ひょい
    m.blip_down(22.6, f0=900, f1=300, dur=0.5, vel=0.16) # ガーン
    m.whoosh(25.4, 0.6, vel=0.1)
    m.notes([(26.2, "E5"), (26.4, "G5"), (26.6, "C6")], vel=0.2, decay=0.9)
    return m
