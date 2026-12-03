import re,glob,os,sys,subprocess
sys.path.insert(0,'/home/claude/notes'); import conv
TITLES={1:"Iterative Techniques in Matrix Algebra",2:"Nonlinear Systems of Equations",3:"Initial-Value Problems for Ordinary Differential Equations",4:"Boundary-Value Problems for Ordinary Differential Equations",5:"Numerical Solution of Partial Differential Equations"}
REFS={1:{r"Section 6":"Lecture 4",r"Section 8.1":"Lecture 5",r"Theorem~\ref{thm:conv}":"Lecture 3",r"Theorem~\ref{thm:sdd}":"Lecture 3"},
2:{r"Lemma~\ref{lem:sm}":"Lecture 4",r"Section 4.1":"Lecture 3",r"Section 5.3":"Lecture 4",r"Section 6.2":"Lecture 5",r"Theorem~\ref{thm:fp}":"Lecture 2"},
3:{r"Definition~\ref{def:root}":"Lecture 7",r"Section 3 (Theorem~\ref{thm:eulerr})":"Lecture 1",r"Section 6.2":"Lecture 3",r"Section 9.2":"Lecture 6",r"Theorem~\ref{thm:eulerr}":"Lecture 1",r"Section 3":"Lecture 1"},
4:{r"Section 3.1":"Lecture 1",r"Section 5.1 and Theorem~\ref{thm:fd}":"Lecture 3",r"Theorem~\ref{thm:fd}":"Lecture 3",r"Section 5.1":"Lecture 3",r"Section 7.2":"Lecture 5",r"Theorem~\ref{thm:var}":"Lecture 5"},
5:{r"Section 4.1 and Theorem~\ref{thm:fwd}":"Lecture 3",r"Section 4.3 and Theorem~\ref{thm:cn}":"Lecture 4",r"Theorem~\ref{thm:fwd}":"Lecture 3",r"Theorem~\ref{thm:cn}":"Lecture 4",r"Section 3.1":"Lecture 1",r"Section 4.1":"Lecture 3",r"Section 4.3":"Lecture 4",r"Section 5":"Lecture 5"}}
FIX={5:[("0.213387","0.213388")]}
def build(u):
    src=open(f"/home/claude/src/u{u}/unit{u}.tex",encoding="utf8").read()
    ut=re.search(r"\\unittitle\{.*",src).group(0)
    lo=re.search(r"\\begin\{keyidea\}\[Learning Outcomes\].*?\\end\{keyidea\}",src,re.S).group(0)
    pr=src[src.index(r"\section{Practice Problem Set"):src.index(r"\end{document}")]
    for a,b in sorted(REFS[u].items(),key=lambda x:-len(x[0])): pr=pr.replace(a,b)
    for a,b in FIX.get(u,[]): pr=pr.replace(a,b)
    d={1:"lec1",2:"lec",3:"lec3",4:"lec4",5:"lec5"}[u]
    vids=sorted(glob.glob(f"/home/claude/{d}/out/*.mp4"))
    Ls=sorted(glob.glob(f"/home/claude/{d}/L?.txt"))
    body=[]
    for L,v in zip(Ls,vids):
        body.append(conv.lecture(u,os.path.basename(L)[:-4],os.path.basename(v))); body.append("\\clearpage")
    lst="\n".join(f"\\item Lecture {i+1}: \\texttt{{{conv.fixtext(os.path.basename(v))}}}" for i,v in enumerate(vids))
    doc=rf"""\documentclass[11pt]{{article}}
\usepackage{{../common/mat3121}}
\renewcommand{{\unitshort}}{{Unit {u}: {TITLES[u]}}}
\begin{{document}}
{ut}
\tableofcontents
\vspace{{4pt}}
{lo}
\begin{{keyidea}}[How to use these notes]
Each section of these notes matches one video lecture, board by board: the same headings, the same derivations and the same worked examples, with every number verified by computer. Watch the video first, then work through the section with pen and paper, attempt the homework at the end of the section, and finally solve the exam-style problems at the end of the unit before reading their complete solutions.
\begin{{enumerate}}[leftmargin=*,itemsep=0pt]\small
{lst}
\end{{enumerate}}
\end{{keyidea}}
\clearpage
{chr(10).join(body)}
{pr}
\end{{document}}
"""
    os.makedirs(f"u{u}",exist_ok=True); open(f"u{u}/MAT3121_Unit{u}_Notes.tex","w",encoding="utf8").write(doc)
    for _ in range(2):
        r=subprocess.run(["pdflatex","-interaction=nonstopmode","-halt-on-error",f"MAT3121_Unit{u}_Notes.tex"],cwd=f"u{u}",capture_output=True,text=True)
    if r.returncode: print(r.stdout[-2500:])
    else: print("OK u",u, re.findall(r"Output written on .*",r.stdout))
for u in map(int,sys.argv[1:]): build(u)
