"""Render a lab code-walkthrough video (1920x1080) from scripts/labN.py."""
import sys, os, re, json, hashlib, subprocess, importlib.util, textwrap
from PIL import Image, ImageDraw, ImageFont
from pygments.lexers import PythonLexer, MatlabLexer
from pygments.token import Token

W, H = 1920, 1080
ROOT = "/home/claude/labwt"
BG, PANEL, PANEL2, FG, DIM, ACC, GOLD, RED = "#0f1720", "#16212b", "#1b2833", "#e8e6dc", "#5d6b75", "#2e4a3a", "#e9c46a", "#e06c75"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F = lambda p, s: ImageFont.truetype(p, s)
TOK = {Token.Keyword: "#c678dd", Token.Keyword.Namespace: "#c678dd", Token.Name.Builtin: "#e5c07b", Token.Name.Function: "#61afef",
       Token.Literal.Number: "#d19a66", Token.Literal.String: "#98c379", Token.Comment: "#7f848e", Token.Operator: "#56b6c2",
       Token.Name.Class: "#e5c07b", Token.Literal.String.Doc: "#7f848e", Token.Name.Builtin.Pseudo: "#e06c75"}

def tokcolor(t):
    while t not in TOK and t.parent is not None: t = t.parent
    return TOK.get(t, FG)

def blend(c, a, bg=PANEL):
    c = tuple(int(c[i:i+2], 16) for i in (1, 3, 5)); b = tuple(int(bg[i:i+2], 16) for i in (1, 3, 5))
    return tuple(int(b[i] + (c[i] - b[i])*a) for i in range(3))

# ---------- formulas (pdflatex -> png, cached) ----------
def formula_png(tex, size="Large", fg="F2F0E6", bg="16212B"):
    key = hashlib.md5((tex+size+fg+bg).encode()).hexdigest()[:12]; d = f"{ROOT}/fcache"; os.makedirs(d, exist_ok=True)
    out = f"{d}/{key}.png"
    if not os.path.exists(out):
        src = (r"\documentclass[border=4pt]{standalone}\usepackage{amsmath,amssymb,xcolor}"
               rf"\definecolor{{bg}}{{HTML}}{{{bg}}}\definecolor{{fg}}{{HTML}}{{{fg}}}"
               rf"\begin{{document}}\pagecolor{{bg}}\color{{fg}}\{size} $\displaystyle {tex}$\end{{document}}")
        open(f"{d}/{key}.tex", "w").write(src)
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", f"{key}.tex"], cwd=d, capture_output=True, text=True)
        if r.returncode: raise RuntimeError("LaTeX failed: " + tex + "\n" + r.stdout[-800:])
        subprocess.run(["pdftoppm", "-r", "200", "-png", "-singlefile", f"{key}.pdf", key], cwd=d, check=True)
    im = Image.open(out).convert("RGB"); return im.crop((4, 4, im.width - 4, im.height - 4))

# ---------- code panel ----------
def wrap_line(text, width):
    """Soft-wrap a code line; returns list of (start_col, piece)."""
    if len(text) <= width: return [(0, text)]
    out, start = [], 0
    while start < len(text):
        lim = width if start == 0 else width - 4
        if len(text) - start <= lim: out.append((start, text[start:])); break
        cut = text.rfind("; ", start, start + lim)
        if cut <= start: cut = text.rfind(" ", start, start + lim)
        cut = (cut + 1) if cut > start else start + lim
        out.append((start, text[start:cut])); start = cut
    return out

