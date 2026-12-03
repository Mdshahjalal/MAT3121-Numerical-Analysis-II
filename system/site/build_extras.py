import json, html, random, os
from quizzes import Q
ids = json.load(open('yt_ids.json'))
PL = ids.get('playlist')
UT = {1:"Iterative Techniques in Matrix Algebra",2:"Nonlinear Systems of Equations",3:"Initial-Value Problems for ODEs",4:"Boundary-Value Problems for ODEs",5:"Numerical Solution of PDEs"}
REPO = "https://github.com/Mdshahjalal/MAT3121-Numerical-Analysis-II"

CSS = """:root{--g:#1e3a2c;--y:#e9c46a;--t:#1f2328;--m:#59636e;--b:#d8dee4;--ok:#1a7f37;--no:#b42318}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--t);background:#fafaf7}
header{background:var(--g);color:#f2f0e6;padding:28px 20px}header .w,main{max-width:820px;margin:auto}header a{color:#f2f0e6}
h1{font-size:1.8rem;margin:.2em 0}main{padding:20px 20px 60px}a{color:#0b6e4f}
.q{background:#fff;border:1px solid var(--b);border-radius:10px;padding:16px 18px;margin:16px 0}
fieldset{border:0;margin:0;padding:0}legend{font-weight:600;margin-bottom:8px;padding:0}
label{display:block;padding:8px 10px;border:1px solid var(--b);border-radius:8px;margin:6px 0;cursor:pointer}
label:hover{background:#f3f6f4}input[type=radio]{margin-right:8px}
.fb{margin-top:8px;padding:8px 10px;border-radius:8px;display:none}.fb.ok{display:block;background:#e7f5ec;color:var(--ok)}.fb.no{display:block;background:#fdecea;color:var(--no)}
.fb span{color:var(--t)}button{font:inherit;padding:10px 18px;border-radius:8px;border:0;background:var(--g);color:#fff;cursor:pointer;margin-right:8px}
button.s{background:#e9ecef;color:var(--t)}#score{font-weight:600;margin-top:14px}nav.u a{margin-right:12px}
.note{background:#fff;border-left:4px solid var(--y);padding:10px 14px;border-radius:6px}.cbtn{display:inline-block;margin-top:8px;padding:8px 14px;border-radius:8px;background:var(--g);color:#fff;text-decoration:none;font-weight:600}.small{color:var(--m);font-size:.9rem}#certbox{margin-top:12px}
:focus-visible{outline:3px solid #e9c46a;outline-offset:2px}"""

def head(title, sub=''):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · MAT 3121</title><style>{CSS}</style></head><body>
<header><div class="w"><a href="index.html">← MAT 3121 Numerical Analysis II</a><h1>{html.escape(title)}</h1>{sub}</div></header><main>'''

FOOT = '</main></body></html>'

def vid(k):
    v = ids.get(k)
    return f'https://www.youtube.com/watch?v={v}' + (f'&list={PL}' if PL else '') if v else '#'

for u, qs in Q.items():
    rnd = random.Random(3121 + u)
    body = [head(f'Unit {u} self-check quiz', f'<p>{UT[u]} · 8 questions · instant feedback · nothing is recorded</p>')]
    body.append('<nav class="u" aria-label="Other quizzes">' + ' '.join(f'<a href="quiz-unit{i}.html"{" aria-current=page" if i==u else ""}>Unit {i}</a>' for i in Q) + '</nav>')
    body.append('<p class="note">Answer each question, then press <b>Check answers</b>. Every explanation points to the lecture that covers it. These questions are for practice only and are not taken from the course exams.</p><form id="quiz">')
    answers = []
    for n, (q, opts, ci, expl, lec) in enumerate(qs):
        order = list(range(len(opts))); rnd.shuffle(order)
        answers.append(order.index(ci))
        lab = ''.join(f'<label><input type="radio" name="q{n}" value="{j}">{html.escape(opts[o])}</label>' for j, o in enumerate(order))
        link = f'<a href="{vid(f"U{u}{lec}")}">Unit {u} {lec[0]}ecture {lec[1:]}</a>'
        body.append(f'<div class="q"><fieldset><legend>{n+1}. {html.escape(q)}</legend>{lab}</fieldset>'
                    f'<div class="fb" id="f{n}" role="status" aria-live="polite"></div>'
                    f'<template id="e{n}">{html.escape(expl)} <span>Review: {link}.</span></template></div>')
    body.append(f'''<button type="submit">Check answers</button><button type="reset" class="s">Try again</button><p id="score" role="status" aria-live="polite"></p></form>
<div id="certbox" class="note" hidden><b>Unit {u} passed.</b> You can now create your Unit {u} completion certificate. <a class="cbtn" href="certificate.html?u={u}">Get your certificate →</a></div>
<p class="small">Pass mark for the certificate: 6 of 8. You may retake the quiz; your best score is kept in this browser.</p>''')
    body.append(f'''<script src="cert-common.js?v=6"></script><script>
