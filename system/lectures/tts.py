import sys, os, re, json, hashlib, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M = "/home/claude/m"
k = Kokoro(f"{M}/k32.onnx", f"{M}/voices.bin")
VOICE = 0.7 * k.get_voice_style("bm_george") + 0.3 * k.get_voice_style("hm_psi")
FIX = {"Liebmann": "Leebmann", "Crank": "Krank", "Nicolson": "Nicolson", "Bender": "Bender", "Schmidt": "Shmit", "Courant": "Coorant", "Friedrichs": "Freedriks", "Lewy": "Lay-vee", "d'Alembert": "dalamber", "Tricomi": "Treekomi", "Rayleigh": "Raylee", "Ritz": "Rits", "Galerkin": "Galyorkin", "Sturm": "Shturm", "Liouville": "Lioovil", "Crout": "Kroot", "Runge": "Roonga", "Heun": "Hoyn", "Lipschitz": "Lipshits", "Bulirsch": "Boolirsh", "Dahlquist": "Dahlkvist", "Moulton": "Moalton", "Gragg": "Grag", "Ralston": "Rawlston", "Seidel": "Zydel", "Brouwer's": "Brower's", "Assalamu alaikum": "Assalaamu alaikum",
       "Allah Hafez": "Allah Haafez", "R n": "R n", "Hessian": "Hessian", "zig zag": "zigzag"}
os.makedirs("/home/claude/lec5/aud", exist_ok=True)

def segs(path):
    return [l[1:].strip() for l in open(path, encoding="utf8") if l.startswith(">")]

for L in sys.argv[1:]:
    out = []
    for t in segs(f"/home/claude/lec5/{L}.txt"):
        s = t
        for a, b in FIX.items(): s = s.replace(a, b)
        s = s.replace(" ... ", ". ")
        h = hashlib.md5(s.encode()).hexdigest()[:12]
        fn = f"/home/claude/lec5/aud/{h}.wav"
        if not os.path.exists(fn):
            parts = []
            # think-pause marker: '...' inside text becomes 2.5 s silence
            for i, chunk in enumerate(t.split(" ... ")):
                for a, b in FIX.items(): chunk = chunk.replace(a, b)
                a_, sr = k.create(chunk, voice=VOICE, speed=0.88, lang="en-gb")
                if i: parts.append(np.zeros(int(2.5 * sr), np.float32))
                parts.append(a_)
            sf.write(fn + ".tmp.wav", np.concatenate(parts), sr); os.rename(fn + ".tmp.wav", fn)
        out.append({"text": t, "wav": fn, "dur": sf.info(fn).duration})
        print(L, len(out), flush=True)
    json.dump(out, open(f"/home/claude/lec5/{L}_aud.json", "w"), indent=0)
    print(L, "TOTAL", sum(o["dur"] for o in out) / 60, flush=True)
