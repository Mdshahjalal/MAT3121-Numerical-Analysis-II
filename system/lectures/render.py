"""Chalkboard lecture renderer: python3 render.py L1 [--preview t1,t2,...]"""
import sys, os, json, re, io, subprocess, hashlib, numpy as np, soundfile as sf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
ROOT = "/home/claude/lec5"; FONTS = "/home/claude/fonts"
for f in os.listdir(FONTS): fm.fontManager.addfont(f"{FONTS}/{f}")
plt.rcParams.update({"font.family": ["Kalam", "DejaVu Sans"], "mathtext.fontset": "custom",
    "mathtext.rm": "Kalam", "mathtext.it": "Kalam", "mathtext.bf": "Kalam:bold", "mathtext.sf": "Kalam",
    "mathtext.fallback": "stixsans",
    "axes.unicode_minus": False})
COL = {"w": (242, 240, 230), "y": (250, 222, 118), "p": (246, 163, 182), "c": (150, 214, 240), "g": (172, 228, 150)}
X0, X1, YT, Y0, Y1 = 120, 1800, 70, 175, 1000
rng = np.random.default_rng(7)

# ---------- board background ----------
def make_board():
    def lowfreq(sc, amp):
        n = rng.random((H // sc + 2, W // sc + 2)).astype(np.float32)
        im = Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(sc / 3))
        return (np.asarray(im, np.float32) / 255 - .5) * amp
    base = np.array([30, 56, 44], np.float32)
    b = np.ones((H, W, 3), np.float32) * base
    b += (lowfreq(180, 26) + lowfreq(40, 8) + rng.normal(0, 2.2, (H, W)).astype(np.float32))[..., None]
    smudge = np.clip(lowfreq(120, 1.0) - .25, 0, 1) * 22  # old chalk dust
    b += smudge[..., None] * np.array([1, 1.05, 1.0])
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - .22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    b *= vig[..., None]
    # wooden frame
    fr = 24; wood = np.array([96, 62, 34], np.float32)
    grain = (np.sin(xx / 3.0 + lowfreq(60, 6)) * 8)[..., None]
    m = (xx < fr) | (xx >= W - fr) | (yy < fr) | (yy >= H - fr)
    b[m] = (wood + grain)[m]
    b[(yy >= H - fr - 4) & (yy < H - fr)] *= .6  # shadow under top of tray
    return np.clip(b, 0, 255).astype(np.uint8)

GRAIN = None
def chalkify(alpha):
    """alpha float [0,1] HxW -> grainy chalk alpha"""
    h, w = alpha.shape
    g = rng.random((h, w)).astype(np.float32)
    g = .72 + .28 * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255
    return np.clip(alpha * g * 1.08, 0, 1)

# ---------- item rendering ----------
CACHE = f"{ROOT}/cache"; os.makedirs(CACHE, exist_ok=True)
def tex_text(s, dpi):
    import tempfile, glob
    d = tempfile.mkdtemp(dir="/tmp")
    doc = (r"\documentclass[12pt,border=2pt]{standalone}\usepackage{amsmath,amssymb,bm}"
           r"\renewcommand{\mathbf}[1]{\bm{#1}}\begin{document}" "\n" + s + "\n" r"\end{document}")
    open(f"{d}/a.tex", "w").write(doc)
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "a.tex"], cwd=d, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(s + "\n" + r.stdout[-1500:])
    subprocess.run(["pdftoppm", "-png", "-gray", "-r", str(dpi), "-singlefile", "a.pdf", "a"], cwd=d, check=True, capture_output=True)
    a = 1 - np.asarray(Image.open(f"{d}/a.png").convert("L"), np.float32) / 255
    a = np.pad(a, 8); return a

