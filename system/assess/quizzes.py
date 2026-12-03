from lib import *
import math
import random
def shuffle(mcq,seed):
    rnd=random.Random(seed); out=[]
    for t,opts,a,ex in mcq:
        idx=list(range(len(opts))); rnd.shuffle(idx)
        out.append((t,[opts[i] for i in idx],idx.index(a),ex))
    return out
def quiz(n,title,mcq,short,fname):
    mcq=shuffle(mcq,3121+n)
    L="ABCD"
    q=["\\begin{enumerate}[leftmargin=*,itemsep=4pt]"]
    for (t,opts,a,ex) in mcq: q.append("\\item "+t+"\\\\ "+"\\quad ".join(f"({L[i].lower()}) {o}" for i,o in enumerate(opts)))
    q.append("\\end{enumerate}")
    sh=[]
    for i,(t,s) in enumerate(short,11): sh.append(f"\\begin{{problem}}{{Question {i} \\hfill [5 marks]}}\n{t}\n\\end{{problem}}")
    body="\\noindent\\textbf{Time:} 40 minutes \\hfill \\textbf{Total:} 20 marks. Questions 1--10: one mark each. Questions 11--12: five marks each. Calculators allowed.\n\\subsection*{Part A: Multiple choice}\n"+"\n".join(q)+"\n\\subsection*{Part B: Short problems}\n"+"\n".join(sh)
    doc(fname,f"Quiz {n}",f"Quiz {n}: {title}","Unit "+str(n)+" $\\cdot$ 20 marks $\\cdot$ 40 minutes",body)
    s=["\\begin{center}\\small\\begin{tabular}{@{}clp{11.5cm}@{}}\\toprule Q & Ans & Reason\\\\\\midrule"]
    for i,(t,opts,a,ex) in enumerate(mcq,1): s.append(f"{i} & ({L[a].lower()}) & {ex}\\\\")
    s.append("\\bottomrule\\end{tabular}\\end{center}")
    for i,(t,sol) in enumerate(short,11): s.append(f"\\begin{{problem}}{{Question {i} \\hfill [5 marks]}}\n{t}\n\\end{{problem}}\n\\begin{{solution}}\n{sol}\n\\end{{solution}}")
    doc(fname+" - Solutions",f"Quiz {n} solutions",f"Quiz {n}: Solutions and Marking Scheme","Unit "+str(n)+" $\\cdot$ release after the quiz","\\subsection*{Part A}\n"+"\n".join(s[:len(mcq)+2])+"\n\\subsection*{Part B}\n"+"\n".join(s[len(mcq)+2:]))

# ---------- Quiz 1
A=np.array([[4,1,0],[1,4,1],[0,1,4.]]); b=np.array([5,6,5.])
xj=[np.zeros(3)]; 
for k in range(2): xj.append(sweep(A,b,xj[-1],gs=False))
xg=[np.zeros(3)]
for k in range(2): xg.append(sweep(A,b,xg[-1],gs=True))
ej=np.max(abs(xj[2]-1)); eg=np.max(abs(xg[2]-1))
B=np.array([[5,1],[1,2.]]); x=np.array([1,0.]); p=0; pw=[]
for k in range(2):
    y=B@x; mu=y[p]; p=int(np.argmax(abs(y))); x=y/y[p]; pw.append((y.copy(),mu,x.copy()))
