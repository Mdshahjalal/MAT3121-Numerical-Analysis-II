import json, os, html
meta=json.load(open('/home/claude/notes/meta.json'))
ids=json.load(open('yt_ids.json')) if os.path.exists('yt_ids.json') else {}
UT={1:"Iterative Techniques in Matrix Algebra",2:"Nonlinear Systems of Equations",3:"Initial-Value Problems for ODEs",4:"Boundary-Value Problems for ODEs",5:"Numerical Solution of PDEs"}
PL=ids.get("playlist")
def vlink(key,label):
    v=ids.get(key)
    return f'<a href="https://www.youtube.com/watch?v={v}{"&list="+PL if PL else ""}">{label}</a>' if v else f'<span class="soon">{label} (video coming soon)</span>'
def wbtn(key,label):
    v=ids.get(key)
    return f'<a class="wb" href="https://www.youtube.com/watch?v={v}{"&list="+PL if PL else ""}" aria-label="Watch {label} on YouTube">&#9654; Watch</a>' if v else ''
APAGES={1: 22, 2: 18, 3: 13, 4: 15, 5: 11}
TDUR={1:'15 min',2:'9 min',3:'8 min',4:'7 min',5:'8 min'}
rows=[]; md=[]
for u in range(1,6):
    ms=[m for m in meta if m["unit"]==u]
    rows.append(f'<section><h2>Unit {u} · {UT[u]}</h2><p class="dl"><a href="notes/MAT3121-Unit{u}-Notes.pdf">Unit {u} notes (PDF)</a> · <a href="labs/MAT3121-Lab{u}.pdf">Lab {u} (PDF)</a> · <a href="labs/walkthrough-lab{u}.html">Lab {u} code walkthrough</a> · <a href="assignments/MAT3121-Assignment{u}.pdf">Assignment {u}</a> · <a href="assignments/MAT3121-Assignment{u}-Worked-Answers.pdf">Assignment {u} answers</a> · <a href="quiz-unit{u}.html">Unit {u} self-check quiz</a> · <a href="certificate.html?u={u}">Unit {u} certificate</a> · <a href="quiz.html?u={u}"><b>Official Quiz {u}</b></a> (solutions unlock after you submit) · <a href="feedback.html#unit{u}">Rate Unit {u}</a></p><table><tr><th>#</th><th>Lecture</th><th>Video</th><th>Min</th><th>Handout</th></tr>')
    md.append(f"\n### Unit {u} · {UT[u]}\n[Notes (PDF)](docs/notes/MAT3121-Unit{u}-Notes.pdf) · [Lab {u} (PDF)](docs/labs/MAT3121-Lab{u}.pdf) · [Self-check quiz](https://mdshahjalal.github.io/MAT3121-Numerical-Analysis-II/quiz-unit{u}.html)\n\n| # | Lecture | Min | Handout |\n|---|---|---|---|")
    for m in ms:
        k=f"U{u}L{m['num']}"; t=html.escape(m['title'])
        rows.append(f'<tr><td>L{m["num"]}</td><td>{vlink(k,t)}</td><td>{wbtn(k,"Unit "+str(u)+" Lecture "+str(m["num"]))}</td><td>{m["dur"]/60:.1f}</td><td><a href="handouts/MAT3121-U{u}-L{m["num"]}-Handout.pdf">PDF</a></td></tr>')
        v=ids.get(k); md.append(f"| L{m['num']} | {('['+m['title']+'](https://www.youtube.com/watch?v='+v+')') if v else m['title']} | {m['dur']/60:.1f} | [PDF](docs/handouts/MAT3121-U{u}-L{m['num']}-Handout.pdf) |")
    rows.append(f'<tr class="rev"><td>R</td><td>{vlink("R"+str(u),"Unit "+str(u)+" review and exam practice")}</td><td>{wbtn("R"+str(u),"Unit "+str(u)+" review")}</td><td>10</td><td>–</td></tr></table>'
        f'<div class="asg" id="assignment{u}"><div class="ah"><span class="ic" aria-hidden="true">&#9998;</span> Unit {u} Assignment</div>'
        f'<p>{UT[u]} · 4 questions · 40 marks · hand calculations and a computer task. Attempt it after the unit\'s lectures and review video, then take the self-check quiz.</p>'
        f'<div class="ar"><a class="ab" href="assignments/MAT3121-Assignment{u}.pdf">Assignment {u} questions (PDF)</a>'
        +(f'<a class="ab yt" href="https://www.youtube.com/watch?v={ids["T"+str(u)]}&list={PL}">&#9654; Video solution ({TDUR[u]})</a>' if ids.get("T"+str(u)) else '')+
        f'<a class="ab o" href="assignments/MAT3121-Assignment{u}-Worked-Answers.pdf">Detailed worked answers ({APAGES[u]} pages, PDF)</a></div>'
        f'<p class="ah2">Work every question yourself first. Then watch the step-by-step video solution and compare your working line by line with the detailed answers.</p></div>'
        f'<div class="rate" data-u="{u}"><div class="rs" aria-hidden="true">★★★★★</div><div class="rt"><b>Finished Unit {u}? Rate it in 5 minutes</b><span class="rl">Your anonymous feedback improves the videos, notes and labs for everyone.</span></div><a class="rb" href="feedback.html#unit{u}">Rate Unit {u} →</a></div></section>')
    v=ids.get("R"+str(u)); md.append(f"| R | {('[Unit '+str(u)+' review](https://www.youtube.com/watch?v='+v+')') if v else 'Unit '+str(u)+' review'} | 10 | – |")
    md.append(f"\n**Unit {u} assignment** (4 questions, 40 marks): [Questions (PDF)](docs/assignments/MAT3121-Assignment{u}.pdf) · [Detailed worked answers (PDF)](docs/assignments/MAT3121-Assignment{u}-Worked-Answers.pdf)"+(f" · [Video solution](https://www.youtube.com/watch?v={ids['T'+str(u)]})" if ids.get('T'+str(u)) else ''))
