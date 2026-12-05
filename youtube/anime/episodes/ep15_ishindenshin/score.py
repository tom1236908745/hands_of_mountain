"""ep15『以心伝心』の効果音（曲は meta.yaml の music:）。"""
from audio import Mix

DURATION = 37.2


def build() -> Mix:
    m = Mix(DURATION, seed=15)
    m.birds(0, 36, vel=0.035)
    m.wind(vel=0.015)
    for t in (9.6, 10.8):                                 # ぴょん（とどかない）
        m.boing(t, vel=0.14)
        m.blip_down(t + 0.5, f0=700, f1=500, dur=0.18, vel=0.06)
    m.notes([(13.9, "E5"), (14.4, "D5"), (14.9, "C5")], vel=0.15, decay=1.2)   # しょんぼり
    for i in range(6):                                    # くろが歩く
        m.pop(16.9 + i * 0.3, vel=0.05, note="G4")
    m.boing(20.2, vel=0.16)                               # 頭に のる
    m.boing(21.3, vel=0.14)
    m.pop(21.6, vel=0.2, note="C6")                       # りんご とれた
    m.shimmer(21.6, dur=0.8, vel=0.12)
    m.boing(22.6, vel=0.12)
    m.pop(24.9, vel=0.15, note="E6")                      # はんぶんこ
    m.notes([(25.6, "C6"), (25.75, "E6"), (25.9, "G6")], vel=0.2, decay=0.8)
    return m