l1=(7+math.sqrt(13))/2
q1_short=[
(r"Solve $4x_1+x_2=5,\ x_1+4x_2+x_3=6,\ x_2+4x_3=5$ (exact solution $(1,1,1)$) from $\mathbf{x}^{(0)}=\mathbf{0}$. (a) Perform two Jacobi iterations. (b) Perform two Gauss--Seidel iterations. (c) Compare the errors $\|\mathbf{x}-\mathbf{x}^{(2)}\|_\infty$.",
 rf"(a) Jacobi: $x_1=\frac{{5-x_2}}{{4}},\ x_2=\frac{{6-x_1-x_3}}{{4}},\ x_3=\frac{{5-x_2}}{{4}}$ [1]. $\mathbf{{x}}^{{(1)}}={V(xj[1],4)}$, $\mathbf{{x}}^{{(2)}}={V(xj[2],4)}$ [1.5].\\ (b) Gauss--Seidel: $\mathbf{{x}}^{{(1)}}={V(xg[1],4)}$, $\mathbf{{x}}^{{(2)}}={V(xg[2],4)}$ [1.5].\\ (c) Errors: Jacobi ${F(ej,4)}$, Gauss--Seidel ${F(eg,4)}$; Gauss--Seidel is more accurate ($\rho(T_j)={F(rho(Tj(A)),4)}$, $\rho(T_g)={F(rho(Tg(A)),4)}$) [1]."),
(r"Let $A=\begin{bmatrix}5&1\\1&2\end{bmatrix}$. (a) Use Gerschgorin's theorem to locate the eigenvalues. (b) Perform two iterations of the power method from $\mathbf{x}^{(0)}=(1,0)^T$. (c) Compare $\mu^{(2)}$ with the exact dominant eigenvalue.",
 rf"(a) Discs $|z-5|\leq1$ and $|z-2|\leq1$; $A$ symmetric, so $\lambda_1\in[4,6]$, $\lambda_2\in[1,3]$ (disjoint discs) [1.5].\\ (b) $\mathbf{{y}}^{{(1)}}={V(pw[0][0],4)}$, $\mu^{{(1)}}={F(pw[0][1],4)}$, $\mathbf{{x}}^{{(1)}}={V(pw[0][2],4)}$; $\mathbf{{y}}^{{(2)}}={V(pw[1][0],4)}$, $\mu^{{(2)}}={F(pw[1][1],4)}$ [2].\\ (c) $\lambda^2-7\lambda+9=0$, $\lambda_1=\frac{{7+\sqrt{{13}}}}{{2}}={F(l1)}$; error ${F(abs(pw[1][1]-l1),4)}$ [1.5].")]
q1_mcq=[
(r"$\|(2,-3,6)^T\|_2$ equals",["5","7","11","6"],1,r"$\sqrt{4+9+36}=7$."),
(r"For $A=\begin{bmatrix}1&-2\\3&4\end{bmatrix}$, $\|A\|_\infty$ equals",["6","7","5","10"],1,"Largest absolute row sum: $\\max(3,7)=7$."),
(r"If $\rho(T)=0.9$, the iteration $\mathbf{x}^{(k)}=T\mathbf{x}^{(k-1)}+\mathbf{c}$",["diverges","converges only from good starts","converges for every start","converges only if $\\|T\\|<1$"],2,"Fundamental theorem: converges for every $\\mathbf{x}^{(0)}$ iff $\\rho(T)<1$."),
("The Jacobi iteration matrix (with $A=D-L-U$) is",["$(D-L)^{-1}U$","$D^{-1}(L+U)$","$D(L+U)$","$(D+L)^{-1}U$"],1,"$T_j=D^{-1}(L+U)$."),
("Gauss--Seidel converges for every starting vector if $A$ is",["symmetric","nonsingular","symmetric positive definite","upper triangular"],2,"Theorem: SPD $\\Rightarrow$ Gauss--Seidel converges."),
(r"SOR with $\omega=2.3$",["converges faster than GS","diverges","equals Jacobi","converges only for SPD $A$"],1,"Kahan: $\\rho(T_\\omega)\\geq|\\omega-1|=1.3>1$."),
(r"If $\rho(T)=0.25$, the number of correct decimal digits gained per iteration is about",["0.25","0.60","1.39","4"],1,"$R=-\\log_{10}0.25=0.602$."),
("The power method converges at a rate governed by",["$|\\lambda_1|$","$|\\lambda_2/\\lambda_1|$","$|\\lambda_n/\\lambda_1|$","$\\|A\\|_\\infty$"],1,"Error $=O(|\\lambda_2/\\lambda_1|^k)$."),
(r"A Householder matrix $P=I-2\mathbf{w}\mathbf{w}^T$ with $\mathbf{w}^T\mathbf{w}=1$ satisfies",["$P^2=I$","$P^2=0$","$\\det P=1$","$P=I$"],0,"$P^2=I-4\\mathbf{ww}^T+4\\mathbf{w}(\\mathbf{w}^T\\mathbf{w})\\mathbf{w}^T=I$."),
(r"For $A=\begin{bmatrix}5&1&-1\\0&2&1\\1&1&-3\end{bmatrix}$, the Gerschgorin disc from row 3 is",["$|z+3|\\leq2$","$|z-3|\\leq2$","$|z+3|\\leq1$","$|z-5|\\leq2$"],0,"Centre $a_{33}=-3$, radius $|1|+|1|=2$.")]
quiz(1,"Iterative Techniques in Matrix Algebra",q1_mcq,q1_short,"MAT3121 Quiz 1 - Unit 1")