pl=f'<a class="btn" href="https://www.youtube.com/playlist?list={PL}">▶ Watch the full playlist</a>' if PL else '<a class="btn" href="https://www.youtube.com/@MathEdges">▶ MathEdges on YouTube</a>'
labwt='<p><b>Line-by-line code walkthroughs</b> (every Python line explained, linked to the theory, with the real output analysed; MATLAB files mapped to their Python twins):</p><ul>'+"".join(f'<li>Lab {u} · {UT[u]}: <a href="labs/walkthrough-lab{u}.html">read online</a> · <a href="labs/MAT3121-Lab{u}-Code-Walkthrough.pdf">PDF</a> · {vlink(f"L{u}","video walkthrough")}</li>' for u in range(1,6))+'</ul>'
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MAT 3121 Numerical Analysis II · Open Course · MathEdges</title>
<meta name="description" content="Free university course in Numerical Analysis II: 31 video lectures with notes, handouts and Python/MATLAB labs. Iterative methods, eigenvalues, nonlinear systems, ODE and PDE numerics.">
<style>
:root{{--g:#1e3a2c;--y:#e9c46a;--t:#1f2328;--m:#59636e;--b:#d8dee4}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--t);background:#fafaf7}}
.rate{{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:18px 0 4px;padding:16px 20px;border-radius:14px;background:linear-gradient(120deg,#1e3a2c,#2c5440);color:#f2f0e6}}.rate .rs{{font-size:1.7em;color:#e9c46a;letter-spacing:2px}}.rate .rt{{flex:1;min-width:220px}}.rate .rt b{{display:block;font-size:1.05em}}.rate .rl{{font-size:.88em;opacity:.85}}.rate .rb{{background:#e9c46a;color:#1e3a2c;font-weight:700;padding:10px 18px;border-radius:10px;text-decoration:none;white-space:nowrap}}.rate .rb:hover{{filter:brightness(1.07)}}.rate.done .rs{{color:#7fd1b9}}header{{background:var(--g);color:#f2f0e6;padding:48px 20px 40px}}header .w,main{{max-width:960px;margin:auto}}
h1{{font-size:2.2rem;margin:.2em 0}}header p{{color:#cfd8d0;max-width:720px}}.btn{{display:inline-block;margin:12px 12px 0 0;padding:10px 18px;border-radius:8px;background:var(--y);color:#1b1b1b;font-weight:600;text-decoration:none}}
.btn.o{{background:transparent;color:#f2f0e6;border:1px solid #f2f0e6}}main{{padding:24px 20px 60px}}
h2{{margin-top:2.2em;border-bottom:2px solid var(--g);padding-bottom:4px}}table{{width:100%;border-collapse:collapse;font-size:.95rem}}.asg{{margin-top:16px;background:#fff;border:1px solid #d8dee4;border-left:5px solid #e9c46a;border-radius:10px;padding:14px 16px}}.asg .ah{{font-weight:700;font-size:1.08rem;color:var(--g)}}.asg .ic{{color:#b8913a}}.asg p{{margin:.35em 0}}.asg .ar{{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 4px}}.ab{{display:inline-block;padding:7px 14px;border-radius:8px;background:var(--g);color:#fff;text-decoration:none;font-weight:600;font-size:.92rem}}.ab.yt{{background:#c4302b}}.ab.o{{background:#fff;color:var(--g);border:1.5px solid var(--g)}}.ab:hover{{opacity:.9}}.asg .ah2{{color:var(--m);font-size:.9rem}}
th,td{{text-align:left;padding:7px 8px;border-bottom:1px solid var(--b)}}th{{color:var(--m);font-weight:600}}td:nth-child(4){{color:var(--m)}}.wb{{display:inline-block;white-space:nowrap;padding:3px 10px;border-radius:6px;background:#c4302b;color:#fff;font-size:.85rem;font-weight:600;text-decoration:none}}.wb:hover{{background:#a52722}}tr.rev td{{background:#f3f1e6}}
a{{color:#0b6e4f}}.dl{{margin:.3em 0 .8em}}.soon{{color:var(--m)}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:16px}}
.card{{background:#fff;border:1px solid var(--b);border-radius:10px;padding:14px}}.card b{{display:block;margin-bottom:4px}}footer{{color:var(--m);font-size:.85rem;max-width:960px;margin:auto;padding:0 20px 40px}}
</style></head><body>
<header><div class="w"><div>MathEdges · Department of Mathematics, Jamalpur Science &amp; Technology University (JSTU)</div><h1>MAT 3121 Numerical Analysis II</h1>
<p>A complete, free university course: 31 chalkboard video lectures (10–12 minutes each), a welcome video and five unit reviews, with matching notes, one-page handouts, homework answers and Python/MATLAB labs. Every number on every board is checked by computer. The videos use a synthetic narrator voice; <a href="about.html" style="color:#e9c46a">read how the course was made</a>.</p>
{pl}<a class="btn o" href="guide/MAT3121-Course-Guide.pdf">Course guide &amp; syllabus (PDF)</a><a class="btn o" href="help.html">Get help &amp; ask questions</a><a class="btn o" href="certificate.html">🎓 Unit certificates</a><a class="btn o" href="feedback.html">★ Give feedback</a></div></header>
<main>
<div class="grid"><div class="card"><b>Watch</b>{vlink("W0","Start with the course welcome")}</div><div class="card"><b>Read</b>Unit notes follow the videos board by board, with exam problems and full solutions.</div><div class="card"><b>Practise</b>Handouts with homework answers, five Python/MATLAB labs, and a self-check quiz for each unit.</div><div class="card"><b>Certify</b>Pass a unit quiz (6 of 8) and <a href="certificate.html">create your own unit completion certificate</a>.</div><div class="card"><b>Rate</b><a href="feedback.html">Rate each unit</a> when you finish it, and take the <a href="feedback.html#course">end-of-course survey</a>. <a href="feedback.html#results">See results</a>.</div><div class="card"><b>Ask</b><a href="help.html">Get help</a> in the course discussion forum.</div></div>
{"".join(rows)}
<h2>Labs: source code</h2><p><a href="https://github.com/Mdshahjalal/MAT3121-Numerical-Analysis-II/tree/main/docs/labs/python">Python</a> (tested; NumPy) · <a href="https://github.com/Mdshahjalal/MAT3121-Numerical-Analysis-II/tree/main/docs/labs/matlab">MATLAB/Octave</a> versions of the core functions.</p>{labwt}
<h2>How to study</h2><ol><li>Watch each video once, then again with its handout, copying every board.</li><li>Redo every worked example by hand with a calculator.</li><li>Attempt the homework before checking the answer.</li><li>Run the lab code and change the numbers.</li><li>Use the unit review video and the notes' practice problems before each test.</li></ol>
</main><footer>Main reference: Burden, Faires &amp; Burden, <i>Numerical Analysis</i>. Course materials © MathEdges, licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>; lab code under the MIT License. · <a href="about.html">About this course &amp; accessibility</a> · <a href="help.html">Help</a></footer><script>(async()=>{{let P;try{{P=await fetch('https://script.google.com/macros/s/AKfycbwa1qpLbHwT0X7n7Xbseg1QhRRnUEKNbToLQ6XxhiiDNeFCs4X89yriQYFrx67OsC2rog/exec').then(r=>r.json())}}catch(e){{}}document.querySelectorAll('.rate').forEach(d=>{{const u=d.dataset.u,g=P&&P.groups&&P.groups['unit'+u],l=d.querySelector('.rl');let did;try{{did=localStorage.getItem('mat3121fb_unit'+u)}}catch(e){{}}if(did){{d.classList.add('done');d.querySelector('.rt b').textContent='Thank you for rating Unit '+u+'!';d.querySelector('.rb').textContent='See the results →';d.querySelector('.rb').href='feedback.html#results';return}}if(P&&P.open&&P.open['unit'+u]===false){{d.style.display='none';return}}if(g&&g.n&&!g.few&&g.m.OV1){{l.textContent='Rated '+(g.m.OV1[0]/g.m.OV1[1]).toFixed(1)+' / 5 by '+g.n+' learners so far. Add your voice.'}}else if(g&&g.n){{l.textContent=g.n+' learner'+(g.n>1?'s have':' has')+' rated this unit so far. Add your voice.'}}}})}})();</script></body></html>'''
open('docs/index.html','w').write(page)
readme=f'''# MAT 3121 Numerical Analysis II — Open Course

Free, complete university course by **[MathEdges](https://www.youtube.com/@MathEdges)** (Department of Mathematics, Jamalpur Science & Technology University): 31 chalkboard video lectures with notes, handouts and Python/MATLAB labs.

**Course website:** https://mdshahjalal.github.io/MAT3121-Numerical-Analysis-II/ · **Course guide:** [PDF](docs/guide/MAT3121-Course-Guide.pdf)

## Contents
- Unit 1 Iterative techniques in matrix algebra (Jacobi, Gauss–Seidel, SOR, power method, Householder, QR)
- Unit 2 Nonlinear systems (fixed point, Newton, Broyden, steepest descent)
- Unit 3 Initial-value problems (Euler, Taylor, Runge–Kutta, extrapolation, multistep, stability)
- Unit 4 Boundary-value problems (shooting, finite differences, Rayleigh–Ritz)
- Unit 5 PDEs (Laplace/Poisson, heat, wave; stability and CFL)
{"".join(x+chr(10) for x in md)}
## Labs
`docs/labs/python/lab1.py` … `lab5.py` (Python 3 + NumPy, tested) and `docs/labs/matlab/` (core functions). Line-by-line walkthroughs: `docs/labs/walkthrough-lab1.html` … `lab5` (PDF versions alongside). Run `python lab1.py` and compare with the reference output in each lab sheet.

## Licence
Text, slides, notes and handouts: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Lab code: MIT License (see `LICENSE-CODE`).
'''
open('README.md','w').write(readme)
print("ok", len(page))

import sys as _s; _s.path.insert(0,"/home/claude/tools"); import homebtn as _h; _h.run("docs")
