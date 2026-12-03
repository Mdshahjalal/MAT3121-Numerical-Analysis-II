import subprocess, os
L={
1:("Iterative Techniques in Matrix Algebra",["Implement Jacobi, Gauss--Seidel and SOR and verify them on a test matrix.","Relate iteration counts to the spectral radius and find the optimal relaxation factor experimentally.","Compute all eigenvalues of a symmetric matrix by Householder reduction followed by shifted QR."],
 r"Jacobi: $x_i^{(k)}=\big(b_i-\sum_{j\neq i}a_{ij}x_j^{(k-1)}\big)/a_{ii}$. SOR: $x_i^{(k)}=(1-\omega)x_i^{(k-1)}+\omega\,\big(b_i-\sum_{j<i}a_{ij}x_j^{(k)}-\sum_{j>i}a_{ij}x_j^{(k-1)}\big)/a_{ii}$. For SPD tridiagonal $A$: $\omega_{\rm opt}=2/(1+\sqrt{1-\rho(T_j)^2})$. Householder: $P=I-2\mathbf{ww}^T$; QR: $A^{(k+1)}=R^{(k)}Q^{(k)}$ with Wilkinson shift and deflation.",
 ["Run Task 1 and explain why the iteration counts fall from Jacobi to Gauss--Seidel to optimal SOR, using $\\rho(T_j)$, $\\rho(T_g)=\\rho(T_j)^2$ and $\\rho(T_{\\omega_{\\rm opt}})=\\omega_{\\rm opt}-1$.","Task 1 stops on a relative change of $10^{-8}$, yet the Jacobi error is about $9\\times10^{-7}$. Explain, using $\\|\\mathbf{e}^{(k)}\\|\\leq\\frac{\\rho}{1-\\rho}\\|\\mathbf{x}^{(k)}-\\mathbf{x}^{(k-1)}\\|$ (approximately).","Extend Task 2 to $\\omega\\in[0.1,1.9]$ in steps of $0.05$, plot $\\rho(T_\\omega)$ and mark $\\omega_{\\rm opt}$ and the Kahan line $|\\omega-1|$.","Why does the power method need 124 iterations in Task 3 while shifted QR finds all six eigenvalues in a few steps each?"]),
2:("Nonlinear Systems of Equations",["Implement Newton's method, Broyden's method and steepest descent for systems.","Observe quadratic versus superlinear convergence in the printed step sizes.","Use steepest descent to find a starting point and study basins of attraction of Newton's method."],
 r"Newton: $J(\mathbf{x}^{(k)})\mathbf{y}=-\mathbf{F}(\mathbf{x}^{(k)})$, $\mathbf{x}^{(k+1)}=\mathbf{x}^{(k)}+\mathbf{y}$. Broyden: $A_k^{-1}=A_{k-1}^{-1}+\frac{(\mathbf{s}_k-A_{k-1}^{-1}\mathbf{y}_k)\mathbf{s}_k^TA_{k-1}^{-1}}{\mathbf{s}_k^TA_{k-1}^{-1}\mathbf{y}_k}$. Steepest descent on $g=\mathbf{F}^T\mathbf{F}$ with $\nabla g=2J^T\mathbf{F}$ and quadratic interpolation for the step $\alpha$.",
 ["From the Newton step sizes, verify that each step is roughly the square of the previous one (scaled). What happens to the ratios for Broyden?","Count function and Jacobian evaluations for both methods. When is Broyden cheaper overall?","In Task 4, start Newton from 20 random points in $[-3,3]^2$ and record which root (if any) is found. Sketch the basins.","Explain why steepest descent is not used to finish the computation."]),
3:("Initial-Value Problems for ODEs",["Implement Euler, Heun, RK4 and the AB4--AM3 predictor--corrector.","Measure the order of each method from error ratios when $h$ is halved.","Solve a second-order equation as a system and observe stiffness."],
 r"Global errors: Euler $O(h)$, Heun $O(h^2)$, RK4 and AB4--AM3 $O(h^4)$, so halving $h$ divides the error by about 2, 4, 16, 16. Absolute stability of Euler for $y'=\lambda y$: $|1+h\lambda|<1$.",
 ["Confirm the error ratios $\\approx2,4,16$. Why does AB4--AM3 approach 16 more slowly than RK4?","Why does Euler's method fail for $h=0.05$ in Task 3 but work for $h=1/30$? Relate to $h<2/50$.","Replace backward Euler by the trapezoidal rule (Crank--Nicolson) in Task 3. What changes?","Compare your RK4 results with \\texttt{scipy.integrate.solve\\_ivp} using \\texttt{method='RK45'} and a tight tolerance."]),
4:("Boundary-Value Problems for ODEs",["Implement linear and nonlinear shooting with RK4.","Implement linear and nonlinear finite differences with the Thomas algorithm.","Implement the piecewise-linear Rayleigh--Ritz method."],
 r"Linear shooting: $y=y_1+\frac{\beta-y_1(b)}{y_2(b)}y_2$. Nonlinear shooting: Newton on the slope $t$ with $z''=f_yz+f_{y'}z'$, $z(a)=0$, $z'(a)=1$. Finite differences: $-(1+\frac h2p_i)w_{i-1}+(2+h^2q_i)w_i-(1-\frac h2p_i)w_{i+1}=-h^2r_i$. Ritz: $A\mathbf{c}=\mathbf{b}$, $a_{ij}=\int(p\phi_i'\phi_j'+q\phi_i\phi_j)$, $b_i=\int f\phi_i$.",
 ["From Task 1, estimate the orders of shooting with RK4 and of finite differences.","Apply one Richardson step $(4w_{h/2}-w_h)/3$ to the finite-difference results of Task 1 and report the new error.","Why does nonlinear finite differences need fewer Newton steps than nonlinear shooting in Task 2?","Show that the Ritz errors in Task 3 decrease like $h^2$."]),
5:("Numerical Solution of PDEs",["Solve Laplace's equation by Gauss--Seidel and optimal SOR.","Compare explicit and Crank--Nicolson schemes for the heat equation and observe the stability limit.","Solve the wave equation and verify the CFL condition."],
 r"Five-point formula: $u_{i,j}=\frac14(u_{i-1,j}+u_{i+1,j}+u_{i,j-1}+u_{i,j+1})$, $\omega_{\rm opt}=2/(1+\sin(\pi/N))$. Heat: explicit stable iff $\lambda=k/h^2\leq\frac12$; Crank--Nicolson unconditionally stable. Wave: stable iff $\lambda=\alpha k/h\leq1$, exact on the grid when $\lambda=1$.",
 ["Explain the growth in sweeps for Gauss--Seidel when $N$ doubles, and why SOR grows only linearly.","Why does the smooth initial value $\\sin\\pi x$ hide the instability at $\\lambda=0.52$, while triangle data reveal it at $\\lambda=0.6$?","Crank--Nicolson with $\\lambda=10$ is stable but less accurate. Explain using the amplification factor for high-frequency modes.","Why is the wave scheme exact for $\\lambda=1$?"])}