# ---------- Quiz 2
Fn=lambda v: np.array([v[0]**2+v[1]**2-5, v[0]*v[1]-2]); J=lambda v: np.array([[2*v[0],2*v[1]],[v[1],v[0]]])
o=newton(Fn,J,[2.2,0.8],n=2,tol=0); F0=Fn(np.array([2.2,0.8])); y0=o[1]-o[0]
G=lambda v: np.array([(1+math.sin(v[1]))/4,(1+math.cos(v[0]))/4])
g=[np.zeros(2)]
for k in range(60): g.append(G(g[-1]))
q2_short=[
(r"Apply two iterations of Newton's method to $x^2+y^2=5,\ xy=2$ starting from $(x_0,y_0)=(2.2,\,0.8)$. Exact root: $(2,1)$.",
 rf"$\mathbf{{F}}=(x^2+y^2-5,\ xy-2)$, $J=\begin{{bmatrix}}2x&2y\\y&x\end{{bmatrix}}$ [1]. At $(2.2,0.8)$: $\mathbf{{F}}={V(F0,4)}$, $J=\begin{{bmatrix}}4.4&1.6\\0.8&2.2\end{{bmatrix}}$, $\det J={F(np.linalg.det(J(o[0])),4)}$ [1]. $J\mathbf{{y}}=-\mathbf{{F}}$ gives $\mathbf{{y}}={V(y0)}$, $\mathbf{{x}}^{{(1)}}={V(o[1])}$ [1.5]. Second iteration: $\mathbf{{x}}^{{(2)}}={V(o[2])}$, error ${F(np.max(abs(o[2]-[2,1])),6)}$ (quadratic convergence) [1.5]."),
(r"Let $\mathbf{G}(x,y)=\big(\tfrac{1+\sin y}{4},\ \tfrac{1+\cos x}{4}\big)$ on $D=[0,1]^2$. (a) Show that $\mathbf{G}$ has a unique fixed point in $D$. (b) Perform two fixed-point iterations from $(0,0)$.",
 rf"(a) $g_1\in[0.25,\,{F((1+math.sin(1))/4,4)}]\subset[0,1]$, $g_2\in[{F((1+math.cos(1))/4,4)},\,0.5]\subset[0,1]$, so $\mathbf{{G}}(D)\subset D$ [1]. $|\partial g_1/\partial y|=|\cos y|/4\leq0.25$, $|\partial g_2/\partial x|=|\sin x|/4\leq0.25$, other partials $0$; all $\leq K/2$ with $K=0.5<1$, so a unique fixed point exists [1.5].\\ (b) $\mathbf{{x}}^{{(1)}}={V(g[1])}$, $\mathbf{{x}}^{{(2)}}={V(g[2])}$ [2]; limit ${V(g[-1])}$ [0.5].")]
