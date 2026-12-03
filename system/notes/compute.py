import sys, numpy as np
sys.path.insert(0, "/home/claude/notes/common")
from texhelp import *
setout("/home/claude/notes/u5/gen")
log = open("/home/claude/notes/u5/gen/log.txt", "w")
def L(*a): print(*a, file=log)
pi = np.pi

def gs_grid(U, fixed, rhs, h, k, tol=1e-10, maxit=500, w=1.0, record=None):
    """Gauss-Seidel / SOR on 5-point Poisson: interior update order: j (y) from top? use row by row bottom->top, left->right"""
    lam = (h/k)**2
    n, m = U.shape
    hist = []
    for it in range(1, maxit + 1):
        dmax = 0
        for j in range(1, m - 1):
            for i in range(1, n - 1):
                if fixed[i, j]: continue
                new = (U[i+1, j] + U[i-1, j] + lam*(U[i, j+1] + U[i, j-1]) - h*h*rhs[i, j])/(2*(1 + lam))
                new = (1 - w)*U[i, j] + w*new
                dmax = max(dmax, abs(new - U[i, j])); U[i, j] = new
        if record is not None: record.append((it, U.copy(), dmax))
        if dmax < tol: break
    return U, it

# ---------------- Example 1: foundational Laplace, 2x2 interior, top=100
h = 1/3
U = np.zeros((4, 4)); U[:, 3] = 100.0; U[0, 3] = U[3, 3] = 100.0  # corners irrelevant
fixed = np.ones((4, 4), bool); fixed[1:3, 1:3] = False
rec = []
gs_grid(U, fixed, np.zeros((4, 4)), h, h, tol=1e-6, maxit=60, record=rec)
rows = [["0", "0", "0", "0", "0", "--"]]
for it, Uk, d in rec[:12]:
    rows.append([str(it), f(Uk[1, 2], 6), f(Uk[2, 2], 6), f(Uk[1, 1], 6), f(Uk[2, 1], 6), e(d)])
table("ex1_lieb", ["$k$", "$u_1=u_{1,2}$", "$u_2=u_{2,2}$", "$u_3=u_{1,1}$", "$u_4=u_{2,1}$", r"max change"], rows, small=True)
L("ex1 iters", len(rec), rec[-1][1][1:3, 1:3])

# ---------------- Example 2: Burden 12.1 9 unknowns
n = 5; h = 0.125
xs = h*np.arange(n); ys = h*np.arange(n)
U = np.zeros((n, n)); fixed = np.ones((n, n), bool); fixed[1:4, 1:4] = False
U[:, 4] = 200*xs; U[4, :] = 200*ys
# direct solve
idx = {}
lab = 0
for j in range(3, 0, -1):
    for i in range(1, 4):
        lab += 1; idx[(i, j)] = lab
A = np.zeros((9, 9)); bb = np.zeros(9)
for (i, j), l in idx.items():
    A[l-1, l-1] = 4
    for (di, dj) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        ii, jj = i + di, j + dj
        if (ii, jj) in idx: A[l-1, idx[(ii, jj)]-1] = -1
        else: bb[l-1] += U[ii, jj]
sol = np.linalg.solve(A, bb)
L("ex2 A", A, bb, sol)
rows = []
for (i, j), l in sorted(idx.items(), key=lambda z: z[1]):
    rows.append([f"$w_{l}$", f"({xs[i]:.3f}, {ys[j]:.3f})", f(sol[l-1], 4), f(400*xs[i]*ys[j], 4)])
table("ex2_sol", ["Unknown", "$(x_i,y_j)$", "$w_{i,j}$", "$u=400xy$"], rows, small=True)
raw("ex2_A", r"\left[\begin{array}{rrrrrrrrr}" + r" \\ ".join(" & ".join(str(int(v)) for v in r) for r in A) + r"\end{array}\right]")
raw("ex2_b", r"\begin{bmatrix}" + r" \\ ".join(f"{v:g}" for v in bb) + r"\end{bmatrix}")
rec = []
U0 = U.copy()
gs_grid(U0, fixed, np.zeros((n, n)), h, h, tol=1e-6, maxit=200, record=rec)
rows = []
for it, Uk, d in rec[:8] + [rec[-1]]:
    vals = [Uk[i, j] for (i, j), l in sorted(idx.items(), key=lambda z: z[1])]
    rows.append([str(it)] + [f(v, 4) for v in vals] + [e(d)])
