"""Generator log sintetis berformat sama dengan firmware, untuk menguji pipeline tanpa perangkat."""

from __future__ import annotations

import numpy as np


def make_log_lines(
    hr: float = 72.0,
    ibi_sd: float = 0.03,
    scl_us: float = 5.0,
    scl_rise_us: float = 0.0,
    temp_c: float = 33.0,
    seconds: int = 60,
    fs: int = 100,
    fs_gsr: int = 20,
    mv_per_us: float = 100.0,
    seed: int = 0,
) -> list[str]:
    rng = np.random.default_rng(seed)
    beats, t = [], 0.2
    while t < seconds:
        beats.append(t)
        t += max(0.35, rng.normal(60.0 / hr, ibi_sd))
    n = seconds * fs
    tt = np.arange(n) / fs
    pulse = np.zeros(n)
    for b in beats:
        pulse += np.exp(-0.5 * ((tt - b) / 0.08) ** 2)
    ir = 100000 - 2000 * pulse + rng.normal(0, 40, n)       # denyut = lembah pada IR reflektif
    lines = ["#STATUS,ppg=1,mlx=1,gsr_pin=34,i2c_hz=100000", f"#SESSION,1,{fs}"]
    lines += [f"P,{int(tt[i] * 1000)},{i},{int(ir[i])},{int(ir[i] * 0.8)}" for i in range(n)]

    ng = seconds * fs_gsr
    tg = np.arange(ng) / fs_gsr
    g = scl_us + scl_rise_us * tg / seconds + rng.normal(0, 0.01, ng)
    for c in (seconds * 0.3, seconds * 0.7):                 # dua respons SCR
        g += 0.4 * np.exp(-((tg - c) / 1.5) ** 2)
    lines += [f"G,{int(tg[i] * 1000)},{g[i] * mv_per_us:.0f}" for i in range(ng)]

    lines += [f"T,{s * 1000},{temp_c + rng.normal(0, 0.05):.2f},28.00" for s in range(seconds)]
    lines.append(f"#END,1,{seconds * 1000},{n},{ng},{seconds}")
    return lines
