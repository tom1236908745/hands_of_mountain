"""用語の説明（14.0〜25.5秒）だけ ゆっくり見せる時間の対応表。
  story 時間（story.py・score.py に書いてある秒）⇔ 出力（動画）の秒"""
S0, S1 = 14.0, 25.5       # ゆっくりにする区間（story 時間）
K = 1.4                   # 何倍の長さにするか
EXTRA = (S1 - S0) * (K - 1)


def to_story(t):
    if t <= S0:
        return t
    if t <= S0 + (S1 - S0) * K:
        return S0 + (t - S0) / K
    return t - EXTRA


def to_out(s):
    if s <= S0:
        return s
    if s <= S1:
        return S0 + (s - S0) * K
    return s + EXTRA