def draw_code(img, box, lines, hl, lexer, title):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 16, fill=PANEL)
    d.rounded_rectangle((x0, y0, x1, y0 + 46), 16, fill=PANEL2); d.rectangle((x0, y0 + 30, x1, y0 + 46), fill=PANEL2)
    for i, c in enumerate(("#e06c75", "#e5c07b", "#98c379")): d.ellipse((x0 + 20 + i*24, y0 + 16, x0 + 34 + i*24, y0 + 30), fill=c)
    d.text((x0 + 100, y0 + 11), title, font=F(MONO, 20), fill="#9aa5ad")
    fs = 21; font, fontb = F(MONO, fs), F(MONOB, fs); cw = font.getlength("M"); lh = 33
    gutter = 62; tx = x0 + gutter + 18; width = int((x1 - tx - 20)//cw)
    hlines = {h if isinstance(h, int) else h[0] for h in hl}; subs = [h for h in hl if not isinstance(h, int)]
    # layout rows
    rows = []
    for n, t in enumerate(lines, 1):
        for j, (s, piece) in enumerate(wrap_line(t, width)): rows.append((n, j, s, piece))
    vis = int((y1 - y0 - 70)//lh)
    if hlines:
        idx = [i for i, r in enumerate(rows) if r[0] in hlines]; mid = (idx[0] + idx[-1])//2
        first = max(0, min(mid - vis//2, len(rows) - vis))
        if idx[0] < first: first = idx[0]
    else: first = 0
    toks = [list(lexer.get_tokens(t)) for t in lines]
    y = y0 + 62
    for r in rows[first:first + vis]:
        n, j, s, piece = r; on = n in hlines or not hlines
        if n in hlines: d.rectangle((x0 + 6, y - 3, x1 - 6, y + lh - 5), fill=ACC); d.rectangle((x0 + 6, y - 3, x0 + 11, y + lh - 5), fill=GOLD)
        if j == 0: d.text((x0 + gutter - font.getlength(str(n)), y), str(n), font=font, fill=GOLD if n in hlines else DIM)
        else: d.text((x0 + gutter - cw, y), "↪", font=font, fill=DIM)
        # colour tokens for this piece
        col, x = 0, tx + (0 if j == 0 else 4*cw)
        for tt, val in toks[n - 1]:
            for ch in val:
                if ch == "\n": continue
                if s <= col < s + len(piece):
                    c = tokcolor(tt); c = c if on else "#%02x%02x%02x" % blend(c, .38)
                    d.text((x, y), ch, font=fontb if (n in hlines and tt in Token.Keyword) else font, fill=c); x += cw
                col += 1
        # substring boxes
        for (ln, sub) in subs:
            if ln != n: continue
            p = lines[n - 1].find(sub)
            if p < 0: raise ValueError(f"substring not found on line {n}: {sub}")
            a, b = max(p, s), min(p + len(sub), s + len(piece))
            if a < b:
                xa = tx + (0 if j == 0 else 4*cw) + (a - s)*cw; xb = xa + (b - a)*cw
                d.rounded_rectangle((xa - 4, y - 4, xb + 4, y + lh - 6), 6, outline=GOLD, width=3)
        y += lh

# ---------- right-hand / full panels ----------
def card(d, box, head=None, fill=PANEL):
    d.rounded_rectangle(box, 16, fill=fill)
    if head:
        d.text((box[0] + 26, box[1] + 18), head.upper(), font=F(SANSB, 18), fill=GOLD)
        return box[1] + 56
    return box[1] + 20

def paste_fit(img, im, box, align="center"):
    x0, y0, x1, y1 = box; s = min((x1 - x0)/im.width, (y1 - y0)/im.height, 1.6); im = im.resize((int(im.width*s), int(im.height*s)), Image.LANCZOS)
    x = x0 + ((x1 - x0) - im.width)//2; y = y0 + (((y1 - y0) - im.height)//2 if align == "center" else 0)
    img.paste(im, (x, y)); return y + im.height

def draw_formulas(img, box, texs, head="Theory"):
    d = ImageDraw.Draw(img); top = card(d, box, head)
    ims = [formula_png(t) for t in texs]; gap = 26
    maxw = box[2] - box[0] - 60; avail = box[3] - top - 20 - gap*(len(ims) - 1)
    s = min(1.25, min(maxw/i.width for i in ims), avail/sum(i.height for i in ims))
    ims = [i.resize((int(i.width*s), int(i.height*s)), Image.LANCZOS) for i in ims]
    y = top + (avail - sum(i.height for i in ims))//2
    for i in ims: img.paste(i, (box[0] + (box[2] - box[0] - i.width)//2, y)); y += i.height + gap

def draw_bullets(img, box, items, head=None):
    d = ImageDraw.Draw(img); top = card(d, box, head); y = top + 20
    f = F(SANS, 34); fb = F(SANSB, 34)
    for it in items:
        bold = not it.startswith(("Try", "  ")) and it.endswith(":") is False and it[:1].isupper()
        for k, ln in enumerate(textwrap.wrap(it, 46)):
            if k == 0: d.ellipse((box[0] + 40, y + 16, box[0] + 52, y + 28), fill=GOLD)
            d.text((box[0] + 72, y), ln, font=f, fill=FG); y += 48
        y += 18

def draw_output(img, box, lines, hl):
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, 16, fill="#0b0f13")
    d.text((box[0] + 24, box[1] + 14), "$ python " + CUR["file"], font=F(MONO, 21), fill="#98c379")
    n = len(lines); lh = min(36, (box[3] - box[1] - 70)/max(n, 1)); fs = int(min(21, lh*0.62))
    font = F(MONO, fs); cw = font.getlength("M"); y = box[1] + 58
    for i, t in enumerate(lines):
        on = hl == "all" or i in hl
        if hl != "all" and i in hl: d.rectangle((box[0] + 8, y - 3, box[2] - 8, y + lh - 4), fill="#3a3320")
        d.text((box[0] + 24, y), t[:int((box[2] - box[0] - 40)//cw)], font=font, fill=("#f2f0e6" if on else "#4d5a63") if hl != "all" else "#d8dee4")
        y += lh

def draw_fig(img, box, name):
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, 16, fill="white")
    im = Image.open(f"{ROOT}/fig_{name}.png").convert("RGB")
    paste_fit(img, im, (box[0] + 20, box[1] + 20, box[2] - 20, box[3] - 20))

def draw_title(img, mod):
    d = ImageDraw.Draw(img)
    d.text((140, 250), "MAT 3121  ·  NUMERICAL ANALYSIS II", font=F(SANSB, 30), fill=GOLD)
    d.text((140, 310), "Code walkthrough", font=F(SANS, 44), fill="#9aa5ad")
    y = 380
    for ln in textwrap.wrap(mod.TITLE, 34): d.text((140, y), ln, font=F(SANSB, 76), fill=FG); y += 92
    y += 20
    for ln in textwrap.wrap(mod.SUMMARY, 70): d.text((140, y), ln, font=F(SANS, 32), fill="#b9c2c8"); y += 46
    d.text((140, 900), "Every line explained  ·  outputs analysed  ·  linked to the theory", font=F(SANS, 28), fill="#7f8c95")
    d.rectangle((140, 230, 260, 236), fill=GOLD)

def draw_matlab(img, box, mod):
    d = ImageDraw.Draw(img); top = card(d, box, "MATLAB versions in the lab folder")
    blocks = []
    for fn, py, note in mod.MATLAB:
        src = open(f"/home/claude/course/labs/matlab/{fn}").read().rstrip("\n").split("\n")
        blocks.append((fn, py, note, src))
    colw = (box[2] - box[0] - 80)//2; cols = [[], []]; load = [0, 0]
    for b in blocks:
        c = 0 if load[0] <= load[1] else 1; cols[c].append(b); load[c] += len(b[3]) + 6
    ft = F(SANS, 21); fb = F(SANSB, 24)
    for c, col in enumerate(cols):
        x = box[0] + 28 + c*(colw + 24); y = top + 6
        nl = sum(len(b[3]) for b in col); fixed = sum(36 + 28*len(textwrap.wrap(b[2], 62)) + 30 for b in col)
        lh = max(17, min(26, (box[3] - top - 20 - fixed)/max(nl, 1))); f = F(MONO, int(lh*0.74)); cw = f.getlength("M")
        for fn, py, note, src in col:
            d.text((x, y), f"{fn}  \u2194  Python: {py}", font=fb, fill=GOLD); y += 36
            for ln in textwrap.wrap(note, 62): d.text((x, y), ln, font=ft, fill="#b9c2c8"); y += 28
            y += 8; d.rounded_rectangle((x - 8, y - 6, x + colw, y + lh*len(src) + 4), 8, fill="#0f1720")
            for t in src: d.text((x + 6, y), t[:int((colw - 20)//cw)], font=f, fill="#cfd6db"); y += lh
            y += 24

CUR = {}
def frame(mod, step, code, out, si, total):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    show = step.get("show", {})
    if show.get("title"):
        draw_title(img, mod); return img
    d.text((48, 26), f"MAT 3121  ·  Lab {mod.UNIT}  ·  Code walkthrough", font=F(SANSB, 24), fill="#9aa5ad")
    sec = step["sec"]; tw = F(SANSB, 24).getlength(sec)
    d.rounded_rectangle((W - 48 - tw - 36, 20, W - 48, 60), 20, fill=ACC); d.text((W - 48 - tw - 18, 26), sec, font=F(SANSB, 24), fill=GOLD)
    d.rectangle((0, H - 8, int(W*(si + 1)/total), H), fill=GOLD)
    top, bot = 84, H - 40
    hl = step.get("code")
    right = None
    if hl:
        if any(k in show for k in ("formula", "bullets", "out", "fig")): cbox, right = (40, top, 1110, bot), (1140, top, W - 40, bot)
        else: cbox = (40, top, W - 40, bot)
        draw_code(img, cbox, code, hl, PythonLexer(), mod.FILE)
    else: right = (40, top, W - 40, bot)
    if right:
        if "out" in show and "formula" in show:
            h = right[3] - right[1]; o = show["out"]; sel = [out[i] for i in o] if o != "all" else out
            ob = (right[0], right[1], right[2], right[1] + min(int(h*0.42), 90 + 36*len(sel))); draw_output(img, ob, sel, "all")
            draw_formulas(img, (right[0], ob[3] + 20, right[2], right[3]), show["formula"], "Analysis")
        elif "out" in show: draw_output(img, right, out, show["out"])
        elif "fig" in show: draw_fig(img, right, show["fig"])
        elif "formula" in show: draw_formulas(img, right, show["formula"])
        elif "bullets" in show: draw_bullets(img, right, show["bullets"], step["sec"] if not hl else None)
        elif "matlab" in show: draw_matlab(img, right, mod)
    return img

# ---------- narration ----------
FIX = {"NumPy": "Num Pie", "Seidel": "Zydel", "Faires": "Fairs", "Runge": "Roonga", "Kutta": "Kutta", "Heun": "Hoyn", "Rayleigh": "Raylee",
       "Ritz": "Rits", "Crank": "Krank", "Nicolson": "Nicolson", "Liebmann": "Leebmann", "Courant": "Coorant", "Broyden": "Broyden",
       "Moulton": "Moalton", "Bashforth": "Bashforth", "Legendre": "Lezhondr", "Thomas": "Tomas", "Dirichlet": "Deereeshlay",
       "Gauss": "Gowss", "MATLAB": "Mat lab", "docstring": "doc string", "linspace": "lin space", "eigvals": "eig vals"}
_k = None
def tts(text):
    global _k
    import numpy as np, soundfile as sf
    s = text
    for a, b in FIX.items(): s = re.sub(rf"\b{re.escape(a)}\b", b, s)
    h = hashlib.md5(s.encode()).hexdigest()[:14]; d = f"{ROOT}/aud"; os.makedirs(d, exist_ok=True); fn = f"{d}/{h}.wav"
    if not os.path.exists(fn):
        if _k is None:
            from kokoro_onnx import Kokoro
            _k = Kokoro("/home/claude/m/k32.onnx", "/home/claude/m/voices.bin")
            globals()["VOICE"] = 0.7*_k.get_voice_style("bm_george") + 0.3*_k.get_voice_style("hm_psi")
        a, sr = _k.create(s, voice=VOICE, speed=0.9, lang="en-gb")
        sf.write(fn + ".tmp.wav", a, sr); os.rename(fn + ".tmp.wav", fn)
    return fn

def srt_time(t):
    ms = int(round(t*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"

def build(lab, only_frames=False):
    spec = importlib.util.spec_from_file_location("s", f"{ROOT}/scripts/{lab}.py"); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    code = open(f"/home/claude/course/labs/{mod.FILE}").read().rstrip("\n").split("\n")
    out = [l for l in open(f"{ROOT}/out/{lab}.txt").read().split("\n") if l.strip() and not l.startswith(("real", "user", "sys"))]
    CUR["file"] = mod.FILE
    wd = f"{ROOT}/build/{lab}"; os.makedirs(wd, exist_ok=True)
    n = len(mod.STEPS)
    for i, st in enumerate(mod.STEPS): frame(mod, st, code, out, i, n).save(f"{wd}/f{i:03d}.png")
    if only_frames: return
    import soundfile as sf, numpy as np
    segs, auds, t, subs = [], [], 0.0, []
    PAD_A, PAD_B = 0.35, 0.55
    for i, st in enumerate(mod.STEPS):
        a = tts(st["say"]); dur = sf.info(a).duration; total = PAD_A + dur + PAD_B
        auds.append((a, dur)); segp = f"{wd}/s{i:03d}.mp4"
        key = hashlib.md5(open(f"{wd}/f{i:03d}.png", "rb").read() + f"{total:.3f}".encode()).hexdigest()[:10]
        if not os.path.exists(segp + "." + key):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{wd}/f{i:03d}.png", "-vf",
                            f"format=yuv420p,loop=-1:1,trim=duration={total:.3f},fade=t=in:st=0:d=0.25",
                            "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "30", segp + ".tmp.mp4"], check=True)
            os.rename(segp + ".tmp.mp4", segp); open(segp + "." + key, "w").close()
        segs.append(segp)
        # subtitles: sentence chunks timed by length
        sents = re.split(r"(?<=[.!?])\s+", st["say"]); chunks = []
        for s_ in sents:
            while len(s_) > 84:
                c = s_.rfind(" ", 0, 84); c = c if c > 30 else 84
                chunks.append(s_[:c]); s_ = s_[c:].strip()
            if s_: chunks.append(s_)
        L = sum(len(c) for c in chunks); tt = t + PAD_A
        for c in chunks:
            dd = dur*len(c)/L; subs.append((tt, tt + dd, c)); tt += dd
        t += total
    with open(f"{wd}/list.txt", "w") as fh: fh.writelines(f"file '{s}'\n" for s in segs)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{wd}/list.txt", "-c", "copy", f"{wd}/video.mp4"], check=True)
    sr = sf.info(auds[0][0]).samplerate; parts = []
    for a, dur in auds:
        x, _ = sf.read(a, dtype="float32"); parts += [np.zeros(int(PAD_A*sr), "float32"), x, np.zeros(int(PAD_B*sr), "float32")]
    voice = np.concatenate(parts); voice = voice/max(1e-9, np.max(np.abs(voice)))*0.89
    sf.write(f"{wd}/voice.wav", voice, sr)
    final = f"{ROOT}/final/MAT3121_Lab{mod.UNIT}_Code_Walkthrough.mp4"; os.makedirs(f"{ROOT}/final", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{wd}/video.mp4", "-i", f"{wd}/voice.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", final + ".tmp.mp4"], check=True)
    os.rename(final + ".tmp.mp4", final)
    with open(final.replace(".mp4", ".srt"), "w") as fh:
        for k, (a, b, c) in enumerate(subs, 1): fh.write(f"{k}\n{srt_time(a)} --> {srt_time(b)}\n{c}\n\n")
    json.dump([{"i": i, "sec": st["sec"], "start": sum(PAD_A + d_ + PAD_B for _, d_ in auds[:i])} for i, st in enumerate(mod.STEPS)], open(f"{wd}/times.json", "w"))
    print(lab, "done", round(t/60, 2), "min")

if __name__ == "__main__":
    build(sys.argv[1], only_frames=len(sys.argv) > 2 and sys.argv[2] == "frames")
