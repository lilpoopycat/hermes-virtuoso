#!/usr/bin/env python3
"""
HERMES VIRTUOSO — ASCII Music Video Generator
Commemorative audio-reactive ASCII video for the Hermes Virtuoso platform.
"""

import os, sys, math, random, time, wave, tempfile, subprocess, argparse
import multiprocessing
import platform
import numpy as np
from numpy.fft import rfft, rfftfreq
from PIL import Image, ImageDraw, ImageFont
from scipy import signal
from concurrent.futures import ProcessPoolExecutor, as_completed

# ═══════════════════════════════════════════════════════════════════════
# GLOBALS (set by main)
# ═══════════════════════════════════════════════════════════════════════
VW, VH, FPS = 1920, 1080, 24
N_WORKERS = 4
FONT_PATH = None
AUDIO_PATH = None
OUTPUT_PATH = None

# ═══════════════════════════════════════════════════════════════════════
# PALETTES
# ═══════════════════════════════════════════════════════════════════════
PAL_DEFAULT  = " .`\'-:;!><=+*^~?/|(){}[]#&$@%"
PAL_DENSE    = " .:;+=xX$#@\u2588"
PAL_BLOCKS   = " \u2591\u2592\u2593\u2588\u2584\u2580\u2590\u258c"
PAL_STARS    = " \u00b7\u2727\u2726\u2729\u2728\u2605\u2736\u2733\u2738"
PAL_DOTS     = " \u22c5\u2218\u2219\u2022\u25c9\u25ce\u25c6\u2726\u2605"
PAL_RUNE     = " .\u16a0\u16a2\u16a6\u16b1\u16b7\u16c1\u16c7\u16d2\u16d6\u16da\u16de\u16df"
PAL_GREEK    = " \u03b1\u03b2\u03b3\u03b4\u03b5\u03b6\u03b7\u03b8\u03b9\u03ba\u03bb\u03bc"
PAL_CIRCUIT  = " .\u00b7\u2500\u2502\u250c\u2510\u2514\u2518\u253c\u25cb\u25cf\u25a1\u25a0"
PAL_MUSIC    = " \u266a\u266b\u266c\u2669\u266d\u266e\u266f\u25cb\u25cf"
PAL_HERMES   = " .\u00b7~=\u2248\u221e\u26a1\u263f\u2726\u2605\u2295\u25ca\u25c6"
PAL_MINIMAL  = " .:-=+#@"
PAL_BINARY   = " \u2588"

# ═══════════════════════════════════════════════════════════════════════
# HARDWARE DETECTION
# ═══════════════════════════════════════════════════════════════════════
def detect_hardware():
    cpu = multiprocessing.cpu_count()
    workers = max(1, cpu - 1) if cpu >= 4 else max(1, cpu)
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal"):
                    mem_gb = int(line.split()[1]) * 1024 / (1024**3)
                    break
    except: mem_gb = 8.0
    workers = min(workers, int(mem_gb * 0.6 * 1024 / 150))
    return {"cpu": cpu, "workers": max(1, workers), "mem_gb": mem_gb}

# ═══════════════════════════════════════════════════════════════════════
# FONT DETECTION
# ═══════════════════════════════════════════════════════════════════════
def find_font():
    prefs = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
        "/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf",
    ]
    for p in prefs:
        if os.path.exists(p): return p
    # Fallback: search
    for root, dirs, files in os.walk("/usr/share/fonts"):
        for f in files:
            if "mono" in f.lower() and f.endswith(".ttf"):
                return os.path.join(root, f)
    raise FileNotFoundError("No monospace font found")

