"""ep13『漁夫の利』の効果音（曲は meta.yaml の music:）。"""
from audio import Mix

DURATION = 35.6


def build() -> Mix:
    m = Mix(DURATION, seed=13)
    m.birds(0, 34.5, vel=0.03)
    m.wind(vel=0.015)
    m.pop(1.2, vel=0.16, note="G5")                       # ぴょん（水から）
    m.gust(1.0, dur=0.6, vel=0.08)                        # しぶき
    m.boing(2.35, vel=0.16)                               # ぴちっ（着地）
    m.pop(4.3, vel=0.15, note="C6")                       # つかまえた
    m.pop(4.4, vel=0.15, note="E6")
    for i in range(14):                                   # ぐいぐい
        m.blip_down(5.0 + i * 0.75, f0=520, f1=420, dur=0.12, vel=0.06)
    m.notes([(12.4, "C6"), (13.1, "C6"), (13.8, "C6"), (14.5, "C6")], vel=0.08, decay=0.4)  # そーっと
    m.boing(SLIP, vel=0.22)                               # つるん
    m.gust(SLIP, dur=1.0, vel=0.1)
    m.boing(SLIP + 0.45, vel=0.14)                        # しりもち
    m.pop(SLIP + 1.4, vel=0.2, note="G6")                 # すぽっ
    m.notes([(17.2, "C6"), (17.35, "E6"), (17.5, "G6")], vel=0.2, decay=0.6)
    m.blip_down(23.0, f0=900, f1=600, dur=0.3, vel=0.12)  # …
    m.notes([(24.6, "E5"), (24.8, "G5"), (25.0, "C6")], vel=0.2, decay=0.9)
    return m


SLIP = 15.6