def mpl_text(s, size, bold=False, usetex=False):
    key = hashlib.md5(f"{s}|{size}|{bold}|{usetex}".encode()).hexdigest()
    fn = f"{CACHE}/{key}.npy"
    if os.path.exists(fn): return np.load(fn)
    if usetex:
        a = tex_text(s, int(size * 9.6)); np.save(fn, a); return a
    fig = plt.figure(figsize=(1, 1), dpi=100)
    fig.text(0, 0, s, fontsize=size, color="white", usetex=usetex, fontweight="bold" if bold else "normal")
    buf = io.BytesIO()
    fig.savefig(buf, dpi=100, transparent=True, bbox_inches="tight", pad_inches=0.06); plt.close(fig)
    a = np.asarray(Image.open(buf).convert("RGBA"))[..., 3].astype(np.float32) / 255
    np.save(fn, a); return a

def scale(a, f):
    if f >= 1: return a
    h, w = a.shape[:2]
    im = Image.fromarray((a * 255).astype(np.uint8)) if a.ndim == 2 else Image.fromarray(a)
    im = im.resize((max(1, int(w * f)), max(1, int(h * f))), Image.LANCZOS)
    r = np.asarray(im); return r.astype(np.float32) / 255 if a.ndim == 2 else r

def box(alpha, pad=18):
    h, w = alpha.shape
    out = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); out[pad:pad + h, pad:pad + w] = alpha
    im = Image.new("L", (w + 2 * pad, h + 2 * pad), 0); d = ImageDraw.Draw(im)
    j = lambda: rng.uniform(-2.5, 2.5)
    P = [(3, 3), (w + 2 * pad - 4, 3), (w + 2 * pad - 4, h + 2 * pad - 4), (3, h + 2 * pad - 4), (3, 3)]
    for k in range(2):
        d.line([(x + j(), y + j()) for x, y in P], fill=200, width=3)
    return np.maximum(out, np.asarray(im, np.float32) / 255)

def item_image(kind, color, text, L):
    """returns (rgba uint8 image, align)"""
    if kind == "p":
        rgba = plot_image(text); return rgba, "c"
    text = text.replace("✓", r"$\checkmark$")
    if kind in "tThH":
        text = re.sub(r"\\le(?![a-zA-Z])", r"\\leq", text); text = re.sub(r"\\ge(?![a-zA-Z])", r"\\geq", text)
        text = text.replace(r"\iff", r"\Leftrightarrow").replace(r"\tfrac", r"\frac")
        def _pr(m):
            g = m.group(0)
            g = g.replace("'''", r"^{\prime\prime\prime}").replace("''", r"^{\prime\prime}").replace("'", r"^{\prime}")
            return g
        text = re.sub(r"\$[^$]*\$", _pr, text)
        for _b in (r"\Big", r"\big"): text = text.replace(_b, "")
    if kind == "H": a = mpl_text(text, 46, bold=True); align = "c"
    elif kind == "h": a = mpl_text(text, 36, bold=True); align = "l"
    elif kind == "T": a = mpl_text(text, 40, bold=True); align = "l"
    elif kind == "t": a = mpl_text(text, 30); align = "l"
    else:
        a = mpl_text(text, 30, usetex=True); align = "c"
        a = np.maximum(a, .55 * np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255)
    if kind == "b": a = box(a)
    a = chalkify(a)
    c = COL[color]
    rgba = np.zeros(a.shape + (4,), np.uint8); rgba[..., :3] = c; rgba[..., 3] = (a * 255).astype(np.uint8)
    return rgba, align

# ---------- plots (chalk style) ----------
def chalk_axes(ax):
    for s in ax.spines.values(): s.set_color("#e8e6dc"); s.set_linewidth(1.6)
    ax.tick_params(colors="#e8e6dc", labelsize=20); ax.set_facecolor("none")
    ax.xaxis.label.set_color("#e8e6dc"); ax.yaxis.label.set_color("#e8e6dc")