q2_mcq=[
("Near a simple root, Newton's method for systems converges",["linearly","superlinearly but not quadratically","quadratically","cubically"],2,"Quadratic convergence when $J(\\mathbf{p})$ is nonsingular."),
("Broyden's method evaluates the Jacobian",["every iteration","every second iteration","only at $\\mathbf{x}^{(0)}$","never, not even at the start"],2,"$A_0=J(\\mathbf{x}^{(0)})$; later matrices are rank-one updates."),
(r"For $g(\mathbf{x})=\sum f_i(\mathbf{x})^2$, $\nabla g$ equals",["$J^T\\mathbf{F}$","$2J^T\\mathbf{F}$","$2J\\mathbf{F}$","$J^{-1}\\mathbf{F}$"],1,"$\\partial g/\\partial x_j=2\\sum_i f_i\\,\\partial f_i/\\partial x_j$."),
("For $n=2$, the fixed-point theorem requires $|\\partial g_i/\\partial x_j|\\leq$",["$K$","$K/2$","$2K$","$K^2$"],1,"Bound $K/n$ with $K<1$."),
("Each Newton step solves",["$J\\mathbf{y}=\\mathbf{F}$","$J\\mathbf{y}=-\\mathbf{F}$","$J^T\\mathbf{y}=-\\mathbf{F}$","$\\mathbf{F}\\mathbf{y}=-J$"],1,"$J(\\mathbf{x}^{(k)})\\mathbf{y}=-\\mathbf{F}(\\mathbf{x}^{(k)})$, $\\mathbf{x}^{(k+1)}=\\mathbf{x}^{(k)}+\\mathbf{y}$."),
("Broyden's method converges",["linearly","superlinearly","quadratically","not at all near a root"],1,"Superlinear convergence."),
("Steepest descent is mainly used to",["get a good starting point for Newton","compute the Jacobian","replace Gaussian elimination","prove existence of roots"],0,"It converges from far but slowly (linearly)."),
(r"For $\mathbf{F}=(x^2+y-3,\ x-y+1)$, $J(1,2)$ equals",["$\\begin{bmatrix}2&1\\\\1&-1\\end{bmatrix}$","$\\begin{bmatrix}1&1\\\\1&-1\\end{bmatrix}$","$\\begin{bmatrix}2&1\\\\-1&1\\end{bmatrix}$","$\\begin{bmatrix}2&2\\\\1&-1\\end{bmatrix}$"],0,"$J=\\begin{bmatrix}2x&1\\\\1&-1\\end{bmatrix}$ at $x=1$."),
("The Sherman--Morrison formula gives the inverse of",["a sum of two matrices","a rank-one update $A+\\mathbf{u}\\mathbf{v}^T$","the Jacobian","a symmetric matrix"],1,"$(A+\\mathbf{uv}^T)^{-1}=A^{-1}-\\frac{A^{-1}\\mathbf{uv}^TA^{-1}}{1+\\mathbf{v}^TA^{-1}\\mathbf{u}}$."),
("Per iteration, Newton's method for $n$ equations needs",["$n$ function values and $O(n)$ work","$n^2$ partial derivatives and an $O(n^3)$ solve","only $O(n^2)$ work","no linear solve"],1,"Jacobian evaluation and LU factorisation.")]
quiz(2,"Nonlinear Systems of Equations",q2_mcq,q2_short,"MAT3121 Quiz 2 - Unit 2")

# ---------- Quiz 3
f=lambda t,y: y+t; h=0.1; w=1.0; t=0; me=[]
for i in range(2):
    k1=f(t,w); ws=w+h*k1; k2=f(t+h,ws); wn=w+h/2*(k1+k2); me.append((k1,ws,k2,wn)); w=wn; t+=h
ex=2*math.exp(0.2)-0.2-1
f2=lambda t,y: -2*t*y; h=0.2; ks=[]
k1=h*f2(0,1); k2=h*f2(0.1,1+k1/2); k3=h*f2(0.1,1+k2/2); k4=h*f2(0.2,1+k3); w1=1+(k1+2*k2+2*k3+k4)/6
q3_short=[
(r"Use the Modified Euler method with $h=0.1$ to approximate $y(0.2)$ for $y'=y+t$, $y(0)=1$. Compare with the exact solution $y=2e^t-t-1$.",
 rf"$w_{{i+1}}=w_i+\frac h2[f(t_i,w_i)+f(t_{{i+1}},w_i+hf(t_i,w_i))]$ [1].\\ Step 1: $k_1={F(me[0][0])}$, $w^*={F(me[0][1])}$, $k_2={F(me[0][2])}$, $w_1={F(me[0][3])}$ [1.5].\\ Step 2: $k_1={F(me[1][0])}$, $w^*={F(me[1][1])}$, $k_2={F(me[1][2])}$, $w_2={F(me[1][3])}$ [1.5].\\ Exact $y(0.2)={F(ex)}$, error ${F(abs(ex-me[1][3]))}$ [1]."),
(r"Perform one step of the classical RK4 method with $h=0.2$ for $y'=-2ty$, $y(0)=1$. Compare with $y=e^{-t^2}$.",
 rf"$k_1=hf(0,1)={F(k1)}$; $k_2=hf(0.1,1+k_1/2)={F(k2)}$; $k_3=hf(0.1,1+k_2/2)={F(k3)}$; $k_4=hf(0.2,1+k_3)={F(k4)}$ [3].\\ $w_1=1+\frac16(k_1+2k_2+2k_3+k_4)={F(w1)}$ [1]; exact $e^{{-0.04}}={F(math.exp(-0.04))}$, error ${F(abs(w1-math.exp(-0.04)),8)}$ [1].")]
