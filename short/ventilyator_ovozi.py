"""Ventilyator va dvigatel tovushi (sintez), vaqt.json dagi sahnalarga mos: mufta ulanganda tezlashadi, qoʻngandan keyin pasayadi."""
import json, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
v = json.load(open("vaqt.json")); s = {x["id"]: x for x in v["sahnalar"]}; R = 48000; a = s["lyuk"]["b"]; N = int((v["davomiylik"] - a) * R); t = np.arange(N) / R + a; g = np.random.default_rng(3)
S = lambda p, q: (lambda x: x * x * (3 - 2 * x))(np.clip((t - p) / (q - p), 0, 1)); band = lambda lo, hi: (lambda x: x / np.abs(x).max())(sosfilt(butter(2, [lo, hi], "band", fs=R, output="sos"), g.standard_normal(N)))
f = S(s["lyuk"]["o"] - .6, s["quvvat"]["o"]) * (1 - S(s["yakun"]["b"] + .6, s["yakun"]["o"] - .6)); tone = lambda h: np.sin(2 * np.pi * np.cumsum(h) / R)
x = (tone(55 + 260 * f) + .5 * tone(110 + 520 * f) + .2 * tone(300 + 1500 * f)) * .16 * f + band(300, 1700) * .5 * f + band(35, 200) * (.35 + .5 * f) * (1 - .8 * S(s["yakun"]["b"] + .8, s["yakun"]["o"]))
x *= np.clip((t - a) / .3, 0, 1) * np.clip((t[-1] - t) / .5, 0, 1); wavfile.write("ovoz/ventilyator.wav", R, (x / np.abs(x).max() * .9 * 32767).astype(np.int16))