def plot_image(name):
    fn = f"{CACHE}/plot_{name}.png"
    if not os.path.exists(fn):
        W_, Y_, P_, C_, G_ = "#f2f0e6", "#fade76", "#f6a3b6", "#96d6f0", "#ace496"
        fig = plt.figure(figsize=(15, 7.6), dpi=100)
        import plots5 as plots3
        if name in plots3.NAMES:
            plots3.draw(name, fig, chalk_axes)
        elif name.startswith("intersect"):
            ax = fig.add_subplot(111); chalk_axes(ax)
            t = np.linspace(0, 2 * np.pi, 400); ax.plot(2 * np.cos(t), 2 * np.sin(t), color=W_, lw=3, label=r"$x^2+y^2=4$")
            x = np.linspace(-3, 1.6, 300); ax.plot(x, 1 - np.exp(x), color=Y_, lw=3, label=r"$y=1-e^x$")
            from scipy.optimize import fsolve
            F = lambda v: [v[0] ** 2 + v[1] ** 2 - 4, np.exp(v[0]) + v[1] - 1]
            r1 = fsolve(F, [1, -1.7]); r2 = fsolve(F, [-1.8, 0.8])
            ax.plot(*r1, "o", ms=13, color=P_); ax.plot(*r2, "o", ms=13, color=P_)
            BB = dict(boxstyle="round,pad=0.25", fc="#1e3a2c", ec="none")
            AR = lambda c: dict(arrowstyle="->", color=c, lw=1.8)
            ax.annotate(f"root ({r1[0]:.4f}, {r1[1]:.4f})", r1, (1.55, -2.5), color=P_, fontsize=24, bbox=BB, arrowprops=AR(P_), va="center")
            ax.annotate(f"root ({r2[0]:.4f}, {r2[1]:.4f})", r2, (-3.2, 2.55), color=P_, fontsize=24, bbox=BB, arrowprops=AR(P_), va="center")
            if name == "intersect_root":
                ax.plot(1, -1.7, "s", ms=11, color=C_)
                ax.annotate(r"$\mathbf{x}^{(0)}=(1,-1.7)$", (1, -1.7), (2.15, -0.35), color=C_, fontsize=24, bbox=BB, arrowprops=AR(C_), va="center")
            ax.axhline(0, color=W_, lw=.8, alpha=.4); ax.axvline(0, color=W_, lw=.8, alpha=.4)
            ax.set_aspect("equal"); ax.set_xlim(-3.3, 3.9); ax.set_ylim(-2.8, 2.85)
            ax.legend(loc="upper right", fontsize=24, frameon=False, labelcolor="linecolor", bbox_to_anchor=(1.0, 1.0))
        elif name == "conv":
            ax = fig.add_subplot(111); chalk_axes(ax)
            fp = [4.23e-1, 9.42e-3, 2.35e-4, 1.23e-5, 3.08e-7]; nw = [4.22e-1, 1.79e-2, 1.58e-3, 1.24e-5, 7.76e-10]
            br = [4.22e-1, 1.07e-2, 7.87e-3, 8.28e-4, 3.93e-5, 1.94e-7]
            for d, c, l in [(fp, W_, "Fixed point (linear)"), (br, C_, "Broyden (superlinear)"), (nw, Y_, "Newton (quadratic)")]:
                ax.semilogy(range(1, len(d) + 1), d, "o-", color=c, lw=3, ms=10, label=l)
            ax.set_xlabel("iteration k", fontsize=24); ax.set_ylabel(r"step size $\|\mathbf{x}^{(k)}-\mathbf{x}^{(k-1)}\|_\infty$", fontsize=24)
            ax.legend(fontsize=24, frameon=False, labelcolor="linecolor"); ax.grid(alpha=.15, color=W_)
        elif name == "contour":
            ax = fig.add_subplot(111); chalk_axes(ax)
            x, y = np.meshgrid(np.linspace(-0.3, 1.3, 400), np.linspace(-0.3, 2.6, 400))
            f1 = 4 * x ** 2 - 20 * x + .25 * y ** 2 + 8; f2 = .5 * x * y ** 2 + 2 * x - 5 * y + 8
            ax.contour(x, y, np.log10(f1 ** 2 + f2 ** 2 + 1e-6), levels=18, colors=W_, linewidths=1, alpha=.45)
            sd = np.array([[0, 0], [.4120558, .1144599], [.21305, .9990791], [.4300149, 1.0468405], [.3491509, 1.5154867], [.4571904, 1.5337223], [.4240333, 1.7618942]])
            nw = np.array([[.4240333, 1.7618942], [.49705174, 1.98671128], [.49999274, 1.99996241], [.5, 2]])
            ax.plot(sd[:, 0], sd[:, 1], "o-", color=P_, lw=3, ms=9, label="steepest descent (6 steps)")
            ax.plot(nw[:, 0], nw[:, 1], "o-", color=Y_, lw=3, ms=9, label="then Newton (3 steps)")
            ax.plot(.5, 2, "*", ms=26, color=G_); ax.annotate("root (0.5, 2)", (.5, 2), (.62, 2.25), color=G_, fontsize=25)
            ax.set_xlabel("x", fontsize=24); ax.set_ylabel("y", fontsize=24)
            ax.legend(loc="lower right", fontsize=24, frameon=False, labelcolor="linecolor")
        fig.savefig(fn, transparent=True, bbox_inches="tight", pad_inches=.1); plt.close(fig)
    rgba = np.asarray(Image.open(fn).convert("RGBA")).copy()
    rgba[..., 3] = (chalkify(rgba[..., 3].astype(np.float32) / 255) * 255).astype(np.uint8)
    return rgba