table("ex2_gs", ["$k$"] + [f"$w_{l}$" for l in range(1, 10)] + ["max change"], rows, small=True)
L("ex2 gs iters", len(rec))
# SOR optimal
wopt = 2/(1 + np.sin(pi*h/0.5))
for w in [1.0, wopt]:
    rec2 = []; U0 = U.copy(); gs_grid(U0, fixed, np.zeros((n, n)), h, h, tol=1e-6, maxit=200, w=w, record=rec2); L("sor w", w, len(rec2))

# ---------------- Example 3: Poisson xe^y (Burden 12.2) n=6, m=5
a_, b_, c_, d_ = 0, 2, 0, 1; N, M = 6, 5; hx = (b_ - a_)/N; ky = (d_ - c_)/M
X = a_ + hx*np.arange(N + 1); Y = c_ + ky*np.arange(M + 1)
U = np.zeros((N + 1, M + 1)); fixed = np.ones_like(U, bool); fixed[1:N, 1:M] = False
for i in range(N + 1):
    U[i, 0] = X[i]; U[i, M] = np.e*X[i]
for j in range(M + 1):
    U[0, j] = 0; U[N, j] = 2*np.exp(Y[j])
rhs = np.array([[X[i]*np.exp(Y[j]) for j in range(M + 1)] for i in range(N + 1)])
rec = []; gs_grid(U, fixed, rhs, hx, ky, tol=1e-10, maxit=1000, record=rec)
rows = []
for i in range(1, N):
    for j in range(1, M):
        rows.append([str(i), str(j), f(X[i], 4), f(Y[j], 4), f(U[i, j], 7), f(X[i]*np.exp(Y[j]), 7), e(abs(U[i, j] - X[i]*np.exp(Y[j])))])
table("ex3_poisson", ["$i$", "$j$", "$x_i$", "$y_j$", "$w_{i,j}$", "$u(x_i,y_j)$", "Error"], rows, small=True)
L("ex3 iters", len(rec))

# ---------------- Parabolic: Example 4 hand Bender-Schmidt, u(x,0)=sin pi x, h=0.25, k=1/32 (lam=1/2)
h = 0.25; k = 1/32; lam = k/h**2; xg = h*np.arange(5)
w = np.sin(pi*xg); W = [w.copy()]
for s in range(4):
    wn = w.copy(); wn[1:-1] = 0.5*(w[:-2] + w[2:]); w = wn; W.append(w.copy())
rows = []
for s, ws in enumerate(W):
    t = s*k
    rows.append([str(s), f(t, 5)] + [f(v, 6) for v in ws[1:4]] + [f(np.exp(-pi**2*t)*np.sin(pi*0.5), 6)])
table("ex4_bs", ["$j$", "$t_j$", "$w_{1,j}$ ($x=0.25$)", "$w_{2,j}$ ($x=0.5$)", "$w_{3,j}$ ($x=0.75$)", r"$u(0.5,t_j)$"], rows, small=True)

# Example 5: Burden forward diff h=0.1, k=0.0005 and k=0.01 at t=0.5
def forward(h, k, T, f0):
    m = int(round(1/h)); x = h*np.arange(m + 1); lam = k/h**2
    w = f0(x); steps = int(round(T/k))
    for s in range(steps):
        wn = w.copy(); wn[1:-1] = (1 - 2*lam)*w[1:-1] + lam*(w[:-2] + w[2:]); w = wn
    return x, w
def backward(h, k, T, f0):
    m = int(round(1/h)); x = h*np.arange(m + 1); lam = k/h**2
    n = m - 1; A = np.diag((1 + 2*lam)*np.ones(n)) + np.diag(-lam*np.ones(n-1), 1) + np.diag(-lam*np.ones(n-1), -1)
    w = f0(x)[1:-1]
    for s in range(int(round(T/k))): w = np.linalg.solve(A, w)
    return x, np.concatenate([[0], w, [0]])
