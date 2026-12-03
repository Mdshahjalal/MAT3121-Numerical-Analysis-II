"""MAT3121 Labs: figures that visualise the output of each lab.
Run from the folder that contains lab1.py ... lab5.py:  python lab_figures.py
Every figure is computed with the functions defined in the lab files themselves."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import lab1, lab2, lab3, lab4, lab5

plt.rcParams.update({"figure.dpi": 150, "font.size": 11, "axes.grid": True, "grid.alpha": .3,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight"})
C = ["#1e3a2c", "#c4302b", "#b8913a", "#2f6db5", "#7a4fa0"]

def save(fig, name):
    fig.savefig(f"fig_{name}.png"); plt.close(fig); print("saved", name)

# ---------- Lab 1 ----------
n = 20
A = 2*np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1); b = A @ np.ones(n)
D = np.diag(np.diag(A)); L = -np.tril(A, -1); U = -np.triu(A, 1)
rj = lab1.spectral_radius(np.linalg.solve(D, L + U)); wopt = 2/(1 + np.sqrt(1 - rj**2))
ws = np.linspace(1.0, 1.98, 120)
rho = [lab1.spectral_radius(np.linalg.solve(D - w*L, (1 - w)*D + w*U)) for w in ws]
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(ws, rho, color=C[0], lw=2, label=r"$\rho(T_\omega)$")
ax.plot(ws, ws - 1, "--", color=C[2], lw=1.2, label=r"$\omega-1$")
ax.axvline(wopt, color=C[1], lw=1.2); ax.text(wopt + .01, .62, rf"$\omega_{{opt}}={wopt:.4f}$", color=C[1])
ax.set_xlabel(r"relaxation factor $\omega$"); ax.set_ylabel("spectral radius"); ax.set_ylim(.55, 1.0)
ax.set_title("Lab 1, Task 2: the spectral radius of SOR (n = 20)"); ax.legend(loc="lower left")
save(fig, "lab1_rho")

def history(omega=None):
    x = np.zeros(n); errs = []
    for k in range(1, 1400):
        if omega is None:
            x = (b - (A - np.diag(np.diag(A))) @ x)/np.diag(A)
        else:
            xo = x.copy()
            for i in range(n):
                s = b[i] - A[i, :i] @ x[:i] - A[i, i+1:] @ xo[i+1:]; x[i] = (1 - omega)*xo[i] + omega*s/A[i, i]
        errs.append(np.max(abs(x - 1)))
    return errs
fig, ax = plt.subplots(figsize=(7, 4))
for (lab, w), c in zip([("Jacobi", None), ("Gauss-Seidel", 1.0), (r"SOR $\omega=1.5$", 1.5), (rf"SOR $\omega_{{opt}}$", wopt)], C):
    ax.semilogy(history(w), color=c, lw=1.8, label=lab)
ax.set_xlabel("iteration k"); ax.set_ylabel(r"error $\|x^{(k)}-x\|_\infty$"); ax.set_ylim(1e-9, 2)
ax.set_title("Lab 1, Task 1: how fast each method converges"); ax.legend()
save(fig, "lab1_conv")

# ---------- Lab 2 ----------
x, hn = lab2.newton(lab2.F, lab2.J, [0.1, 0.1, -0.1]); x, hb = lab2.broyden(lab2.F, lab2.J, [0.1, 0.1, -0.1])
fig, ax = plt.subplots(figsize=(7, 4))
ax.semilogy(range(1, len(hn)+1), hn, "o-", color=C[0], lw=2, label="Newton (quadratic)")
ax.semilogy(range(1, len(hb)+1), hb, "s-", color=C[1], lw=2, label="Broyden (superlinear)")
ax.set_xlabel("iteration k"); ax.set_ylabel(r"step size $\|y^{(k)}\|_\infty$"); ax.legend()
ax.set_title("Lab 2, Tasks 1-2: step sizes on a logarithmic scale")
save(fig, "lab2_steps")

G = lambda v: np.array([v[0]**2 - 2*v[0] - v[1] + 0.5, v[0]**2 + 4*v[1]**2 - 4])
JG = lambda v: np.array([[2*v[0] - 2, -1], [2*v[0], 8*v[1]]])
fig, ax = plt.subplots(figsize=(7, 4.6))
t = np.linspace(0, 2*np.pi, 300); ax.plot(2*np.cos(t), np.sin(t), color=C[0], lw=2, label=r"$x^2+4y^2=4$")
xx = np.linspace(-2.4, 3.2, 300); ax.plot(xx, xx**2 - 2*xx + 0.5, color=C[2], lw=2, label=r"$y=x^2-2x+0.5$")
v = np.array([-1., -1.]); P = [v.copy()]
for k in range(14):
    v = v + np.linalg.solve(JG(v), -G(v)); P.append(v.copy())
P = np.array(P); ax.plot(P[:, 0], P[:, 1], ".-", color=C[1], lw=1, ms=6, label="Newton path from (-1,-1)")
for r in ([1.900677, 0.311219], [-0.222215, 0.993808]): ax.plot(*r, "k*", ms=13)
ax.set_xlim(-4, 5); ax.set_ylim(-2.5, 3); ax.set_aspect("equal"); ax.legend(loc="upper left", fontsize=9)
ax.set_title("Lab 2, Task 4: the two roots (stars) and a failing start")
save(fig, "lab2_basin")

# ---------- Lab 3 ----------
f = lambda t, y: y - t**2 + 1; exact = 9 - 0.5*np.exp(2); Ns = np.array([10, 20, 40, 80, 160])
fig, ax = plt.subplots(figsize=(7, 4.4))
for (name, m), c in zip([("Euler", lab3.euler), ("Heun", lab3.heun), ("RK4", lab3.rk4), ("AB4-AM3", lab3.ab4_am3)], C):
    ax.loglog(2/Ns, [abs(m(f, 0, 2, 0.5, N) - exact) for N in Ns], "o-", color=c, lw=2, label=name)
h = 2/Ns
for p, y0 in [(1, .5), (2, .12), (4, 2e-4)]: ax.loglog(h, y0*(h/h[0])**p, ":", color="gray", lw=1)
ax.text(h[0]*1.05, .5, "slope 1", color="gray"); ax.text(h[0]*1.05, .12, "slope 2", color="gray"); ax.text(h[0]*1.05, 2e-4, "slope 4", color="gray")
ax.set_xlabel("step size h"); ax.set_ylabel("error at t = 2"); ax.legend(loc="lower right")
ax.set_title("Lab 3, Task 1: error against step size (log-log)")
save(fig, "lab3_order")

ft = lambda t, y: -50*(y - np.cos(t)); ex = lambda t: (2500/2501)*np.cos(t) + (50/2501)*np.sin(t) - (2500/2501)*np.exp(-50*t)
fig, ax = plt.subplots(figsize=(7, 4))
tt = np.linspace(0, 1, 400); ax.plot(tt, ex(tt), color=C[0], lw=2.5, label="exact solution")
for N, c in [(20, C[1]), (30, C[3])]:
    hh = 1/N; ts = [0]; ys = [0.0]; y = 0.0
    for i in range(N): y = y + hh*ft(ts[-1], y); ts.append(ts[-1] + hh); ys.append(y)
    ax.plot(ts, ys, "o-", color=c, ms=3, lw=1, label=f"Euler h=1/{N}  |1-50h|={abs(1-50*hh):.2f}")
ax.set_ylim(-3, 4); ax.set_xlabel("t"); ax.set_ylabel("y"); ax.legend(fontsize=9)
ax.set_title("Lab 3, Task 3: stiffness and the stability limit h < 2/50")
save(fig, "lab3_stiff")

# ---------- Lab 4 ----------
ex4 = lambda x: np.exp(2)/(np.exp(4) - 1)*(np.exp(2*x) - np.exp(-2*x)) + x
p0 = lambda x: 0*x; q4 = lambda x: 4 + 0*x; r4 = lambda x: -4*x
Ns = np.array([4, 8, 16, 32]); es, ef, er = [], [], []
for N in Ns:
    xs, w = lab4.linear_shooting(p0, q4, r4, 0, 1, 0, 2, N); es.append(np.max(abs(w - ex4(xs))))
    xs, w = lab4.fd_linear(p0, q4, r4, 0, 1, 0, 2, N); ef.append(np.max(abs(w - ex4(xs))))
    xs, c = lab4.ritz_linear(lambda s: 1 + 0*s, lambda s: 1 + 0*s, lambda s: s, N); er.append(np.max(abs(c - (xs - np.sinh(xs)/np.sinh(1)))))
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.loglog(1/Ns, es, "o-", color=C[0], lw=2, label="linear shooting (RK4): order 4")
ax.loglog(1/Ns, ef, "s-", color=C[1], lw=2, label="finite differences: order 2")
ax.loglog(1/Ns, er, "^-", color=C[2], lw=2, label="Rayleigh-Ritz (Task 3): order 2")
ax.set_xlabel("step size h"); ax.set_ylabel("maximum nodal error"); ax.legend(fontsize=9)
ax.set_title("Lab 4: error against step size (log-log)")
save(fig, "lab4_order")

f4 = lambda x, y, yp: -yp**2 - y + np.log(x); fy = lambda x, y, yp: -1 + 0*y; fyp = lambda x, y, yp: -2*yp
xs, ws, t, k = lab4.nonlinear_shooting(f4, fy, fyp, 1, 2, 0, np.log(2), 4)
xf, wf, k2 = lab4.fd_nonlinear(f4, fy, fyp, 1, 2, 0, np.log(2), 4)
fig, ax = plt.subplots(figsize=(7, 4))
xx = np.linspace(1, 2, 200); ax.plot(xx, np.log(xx), color=C[0], lw=2, label=r"exact $y=\ln x$")
ax.plot(xs, ws, "o", color=C[1], ms=8, label="nonlinear shooting, h = 0.25")
ax.plot(xf, wf, "s", color=C[2], ms=6, mfc="none", mew=2, label="nonlinear finite differences, h = 0.25")
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.legend(); ax.set_title("Lab 4, Task 2: both methods follow ln x")
save(fig, "lab4_nonlin")

# ---------- Lab 5 ----------
U, k = lab5.laplace_sor(lambda x: np.sin(np.pi*x), 16, 2/(1 + np.sin(np.pi/16)))
fig, ax = plt.subplots(figsize=(6, 4.6))
g = np.linspace(0, 1, 17); cs = ax.contourf(g, g, U.T, 20, cmap="viridis"); fig.colorbar(cs, ax=ax)
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_aspect("equal"); ax.grid(False)
ax.set_title(r"Lab 5, Task 1: Laplace solution, $u(x,1)=\sin\pi x$, N = 16")
save(fig, "lab5_laplace")

tri = lambda x: 1 - abs(2*x - 1)
fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
for ax, lam, T in [(axs[0], 0.5, 0.1), (axs[1], 0.6, 0.1)]:
    for TT, c in [(0, C[0]), (0.03, C[2]), (T, C[1])]:
        x, w, t = lab5.heat_explicit(tri, 0.1, lam, TT) if TT else (np.arange(0, 1.05, .1), tri(np.arange(0, 1.05, .1)), 0)
        ax.plot(x, w, "o-", color=c, ms=3, label=f"t = {t:.2f}")
    ax.set_title(rf"explicit, $\lambda={lam}$" + ("  (stable)" if lam <= .5 else "  (unstable)")); ax.legend(fontsize=8); ax.set_xlabel("x")
fig.suptitle("Lab 5, Task 2: the explicit heat scheme with triangle data", y=1.03)
save(fig, "lab5_heat")

fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
for ax, kk, T in [(axs[0], 0.1, 1.0), (axs[1], 0.12, 1.2)]:
    xx = np.linspace(0, 1, 200)
    x, w, lam = lab5.wave_explicit(tri, lambda x: 0*x, 1.0, 0.1, kk, T)
    ax.plot(x, w, "o-", color=C[1], label=f"computed, t = {T}")
    if kk == 0.1: ax.plot(xx, -tri(xx), color=C[0], lw=1.5, alpha=.6, label="exact")
    ax.set_title(rf"$\lambda = \alpha k/h = {lam:.1f}$" + ("  (exact)" if lam == 1 else "  (CFL violated)")); ax.legend(fontsize=8); ax.set_xlabel("x")
fig.suptitle("Lab 5, Task 3: the wave equation and the CFL condition", y=1.03)
save(fig, "lab5_wave")