# ---------- parse ----------
def parse(L):
    lines = open(f"{ROOT}/{L}.txt", encoding="utf8").read().splitlines()
    head = lines[0][1:].strip(); num, title = [s.strip() for s in head.split("|")]
    boards, cur = [], None
    for ln in lines[1:]:
        if not ln.strip(): continue
        if ln.startswith("="):
            cur = {"title": ln[1:].strip(), "segs": []}; boards.append(cur)
        elif ln.startswith(">"):
            cur["segs"].append({"text": ln[1:].strip(), "items": []})
        else:
            tag, _, body = ln.partition(" ")
            kind, _, color = tag.partition(".")
            color = color or ("y" if kind in "hT" else "w")
            cur["segs"][-1]["items"].append((kind, color, body.strip()))
    return num, title, boards

# ---------- layout + timeline ----------
def build(L, gap=1.1):
    num, title, boards = parse(L)
    try: aud = json.load(open(f"{ROOT}/{L}_aud.json"))
    except FileNotFoundError:
        aud = [{"text": sg["text"], "dur": len(sg["text"].split()) / 2.55 + 2.5 * sg["text"].count(" ... "), "wav": None} for b in boards for sg in b["segs"]]
    hdr = f"MAT 3121 · Unit 5 · Lecture {num}"
    events = []  # each: dict(t0, t1, kind='write'|'wipe', ...)
    pages = []  # list of placed items per page
    segtimes = []; t = 0.8; ai = 0
    for b in boards:
        page = None
        def newpage(title_text, cont=False):
            nonlocal page, t
            page = {"items": [], "y": Y0, "title": title_text}
            pages.append(page)
            events.append({"kind": "wipe", "t0": t, "t1": t + 0.9, "page": len(pages) - 1}); t += 0.95
            if title_text:
                tt = title_text + ("  (contd.)" if cont else "")
                rgba, _ = item_image("T", "y", tt, L)
                ev = place(rgba, "l", X0, YT, title=True); t = ev["t1"] + 0.2
        def place(rgba, align, x=None, y=None, title=False, dur=None):
            nonlocal t
            h, w = rgba.shape[:2]
            if x is None: x = (X0 + X1 - w) // 2 if align == "c" else X0
            if y is None: y = page["y"]; page["y"] += h + 26
            d = dur if dur else min(3.2, max(0.6, w / 900))
            ev = {"kind": "write", "rgba": rgba, "x": x, "y": y, "page": len(pages) - 1, "t0": t, "t1": t + d, "plot": False}
            events.append(ev); page["items"].append(ev); return ev
        newpage(b["title"])
        for s in b["segs"]:
            a = aud[ai]; ai += 1; assert a["text"] == s["text"], (a["text"][:40], s["text"][:40])
            st = t; segtimes.append((st, a)); tend_audio = st + 0.25 + a["dur"]
            items = []
            for kind, color, body in s["items"]:
                rgba, align = item_image(kind, color, body, L)
                f = min(1, (X1 - X0) / rgba.shape[1], (Y1 - Y0 - 10) / rgba.shape[0] if kind != "p" else 790 / rgba.shape[0])
                if f < 1: rgba = scale(rgba, f)
                items.append((kind, rgba, align))
            # writing: spread items across the narration
            wt = [min(3.2, max(0.6, r.shape[1] / 900)) if k != "p" else 1.6 for k, r, _ in items]
            avail = max(1.0, a["dur"] - 0.6)
            sp = (avail - sum(wt)) / max(1, len(items)) if sum(wt) < avail else 0.15
            sp = min(sp, 2.2)
            t = st + 0.5
            for (kind, rgba, align), d in zip(items, wt):
                if page["y"] + rgba.shape[0] > Y1:
                    newpage(b["title"], cont=True)
                ev = place(rgba, align, dur=d); ev["plot"] = kind == "p"
                t = ev["t1"] + sp
            t = max(t, tend_audio) + gap
    return hdr, title, pages, events, segtimes, t + 1.5