def cn(h, k, T, f0, keep=False):
    m = int(round(1/h)); x = h*np.arange(m + 1); lam = k/h**2
    n = m - 1
    A = np.diag((1 + lam)*np.ones(n)) + np.diag(-lam/2*np.ones(n-1), 1) + np.diag(-lam/2*np.ones(n-1), -1)
    B = np.diag((1 - lam)*np.ones(n)) + np.diag(lam/2*np.ones(n-1), 1) + np.diag(lam/2*np.ones(n-1), -1)
    w = f0(x)[1:-1]; hist = [w.copy()]
    for s in range(int(round(T/k))): w = np.linalg.solve(A, B @ w); hist.append(w.copy())
    out = np.concatenate([[0], w, [0]])
    return (x, out, hist, A, B) if keep else (x, out)
f0 = lambda x: np.sin(pi*x)
x, wa = forward(0.1, 0.0005, 0.5, f0); _, wb = forward(0.1, 0.01, 0.5, f0)
_, wc = backward(0.1, 0.01, 0.5, f0); _, wd = cn(0.1, 0.01, 0.5, f0)
ex = np.exp(-pi**2*0.5)*np.sin(pi*x)
rows = [[f(x[i], 1), f(ex[i], 8), f(wa[i], 8), e(abs(wa[i]-ex[i])), (f"${wb[i]:.3e}$".replace("e+", r"\times10^{").replace("e-", r"\times10^{-") + "}$") if abs(wb[i]) > 1e-12 else "0"] for i in range(1, 10)]
# cleanup format of wb column
def sci(v):
    m_, ex_ = f"{v:.2e}".split("e"); return rf"${m_}\times10^{{{int(ex_)}}}$"
rows = [[f(x[i], 1), f(ex[i], 8), f(wa[i], 8), e(abs(wa[i]-ex[i])), sci(wb[i])] for i in range(1, 10)]
table("ex5_fwd", ["$x_i$", "$u(x_i,0.5)$", r"$w_{i,1000}$ ($k=0.0005$)", "Error", r"$w_{i,50}$ ($k=0.01$)"], rows, small=True)
rows = [[f(x[i], 1), f(ex[i], 8), f(wc[i], 8), e(abs(wc[i]-ex[i])), f(wd[i], 8), e(abs(wd[i]-ex[i]))] for i in range(1, 10)]
table("ex6_bwcn", ["$x_i$", "$u(x_i,0.5)$", "Backward diff.", "Error", "Crank--Nicolson", "Error"], rows, small=True)
L("fwd unstable max", np.max(np.abs(wb)))

# Example 7: hand CN h=0.25, k=1/16 lam=1, sin pi x, 2 steps
x, w, hist, A, B = cn(0.25, 1/16, 1/8, f0, keep=True)
rows = []
for s, hs in enumerate(hist):
    t = s/16
    rows.append([str(s), f(t, 4)] + [f(v, 6) for v in hs] + [f(np.exp(-pi**2*t)*np.sin(pi*0.25), 6), f(np.exp(-pi**2*t), 6)])
table("ex7_cn", ["$j$", "$t_j$", "$w_{1,j}$", "$w_{2,j}$", "$w_{3,j}$", r"$u(0.25,t_j)$", r"$u(0.5,t_j)$"], rows, small=True)
L("ex7 B w0", B @ hist[0], "A", A)

# ---------------- Hyperbolic: Example 8 Burden wave alpha=2, h=0.1, k=0.05, lam=1
def wave(alpha, h, k, T, fx, gx, start="taylor"):
    m = int(round(1/h)); x = h*np.arange(m + 1); lam = alpha*k/h
    w0 = fx(x); w1 = w0.copy()
    w1[1:-1] = (1 - lam**2)*w0[1:-1] + lam**2/2*(w0[2:] + w0[:-2]) + k*gx(x[1:-1])
    W = [w0, w1]
    for s in range(1, int(round(T/k))):
        wn = np.zeros_like(w0)
        wn[1:-1] = 2*(1 - lam**2)*W[-1][1:-1] + lam**2*(W[-1][2:] + W[-1][:-2]) - W[-2][1:-1]
        W.append(wn)
    return x, W
