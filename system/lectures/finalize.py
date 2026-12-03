import sys, json, re, subprocess, os
ROOT = "/home/claude/lec5"; OUT = f"{ROOT}/out"; os.makedirs(OUT, exist_ok=True)

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"

def chunks(text, n=84):
    words, out, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
        if re.search(r"[.?!]$", w) and len(cur) > 40: out.append(cur); cur = ""
    if cur: out.append(cur)
    return out

for L in sys.argv[1:]:
    tl = json.load(open(f"{ROOT}/{L}_tl.json"))
    head = open(f"{ROOT}/{L}.txt", encoding="utf8").readline()[1:].strip()
    num, title = [s.strip() for s in head.split("|")]
    base = f"MAT3121 Unit 5 - Lecture {num} - {title}".replace("'", "").replace(":", " -")
    # subtitles
    srt, k = [], 1
    for st, text, dur in tl["segs"]:
        parts = text.split(" ... "); t = st + 0.25
        speech = dur - 2.5 * (len(parts) - 1); nch = sum(len(p) for p in parts)
        for pi, p in enumerate(parts):
            for c in chunks(p):
                d = speech * len(c) / nch
                srt.append(f"{k}\n{ts(t)} --> {ts(t + d - 0.05)}\n{c}\n"); k += 1; t += d
            t += 2.5
    open(f"{OUT}/{base}.srt", "w", encoding="utf8").write("\n".join(srt))
    # chapters
    meta = [";FFMETADATA1", f"title={base}", "artist=MAT 3121 Numerical Analysis II", "genre=Lecture"]
    ch = tl["chapters"] + [(tl["T"], None)]
    for i in range(len(ch) - 1):
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(ch[i][0]*1000)}", f"END={int(ch[i+1][0]*1000)}", f"title={ch[i][1]}"]
    open(f"{ROOT}/{L}_meta.txt", "w", encoding="utf8").write("\n".join(meta) + "\n")
    fc = ("[1:a]asetrate=24000*0.97,aresample=48000,atempo=1.0309,highpass=f=70,lowpass=f=9500,"
          "equalizer=f=170:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,"
          "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180,aecho=0.85:0.6:32|57:0.09|0.05[v];"
          "[2:a]aresample=48000,highpass=f=1800,lowpass=f=7500,volume=0.55[c];"
          "[v][c]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    tmp = f"{OUT}/{L}.tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ROOT}/{L}_v.mp4", "-i", f"{ROOT}/{L}_voice.wav", "-i", f"{ROOT}/{L}_chalk.wav",
        "-i", f"{ROOT}/{L}_meta.txt", "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-map_metadata", "3", "-map_chapters", "3",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", tmp], check=True)
    os.rename(tmp, f"{OUT}/{base}.mp4"); print("done", base, flush=True)