# ---------- frame rendering ----------
def composite(dst, rgba, x, y, frac=1.0, fade=False, rowmask=None):
    h, w = rgba.shape[:2]
    a = rgba[..., 3].astype(np.float32) / 255
    if fade: a = a * frac
    elif frac < 1:
        edge = frac * (w + 40) - 20
        cols = np.clip((edge - np.arange(w)) / 20, 0, 1)
        a = a * cols[None, :]
    reg = dst[y:y + h, x:x + w].astype(np.float32)
    dst[y:y + h, x:x + w] = (reg * (1 - a[..., None]) + rgba[..., :3] * a[..., None]).astype(np.uint8)

def chalk_stick(dst, x, y):
    im = Image.fromarray(dst); d = ImageDraw.Draw(im)
    d.polygon([(x, y), (x + 9, y - 6), (x + 46, y - 44), (x + 37, y - 38 + 0)], fill=(236, 234, 222))
    d.polygon([(x + 9, y - 6), (x + 50, y - 46), (x + 46, y - 44)], fill=(200, 198, 186))
    return np.array(im)

def render(L, preview=None):
    for gap in [1.1, 1.5, 2.0, 2.6, 3.2]:
        hdr, title, pages, events, segtimes, T = build(L, gap)
        if T >= 10.25 * 60: break
    if T > 11.9 * 60:
        hdr, title, pages, events, segtimes, T = build(L, 0.5)
    print(f"gap={gap}", end=" ")
    print(f"{L}: {T/60:.2f} min, {len(pages)} boards", flush=True)
    board = make_board()
    hd = item_image("t", "w", hdr, L)[0]; hd[..., 3] = (hd[..., 3] * .45).astype(np.uint8)
    composite(board, scale(hd, .8), W - 40 - int(hd.shape[1] * .8), 30)
    writes = [e for e in events if e["kind"] == "write"]; wipes = [e for e in events if e["kind"] == "wipe"]
    def page_static(pi, upto_t):
        img = board.copy()
        for e in writes:
            if e["page"] == pi and e["t1"] <= upto_t: composite(img, e["rgba"], e["x"], e["y"])
        n = Image.fromarray(img); return np.asarray(n).copy()
    def frame_at(tt, cache):
        # current page
        pi = max([w["page"] for w in wipes if w["t0"] <= tt] or [0])
        wp = wipes[pi]
        key = (pi, sum(1 for e in writes if e["page"] == pi and e["t1"] <= tt))
        if cache.get("key") != key:
            cache["key"] = key; cache["img"] = page_static(pi, tt)
        img = cache["img"]
        act = [e for e in writes if e["page"] == pi and e["t0"] <= tt < e["t1"]]
        if wp["t0"] <= tt < wp["t1"] and pi > 0:  # eraser sweep from previous page
            prev = cache.get("prevfull")
            if cache.get("prevpi") != pi - 1:
                cache["prevpi"] = pi - 1; cache["prevfull"] = page_static(pi - 1, 1e9); prev = cache["prevfull"]
            fr = (tt - wp["t0"]) / (wp["t1"] - wp["t0"]); sx = int(fr * (W + 300)) - 150
            out = prev.copy(); out[:, :max(0, sx)] = board[:, :max(0, sx)]
            x0 = max(0, sx - 150); x1 = min(W, sx + 150)
            if x1 > x0: out[:, x0:x1] = (out[:, x0:x1] * .5 + board[:, x0:x1] * .5).astype(np.uint8)
            return chalk_eraser(out, sx)
        if not act: return img
        out = img.copy()
        for e in act:
            fr = (tt - e["t0"]) / (e["t1"] - e["t0"])
            composite(out, e["rgba"], e["x"], e["y"], fr, fade=e["plot"])
            if not e["plot"]:
                h, w = e["rgba"].shape[:2]; ex = e["x"] + int(fr * w)
                ey = e["y"] + int(h * (.55 + .25 * np.sin(tt * 38)))
                out = chalk_stick(out, ex, ey)
        return out
    if preview:
        os.makedirs(f"{ROOT}/prev", exist_ok=True)
        for p in preview:
            Image.fromarray(frame_at(p, {})).save(f"{ROOT}/prev/{L}_{p:07.1f}.jpg", quality=88)
        return
    # audio track
    sr = 24000; N = int(T * sr); voice = np.zeros(N, np.float32); chalk = np.zeros(N, np.float32)
    for st, a in segtimes:
        d, _ = sf.read(a["wav"], dtype="float32"); i = int((st + .25) * sr); voice[i:i + len(d)] += d[:N - i]
    for e in writes:
        if e["plot"]: continue
        i0, i1 = int(e["t0"] * sr), int(e["t1"] * sr); n = i1 - i0
        noise = rng.normal(0, 1, n).astype(np.float32)
        tt = np.arange(n) / sr; env = (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(5, 8) * tt + rng.uniform(0, 6))) ** 3
        chalk[i0:i1] += noise * env * 0.018
    sf.write(f"{ROOT}/{L}_voice.wav", voice, sr); sf.write(f"{ROOT}/{L}_chalk.wav", chalk, sr)
    tmp = f"{ROOT}/{L}_v.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "20", "-pix_fmt", "yuv420p", "-g", "300", tmp], stdin=subprocess.PIPE)
    cache = {}; last = None; lastb = None
    nf = int(T * FPS)
    for fi in range(nf):
        im = frame_at(fi / FPS, cache)
        if im is not last: lastb = im.tobytes(); last = im
        ff.stdin.write(lastb)
        if fi % 3000 == 0: print(L, fi, "/", nf, flush=True)
    ff.stdin.close(); assert ff.wait() == 0
    os.rename(tmp, f"{ROOT}/{L}_v.mp4")
    json.dump({"T": T, "segs": [(st, a["text"], a["dur"]) for st, a in segtimes],
               "chapters": [(w["t0"], pages[w["page"]]["title"] or "Introduction") for w in wipes]}, open(f"{ROOT}/{L}_tl.json", "w"))

def chalk_eraser(img, sx):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    y = 500 + int(120 * np.sin(sx / 140))
    d.rounded_rectangle([sx - 70, y - 40, sx + 70, y + 40], 10, fill=(120, 84, 52))
    d.rectangle([sx - 70, y + 22, sx + 70, y + 40], fill=(214, 214, 205))
    return np.array(im)

if __name__ == "__main__":
    L = sys.argv[1]
    if len(sys.argv) > 2: render(L, [float(x) for x in sys.argv[2].split(",")])
    else: render(L)