q3_mcq=[
("The global error of Euler's method is",["$O(h)$","$O(h^2)$","$O(h^3)$","$O(h^4)$"],0,"Local $O(h^2)$, global $O(h)$."),
("The global error of classical RK4 is",["$O(h^2)$","$O(h^3)$","$O(h^4)$","$O(h^5)$"],2,"Fourth order."),
("Modified Euler (Heun) is the RK2 method with",["$a_1=0,a_2=1,p=q=\\frac12$","$a_1=a_2=\\frac12,\\ p=q=1$","$a_1=1,a_2=0$","$a_1=\\frac14,a_2=\\frac34,p=q=\\frac23$"],1,"Average of slopes at both ends."),
("Euler's method for $y'=-50y$ is absolutely stable only if",["$h<0.02$","$h<0.04$","$h<0.1$","$h<0.5$"],1,"$|1-50h|<1\\iff h<0.04$."),
("A Lipschitz constant for $f(t,y)=ty$ on $0\\leq t\\leq2$ is",["1","2","4","$e^2$"],1,"$|\\partial f/\\partial y|=|t|\\leq2$."),
("Adams--Bashforth four-step needs how many starting values besides $w_0$?",["1","2","3","4"],2,"$w_1,w_2,w_3$, usually from RK4."),
("The Milne--Simpson method is",["strongly stable","weakly stable","unstable","A-stable"],1,"$P(\\lambda)=\\lambda^2-1$ has roots $\\pm1$ on the unit circle."),
("Which method is A-stable?",["Euler","RK4","Backward Euler","Adams--Bashforth 2"],2,"$|1/(1-z)|<1$ for all $\\mathrm{Re}\\,z<0$."),
("$y'''=f(t,y,y',y'')$ is rewritten as a system of",["1","2","3","4"],2,"$u_1=y,u_2=y',u_3=y''$ first-order equations."),
("Gragg extrapolation gains two orders per column because the error expansion contains",["only odd powers of $h$","only even powers of $h$","only $h$","no powers of $h$"],1,"Even powers of $h$.")]
quiz(3,"Initial-Value Problems for ODEs",q3_mcq,q3_short,"MAT3121 Quiz 3 - Unit 3")

# ---------- Quiz 4
h=1/3; a=-(2+4*h*h); Af=np.array([[a,1],[1,a]]); bf=np.array([0,-1.]); wf=np.linalg.solve(Af,bf); exf=np.sinh(2*np.array([1/3,2/3]))/math.sinh(2)
c=(2-math.cosh(1))/math.sinh(1); w5=math.cosh(.5)+c*math.sinh(.5)
q4_short=[
(r"Use the finite-difference method with $h=\tfrac13$ to solve $y''=4y$, $y(0)=0$, $y(1)=1$. Compare with $y=\dfrac{\sinh 2x}{\sinh 2}$.",
 rf"$\frac{{w_{{i+1}}-2w_i+w_{{i-1}}}}{{h^2}}=4w_i\Rightarrow w_{{i-1}}-(2+4h^2)w_i+w_{{i+1}}=0$, $2+4h^2={F(-a,6)}$ [1.5].\\ $i=1$: $-{F(-a,6)}w_1+w_2=0$; $i=2$: $w_1-{F(-a,6)}w_2=-1$ [1].\\ Solution $w_1={F(wf[0])}$, $w_2={F(wf[1])}$ [1.5]; exact ${F(exf[0])}$, ${F(exf[1])}$; errors ${F(abs(wf[0]-exf[0]))}$, ${F(abs(wf[1]-exf[1]))}$ [1]."),
(r"For $y''=y$, $y(0)=1$, $y(1)=2$, the two linear-shooting IVPs have solutions $y_1=\cosh x$ ($y_1(0)=1,y_1'(0)=0$) and $y_2=\sinh x$ ($y_2(0)=0,y_2'(0)=1$). Using $\cosh1=1.543081$, $\sinh1=1.175201$, $\cosh0.5=1.127626$, $\sinh0.5=0.521095$, find $y(0.5)$.",
 rf"$y=y_1+c\,y_2$ with $c=\frac{{\beta-y_1(1)}}{{y_2(1)}}=\frac{{2-1.543081}}{{1.175201}}={F(c)}$ [2.5].\\ $y(0.5)=1.127626+{F(c)}(0.521095)={F(w5)}$ [2]. (Here the IVPs are solved exactly, so this is the exact value.) [0.5]")]
