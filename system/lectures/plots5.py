import numpy as np, math
W_, Y_, P_, C_, G_ = "#f2f0e6", "#fade76", "#f6a3b6", "#96d6f0", "#ace496"
BB = dict(boxstyle="round,pad=0.25", fc="#1e3a2c", ec="none")
NAMES = {"star", "plate", "sorconv", "heatmap", "unstable", "xiplot", "string", "cfl", "mol"}

def leg(ax, loc="best", out=False):
    kw = dict(fontsize=22, labelcolor="linecolor", frameon=True, facecolor="#1e3a2c", edgecolor="none", framealpha=1)
    if out: ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), **kw)
    else: ax.legend(loc=loc, **kw)

def sweeps(omega):
    h = 0.125; n = 4; w = np.zeros((n + 1, n + 1)); xs = np.arange(n + 1) * h
    w[:, n] = 200 * xs; w[n, :] = 200 * xs
    ch = []
    for it in range(60):
        mx = 0
        for j in range(1, n):
            for i in range(1, n):
                z = 0.25 * (w[i + 1, j] + w[i - 1, j] + w[i, j + 1] + w[i, j - 1]); new = (1 - omega) * w[i, j] + omega * z
                mx = max(mx, abs(new - w[i, j])); w[i, j] = new
        ch.append(mx)
        if mx < 1e-6: break
    return ch

