import json, glob, os
D={1:"lec1",2:"lec",3:"lec3",4:"lec4",5:"lec5"}
UT={1:"Iterative Techniques in Matrix Algebra",2:"Nonlinear Systems of Equations",3:"Initial-Value Problems for ODEs",4:"Boundary-Value Problems for ODEs",5:"Numerical Solution of PDEs"}
import re
MAP=[("\\|","‖"),("\\sum","Σ"),("\\partial","∂"),("\\neq","≠"),("\\rho","ρ"),("\\leq","≤"),("\\geq","≥"),("\\Leftrightarrow","⇔"),("\\Rightarrow","⇒"),("\\to","→"),("\\infty","∞"),("\\lambda","λ"),("\\omega","ω"),("\\alpha","α"),("\\beta","β"),("\\pi","π"),("\\Delta","Δ"),("\\nabla","∇"),("\\ldots","…"),("\\dots","…"),("\\cdot","·"),("\\times","×"),("\\sqrt","√"),("\\ ", " "),("\\,",""),("\\;"," ")]
def plain(t):
    t=re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}",r"\1/\2",t)
    t=re.sub(r"\\(?:mathbf|mathrm|text|textbf|operatorname)\{([^{}]*)\}",r"\1",t)
    for a,b in MAP: t=t.replace(a,b)
    t=re.sub(r"\^\{([^{}]*)\}",r"^(\1)",t); t=re.sub(r"_\{([^{}]*)\}",r"_\1",t)
    t=re.sub(r"\\[A-Za-z]+","",t); t=t.replace("{","").replace("}","").replace("$","")
    t=t.replace("((","(").replace("))",")")
    return re.sub(r"\s+"," ",t)
TAGS={0:"numerical analysis, MAT3121, JSTU, online course",1:"Jacobi method, Gauss-Seidel, SOR, power method, Householder, QR algorithm, eigenvalues",2:"Newton method systems, Broyden method, steepest descent, nonlinear equations",3:"Euler method, Runge-Kutta, RK4, Adams predictor corrector, stiff ODE",4:"shooting method, finite difference method, boundary value problem, Rayleigh-Ritz",5:"Laplace equation, heat equation, Crank-Nicolson, wave equation, CFL condition"}
def mmss(t): t=int(t); return f"{t//60}:{t%60:02d}"
def chapters(tl):
    out=[]; last=None
    for t,name in tl["chapters"]:
        name=name.replace(" (contd.)","").strip()
        if name==last: continue
        if out and t-out[-1][0]<10: continue
        out.append((0 if not out else t,name)); last=name
    return out
def entry(path_tl, title, desc, files, unit=0):
    tl=json.load(open(path_tl)); ch=chapters(tl)
    s=[f"TITLE: {title}"[:107], "", "DESCRIPTION:", plain(desc), "",
       "Course pack (PDF): "+"; ".join(files), "", "Chapters:"]
    s+= [f"{mmss(t)} {n}" for t,n in ch]
    s+= ["", "#NumericalAnalysis #Mathematics #JSTU #MAT3121", "TAGS: numerical analysis, MAT3121, JSTU, "+TAGS[unit], f"LENGTH: {mmss(tl['T'])}", "-"*70, ""]
    return "\n".join(s)
out=["MAT 3121 NUMERICAL ANALYSIS II - YOUTUBE UPLOAD KIT","="*70,"",
"PLAYLIST TITLE: MAT 3121 Numerical Analysis II (JSTU) - Complete Video Course",
"PLAYLIST DESCRIPTION:","A complete undergraduate course in Numerical Analysis II: iterative methods and eigenvalues, nonlinear systems, initial- and boundary-value problems for ODEs, and finite-difference methods for PDEs. 31 chalkboard lectures of 10-12 minutes, a welcome video and five unit review videos. Every lecture has matching unit notes, a one-page handout, homework with answers, Python/MATLAB labs, quizzes and assignments (see the course pack). Department of Mathematics, JSTU.","",
"UPLOAD SETTINGS (all videos): Category Education; Language English; Captions: upload the matching .srt file (English); Made for kids: No; add each video to the playlist in the order below.","", "-"*70, ""]
out.append(entry("/home/claude/rev/W0_tl.json","MAT3121 Numerical Analysis II | Course Welcome","How the course works: the five units, the course pack, how to study with the videos, assessment and support.",["Course Guide and Syllabus"]))
for u in range(1,6):
    for L in sorted(glob.glob(f"/home/claude/{D[u]}/L?_tl.json")):
        n=os.path.basename(L)[1]; head=open(L.replace("_tl.json",".txt"),encoding="utf8").readline()[1:].split("|",1)[1].strip()
        lines=open(L.replace("_tl.json",".txt"),encoding="utf8").read().splitlines()
        outs=[l[2:].strip() for l in lines if l.startswith("t ") and l[2:3].isdigit()][:3]
        desc=f"Unit {u}: {UT[u]} - Lecture {n}. "+head+". In this lecture you will learn to: "+"; ".join(o.split('. ',1)[-1].replace('$','') for o in outs)+"."
        out.append(entry(L,f"MAT3121 U{u} L{n} | {head}",desc,[f"Unit {u} Notes (section {n})",f"Handout U{u} L{n}"],u))
    if os.path.exists(f"/home/claude/rev/R{u}_tl.json"):
        out.append(entry(f"/home/claude/rev/R{u}_tl.json",f"MAT3121 Unit {u} Review | {UT[u]}",f"Revision of Unit {u} with a complete exam-style problem solved step by step and the common mistakes that cost marks.",[f"Unit {u} Notes (practice problems and formula sheet)",f"Quiz {u}",f"Assignment {u}"],u))
open("/home/claude/course/youtube/MAT3121 YouTube Upload Kit.txt","w",encoding="utf8").write("\n".join(out))
print(len(out))