q4_mcq=[
("In linear shooting, $y=y_1+c\\,y_2$ with $c=$",["$\\frac{\\beta-y_1(b)}{y_2(b)}$","$\\frac{y_1(b)}{y_2(b)}$","$\\beta-y_1(b)$","$\\frac{\\beta}{y_2(b)}$"],0,"Choose $c$ so that $y(b)=\\beta$."),
("Newton's method in nonlinear shooting needs $\\partial y(b,t)/\\partial t$, obtained from",["a secant step","the variational IVP for $z=\\partial y/\\partial t$","Richardson extrapolation","a finite-difference Jacobian only"],1,"$z''=f_yz+f_{y'}z'$, $z(a)=0$, $z'(a)=1$."),
("The central difference for $y''$ has truncation error",["$O(h)$","$O(h^2)$","$O(h^3)$","$O(h^4)$"],1,"$-\\frac{h^2}{12}y^{(4)}(\\xi)$."),
("Linear FD for $y''=py'+qy+r$ has a unique solution if $q\\geq0$ (for some $q>0$ bound) and",["$h<2/L$, $L=\\max|p|$","$h<L$","$h>2/L$","$p=0$"],0,"Diagonal dominance condition."),
("The linear FD system matrix is",["full","tridiagonal","upper triangular","diagonal"],1,"Each equation involves $w_{i-1},w_i,w_{i+1}$."),
("Rayleigh--Ritz minimises",["the residual at nodes","$I[u]=\\int_0^1(p(u')^2+qu^2-2fu)\\,dx$","$\\max|u-y|$","the truncation error"],1,"Variational principle."),
("With piecewise-linear hat functions the Ritz matrix is tridiagonal because",["$\\phi_i$ are orthogonal","$\\phi_i\\phi_j\\equiv0$ when $|i-j|>1$","$p$ is constant","$f=0$"],1,"Disjoint supports."),
("Richardson extrapolation of $O(h^2)$ FD results is",["$\\frac{4w(h/2)-w(h)}{3}$","$\\frac{w(h/2)+w(h)}{2}$","$2w(h/2)-w(h)$","$\\frac{16w(h/2)-w(h)}{15}$"],0,"Eliminates the $h^2$ term."),
("Nonlinear FD equations are solved by Newton's method whose Jacobian is",["full","tridiagonal","diagonal","singular"],1,"Same stencil structure."),
("In Rayleigh--Ritz with cubic B-splines, $a_{ij}=0$ when",["$|i-j|>1$","$|i-j|>3$","$i\\neq j$","never"],1,"B-spline supports overlap for $|i-j|\\leq3$ (band width 7).")]
quiz(4,"Boundary-Value Problems for ODEs",q4_mcq,q4_short,"MAT3121 Quiz 4 - Unit 4")

# ---------- Quiz 5
x=np.array([0,.25,.5,.75,1]); w=np.sin(math.pi*x); hs=[w.copy()]
for j in range(2):
    wn=w.copy(); wn[1:-1]=0.5*(w[:-2]+w[2:]); w=wn; hs.append(w.copy())