def draw(name, fig, chalk_axes):
    if name in ("star", "plate"): fig.set_size_inches(8.5, 8.5)
    ax = fig.add_subplot(111); chalk_axes(ax)
    if name == "star":
        for v in range(5): ax.plot([v, v], [0, 4], color=W_, alpha=.25, lw=1); ax.plot([0, 4], [v, v], color=W_, alpha=.25, lw=1)
        c = (2, 2); nb = [(3, 2), (1, 2), (2, 3), (2, 1)]
        for p in nb: ax.plot([c[0], p[0]], [c[1], p[1]], color=Y_, lw=4)
        ax.plot(*c, "o", ms=30, color=Y_); ax.text(c[0], c[1], "4", ha="center", va="center", fontsize=24, color="#1e3a2c", weight="bold")
        labs = {(3, 2): "$w_{i+1,j}$", (1, 2): "$w_{i-1,j}$", (2, 3): "$w_{i,j+1}$", (2, 1): "$w_{i,j-1}$"}
        for p in nb:
            ax.plot(*p, "o", ms=26, color=C_); ax.text(p[0], p[1], "$-1$", ha="center", va="center", fontsize=18, color="#1e3a2c")
            dx, dy = (p[0] - 2) * .45, (p[1] - 2) * .45
            ax.text(p[0] + dx, p[1] + dy + (0.0 if dy == 0 else 0), labs[p], ha="center", va="center", fontsize=24, color=C_, bbox=BB)
        ax.text(2.35, 1.6, "$w_{i,j}$", fontsize=24, color=Y_, bbox=BB)
        ax.set_xlim(-0.2, 4.2); ax.set_ylim(-0.2, 4.2); ax.set_aspect("equal"); ax.axis("off")
    elif name == "plate":
        xs = [0, 1, 2, 3]
        for v in xs: ax.plot([v, v], [0, 3], color=W_, alpha=.35, lw=1.5); ax.plot([0, 3], [v, v], color=W_, alpha=.35, lw=1.5)
        ax.plot([0, 3], [3, 3], color=P_, lw=6); ax.text(1.5, 3.3, "top edge $100^\\circ$", ha="center", fontsize=24, color=P_)
        ax.plot([0, 0, 3, 3], [3, 0, 0, 3], color=C_, lw=4); ax.text(-0.35, 1.5, "$0^\\circ$", fontsize=24, color=C_, ha="center"); ax.text(3.35, 1.5, "$0^\\circ$", fontsize=24, color=C_, ha="center"); ax.text(1.5, -0.4, "$0^\\circ$", fontsize=24, color=C_, ha="center")
        pts = {(1, 2): ("$u_1$", "37.5"), (2, 2): ("$u_2$", "37.5"), (1, 1): ("$u_3$", "12.5"), (2, 1): ("$u_4$", "12.5")}
        for (x, y), (lab, val) in pts.items():
            ax.plot(x, y, "o", ms=22, color=Y_, zorder=5); ax.text(x + .2, y + .18, lab, fontsize=24, color=Y_, bbox=BB)
        ax.set_xlim(-0.7, 3.7); ax.set_ylim(-0.7, 3.7); ax.set_aspect("equal"); ax.axis("off")
    elif name == "sorconv":
        gs = sweeps(1.0); so = sweeps(2 / (1 + math.sin(math.pi / 4)))
        ax.semilogy(range(1, len(gs) + 1), gs, "o-", color=P_, lw=3, ms=7, label=f"Gauss–Seidel ({len(gs)} sweeps)")
        ax.semilogy(range(1, len(so) + 1), so, "o-", color=Y_, lw=3, ms=7, label=f"SOR, $\\omega=1.1716$ ({len(so)} sweeps)")
        ax.axhline(1e-6, color=G_, ls="--", lw=2); ax.set_xlabel("sweep", fontsize=22); ax.set_ylabel("largest change", fontsize=22); ax.grid(alpha=.15, color=W_); leg(ax, "upper right")
    elif name == "heatmap":
        x = np.linspace(0, 1, 200)
        for t, c in zip([0, 0.03125, 0.0625, 0.125, 0.25], [W_, Y_, C_, P_, G_]):
            ax.plot(x, np.exp(-math.pi ** 2 * t) * np.sin(math.pi * x), color=c, lw=3.5, label=f"$t={t:g}$")
        ax.set_xlabel("x", fontsize=22); ax.set_ylabel("temperature $u(x,t)$", fontsize=22); leg(ax, out=True)
        ax.set_title(r"$u=e^{-\pi^2t}\sin\pi x$: heat spreads out and decays", color=W_, fontsize=22)
    elif name == "unstable":
        h = 0.1; x = np.arange(0, 1.0001, h)
        for lam, c, lab in [(0.05, G_, r"$\lambda=0.05$ (stable)"), (1.0, P_, r"$\lambda=1$ (unstable)")]:
            k = lam * h * h; n = int(round(0.5 / k)); w = np.sin(math.pi * x); m = []
            for j in range(n):
                w[1:-1] = (1 - 2 * lam) * w[1:-1] + lam * (w[2:] + w[:-2]); m.append(np.max(np.abs(w)))
            ax.semilogy(np.arange(1, n + 1) * k, m, color=c, lw=3.5, label=lab)
        t = np.linspace(0, 0.5, 100); ax.semilogy(t, np.exp(-math.pi ** 2 * t), "--", color=Y_, lw=2.5, label="exact max $|u|$")
        ax.set_xlabel("t", fontsize=22); ax.set_ylabel(r"$\max_i|w_{i,j}|$", fontsize=22); ax.grid(alpha=.15, color=W_); leg(ax, "upper left")
    elif name == "xiplot":
        bh = np.linspace(0, math.pi, 300); s = np.sin(bh / 2) ** 2; lam = 1.0
        ax.axhspan(-1, 1, color=G_, alpha=.08)
        ax.plot(bh, 1 - 4 * lam * s, color=P_, lw=3.5, label="explicit $1-4\\lambda s$")
        ax.plot(bh, 1 / (1 + 4 * lam * s), color=C_, lw=3.5, label="backward $1/(1+4\\lambda s)$")
        ax.plot(bh, (1 - 2 * lam * s) / (1 + 2 * lam * s), color=Y_, lw=3.5, label="Crank–Nicolson")
        ax.plot(bh, np.exp(-lam * bh ** 2), "--", color=W_, lw=2.5, label="exact $e^{-\\lambda(\\beta h)^2}$")
        ax.axhline(-1, color=G_, lw=1.5); ax.axhline(1, color=G_, lw=1.5)
        ax.set_xlabel(r"$\beta h$", fontsize=22); ax.set_ylabel(r"amplification $\xi$  ($\lambda=1$)", fontsize=22); ax.set_ylim(-3.2, 1.3); leg(ax, out=True)
    elif name == "string":
        x = np.linspace(0, 1, 200)
        for t, c in zip([0, 0.05, 0.1, 0.2, 0.25, 0.35, 0.5], [W_, Y_, C_, G_, P_, C_, W_]):
            ax.plot(x, np.sin(math.pi * x) * np.cos(2 * math.pi * t), color=c, lw=3 if t in (0, 0.25, 0.5) else 2, ls="-" if t <= 0.25 else "--", label=f"$t={t:g}$")
        ax.plot([0, 1], [0, 0], "o", ms=12, color=W_); ax.set_xlabel("x", fontsize=22); ax.set_ylabel("displacement $u$", fontsize=22); leg(ax, out=True)
        ax.set_title(r"$u=\sin\pi x\cos2\pi t$: flat at $t=0.25$, inverted at $t=0.5$", color=W_, fontsize=22)
    elif name == "cfl":
        xi, tj = 0.0, 1.0
        ax.fill([xi - 1.6, xi, xi + 1.6], [0, tj, 0], color=C_, alpha=.18); ax.plot([xi - 1.6, xi, xi + 1.6], [0, tj, 0], color=C_, lw=3, label="numerical domain ($\\pm jh$)")
        ax.fill([xi - 1.0, xi, xi + 1.0], [0, tj, 0], color=Y_, alpha=.25); ax.plot([xi - 1.0, xi, xi + 1.0], [0, tj, 0], color=Y_, lw=3, label="true domain ($\\pm\\alpha t_j$)")
        for k in range(6):
            yy = k * 0.2; ax.plot(np.linspace(-1.6 * (1 - yy), 1.6 * (1 - yy), max(2, 9 - k)), [yy] * max(2, 9 - k), "o", color=W_, ms=6)
        ax.plot(xi, tj, "*", ms=24, color=P_); ax.annotate("$w_{i,j}$", (xi, tj), (0.15, 1.02), fontsize=24, color=P_, bbox=BB)
        ax.text(-2.2, 0.85, "CFL: $\\lambda=\\alpha k/h\\leq1$\nnumerical cone contains\nthe true cone", fontsize=22, color=G_, bbox=BB)
        ax.set_xlabel("x", fontsize=22); ax.set_ylabel("t", fontsize=22); ax.set_xlim(-2.4, 2.4); ax.set_ylim(-0.1, 1.2); leg(ax, "upper right")
    elif name == "mol":
        m = 10; mu = -4 * np.sin(np.arange(1, m) * math.pi / (2 * m)) ** 2
        ax.fill_between([-2, 0], [-0.5, -0.5], [2.5, 2.5], color=G_, alpha=.10)
        ax.axvline(-2, color=G_, lw=2, ls="--"); ax.axvline(0, color=G_, lw=2, ls="--"); ax.text(-1.95, 2.25, "Euler stable: $-2\\leq z\\leq0$", fontsize=22, color=G_, bbox=BB)
        for row, lam, c in [(1.5, 0.4, Y_), (0.5, 1.0, P_)]:
            z = lam * mu; ax.plot(z, [row] * len(z), "o", ms=12, color=c)
            ax.text(-4.4, row + .22, f"$\\lambda={lam}$: $z=k\\mu_i$" + ("  (all inside)" if lam < 0.5 else "  (some outside: unstable)"), fontsize=22, color=c, bbox=BB)
        ax.axhline(0, color=W_, lw=1, alpha=.4); ax.set_yticks([]); ax.set_xlim(-4.5, 0.5); ax.set_ylim(-0.3, 2.6); ax.set_xlabel(r"$z=k\cdot$ eigenvalue of $\frac{\alpha^2}{h^2}T$", fontsize=22)
