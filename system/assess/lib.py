import numpy as np, math, subprocess, os
np.set_printoptions(precision=6, suppress=True)
def e(x,d=2):
    m,ex=f"{float(x):.{d}e}".split("e"); return f"${m}\\times10^{{{int(ex)}}}$"
def F(x,d=6):
    x=float(x)
    if abs(x)<0.5*10**-d: x=0.0
    return f"{x:.{d}f}"
def V(v,d=6): return "("+",\\ ".join(F(x,d) for x in v)+")"
def M(A,d=4):
    return "\\begin{bmatrix}"+"\\\\".join("&".join(F(x,d) for x in r) for r in A)+"\\end{bmatrix}"
def split(A):
    D=np.diag(np.diag(A)); L=-np.tril(A,-1); U=-np.triu(A,1); return D,L,U
def rho(T): return max(abs(np.linalg.eigvals(T)))
def Tj(A): D,L,U=split(A); return np.linalg.solve(D,L+U)
def Tg(A): D,L,U=split(A); return np.linalg.solve(D-L,U)
def Tw(A,w): D,L,U=split(A); return np.linalg.solve(D-w*L,(1-w)*D+w*U)
def sweep(A,b,x,w=1.0,gs=True):
    x=np.array(x,float); xo=x.copy()
    for i in range(len(b)):
        src=x if gs else xo
        s=b[i]-A[i,:i]@src[:i]-A[i,i+1:]@xo[i+1:]
        x[i]=(1-w)*xo[i]+w*s/A[i,i]
    return x
def iters(A,b,x0,tol,w=1.0,gs=True,maxit=10000):
    x=np.array(x0,float)
    for k in range(1,maxit+1):
        xn=sweep(A,b,x,w,gs)
        if np.max(abs(xn-x))/np.max(abs(xn))<tol: return k,xn
        x=xn
    return None,x
def rk4(f,t,y,h,n):
    y=np.atleast_1d(np.array(y,float)); out=[(t,y.copy())]
    for i in range(n):
        k1=h*f(t,y);k2=h*f(t+h/2,y+k1/2);k3=h*f(t+h/2,y+k2/2);k4=h*f(t+h,y+k3); y=y+(k1+2*k2+2*k3+k4)/6; t+=h; out.append((t,y.copy()))
    return out
def newton(Fn,J,x,n=50,tol=1e-12):
    x=np.array(x,float); out=[x.copy()]
    for k in range(n):
        y=np.linalg.solve(J(x),-Fn(x)); x=x+y; out.append(x.copy())
        if np.max(abs(y))<tol: break
    return out
PRE=r"""\documentclass[11pt]{article}
\usepackage{/home/claude/notes/common/mat3121}
\renewcommand{\unitshort}{%s}
\begin{document}\sloppy
\begin{tcolorbox}[enhanced,colback=navy,colframe=navy,arc=0pt]
{\color{white}\sffamily{\small Department of Mathematics, JSTU \hfill MAT 3121 Numerical Analysis II}\\[4pt]{\LARGE\bfseries %s}\\[2pt]{\small %s}}
\end{tcolorbox}
"""
def doc(fname,short,title,sub,body):
    os.makedirs("out",exist_ok=True)
    open(f"out/{fname}.tex","w").write(PRE%(short,title,sub)+body+"\n\\end{document}\n")
    for _ in range(2): r=subprocess.run(["pdflatex","-interaction=nonstopmode","-halt-on-error",fname+".tex"],cwd="out",capture_output=True,text=True)
    ov=open(f"out/{fname}.log",errors="ignore").read().count("Overfull")
    print(fname,"OK" if r.returncode==0 else "FAIL", "overfull",ov)
    if r.returncode: print([l for l in r.stdout.splitlines() if l.startswith("!") or l.startswith("l.")][:6])
def paper(fname,short,title,sub,instr,qs,solutions=False):
    b=["\\noindent\\textbf{Instructions.} "+instr+"\\par\\medskip"]
    for i,q in enumerate(qs,1):
        b.append(f"\\begin{{problem}}{{Question {i} \\hfill [{q['marks']} marks]}}\n{q['q']}\n\\end{{problem}}")
        if solutions: b.append("\\begin{solution}\n"+q['s']+"\n\\end{solution}\\bigskip")
    doc(fname,short,title,sub,"\n".join(b))