x, W = wave(2, 0.1, 0.05, 1.0, f0, lambda x: 0*x)
rows = [[f(x[i], 1), f(W[-1][i], 10), f(np.sin(pi*x[i])*np.cos(2*pi*1.0), 10)] for i in range(11)]
table("ex8_wave", ["$x_i$", "$w_{i,20}$", "$u(x_i,1)=\\sin\\pi x_i\\cos2\\pi$"], rows, small=True)
rows = []
for s in range(0, 6):
    rows.append([str(s), f(s*0.05, 2)] + [f(W[s][i], 6) for i in [1, 2, 3, 4, 5]])
table("ex8_steps", ["$j$", "$t_j$", "$x=0.1$", "$x=0.2$", "$x=0.3$", "$x=0.4$", "$x=0.5$"], rows, small=True)

# instability demo lam>1: alpha=2,h=0.1,k=0.06 (lam=1.2)
x, Wb = wave(2, 0.1, 0.06, 0.96, f0, lambda x: 0*x)
L("wave unstable max", max(np.max(np.abs(v)) for v in Wb), len(Wb))

# ---------------- Practice problems
# P1: Laplace unit square h=1/4, top u=sin(pi x), others 0; exact sin(pi x) sinh(pi y)/sinh(pi)
n = 5; h = 0.25; xs = h*np.arange(n)
U = np.zeros((n, n)); U[:, 4] = np.sin(pi*xs); fixed = np.ones((n, n), bool); fixed[1:4, 1:4] = False
rec = []; gs_grid(U, fixed, np.zeros((n, n)), h, h, tol=1e-6, maxit=200, record=rec)
idx = {}; lab = 0
for j in range(3, 0, -1):
    for i in range(1, 4):
        lab += 1; idx[(i, j)] = lab
exP1 = lambda x, y: np.sin(pi*x)*np.sinh(pi*y)/np.sinh(pi)
rows = []
for it, Uk, d in rec[:6] + [rec[-1]]:
    vals = [Uk[i, j] for (i, j), l in sorted(idx.items(), key=lambda z: z[1])]
    rows.append([str(it)] + [f(v, 5) for v in vals] + [e(d)])
table("p1_gs", ["$k$"] + [f"$u_{l}$" for l in range(1, 10)] + ["max change"], rows, small=True)
rows = [[f"$u_{l}$", f"({xs[i]:.2f}, {xs[j]:.2f})", f(U[i, j], 6), f(exP1(xs[i], xs[j]), 6), e(abs(U[i, j] - exP1(xs[i], xs[j])))] for (i, j), l in sorted(idx.items(), key=lambda z: z[1])]
table("p1_sol", ["Node", "$(x,y)$", "FD value", "Exact", "Error"], rows, small=True)
L("P1 iters", len(rec), "top", np.sin(pi*0.25), np.sin(pi*0.5))

# P2: Poisson -10(x^2+y^2+10) on [0,3]^2, h=1, u=0 boundary: 4 unknowns
# nodes u1=(1,2), u2=(2,2), u3=(1,1), u4=(2,1)
g = lambda x, y: -10*(x**2 + y**2 + 10)
A2 = np.array([[4, -1, -1, 0], [-1, 4, 0, -1], [-1, 0, 4, -1], [0, -1, -1, 4]], float)
b2 = -np.array([g(1, 2), g(2, 2), g(1, 1), g(2, 1)])
s2 = np.linalg.solve(A2, b2); L("P2", b2, s2)
U = np.zeros((4, 4)); fixed = np.ones((4, 4), bool); fixed[1:3, 1:3] = False
rhs = np.array([[g(i, j) for j in range(4)] for i in range(4)], float)
rec = []; gs_grid(U, fixed, rhs, 1, 1, tol=1e-6, maxit=100, record=rec)
rows = [[str(it), f(Uk[1, 2], 6), f(Uk[2, 2], 6), f(Uk[1, 1], 6), f(Uk[2, 1], 6), e(d)] for it, Uk, d in rec[:10]]
table("p2_gs", ["$k$", "$u_1$", "$u_2$", "$u_3$", "$u_4$", "max change"], rows, small=True)
L("P2 iters", len(rec))

