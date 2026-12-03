import importlib.util, json, subprocess, html, re, os, sys
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter
R="/home/claude/labwt"; NUM={1:"one",2:"two",3:"three",4:"four",5:"five"}
YT=json.load(open(f"{R}/yt_labs.json")) if os.path.exists(f"{R}/yt_labs.json") else {}
def fix(t):
    t=re.sub(r"python lab (\w+) dot p y", lambda m:f"<code>python lab{[k for k,v in NUM.items() if v==m.group(1)][0]}.py</code>", t)
    return html.escape(t,quote=False).replace("&lt;code&gt;","<code>").replace("&lt;/code&gt;","</code>")
def build(n):
    lab=f"lab{n}"; sp=importlib.util.spec_from_file_location("s",f"{R}/scripts/{lab}.py"); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    code=open(f"{R}/{m.FILE}").read().rstrip("\n").split("\n")
    out=[l for l in open(f"{R}/out/{lab}.txt").read().split("\n") if l.strip() and not l.startswith(("real","user","sys"))]
    forms=[f for st in m.STEPS for f in st.get("show",{}).get("formula",[])]
    json.dump(forms,open("/tmp/f.json","w")); subprocess.run(["node",f"{R}/katex_batch.js","/tmp/f.json","/tmp/g.json"],check=True)
    fr=dict(zip(forms,json.load(open("/tmp/g.json")))); figs=[]
    body=[]; sec=None
    for st in m.STEPS:
        if st["sec"]!=sec:
            sec=st["sec"]; body.append(f'<h2 id="s{len(body)}">{html.escape(sec)}</h2>')
        sh=st.get("show",{})
        if st.get("code"):
            ls=sorted({c if isinstance(c,int) else c[0] for c in st["code"]}); a,b=ls[0],ls[-1]
            fm=HtmlFormatter(linenos="inline",linenostart=a,hl_lines=[l-a+1 for l in ls],nowrap=False,cssclass="hl")
            body.append(highlight("\n".join(code[a-1:b])+"\n",PythonLexer(),fm))
        body.append(f"<p>{fix(st['say'])}</p>")
        for f in sh.get("formula",[]): body.append(f'<div class="eq">{fr[f]}</div>')
        o=sh.get("out")
        if o is not None:
            ls=out if o=="all" else [out[i] for i in o]
            body.append('<pre class="out">'+("$ python "+m.FILE+"\n" if o=="all" else "")+html.escape("\n".join(ls))+"</pre>")
        if sh.get("fig"): f=f"fig_{sh['fig']}.png"; figs.append(f); body.append(f'<figure><img src="{f}" alt="{sh["fig"]}"></figure>')
        if sh.get("bullets") and not sh.get("title"): body.append("<ul>"+"".join(f"<li>{html.escape(x)}</li>" for x in sh["bullets"])+"</ul>")
        if sh.get("matlab"):
            body.append('<table><tr><th>MATLAB file</th><th>Python counterpart</th><th>Notes</th></tr>'+"".join(f"<tr><td><code>{a}</code></td><td><code>{html.escape(b)}</code></td><td>{html.escape(c)}</td></tr>" for a,b,c in m.MATLAB)+"</table>")
    vid=YT.get(lab); vh=f'<div class="vid"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" allowfullscreen></iframe></div>' if vid else ""
    css=HtmlFormatter(style="friendly").get_style_defs(".hl")
    doc=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(m.TITLE)} — Code Walkthrough | MAT3121</title>
<link rel="stylesheet" href="katex/katex.min.css">
<style>body{{font:16px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1d2433;max-width:920px;margin:0 auto;padding:24px 20px 60px}}
a{{color:#1f5fbf}}h1{{font-size:1.9em;margin:.2em 0}}h2{{margin-top:1.8em;border-bottom:2px solid #e3e8ef;padding-bottom:4px;color:#17305c}}
.sub{{color:#5b6475}}.hl{{background:#f7f8fa;border:1px solid #e3e8ef;border-radius:8px;padding:8px 12px;overflow-x:auto;font-size:13.5px}}
.hl pre{{margin:0;white-space:pre-wrap;word-break:break-word}}.hl .hll{{background:#fff3c4;display:block}}.hl .linenos{{color:#5f6878;margin-right:8px}}
pre.out{{background:#111826;color:#d8e1ee;border-radius:8px;padding:12px 14px;overflow-x:auto;font-size:13.5px}}
.eq{{overflow-x:auto;margin:.6em 0}}figure{{margin:1em 0;text-align:center}}figure img{{max-width:100%;border:1px solid #e3e8ef;border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:14.5px}}td,th{{border:1px solid #dfe4ec;padding:6px 8px;vertical-align:top;text-align:left}}th{{background:#f1f4f8}}
.vid{{position:relative;padding-top:56.25%;margin:1em 0}}.vid iframe{{position:absolute;inset:0;width:100%;height:100%;border:0;border-radius:8px}}
.bar a{{margin-right:14px}}@media print{{.vid,.bar{{display:none}}h2{{break-after:avoid}}.hl,pre,figure{{break-inside:avoid}}}}{css}.hl .nn{{color:#0b6488}}.hl .vm,.hl .nv,.hl .bp{{color:#7d3399}}.hl .o,.hl .ow{{color:#4a4a4a}}.hl .c1,.hl .sd,.hl .c{{color:#3b6f7d}}.hl .mi,.hl .mf{{color:#2f7a4a}}.hl .s1,.hl .s2,.hl .sa{{color:#2b5a8a}}</style></head><body>
<div class="bar"><a href="../index.html">← Course home</a><a href="python/{lab}.py">Source {m.FILE}</a><a href="MAT3121-Lab{n}-Code-Walkthrough.pdf">PDF version</a></div>
<main><p class="sub">MAT 3121 Numerical Analysis II · Unit {m.UNIT} · Code walkthrough</p><h1>{html.escape(m.TITLE)}</h1>
<p>{html.escape(m.SUMMARY)}</p>{vh}
<p class="sub">Every line of <code>{m.FILE}</code> is explained below with the theory it implements, the program's real output, and an analysis of what the numbers show. Highlighted lines are the ones discussed in each paragraph.</p>
{''.join(body)}
<p class="sub" style="margin-top:3em">Figures produced by <a href="python/lab_figures.py">lab_figures.py</a>.</p></main></body></html>"""
    return doc, figs
if __name__=="__main__":
    for n in map(int,sys.argv[1:]):
        d,f=build(n); open(f"{R}/docs/walkthrough-lab{n}.html","w").write(d)
        for x in f: subprocess.run(["cp",f"{R}/{x}",f"{R}/docs/"])
        print(n,len(d))

import sys as _s; _s.path.insert(0,"/home/claude/tools"); import homebtn as _h; _h.run(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"docs"))