for n,(title,obj,bg,disc) in L.items():
    out=subprocess.run(["python3",f"lab{n}.py"],capture_output=True,text=True).stdout
    code=open(f"lab{n}.py").read()
    doc=r"""\documentclass[10pt]{article}
\usepackage{/home/claude/notes/common/mat3121}
\usepackage{fancyvrb}
\renewcommand{\unitshort}{Lab %d}
\begin{document}\sloppy
\begin{tcolorbox}[enhanced,colback=navy,colframe=navy,arc=0pt]
{\color{white}\sffamily{\small MAT 3121 Numerical Analysis II $\cdot$ Computer Laboratory}\\[3pt]{\LARGE\bfseries Lab %d: %s}\\[2pt]{\small Python 3 (NumPy) $\cdot$ MATLAB/Octave versions of the core functions are provided $\cdot$ 2 hours}}
\end{tcolorbox}
\begin{keyidea}[Objectives]\begin{enumerate}[leftmargin=*,itemsep=0pt]%s\end{enumerate}\end{keyidea}
\subsection*{Background}
%s
\subsection*{Procedure}
\begin{enumerate}[leftmargin=*]
\item Open \texttt{lab%d.py} (listed in the appendix). Read each function and match it to the algorithm in the notes.
\item Run \texttt{python lab%d.py}. Your output must agree with the reference output below to the digits shown.
\item Answer the discussion questions; include any extra code and plots in your report.
\end{enumerate}
\subsection*{Reference output}
\begin{Verbatim}[fontsize=\footnotesize,frame=single]
%s\end{Verbatim}
\subsection*{Discussion questions}
\begin{enumerate}[leftmargin=*]%s\end{enumerate}
\subsection*{Report checklist}
Code (with comments), printed output, answers to the discussion questions, at least one plot, and a one-paragraph conclusion. Submit as a single PDF.
\clearpage
\subsection*{Appendix: \texttt{lab%d.py}}
\begin{Verbatim}[fontsize=\scriptsize,frame=single,numbers=left]
%s\end{Verbatim}
\end{document}
"""%(n,n,title,"".join("\\item "+o for o in obj),bg,n,n,out,"".join("\\item "+d for d in disc),n,code)
    os.makedirs("sheets",exist_ok=True); fn=f"MAT3121 Lab {n} - {title.replace(' for ODEs','')}"
    open(f"sheets/{fn}.tex","w").write(doc)
    for _ in range(2): r=subprocess.run(["pdflatex","-interaction=nonstopmode","-halt-on-error",fn+".tex"],cwd="sheets",capture_output=True,text=True)
    print(fn, "OK" if r.returncode==0 else [l for l in r.stdout.splitlines() if l.startswith("!")], open(f"sheets/{fn}.log",errors="ignore").read().count("Overfull"))