# P3: explicit lam=1/2 triangle initial, h=0.2, k=0.02, 5 steps
h = 0.2; k = 0.02; xg = h*np.arange(6)
tri = lambda x: np.where(x <= 0.5, 2*x, 2*(1 - x))
w = tri(xg); Wt = [w.copy()]
for s in range(5):
    wn = w.copy(); wn[1:-1] = 0.5*(w[:-2] + w[2:]); w = wn; Wt.append(w.copy())
def exact_tri(x, t, N=400):
    s = 0
    for n_ in range(1, N):
        bn = 8/(n_*pi)**2*np.sin(n_*pi/2)
        s += bn*np.sin(n_*pi*x)*np.exp(-(n_*pi)**2*t)
    return s
rows = [[str(s), f(s*k, 2)] + [f(v, 6) for v in Wt[s][1:5]] for s in range(6)]
table("p3", ["$j$", "$t_j$", "$x=0.2$", "$x=0.4$", "$x=0.6$", "$x=0.8$"], rows, small=True)
rows = [[f(xg[i], 1), f(Wt[5][i], 6), f(exact_tri(xg[i], 0.1), 6), e(abs(Wt[5][i] - exact_tri(xg[i], 0.1)))] for i in range(1, 5)]
table("p3_cmp", ["$x_i$", "$w_{i,5}$", "$u(x_i,0.1)$ (Fourier)", "Error"], rows, small=True)

# P4: CN h=0.25, k=1/16 sin pi x -- same as ex7; reuse; also lam=1 heat with u(x,0)=x(1-x)? keep distinct: u(x,0)=sin(pi x)+sin(3pi x)?
f4 = lambda x: np.sin(2*pi*x)
x4, w4, hist4, A4, B4 = cn(0.25, 1/32, 1/16, f4, keep=True)
rows = []
for s, hs in enumerate(hist4):
    t = s/32
    rows.append([str(s), f(t, 5)] + [f(v, 6) for v in hs] + [f(np.exp(-4*pi**2*t), 6)])
table("p4", ["$j$", "$t_j$", "$w_{1,j}$", "$w_{2,j}$", "$w_{3,j}$", r"$u(0.25,t_j)=e^{-4\pi^2t_j}$"], rows, small=True)
L("P4", A4, B4, [B4 @ hh for hh in hist4[:2]], hist4)

# P5: wave u_tt=u_xx, f=x(1-x), g=0, h=0.2, k=0.1 lam=0.5, to t=0.5
fx5 = lambda x: x*(1 - x)
x5, W5 = wave(1, 0.2, 0.1, 0.5, fx5, lambda x: 0*x)
def ext_odd(x):
    xm = np.mod(x, 2.0)
    return np.where(xm <= 1, xm*(1 - xm), -(xm - 1)*(1 - (xm - 1)))
ex5 = lambda x, t: 0.5*(ext_odd(x + t) + ext_odd(x - t))
rows = [[str(s), f(s*0.1, 1)] + [f(W5[s][i], 6) for i in [1, 2, 3, 4]] for s in range(6)]
table("p5", ["$j$", "$t_j$", "$x=0.2$", "$x=0.4$", "$x=0.6$", "$x=0.8$"], rows, small=True)
rows = [[f(x5[i], 1), f(W5[5][i], 6), f(ex5(x5[i], 0.5), 6), e(abs(W5[5][i] - ex5(x5[i], 0.5)))] for i in range(1, 5)]
table("p5_cmp", ["$x_i$", "$w_{i,5}$", "$u(x_i,0.5)$", "Error"], rows, small=True)
L("P5 W", W5[:3])
log.close()