# ═══════════════════════════════════════════════════════════════════════
# AUDIO ANALYSIS
# ═══════════════════════════════════════════════════════════════════════
def analyze_audio(path, fps=24):
    log("Analyzing audio...")
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-i", path, "-ac", "1", "-ar", "22050",
                    "-sample_fmt", "s16", tmp], capture_output=True, check=True)
    with wave.open(tmp) as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    os.remove(tmp)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    duration = len(samples) / sr
    n_frames = int(duration * fps)
    hop = sr // fps
    win = hop * 2
    window = np.hanning(win)
    freqs = rfftfreq(win, 1.0 / sr)

    bands = {
        "sub":  (freqs >= 20)  & (freqs < 80),
        "bass": (freqs >= 80)  & (freqs < 250),
        "lomid":(freqs >= 250) & (freqs < 500),
        "mid":  (freqs >= 500) & (freqs < 2000),
        "himid":(freqs >= 2000)& (freqs < 6000),
        "hi":   (freqs >= 6000),
    }

    features = {k: np.zeros(n_frames, dtype=np.float32) for k in
                ["rms","sub","bass","lomid","mid","himid","hi",
                 "cent","flat","flux","sub_r","bass_r","lomid_r",
                 "mid_r","himid_r","hi_r","cent_d","beat","bdecay"]}

    prev_mag = None
    for fi in range(n_frames):
        start = fi * hop
        end = start + win
        if end > len(samples): break
        chunk = samples[start:end] * window
        mag = np.abs(rfft(chunk))
        features["rms"][fi] = np.sqrt(np.mean(chunk**2))
        total = 0
        for bk, bm in bands.items():
            v = np.sqrt(np.mean(mag[bm]**2)) if bm.any() else 0
            features[bk][fi] = v
            total += v
        if total > 0:
            for bk in bands:
                features[bk+"_r"][fi] = features[bk][fi] / total
        wf_sum = mag.sum()
        features["cent"][fi] = np.sum(freqs * mag) / (wf_sum + 1e-10)
        gm = np.exp(np.mean(np.log(mag + 1e-10)))
        features["flat"][fi] = gm / (mag.mean() + 1e-10)
        if prev_mag is not None:
            features["flux"][fi] = np.sum(np.maximum(0, mag - prev_mag))
        prev_mag = mag.copy()

    # Beat detection
    flux_s = np.convolve(features["flux"], np.ones(5)/5, mode="same")
    peaks, _ = signal.find_peaks(flux_s, height=0.15, distance=fps//5, prominence=0.05)
    for p in peaks:
        if p < n_frames: features["beat"][p] = 1.0
        for d in range(fps // 2):
            if p + d < n_frames:
                features["bdecay"][p+d] = max(features["bdecay"][p+d],
                                               math.exp(-d * 2.5 / (fps//2)))

    # EMA smoothing
    def ema(arr, alpha):
        out = np.empty_like(arr); out[0] = arr[0]
        for i in range(1, len(arr)):
            out[i] = alpha * arr[i] + (1 - alpha) * out[i-1]
        return out
    for k in ["cent","flat","cent_d"]+[b+"_r" for b in bands]:
        features[k] = ema(features[k], 0.12)
    for k in ["rms","flux"]+list(bands.keys()):
        features[k] = ema(features[k], 0.3)

    # Normalize
    for k in features:
        a = features[k]
        lo, hi = a.min(), a.max()
        if hi - lo > 0: features[k] = (a - lo) / (hi - lo)

    features["_n_frames"] = n_frames
    features["_duration"] = duration
    features["_sr"] = sr
    log(f"  {n_frames} frames, {duration:.1f}s, {len(peaks)} beats detected")
    return features

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ═══════════════════════════════════════════════════════════════════════
# COLOR UTILITIES
# ═══════════════════════════════════════════════════════════════════════
def hsv2rgb(h, s, v):
    h = h % 1.0
    c = v * s; x = c * (1 - np.abs((h*6) % 2 - 1)); m = v - c
    r = np.zeros_like(h); g = np.zeros_like(h); b = np.zeros_like(h)
    for lo, hi, rv, gv, bv in [(0,1,'c','x',0),(1,2,'x','c',0),(2,3,0,'c','x'),
                                (3,4,0,'x','c'),(4,5,'x',0,'c'),(5,6,'c',0,'x')]:
        mask = (h*6 >= lo) & (h*6 < hi)
        for ch_arr, val in [(r,rv),(g,gv),(b,bv)]:
            if val == 'c': ch_arr[mask] = c[mask]
            elif val == 'x': ch_arr[mask] = x[mask]
    R = np.clip((r+m)*255, 0, 255).astype(np.uint8)
    G = np.clip((g+m)*255, 0, 255).astype(np.uint8)
    B = np.clip((b+m)*255, 0, 255).astype(np.uint8)
    return R, G, B

def hsv2rgb_scalar(h, s, v):
    h = h % 1.0; c = v*s; x = c*(1-abs((h*6)%2-1)); m = v-c
    if h*6<1: r,g,b=c,x,0
    elif h*6<2: r,g,b=x,c,0
    elif h*6<3: r,g,b=0,c,x
    elif h*6<4: r,g,b=0,x,c
    elif h*6<5: r,g,b=x,0,c
    else: r,g,b=c,0,x
    return (int((r+m)*255), int((g+m)*255), int((b+m)*255))

def mkc(R, G, B, rows, cols):
    o = np.zeros((rows, cols, 3), dtype=np.uint8)
    o[:,:,0] = R; o[:,:,1] = G; o[:,:,2] = B
    return o

def val2char(v, mask, pal):
    n = len(pal); idx = np.clip((v * n).astype(int), 0, n-1)
    out = np.full(v.shape, " ", dtype="U1")
    for i, ch in enumerate(pal):
        out[mask & (idx == i)] = ch
    return out

def stamp(ch, co, text, row, col, color=(255,255,255)):
    for i, c in enumerate(text):
        cc = col + i
        if 0 <= row < ch.shape[0] and 0 <= cc < ch.shape[1]:
            ch[row, cc] = c; co[row, cc] = color

# ═══════════════════════════════════════════════════════════════════════
# GRID SYSTEM
# ═══════════════════════════════════════════════════════════════════════
all_chars = set()
for pal in [PAL_DEFAULT, PAL_DENSE, PAL_BLOCKS, PAL_STARS, PAL_DOTS, PAL_RUNE,
            PAL_GREEK, PAL_CIRCUIT, PAL_MUSIC, PAL_HERMES, PAL_MINIMAL]:
    all_chars.update(pal)
all_chars.update("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,-:;!?/|&+*#@$%^~<>=(){}[]\u2665\u266a\u266b")
all_chars.discard(" ")

class GridLayer:
    def __init__(self, font_path, font_size):
        self.font = ImageFont.truetype(font_path, font_size)
        asc, desc = self.font.getmetrics()
        bbox = self.font.getbbox("M")
        self.cw = bbox[2] - bbox[0]
        self.ch = asc + desc
        self.cols = VW // self.cw
        self.rows = VH // self.ch
        self.ox = (VW - self.cols * self.cw) // 2
        self.oy = (VH - self.rows * self.ch) // 2
        self.rr = np.arange(self.rows, dtype=np.float32)[:, None]
        self.cc = np.arange(self.cols, dtype=np.float32)[None, :]
        cx, cy = self.cols / 2.0, self.rows / 2.0
        asp = self.cw / self.ch
        self.dx = self.cc - cx
        self.dy = (self.rr - cy) * asp
        self.dist = np.sqrt(self.dx**2 + self.dy**2)
        self.angle = np.arctan2(self.dy, self.dx)
        self.dx_n = (self.cc - cx) / max(self.cols, 1)
        self.dy_n = (self.rr - cy) / max(self.rows, 1) * asp
        self.dist_n = np.sqrt(self.dx_n**2 + self.dy_n**2)
        # Pre-rasterize bitmaps
        self.bm = {}
        for c in all_chars:
            try:
                img = Image.new("L", (self.cw, self.ch), 0)
                ImageDraw.Draw(img).text((0, 0), c, fill=255, font=self.font)
                arr = np.array(img, dtype=np.float32) / 255.0
                if arr.max() > 0:
                    self.bm[c] = arr
            except: pass

    def render(self, chars, colors, canvas=None):
        if canvas is None:
            canvas = np.zeros((VH, VW, 3), dtype=np.uint8)
        for row in range(self.rows):
            y = self.oy + row * self.ch
            if y + self.ch > VH: break
            for col in range(self.cols):
                c = chars[row, col]
                if c == " " or c not in self.bm: continue
                x = self.ox + col * self.cw
                if x + self.cw > VW: break
                a = self.bm[c]
                canvas[y:y+self.ch, x:x+self.cw] = np.maximum(
                    canvas[y:y+self.ch, x:x+self.cw],
                    (a[:, :, None] * colors[row, col]).astype(np.uint8))
        return canvas

class Renderer:
    def __init__(self):
        self.grids = {}
        self.S = {}
    def get_grid(self, key):
        if key not in self.grids:
            sizes = {"xs": 8, "sm": 10, "md": 16, "lg": 20, "xl": 24, "xxl": 40}
            self.grids[key] = GridLayer(FONT_PATH, sizes[key])
        return self.grids[key]

# ═══════════════════════════════════════════════════════════════════════
# RENDER HELPERS
# ═══════════════════════════════════════════════════════════════════════
def _render_vf(r, grid_key, val_fn, hue_fn, pal, f, t, S, sat=0.8, threshold=0.03):
    g = r.get_grid(grid_key)
    val = np.clip(val_fn(g, f, t, S), 0, 1)
    mask = val > threshold
    ch = val2char(val, mask, pal)
    if callable(hue_fn):
        h = hue_fn(g, f, t, S) % 1.0
    else:
        h = np.full((g.rows, g.cols), float(hue_fn), dtype=np.float32)
    h = np.broadcast_to(h, (g.rows, g.cols)).copy()
    R, G, B = hsv2rgb(h, np.full_like(val, sat), val)
    co = mkc(R, G, B, g.rows, g.cols)
    return g.render(ch, co)

def blend_canvas(base, top, mode="screen", opacity=1.0):
    af = base.astype(np.float32) / 255.0
    bf = top.astype(np.float32) / 255.0
    modes = {
        "screen":    lambda a, b: 1-(1-a)*(1-b),
        "add":       lambda a, b: np.clip(a+b, 0, 1),
        "difference":lambda a, b: np.abs(a-b),
        "exclusion": lambda a, b: a+b-2*a*b,
        "multiply":  lambda a, b: a*b,
        "normal":    lambda a, b: b,
    }
    result = modes.get(mode, modes["screen"])(af, bf)
    if opacity < 1.0:
        result = af * (1-opacity) + result * opacity
    return np.clip(result * 255, 0, 255).astype(np.uint8)

def tonemap(canvas, gamma=0.75):
    f = canvas.astype(np.float32)
    sub = f[::4, ::4]
    lo = np.percentile(sub, 1)
    hi = np.percentile(sub, 99.5)
    if hi - lo < 10: hi = lo + 10
    f = np.clip((f - lo) / (hi - lo), 0, 1)
    np.power(f, gamma, out=f)
    return np.clip(f * 253 + 2, 0, 255).astype(np.uint8)


# ═══════════════════════════════════════════════════════════════════════
# SHADERS
# ═══════════════════════════════════════════════════════════════════════
_vig_cache = {}
def sh_vignette(c, s=0.22):
    k = (c.shape[0], c.shape[1], round(s, 2))
    if k not in _vig_cache:
        h, w = c.shape[:2]
        Y = np.linspace(-1,1,h)[:,None]; X = np.linspace(-1,1,w)[None,:]
        _vig_cache[k] = np.clip(1.0-np.sqrt(X**2+Y**2)*s, 0.15, 1).astype(np.float32)
    return np.clip(c * _vig_cache[k][:,:,None], 0, 255).astype(np.uint8)

def sh_bloom(c, thr=130):
    sm = c[::4, ::4].astype(np.float32)
    br = np.where(sm > thr, sm, 0)
    for _ in range(3):
        p = np.pad(br, ((1,1),(1,1),(0,0)), mode="edge")
        br = (p[:-2,:-2]+p[:-2,1:-1]+p[:-2,2:]+p[1:-1,:-2]+p[1:-1,1:-1]+
              p[1:-1,2:]+p[2:,:-2]+p[2:,1:-1]+p[2:,2:]) / 9.0
    bl = np.repeat(np.repeat(br, 4, axis=0), 4, axis=1)[:c.shape[0], :c.shape[1]]
    return np.clip(c.astype(np.float32) + bl * 0.5, 0, 255).astype(np.uint8)

def sh_grain(c, amt=10):
    noise = np.random.randint(-amt,amt+1,(c.shape[0]//2,c.shape[1]//2,1),dtype=np.int16)
    noise = np.repeat(np.repeat(noise,2,axis=0),2,axis=1)[:c.shape[0],:c.shape[1]]
    return np.clip(c.astype(np.int16)+noise, 0, 255).astype(np.uint8)

def sh_chromatic(c, amt=3):
    if amt < 1: return c
    a = int(amt); o = c.copy()
    o[:,a:,0] = c[:,:-a,0]; o[:,:-a,2] = c[:,a:,2]
    return o

def sh_scanlines(c, intensity=0.08, spacing=3):
    m = np.ones(c.shape[0], dtype=np.float32); m[::spacing] = 1.0 - intensity
    return np.clip(c * m[:,None,None], 0, 255).astype(np.uint8)

def sh_color_grade(c, tint):
    o = c.astype(np.float32)
    o[:,:,0] *= tint[0]; o[:,:,1] *= tint[1]; o[:,:,2] *= tint[2]
    return np.clip(o, 0, 255).astype(np.uint8)

def sh_color_wobble(c, t, amt=0.3):
    o = c.astype(np.float32)
    o[:,:,0] *= 1.0+amt*math.sin(t*5.0)
    o[:,:,1] *= 1.0+amt*math.sin(t*5.0+2.09)
    o[:,:,2] *= 1.0+amt*math.sin(t*5.0+4.19)
    return np.clip(o, 0, 255).astype(np.uint8)

_crt_cache = {}
def sh_crt(c, strength=0.05):
    k = (c.shape[0], c.shape[1], round(strength,3))
    if k not in _crt_cache:
        h, w = c.shape[:2]; cy, cx = h/2, w/2
        Y = np.arange(h, dtype=np.float32)[:,None]; X = np.arange(w, dtype=np.float32)[None,:]
        ny = (Y-cy)/cy; nx = (X-cx)/cx; r2 = nx**2+ny**2
        factor = 1+strength*r2
        sx = np.clip((nx*factor*cx+cx),0,w-1).astype(np.int32)
        sy = np.clip((ny*factor*cy+cy),0,h-1).astype(np.int32)
        _crt_cache[k] = (sy, sx)
    sy, sx = _crt_cache[k]
    return c[sy, sx]

def sh_soft_focus(c, strength=0.3):
    sm = c[::2,::2].astype(np.float32)
    p = np.pad(sm,((1,1),(1,1),(0,0)),mode="edge")
    bl = (p[:-2,:-2]+p[:-2,1:-1]+p[:-2,2:]+p[1:-1,:-2]+p[1:-1,1:-1]+
          p[1:-1,2:]+p[2:,:-2]+p[2:,1:-1]+p[2:,2:]) / 9.0
    bl = np.repeat(np.repeat(bl,2,axis=0),2,axis=1)[:c.shape[0],:c.shape[1]]
    return np.clip(c*(1-strength)+bl*strength, 0, 255).astype(np.uint8)

def sh_edge_glow(c, hue=0.5):
    gray = c.astype(np.float32).mean(axis=2)
    gx = np.abs(gray[:,2:]-gray[:,:-2]); gy = np.abs(gray[2:,:]-gray[:-2,:])
    ex = np.zeros_like(gray); ey = np.zeros_like(gray)
    ex[:,1:-1] = gx; ey[1:-1,:] = gy
    edge = np.clip((ex+ey)/255*2, 0, 1)
    R, G, B = hsv2rgb(np.full_like(edge, hue), np.full_like(edge, 0.8), edge*0.5)
    out = c.astype(np.int16).copy()
    out[:,:,0] = np.clip(out[:,:,0]+R.astype(np.int16), 0, 255)
    out[:,:,1] = np.clip(out[:,:,1]+G.astype(np.int16), 0, 255)
    out[:,:,2] = np.clip(out[:,:,2]+B.astype(np.int16), 0, 255)
    return out.astype(np.uint8)

def sh_posterize(c, levels=4):
    step = 256.0/levels
    return (np.floor(c.astype(np.float32)/step)*step).astype(np.uint8)

def sh_kaleidoscope(c, folds=6):
    h, w = c.shape[:2]; cy, cx = h//2, w//2
    Y = np.arange(h, dtype=np.float32)[:,None]-cy
    X = np.arange(w, dtype=np.float32)[None,:]-cx
    angle = np.arctan2(Y, X); dist = np.sqrt(X**2+Y**2)
    wedge = 2*np.pi/folds
    folded_angle = np.abs((angle % wedge)-wedge/2)
    ny = np.clip((cy+dist*np.sin(folded_angle)).astype(int), 0, h-1)
    nx = np.clip((cx+dist*np.cos(folded_angle)).astype(int), 0, w-1)
    return c[ny, nx]

class ShaderChain:
    def __init__(self):
        self.steps = []
    def add(self, name, **kwargs):
        self.steps.append((name, kwargs)); return self
    def apply(self, canvas, f=None, t=0):
        if f is None: f = {}
        bd = f.get("bdecay", 0); rms = f.get("rms", 0.3)
        for name, kw in self.steps:
            if name == "bloom": canvas = sh_bloom(canvas, kw.get("thr", 130))
            elif name == "vignette": canvas = sh_vignette(canvas, kw.get("s", 0.22))
            elif name == "grain": canvas = sh_grain(canvas, int(kw.get("amt",10)*(0.5+rms*0.8)))
            elif name == "chromatic": canvas = sh_chromatic(canvas, max(1,int(kw.get("amt",3)*(0.4+bd*0.8))))
            elif name == "scanlines": canvas = sh_scanlines(canvas, kw.get("intensity",0.08))
            elif name == "color_grade": canvas = sh_color_grade(canvas, kw.get("tint",(1,1,1)))
            elif name == "color_wobble": canvas = sh_color_wobble(canvas, t, kw.get("amt",0.3)*(0.5+rms*0.8))
            elif name == "crt": canvas = sh_crt(canvas, kw.get("strength",0.05))
            elif name == "soft_focus": canvas = sh_soft_focus(canvas, kw.get("strength",0.3))
            elif name == "edge_glow": canvas = sh_edge_glow(canvas, kw.get("hue",0.5))
            elif name == "posterize": canvas = sh_posterize(canvas, kw.get("levels",4))
            elif name == "kaleidoscope": canvas = sh_kaleidoscope(canvas.copy(), kw.get("folds",6))
        return canvas

# ═══════════════════════════════════════════════════════════════════════
# FEEDBACK BUFFER
# ═══════════════════════════════════════════════════════════════════════
class FeedbackBuffer:
    def __init__(self):
        self.buf = None
    def apply(self, canvas, decay=0.85, blend_mode="screen", opacity=0.5,
              transform=None, transform_amt=0.02, hue_shift=0.0):
        if self.buf is None:
            self.buf = canvas.astype(np.float32) / 255.0
            return canvas
        self.buf *= decay
        if transform == "zoom":
            h, w = self.buf.shape[:2]
            m = max(1, int(h*transform_amt)); n = max(1, int(w*transform_amt))
            cropped = self.buf[m:-m or None, n:-n or None]
            if cropped.shape[0] > 0 and cropped.shape[1] > 0:
                self.buf = np.array(Image.fromarray(
                    np.clip(cropped*255,0,255).astype(np.uint8)
                ).resize((w,h), Image.NEAREST)).astype(np.float32)/255.0
        result = blend_canvas(canvas, np.clip(self.buf*255,0,255).astype(np.uint8),
                              blend_mode, opacity)
        self.buf = result.astype(np.float32) / 255.0
        return result


# ═══════════════════════════════════════════════════════════════════════
# VALUE FIELD GENERATORS
# ═══════════════════════════════════════════════════════════════════════
def _hash2d(ix, iy):
    n = ix * 374761393 + iy * 668265263
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0x7fffffff).astype(np.float32) / 0x7fffffff

def _smootherstep(t):
    t = np.clip(t, 0, 1)
    return t*t*t*(t*(t*6-15)+10)

def _value_noise_2d(x, y):
    ix = np.floor(x).astype(np.int64); iy = np.floor(y).astype(np.int64)
    fx = _smootherstep(x - ix); fy = _smootherstep(y - iy)
    n00 = _hash2d(ix, iy); n10 = _hash2d(ix+1, iy)
    n01 = _hash2d(ix, iy+1); n11 = _hash2d(ix+1, iy+1)
    nx0 = n00*(1-fx)+n10*fx; nx1 = n01*(1-fx)+n11*fx
    return nx0*(1-fy)+nx1*fy

def vf_glow(g, f, t, S, spread=2.0):
    return np.clip(0.6*np.exp(-g.dist_n*spread)*(0.5+f.get("rms",0.3)*2+np.sin(t*1.2)*0.2), 0, 0.9)

def vf_fbm(g, f, t, S, octaves=5, freq=0.06, speed=0.2, bri=0.8):
    val = np.zeros((g.rows, g.cols), dtype=np.float32)
    amp = 1.0; fx = freq; fy = freq * 0.85
    for i in range(octaves):
        phase = t*speed*(1+i*0.3)
        val = val + _value_noise_2d(g.cc*fx+phase+i*17.3, g.rr*fy-phase*0.6+i*31.7)*amp
        amp *= 0.5; fx *= 2.0; fy *= 2.0
    max_amp = (1-0.5**octaves)/0.5
    return np.clip(val/max_amp*bri*(0.6+f.get("rms",0.3)*0.6), 0, 1)

def vf_domain_warp(g, f, t, S, warp_strength=15.0, freq=0.06, speed=0.2):
    wx = _value_noise_2d(g.cc*freq*1.3+t*speed, g.rr*freq+7.1)
    wy = _value_noise_2d(g.cc*freq+t*speed*0.7+3.2, g.rr*freq*1.1-11.8)
    wx = (wx-0.5)*warp_strength*(0.5+f.get("rms",0.3)*1.0)
    wy = (wy-0.5)*warp_strength*(0.5+f.get("bass",0.3)*0.8)
    warped_cc = g.cc + wx; warped_rr = g.rr + wy
    val = np.zeros((g.rows, g.cols), dtype=np.float32)
    amp = 1.0; fx2 = freq*0.8; fy2 = freq*0.7
    for i in range(4):
        val = val + _value_noise_2d(warped_cc*fx2+t*speed*0.5+i*13.7,
                                     warped_rr*fy2-t*speed*0.3+i*27.3)*amp
        amp *= 0.5; fx2 *= 2.0; fy2 *= 2.0
    return np.clip(val/1.875*0.8, 0, 1)

def vf_rings(g, f, t, S, n_base=6, spacing_base=4):
    n = int(n_base + f.get("sub_r",0.3)*25 + f.get("bass",0.3)*10)
    sp = spacing_base + f.get("bass_r",0.3)*7 + f.get("rms",0.3)*3
    val = np.zeros((g.rows, g.cols), dtype=np.float32)
    for ri in range(n):
        rad = (ri+1)*sp + f.get("bdecay",0)*15
        wobble = f.get("mid_r",0.3)*5*np.sin(g.angle*3+t*4)
        rd = np.abs(g.dist-rad-wobble)
        th = 1+f.get("sub",0.3)*3
        val = np.maximum(val, np.clip((1-rd/th)*(0.4+f.get("bass",0.3)*0.8), 0, 1))
    return val

def vf_spiral(g, f, t, S, n_arms=3, tightness=2.5):
    val = np.zeros((g.rows, g.cols), dtype=np.float32)
    for ai in range(n_arms):
        offset = ai*2*np.pi/n_arms
        log_r = np.log(g.dist+1)*tightness
        arm_phase = g.angle+offset-log_r+t*0.8
        arm_val = np.clip(np.cos(arm_phase*n_arms)*0.6+0.2, 0, 1)
        arm_val *= (0.4+f.get("rms",0.3)*0.6)*np.clip(1-g.dist_n*0.5, 0.2, 1)
        val = np.maximum(val, arm_val)
    return val

def vf_vortex(g, f, t, S, twist=3.0):
    twisted = g.angle + g.dist_n*twist*np.sin(t*0.5)
    val = np.sin(twisted*4-t*2)*0.5+0.5
    return np.clip(val*(0.5+f.get("bass",0.3)*0.8), 0, 1)

def vf_tunnel(g, f, t, S, speed=3.0, complexity=6):
    tunnel_d = 1.0/(g.dist_n+0.1)
    v1 = np.sin(tunnel_d*2-t*speed)*0.45+0.55
    v2 = np.sin(g.angle*complexity+tunnel_d*1.5-t*2)*0.35+0.55
    return np.clip(v1*0.5+v2*0.5, 0, 1)

def vf_smooth_noise(g, f, t, S, octaves=3, bri=0.5):
    val = np.zeros((g.rows, g.cols), dtype=np.float32)
    for i in range(octaves):
        freq=0.05*(2**i); amp=0.5/(i+1); phase=t*(0.3+i*0.2)
        val = val + np.sin(g.cc*freq+phase)*np.cos(g.rr*freq*0.7-phase*0.5)*amp
    return np.clip(val*0.5+0.5, 0, 1)*bri

def vf_noise_static(g, f, t, S, density=0.4):
    return np.random.random((g.rows, g.cols)).astype(np.float32)*density*(0.5+f.get("rms",0.3)*0.5)

def vf_reaction_diffusion(g, f, t, S, feed=0.055, kill=0.062, steps=8):
    key = "rd"
    if key+"_a" not in S:
        A = np.ones((g.rows, g.cols), dtype=np.float32)
        B = np.zeros((g.rows, g.cols), dtype=np.float32)
        rng = np.random.RandomState(42)
        for _ in range(max(3, g.rows*g.cols//200)):
            r, c = rng.randint(2,g.rows-2), rng.randint(2,g.cols-2)
            B[r-1:r+2, c-1:c+2] = 1.0
        S[key+"_a"] = A; S[key+"_b"] = B
    A = S[key+"_a"]; B = S[key+"_b"]
    f_mod = feed + f.get("bass",0.3)*0.003
    k_mod = kill + f.get("hi_r",0.3)*0.002
    for _ in range(steps):
        pA = np.pad(A,1,mode="wrap"); pB = np.pad(B,1,mode="wrap")
        lapA = (pA[:-2,1:-1]+pA[2:,1:-1]+pA[1:-1,:-2]+pA[1:-1,2:])*0.2 +                (pA[:-2,:-2]+pA[:-2,2:]+pA[2:,:-2]+pA[2:,2:])*0.05 - A*1.0
        lapB = (pB[:-2,1:-1]+pB[2:,1:-1]+pB[1:-1,:-2]+pB[1:-1,2:])*0.2 +                (pB[:-2,:-2]+pB[:-2,2:]+pB[2:,:-2]+pB[2:,2:])*0.05 - B*1.0
        ABB = A*B*B
        A = np.clip(A+(1.0*lapA-ABB+f_mod*(1-A)), 0, 1)
        B = np.clip(B+(0.5*lapB+ABB-(f_mod+k_mod)*B), 0, 1)
    S[key+"_a"] = A; S[key+"_b"] = B
    return np.clip(B*2.0, 0, 1)

# ═══════════════════════════════════════════════════════════════════════
# HUE FIELD GENERATORS
# ═══════════════════════════════════════════════════════════════════════
def hf_fixed(hue):
    def fn(g, f, t, S): return np.full((g.rows, g.cols), hue, dtype=np.float32)
    return fn

def hf_angle(offset=0.0):
    def fn(g, f, t, S): return (g.angle/(2*np.pi)+offset+t*0.05) % 1.0
    return fn

def hf_distance(base=0.5, scale=0.02):
    def fn(g, f, t, S): return (base+g.dist*scale+t*0.03) % 1.0
    return fn

def hf_time_cycle(speed=0.1):
    def fn(g, f, t, S): return np.full((g.rows, g.cols), (t*speed)%1.0, dtype=np.float32)
    return fn


# ═══════════════════════════════════════════════════════════════════════
# SCENE FUNCTIONS (all module-level for pickling)
# ═══════════════════════════════════════════════════════════════════════

def fx_genesis(r, f, t, S):
    """Scene 1: Title reveal — center glow expanding, HERMES VIRTUOSO text."""
    g = r.get_grid("md")
    progress = min(t / 10.0, 1.0)
    # Center glow expanding
    spread = max(0.3, 4.0 - progress * 3.5)
    glow = np.clip(0.8 * np.exp(-g.dist_n * spread) * (0.5 + f.get("rms",0.3)*2), 0, 0.95)
    # Music note background
    bg_val = vf_smooth_noise(g, f, t*0.5, S, octaves=2, bri=0.12)
    combined = np.clip(glow + bg_val, 0, 1)
    mask = combined > 0.03
    ch = val2char(combined, mask, PAL_MUSIC)
    h = np.full_like(combined, 0.08) + combined * 0.04  # warm amber
    R, G, B = hsv2rgb(h, np.full_like(combined, 0.85), combined)
    co = mkc(R, G, B, g.rows, g.cols)
    canvas = g.render(ch, co)
    # Title text (appears after 3s)
    if t > 3.0:
        text_alpha = min(1.0, (t - 3.0) / 2.0)
        g_text = r.get_grid("lg")
        ch_t = np.full((g_text.rows, g_text.cols), " ", dtype="U1")
        co_t = np.zeros((g_text.rows, g_text.cols, 3), dtype=np.uint8)
        title = "HERMES VIRTUOSO"
        sub = "AI Rhythm Section"
        v = int(text_alpha * 255)
        color = (v, int(v*0.85), int(v*0.5))
        stamp(ch_t, co_t, title, g_text.rows//2-1, (g_text.cols-len(title))//2, color)
        stamp(ch_t, co_t, sub, g_text.rows//2+1, (g_text.cols-len(sub))//2,
              (int(v*0.6), int(v*0.5), int(v*0.3)))
        canvas = blend_canvas(canvas, g_text.render(ch_t, co_t), "screen", 0.9)
    return canvas

def fx_workshop(r, f, t, S):
    """Scene 2: Organic flow — domain-warped fBM noise."""
    progress = min(t / 22.0, 1.0)
    warp_str = 5.0 + progress * 15.0
    canvas_bg = _render_vf(r, "sm",
        lambda g,f,t,S: vf_fbm(g,f,t,S, octaves=3, bri=0.2),
        hf_fixed(0.08), PAL_DENSE, f, t, S, sat=0.5)
    canvas_main = _render_vf(r, "md",
        lambda g,f,t,S: vf_domain_warp(g,f,t,S, warp_strength=warp_str),
        hf_distance(0.06, 0.015), PAL_DOTS, f, t, S, sat=0.75)
    return blend_canvas(canvas_bg, canvas_main, "screen", 0.85)

def fx_frequency(r, f, t, S):
    """Scene 3: Spectrum rings + rays + beat particles."""
    canvas_rings = _render_vf(r, "md",
        lambda g,f,t,S: vf_rings(g,f,t,S, n_base=8, spacing_base=3),
        hf_angle(0.0), PAL_BLOCKS, f, t, S, sat=0.85)
    # Rays on small grid
    def vf_rays(g, f, t, S):
        n = int(8 + f.get("hi_r",0.3)*25)
        return np.clip(np.cos(g.angle*n+t*3)*f.get("bdecay",0)*0.6*(1-g.dist_n), 0, 0.7)
    canvas_rays = _render_vf(r, "sm", vf_rays, hf_angle(0.3), PAL_STARS, f, t, S, sat=0.9)
    result = blend_canvas(canvas_rings, canvas_rays, "screen", 0.7)
    # Beat particles
    g = r.get_grid("sm")
    if "px" not in S: S["px"]=[]; S["py"]=[]; S["vx"]=[]; S["vy"]=[]; S["life"]=[]; S["pch"]=[]
    if f.get("beat",0) > 0.5:
        chars = list("*+#\u26a1\u2726\u2605")
        for _ in range(int(60+f.get("rms",0.3)*100)):
            ang=random.uniform(0,2*math.pi); sp=random.uniform(1,8)
            S["px"].append(float(g.cols//2)); S["py"].append(float(g.rows//2))
            S["vx"].append(math.cos(ang)*sp*2); S["vy"].append(math.sin(ang)*sp)
            S["life"].append(1.0); S["pch"].append(random.choice(chars))
    ch_p = np.full((g.rows,g.cols)," ",dtype="U1")
    co_p = np.zeros((g.rows,g.cols,3),dtype=np.uint8)
    i = 0
    while i < len(S.get("px",[])):
        S["px"][i] += S["vx"][i]; S["py"][i] += S["vy"][i]
        S["vy"][i] += 0.03; S["life"][i] -= 0.02
        if S["life"][i] <= 0:
            for k in ("px","py","vx","vy","life","pch"): S[k].pop(i)
        else:
            pr,pc = int(S["py"][i]),int(S["px"][i])
            if 0<=pr<g.rows and 0<=pc<g.cols:
                ch_p[pr,pc] = S["pch"][i]
                co_p[pr,pc] = hsv2rgb_scalar(0.08+(1-S["life"][i])*0.15, 0.95, S["life"][i])
            i += 1
    if len(S.get("px",[])) > 1000:
        for k in ("px","py","vx","vy","life","pch"): S[k] = S[k][-1000:]
    canvas_p = g.render(ch_p, co_p)
    result = blend_canvas(result, canvas_p, "add", 0.8)
    return result

def fx_datastream(r, f, t, S):
    """Scene 4: Matrix rain with music characters + tunnel."""
    g = r.get_grid("md")
    pal = PAL_MUSIC
    if "ry" not in S or len(S["ry"]) != g.cols:
        S["ry"] = np.random.uniform(-g.rows, g.rows, g.cols).astype(np.float32)
        S["rsp"] = np.random.uniform(0.3, 2.0, g.cols).astype(np.float32)
        S["rln"] = np.random.randint(8, 35, g.cols)
        S["rch"] = np.random.randint(1, len(pal), (g.rows, g.cols))
    speed = 0.6 + f.get("bass",0.3)*3
    if f.get("beat",0) > 0.5: speed *= 2.5
    S["ry"] += S["rsp"] * speed
    rst = (S["ry"] - S["rln"]) > g.rows
    S["ry"][rst] = np.random.uniform(-25, -2, rst.sum())
    ch = np.full((g.rows,g.cols), " ", dtype="U1")
    co = np.zeros((g.rows,g.cols,3), dtype=np.uint8)
    heads = S["ry"].astype(int)
    for c in range(g.cols):
        head = heads[c]
        for i in range(S["rln"][c]):
            row = head - i
            if 0 <= row < g.rows:
                fade = 1.0 - i/S["rln"][c]
                ch[row,c] = pal[S["rch"][row,c] % len(pal)]
                if i == 0:
                    v = int(min(255, fade*300))
                    co[row,c] = (v, int(v*0.85), int(v*0.4))
                else:
                    v = int(fade*240)
                    co[row,c] = (v, int(v*0.75), int(v*0.3))
    canvas_rain = g.render(ch, co)
    canvas_tunnel = _render_vf(r, "xs",
        lambda g,f,t,S: vf_tunnel(g,f,t,S, speed=5.0, complexity=10),
        hf_fixed(0.08), PAL_BLOCKS, f, t, S, sat=0.5)
    return blend_canvas(canvas_tunnel, canvas_rain, "screen", 0.85)

def fx_vortex(r, f, t, S):
    """Scene 5: Psychedelic peak — counter-rotating spirals + vortex."""
    progress = min(t / 20.0, 1.0)
    twist = 2.0 + progress * 5.0
    canvas_a = _render_vf(r, "sm",
        lambda g,f,t,S: vf_spiral(g,f,t*1.5,S, n_arms=3, tightness=2.5+progress*2),
        hf_angle(0.0), PAL_GREEK, f, t, S, sat=0.8)
    canvas_b = _render_vf(r, "md",
        lambda g,f,t,S: vf_vortex(g,f,t,S, twist=twist),
        hf_time_cycle(0.15), PAL_RUNE, f, t, S, sat=0.7)
    canvas_c = _render_vf(r, "lg",
        lambda g,f,t,S: vf_rings(g,f,t,S, n_base=6, spacing_base=4),
        hf_distance(0.3, 0.02), PAL_HERMES, f, t, S, sat=0.85)
    result = blend_canvas(canvas_a, canvas_b, "screen", 0.8)
    result = blend_canvas(result, canvas_c, "difference", 0.5)
    if f.get("bdecay",0) > 0.4:
        result = sh_kaleidoscope(result.copy(), folds=6)
    return result

def fx_machine(r, f, t, S):
    """Scene 6: The engine — reaction-diffusion consuming circuit geometry."""
    progress = min(t / 16.0, 1.0)
    # Circuit geometry fading
    def vf_circuit(g, f, t, S):
        v1 = np.sin(g.cc*0.15+t*0.5)*np.sin(g.rr*0.12-t*0.3)
        v2 = np.abs(np.sin(g.cc*0.08))*np.abs(np.sin(g.rr*0.08))
        return np.clip((v1*0.4+v2*0.6)*(0.6+f.get("rms",0.3)*0.6), 0, 1)*max(0.05, 1.0-progress*0.9)
    canvas_geo = _render_vf(r, "md", vf_circuit,
        hf_distance(0.55, 0.01), PAL_CIRCUIT, f, t, S, sat=0.7)
    # Reaction-diffusion growing
    def vf_rd_grow(g, f, t, S):
        return vf_reaction_diffusion(g, f, t, S, feed=0.037, kill=0.060, steps=6) * min(1.0, progress*1.5)
    canvas_rd = _render_vf(r, "sm", vf_rd_grow,
        hf_time_cycle(0.08), PAL_BLOCKS, f, t, S, sat=0.8)
    return blend_canvas(canvas_geo, canvas_rd, "exclusion", 0.75)

def fx_credits(r, f, t, S):
    """Scene 7: Finale — starfield + credits."""
    g = r.get_grid("sm")
    progress = min(t / 15.5, 1.0)
    # Starfield
    if "stars_x" not in S:
        n = 500; rng = np.random.RandomState(77)
        S["stars_x"] = (rng.rand(n)-0.5).astype(np.float32)
        S["stars_y"] = (rng.rand(n)-0.5).astype(np.float32)
        S["stars_z"] = rng.rand(n).astype(np.float32)
    speed = max(0.002, 0.015 * (1 - progress * 0.7))
    S["stars_z"] -= speed
    reset = S["stars_z"] <= 0.01
    S["stars_z"][reset] = np.random.uniform(0.5, 1.0, reset.sum()).astype(np.float32)
    S["stars_x"][reset] = (np.random.rand(reset.sum())-0.5).astype(np.float32)
    S["stars_y"][reset] = (np.random.rand(reset.sum())-0.5).astype(np.float32)
    ch_s = np.full((g.rows,g.cols), " ", dtype="U1")
    co_s = np.zeros((g.rows,g.cols,3), dtype=np.uint8)
    cx, cy = g.cols/2, g.rows/2
    star_chars = list(PAL_STARS[1:])
    for i in range(len(S["stars_z"])):
        sz = S["stars_z"][i]
        if sz < 0.01: continue
        px = int(cx + S["stars_x"][i]/sz*cx)
        py = int(cy + S["stars_y"][i]/sz*cy)
        if 0<=py<g.rows and 0<=px<g.cols:
            bri = min(1.0, (1-sz)*2)
            ch_s[py,px] = star_chars[min(int(bri*(len(star_chars)-1)), len(star_chars)-1)]
            v = int(bri*255)
            co_s[py,px] = (int(v*0.7), int(v*0.8), v)
    canvas = g.render(ch_s, co_s)
    # Credits text
    g_lg = r.get_grid("lg")
    ch_t = np.full((g_lg.rows, g_lg.cols), " ", dtype="U1")
    co_t = np.zeros((g_lg.rows, g_lg.cols, 3), dtype=np.uint8)
    credits = [
        (2.0, "HERMES VIRTUOSO", (255,220,140)),
        (4.0, "AI Rhythm Section", (200,180,120)),
        (6.0, "Built with \u2665 by Nous Research", (180,160,100)),
        (8.5, "Powered by CrocellKit & FluidSynth", (160,140,90)),
        (11.0, "Soul / R&B in Dm", (140,120,80)),
    ]
    for enter_t, text, color in credits:
        if t > enter_t:
            alpha = min(1.0, (t - enter_t) / 1.5)
            # Fade to black last 3s
            if t > 12.5:
                alpha *= max(0, 1.0 - (t - 12.5) / 3.0)
            c = tuple(int(v * alpha) for v in color)
            row = int(g_lg.rows * 0.3 + credits.index((enter_t,text,color)) * 2.5)
            stamp(ch_t, co_t, text, row, (g_lg.cols - len(text))//2, c)
    canvas = blend_canvas(canvas, g_lg.render(ch_t, co_t), "screen", 0.9)
    return canvas


# ═══════════════════════════════════════════════════════════════════════
# SCENE TABLE
# ═══════════════════════════════════════════════════════════════════════
def build_scenes(duration):
    return [
        {"start": 0.0, "end": 10.0, "name": "genesis", "fx": fx_genesis, "gamma": 0.65,
         "shaders": [("bloom",{"thr":110}),("vignette",{"s":0.3}),("grain",{"amt":8})],
         "feedback": {"decay":0.75,"blend_mode":"screen","opacity":0.3,"transform":"zoom","transform_amt":0.015}},
        {"start": 10.0, "end": 32.0, "name": "workshop", "fx": fx_workshop, "gamma": 0.70,
         "shaders": [("bloom",{"thr":120}),("soft_focus",{"strength":0.15}),
                     ("color_grade",{"tint":(1.15,1.0,0.85)}),("vignette",{"s":0.2}),("grain",{"amt":6})],
         "feedback": None},
        {"start": 32.0, "end": 52.0, "name": "frequency", "fx": fx_frequency, "gamma": 0.70,
         "shaders": [("chromatic",{"amt":4}),("bloom",{"thr":110}),("scanlines",{"intensity":0.06}),
                     ("vignette",{"s":0.18}),("grain",{"amt":8})],
         "feedback": None},
        {"start": 52.0, "end": 72.0, "name": "datastream", "fx": fx_datastream, "gamma": 0.60,
         "shaders": [("crt",{"strength":0.03}),("scanlines",{"intensity":0.1}),("bloom",{"thr":100}),
                     ("color_grade",{"tint":(1.2,0.95,0.65)}),("grain",{"amt":10})],
         "feedback": None},
        {"start": 72.0, "end": 92.0, "name": "vortex", "fx": fx_vortex, "gamma": 0.65,
         "shaders": [("chromatic",{"amt":5}),("bloom",{"thr":100}),("color_wobble",{"amt":0.2}),
                     ("vignette",{"s":0.15}),("grain",{"amt":7})],
         "feedback": {"decay":0.7,"blend_mode":"screen","opacity":0.3,"transform":"zoom","transform_amt":0.01}},
        {"start": 92.0, "end": 108.0, "name": "machine", "fx": fx_machine, "gamma": 0.60,
         "shaders": [("edge_glow",{"hue":0.55}),("bloom",{"thr":110}),("posterize",{"levels":6}),
                     ("vignette",{"s":0.2}),("grain",{"amt":9})],
         "feedback": None},
        {"start": 108.0, "end": min(duration, 123.5), "name": "credits", "fx": fx_credits, "gamma": 0.70,
         "shaders": [("bloom",{"thr":120}),("vignette",{"s":0.35}),("grain",{"amt":6})],
         "feedback": None},
    ]

# ═══════════════════════════════════════════════════════════════════════
# RENDER CLIP
# ═══════════════════════════════════════════════════════════════════════
def render_clip(seg, features, clip_path):
    global FONT_PATH, VW, VH, FPS
    r = Renderer()
    S = r.S
    random.seed(hash(seg["id"]) + 42)
    chain = ShaderChain()
    for sname, kwargs in seg.get("shaders", []):
        chain.add(sname, **kwargs)
    fb = None
    fb_cfg = seg.get("feedback", None)
    if fb_cfg: fb = FeedbackBuffer()
    fx_fn = seg["fx"]
    gamma = seg.get("gamma", 0.75)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "pipe:0",
           "-c:v", "libx264", "-preset", "fast", "-crf", "20",
           "-pix_fmt", "yuv420p", clip_path]
    err_path = clip_path.replace(".mp4", ".log")
    stderr_fh = open(err_path, "w")
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=stderr_fh)
    n_total = seg["frame_end"] - seg["frame_start"]
    scene_start = seg["start"]
    for idx, fi in enumerate(range(seg["frame_start"], seg["frame_end"])):
        t_global = fi / FPS
        t_local = t_global - scene_start
        feat = {k: float(features[k][min(fi, len(features[k])-1)]) for k in features if not k.startswith("_")}
        canvas = fx_fn(r, feat, t_local, S)
        canvas = tonemap(canvas, gamma=gamma)
        if fb and fb_cfg: canvas = fb.apply(canvas, **{k: fb_cfg[k] for k in fb_cfg})
        canvas = chain.apply(canvas, f=feat, t=t_global)
        pipe.stdin.write(canvas.tobytes())
        if idx % 100 == 0:
            log(f"  [{seg['id']}] {int(idx/max(1,n_total)*100)}% ({idx}/{n_total})")
    pipe.stdin.close(); pipe.wait(); stderr_fh.close()
    log(f"  [{seg['id']}] DONE")

# ═══════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════
def main():
    global VW, VH, FPS, N_WORKERS, FONT_PATH, AUDIO_PATH, OUTPUT_PATH
    parser = argparse.ArgumentParser(description="Hermes Virtuoso ASCII Video")
    parser.add_argument("--quality", choices=["draft","preview","production"], default="production")
    parser.add_argument("--test-frame", type=float, default=-1)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--audio", default="/home/sauce/Downloads/untitled.mp3")
    parser.add_argument("--output", default="/home/sauce/hermes_ensemble/virtuoso_video.mp4")
    args = parser.parse_args()
    AUDIO_PATH = args.audio; OUTPUT_PATH = args.output
    hw = detect_hardware()
    if args.quality == "draft": VW, VH, FPS = 960, 540, 12
    elif args.quality == "preview": VW, VH, FPS = 1280, 720, 15
    else: VW, VH, FPS = 1920, 1080, 24
    N_WORKERS = args.workers if args.workers > 0 else hw["workers"]
    FONT_PATH = find_font()
    log(f"\n{'='*60}")
    log(f"  HERMES VIRTUOSO — ASCII Music Video Generator")
    log(f"{'='*60}")
    log(f"  Hardware: {hw['cpu']} cores, {hw['mem_gb']:.1f}GB RAM")
    log(f"  Render:   {VW}x{VH} @{FPS}fps, {N_WORKERS} workers")
    log(f"  Font:     {FONT_PATH}")
    log(f"  Audio:    {AUDIO_PATH}")
    log(f"  Output:   {OUTPUT_PATH}")
    log(f"{'='*60}\n")
    features = analyze_audio(AUDIO_PATH, FPS)
    n_frames = features["_n_frames"]
    duration = features["_duration"]
    scenes = build_scenes(duration)
    segments = []
    for i, scene in enumerate(scenes):
        segments.append({"id": f"s{i:02d}_{scene['name']}", "name": scene["name"],
            "fx": scene["fx"], "shaders": scene.get("shaders",[]),
            "feedback": scene.get("feedback"), "gamma": scene.get("gamma",0.75),
            "start": scene["start"],
            "frame_start": int(scene["start"]*FPS),
            "frame_end": min(int(scene["end"]*FPS), n_frames)})
    # Test frame mode
    if args.test_frame >= 0:
        t_test = args.test_frame
        seg = segments[0]
        for s in reversed(segments):
            if t_test >= s["start"]: seg = s; break
        r = Renderer()
        feat = {k: float(features[k][min(int(t_test*FPS), n_frames-1)]) for k in features if not k.startswith("_")}
        canvas = seg["fx"](r, feat, t_test-seg["start"], r.S)
        canvas = tonemap(canvas, gamma=seg.get("gamma",0.75))
        chain = ShaderChain()
        for sn, kw in seg.get("shaders",[]): chain.add(sn, **kw)
        canvas = chain.apply(canvas, f=feat, t=t_test)
        out_img = f"test_{t_test:.1f}s.png"
        Image.fromarray(canvas).save(out_img)
        log(f"Saved {out_img} — mean brightness: {canvas.astype(float).mean():.1f}")
        return
    # Full render
    seg_dir = os.path.join(os.path.dirname(OUTPUT_PATH), "segments")
    os.makedirs(seg_dir, exist_ok=True)
    t0 = time.time()
    clip_paths = []
    log(f"Rendering {len(segments)} scenes...")
    for seg in segments:
        clip_path = os.path.join(seg_dir, f"{seg['id']}.mp4")
        clip_paths.append(clip_path)
        render_clip(seg, features, clip_path)
    elapsed = time.time() - t0
    log(f"\nAll clips rendered in {elapsed/60:.1f} minutes")
    log("Concatenating + muxing audio...")
    concat_file = os.path.join(seg_dir, "concat.txt")
    with open(concat_file, "w") as cf:
        for cp in clip_paths: cf.write(f"file \'{cp}\'\n")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file,
           "-i", AUDIO_PATH, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-shortest", OUTPUT_PATH]
    subprocess.run(cmd, capture_output=True, check=True)
    import shutil
    shutil.rmtree(seg_dir, ignore_errors=True)
    total = time.time() - t0
    sz = os.path.getsize(OUTPUT_PATH) / (1024*1024)
    log(f"\n{'='*60}")
    log(f"  COMPLETE — {OUTPUT_PATH}")
    log(f"  Total time: {total/60:.1f} minutes")
    log(f"  File size: {sz:.1f} MB")
    log(f"{'='*60}")

if __name__ == "__main__":
    main()