const A={json.dumps(answers)};
const f=document.getElementById('quiz');
f.addEventListener('submit',e=>{{e.preventDefault();let s=0;
A.forEach((a,i)=>{{const c=f.querySelector('input[name=q'+i+']:checked');const d=document.getElementById('f'+i);
const ex=document.getElementById('e'+i).innerHTML;
if(!c){{d.className='fb no';d.innerHTML='Not answered. '+ex;return;}}
if(+c.value===a){{s++;d.className='fb ok';d.innerHTML='Correct. '+ex;}}else{{d.className='fb no';d.innerHTML='Not quite. '+ex;}}}});
document.getElementById('score').textContent='Score: '+s+' / '+A.length+(s===A.length?' — excellent!':s>=6?' — good, review the ones you missed.':' — rewatch the linked lectures and try again.');
const cb=document.getElementById('certbox');
if(s>=CERT.pass){{setPass({u},s,A.length);cb.hidden=false;}}else{{cb.hidden=!getPass({u});}}}});
if(getPass({u}))document.getElementById('certbox').hidden=false;
f.addEventListener('reset',()=>{{document.querySelectorAll('.fb').forEach(d=>{{d.className='fb';d.innerHTML='';}});document.getElementById('score').textContent='';}});
</script>''')
    body.append(FOOT)
    open(f'docs/quiz-unit{u}.html', 'w').write(''.join(body))

# Help page
help_page = head('Getting help', '<p>Where to ask questions and what to do when you are stuck</p>') + f'''
<h2>Ask a question</h2>
<p>Post your question in the <a href="{REPO}/discussions">course discussion forum</a> (free GitHub account needed). Other learners and the MathEdges team can answer, and everyone benefits from the answer.</p>
<ul><li>Say which unit and lecture you are asking about, for example "Unit 3, Lecture 3, RK4 example".</li>
<li>Show your working: the step where your answer differs is usually the key.</li>
<li>For a quick comment on a specific moment in a video, you can also comment on the video on YouTube.</li></ul>
<h2>Found a mistake?</h2>
<p>Please report errors in the notes, handouts, captions or code in the <a href="{REPO}/discussions">forum</a> or as a <a href="{REPO}/issues">GitHub issue</a>, with the page or video time.</p>
<h2>When you are stuck</h2>
<ol><li>Rewatch the part of the video using its chapters (listed in each video description).</li>
<li>Work through the same example in the unit notes; every number is given.</li>
<li>Run the matching lab code and print each iteration.</li>
<li>Take the unit's self-check quiz: each explanation links to the lecture to review.</li></ol>
<h2>Before you start</h2>
<p>You should be comfortable with linear algebra (matrices, determinants, eigenvalues), calculus including Taylor series, ordinary differential equations, and the topics of Numerical Analysis I (root finding, interpolation, Gaussian elimination). For a refresher, see <a href="https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/">MIT 18.06 Linear Algebra</a> and <a href="https://ocw.mit.edu/courses/18-03-differential-equations-spring-2010/">MIT 18.03 Differential Equations</a> (free).</p>
<h2>Study plan</h2>
<p>Allow about 8–10 hours per unit: 1 hour of video, 3–4 hours working through notes and handouts, 2 hours of lab work, and the quiz and review video.</p>
''' + FOOT
open('docs/help.html', 'w').write(help_page)

# About / transparency
about = head('About this course', '<p>Who made it, how it was produced, and how to reuse it</p>') + f'''
<h2>Who made it</h2>
<p>MAT 3121 Numerical Analysis II is prepared by <b>MathEdges</b> for the Department of Mathematics, Jamalpur Science &amp; Technology University (JSTU), following the departmental syllabus and the main reference text, Burden, Faires &amp; Burden, <i>Numerical Analysis</i>.</p>
<h2>How the videos were produced</h2>
<p class="note">The lectures were produced with the help of AI tools. The narration is a <b>synthetic (computer-generated) voice</b>, not a recording of a real person, and the chalkboard slides were generated by computer. The content follows the course syllabus, and every worked example and every number on the boards was checked by computer calculation. Captions were written from the lecture scripts, not auto-generated.</p>
<p>If you find any mistake, please <a href="help.html">report it</a>; corrections are published here.</p>
<h2>Accessibility</h2>
<ul><li>All videos have accurate English captions.</li>
<li>Chalk colours on the green board meet WCAG 2.2 contrast requirements (6.4:1 to 10.8:1).</li>
<li>PDFs are text-based and tagged with document structure and language for screen readers.</li>
<li>Quizzes work with keyboard and screen readers.</li></ul>
<p>If something is not accessible to you, please tell us via the <a href="help.html">help page</a>.</p>
<h2>Licence</h2>
<p>Course materials: <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a> (share and adapt with attribution, non-commercial). Lab code: MIT License.</p>
''' + FOOT
open('docs/about.html', 'w').write(about)
print('ok')

import sys as _s; _s.path.insert(0,"/home/claude/tools"); import homebtn as _h; _h.run(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"docs"))
