#!/usr/bin/env python3
"""Channel width of Lemon Creek above the gauge on the 2017 Wayback image (summer foliage; date of capture not read): width at half height of red + blue brightness, straight
across a centre line traced by hand every 5 m: measure.py > measure.txt"""
import os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); R = 0.597164 * np.cos(np.radians(58.39)); day = "2017-06-14"
L = {0: (2.0, [(30, 830), (105, 850), (165, 880), (235, 893), (320, 885), (375, 855), (430, 780), (480, 720), (540, 640), (590, 610), (597, 540), (580, 470), (570, 420), (570, 380), (610, 310), (670, 265), (750, 190), (785, 110), (830, 75), (878, 15)]),
     1000: (2.42, [(45, 1040), (60, 985), (135, 940), (205, 905), (275, 870), (305, 815), (325, 740), (325, 680), (335, 620), (318, 585), (345, 540), (385, 500), (480, 400), (490, 350), (520, 325), (690, 345), (750, 290), (780, 190), (768, 90), (870, 65), (990, 60)]),
     2600: (2.0, [(10, 115), (45, 150), (110, 135), (240, 105), (340, 105), (420, 122), (540, 118), (650, 170), (720, 185), (800, 225), (850, 240), (890, 290), (940, 300), (1020, 315), (1090, 290), (1160, 262), (1240, 235), (1290, 225)])}
A = []
for a, (k, p) in L.items():
    im = Image.open(f"{H}/w{a}_{day}.png"); v = np.asarray(im).astype(float); q = nd.gaussian_filter((v[..., 0] + v[..., 2]) / 2, 1.5); p = np.array(p) * k
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.arange(0, c[-1], 5 / R); x, y = np.interp(s, c, p[:, 0]), np.interp(s, c, p[:, 1]); tx, ty = np.gradient(nd.gaussian_filter1d(x, 3)), np.gradient(nd.gaussian_filter1d(y, 3)); n = np.hypot(tx, ty); nx, ny = -ty / n, tx / n
    D = np.arange(-40 / R, 40 / R, .5); W = []; d = ImageDraw.Draw(im)
    for i in range(len(s)):
        f = nd.map_coordinates(q, [y[i] + D * ny[i], x[i] + D * nx[i]], order=1, mode="nearest"); near = np.abs(D) * R < 14; j = np.where(near)[0][np.argmax(f[near])]; base = np.percentile(f, 30)
        if f[j] - base < 35: continue
        on = f > base + .5 * (f[j] - base); lo = j - np.argmin(on[j::-1]) if not on[:j + 1].all() else 0; hi = j + np.argmin(on[j:]) if not on[j:].all() else len(D) - 1; w = (hi - lo) * .5 * R
        if lo == 0 or hi == len(D) - 1: continue
        W.append(w); d.line([x[i] + D[lo] * nx[i], y[i] + D[lo] * ny[i], x[i] + D[hi] * nx[i], y[i] + D[hi] * ny[i]], fill="red")
    im.resize((im.size[0] // 2, im.size[1] // 2)).save(f"/tmp/claude-598/tr_{a}.png"); W = np.array(W); A += [(a, w) for w in W]
    print(f"from {a} m: {len(W)} of {len(s)} sections, width median {np.median(W):.1f} m, middle half {np.percentile(W, 25):.1f}-{np.percentile(W, 75):.1f}, mean {W.mean():.1f}")
w = np.array([x[1] for x in A]); print(f"all: median {np.median(w):.1f}, mean {w.mean():.1f} m; the model has 16 m")
