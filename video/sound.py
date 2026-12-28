"""Synthesised sound for the film (no recordings): wind, engine, gear motors, touchdown, roll-out and fan. usage: python sound.py OUT.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
R, N = 48000, 28 * 48000; t = np.arange(N) / R; g = np.random.default_rng(5)
S = lambda a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((t - a) / (b - a), 0, 1))
def band(lo, hi, n=None): x = g.standard_normal(N) if n is None else n; return sosfilt(butter(2, [lo, hi], "band", fs=R, output="sos"), x)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def tone(f): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, N)) / R)
air = 1 - S(11.05, 11.3); spool = 1 - .72 * S(14, 19.5)
def side(k):
    wob = 1 + .25 * np.sin(t * 1.7 + k) * np.sin(t * .63 + k * 2)
    wind = norm(band(250, 2600)) * wob * (.34 * air + .30 * (S(11, 11.4) - S(13, 19.6)))
    roar = norm(band(35, 210)) * (.62 * air + .85 * (S(11, 11.5)) * spool) + norm(band(200, 900)) * .22 * spool
    whine = (tone(1850 * spool + 260) + .5 * tone(2790 * spool + 300)) * .012
    m = S(6.2, 6.5) - S(10.1, 10.4); motor = (tone(182 + 14 * np.sin(t * 9)) + .6 * tone(366)) * .05 * m + norm(band(900, 3200)) * .04 * m
    f = S(20.8, 21) - S(23, 23.2); motor += (tone(150) + .5 * tone(301)) * .05 * f
    x = wind + roar * .55 + whine + motor
    def hit(a, d, lo, hi, v): return norm(band(lo, hi)) * v * np.where(t > a, np.exp(-(t - a) / d), 0) * np.clip((t - a) * 400, 0, 1)
    x += hit(10.3, .07, 60, 700, .5) + hit(13.1, .30, 700, 3600, .55) + hit(13.12, .22, 30, 120, 1.0) + hit(15.4, .16, 35, 160, .7) + hit(23.2, .06, 70, 800, .35)
    x += norm(band(60, 420)) * .28 * (S(13.1, 13.4) - S(16, 20.1))
    fan = S(22, 25.5); x += (tone(60 + 330 * fan) + .5 * tone(120 + 660 * fan)) * .035 * fan + norm(band(400, 1800)) * .12 * fan
    return x * np.clip(t / .5, 0, 1) * np.clip((28 - t) / 1.2, 0, 1)
x = np.stack([side(0), side(1.4)], 1); x = np.tanh(x / np.abs(x).max() * 1.6); wavfile.write(sys.argv[1], R, (x / np.abs(x).max() * .85 * 32767).astype(np.int16))