exh=math.exp(-math.pi**2/16)*np.sin(math.pi*x)
q5_short=[
(r"Solve $u_t=u_{xx}$, $u(0,t)=u(1,t)=0$, $u(x,0)=\sin\pi x$ with $h=0.25$ and $k=\tfrac1{32}$ (Bender--Schmidt) for two time steps. Compare with $u=e^{-\pi^2t}\sin\pi x$ at $t=\tfrac1{16}$.",
 rf"$\lambda=k/h^2=\frac12$: $w_{{i,j+1}}=\frac12(w_{{i-1,j}}+w_{{i+1,j}})$ [1].\\ $j=0$: $(w_1,w_2,w_3)={V(hs[0][1:4])}$. $j=1$: ${V(hs[1][1:4])}$ [1.5]. $j=2$: ${V(hs[2][1:4])}$ [1.5].\\ Exact at $t=\frac1{{16}}$: ${V(exh[1:4])}$; error at $x=0.5$: ${F(abs(hs[2][2]-exh[2]))}$ [1]."),
(r"Solve Laplace's equation on $0\leq x,y\leq3$ with $h=1$ and boundary values $u=x^2-y^2$. Explain why the answer is exact.",
 r"Unknowns $u_1=u(1,1)$, $u_2=u(2,1)$, $u_3=u(1,2)$, $u_4=u(2,2)$. Boundary values: $u(0,1)=-1$, $u(1,0)=1$, $u(3,1)=8$, $u(2,0)=4$, $u(0,2)=-4$, $u(1,3)=-8$, $u(3,2)=5$, $u(2,3)=-5$ [1.5].\\ $4u_1-u_2-u_3=0$, $4u_2-u_1-u_4=12$, $4u_3-u_1-u_4=-12$, $4u_4-u_2-u_3=0$ [1.5].\\ Solution $u_1=0,\ u_2=3,\ u_3=-3,\ u_4=0$ [1]. Exact because $x^2-y^2$ is harmonic and its fourth derivatives vanish, so the five-point formula has zero truncation error [1].")]
# verify Laplace
Al=np.array([[4,-1,-1,0],[-1,4,0,-1],[-1,0,4,-1],[0,-1,-1,4.]]); bl=np.array([-1+1,8+4,-4-8,5-5.])
assert np.allclose(np.linalg.solve(Al,bl),[0,3,-3,0]), np.linalg.solve(Al,bl)
q5_mcq=[
("$u_{xx}+4u_{xy}+3u_{yy}=0$ is",["elliptic","parabolic","hyperbolic","none"],2,"$B^2-4AC=16-12=4>0$."),
("The heat equation $u_t=\\alpha^2u_{xx}$ is",["elliptic","parabolic","hyperbolic","nonlinear"],1,"$B^2-4AC=0$."),
("The explicit scheme for $u_t=u_{xx}$ is stable if and only if",["$k/h^2\\leq\\frac12$","$k/h\\leq1$","$k\\leq h$","always"],0,"von Neumann: $|1-4\\lambda\\sin^2|\\leq1$."),
("Crank--Nicolson is",["conditionally stable, $O(k+h^2)$","unconditionally stable, $O(k^2+h^2)$","unstable","explicit"],1,"Trapezoidal in time."),
("The CFL condition for the explicit wave scheme is",["$\\alpha k/h\\leq1$","$k/h^2\\leq\\frac12$","$\\alpha h/k\\leq1$","$k\\leq h^2$"],0,"Numerical domain of dependence must contain the true one."),
("The five-point Laplacian has truncation error",["$O(h)$","$O(h^2)$","$O(h^4)$","$O(1)$"],1,"$\\frac{h^2}{12}(u_{xxxx}+u_{yyyy})$."),
("The Bender--Schmidt formula is",["$w_{i,j+1}=\\frac12(w_{i-1,j}+w_{i+1,j})$","$w_{i,j+1}=w_{i,j}$","$w_{i,j+1}=\\frac14(w_{i-1,j}+2w_{i,j}+w_{i+1,j})$","implicit"],0,"Explicit scheme with $\\lambda=\\frac12$."),
("Optimal SOR for Laplace on a square with $N$ intervals per side is",["$\\frac{2}{1+\\sin(\\pi/N)}$","$1$","$\\frac{1}{1+\\sin(\\pi/N)}$","$2$"],0,"$\\omega_{\\rm opt}=2/(1+\\sqrt{1-\\cos^2(\\pi/N)})$."),
("The backward-difference (implicit) heat scheme is",["unconditionally stable, first order in time","conditionally stable","second order in time","unstable"],0,"Amplification $1/(1+4\\lambda\\sin^2)$."),
("The explicit wave scheme with $\\lambda=\\alpha k/h=1$",["is unstable","reproduces the exact solution at grid points","is first order","needs $k\\to0$"],1,"It reduces to d'Alembert's formula on the grid.")]
quiz(5,"Numerical Solution of PDEs",q5_mcq,q5_short,"MAT3121 Quiz 5 - Unit 5")
