"""MAT3121 Lab 5: Finite-difference methods for PDEs."""
import numpy as np

def laplace_sor(top, N, omega=1.0, tol=1e-8, maxit=100000):
    """Laplace on the unit square, u = top(x) on y=1 and 0 elsewhere; N intervals per side."""
    x = np.linspace(0, 1, N + 1); U = np.zeros((N + 1, N + 1)); U[:, N] = top(x)
    for k in range(1, maxit + 1):
        dmax = 0.0
        for j in range(1, N):
            for i in range(1, N):
                new = (U[i-1, j] + U[i+1, j] + U[i, j-1] + U[i, j+1]) / 4
                d = omega * (new - U[i, j]); U[i, j] += d; dmax = max(dmax, abs(d))
        if dmax < tol: return U, k
    raise RuntimeError("no convergence")

def heat_explicit(f, h, lam, T):
    x = np.arange(0, 1 + h/2, h); w = f(x); w[0] = w[-1] = 0; k = lam*h*h; n = int(round(T/k))
    for j in range(n): w[1:-1] = w[1:-1] + lam*(w[2:] - 2*w[1:-1] + w[:-2])
    return x, w, n*k

def heat_cn(f, h, k, T):
    x = np.arange(0, 1 + h/2, h); w = f(x); w[0] = w[-1] = 0; lam = k/(h*h); m = len(x) - 2; n = int(round(T/k))
    A = (1 + lam)*np.eye(m) - lam/2*(np.eye(m, k=1) + np.eye(m, k=-1))
    B = (1 - lam)*np.eye(m) + lam/2*(np.eye(m, k=1) + np.eye(m, k=-1))
    for j in range(n): w[1:-1] = np.linalg.solve(A, B @ w[1:-1])
    return x, w, n*k

def wave_explicit(f, g, alpha, h, k, T):
    x = np.arange(0, 1 + h/2, h); lam = alpha*k/h; n = int(round(T/k))
    w0 = f(x); w1 = w0.copy()
    w1[1:-1] = (1 - lam**2)*w0[1:-1] + lam**2/2*(w0[2:] + w0[:-2]) + k*g(x[1:-1])
    for j in range(1, n):
        w2 = np.zeros_like(w1); w2[1:-1] = 2*(1 - lam**2)*w1[1:-1] + lam**2*(w1[2:] + w1[:-2]) - w0[1:-1]
        w0, w1 = w1, w2
    return x, w1, lam

if __name__ == "__main__":
    print("Task 1: Laplace, u(x,1)=sin(pi x); Gauss-Seidel vs optimal SOR")
    top = lambda x: np.sin(np.pi*x)
    for N in (8, 16):
        wopt = 2/(1 + np.sin(np.pi/N))
        U1, k1 = laplace_sor(top, N, 1.0); U2, k2 = laplace_sor(top, N, wopt)
        ex = np.sin(np.pi*0.5)*np.sinh(np.pi*0.5)/np.sinh(np.pi)
        print(f"  N={N:2d}: GS {k1:4d} sweeps, SOR(w={wopt:.4f}) {k2:3d} sweeps, u(0.5,0.5)={U2[N//2, N//2]:.6f} (exact {ex:.6f})")
    print("Task 2: heat equation, u(x,0)=sin(pi x), error at t=0.5, h=0.1")
    f = lambda x: np.sin(np.pi*x)
    for lam in (0.25, 0.5):
        x, w, t = heat_explicit(f, 0.1, lam, 0.5)
        print(f"  explicit lambda={lam:4.2f}: max error {np.max(abs(w - np.exp(-np.pi**2*t)*f(x))):.2e}")
    tri = lambda x: 1 - abs(2*x - 1)
    for lam in (0.5, 0.6):
        x, w, t = heat_explicit(tri, 0.1, lam, 0.5)
        print(f"  explicit lambda={lam:4.2f}, triangle data: max|w(x,{t:.2f})| = {np.max(abs(w)):.2e}  (true solution about 5.8e-03)")
    for k in (0.1, 0.05, 0.01):
        x, w, t = heat_cn(f, 0.1, k, 0.5)
        print(f"  Crank-Nicolson k={k:4.2f} (lambda={k/0.01:4.0f}): max error {np.max(abs(w - np.exp(-np.pi**2*t)*f(x))):.2e}")
    print("Task 3: wave equation u_tt=u_xx, u(x,0)=sin(pi x), u_t=0, error at t=1, h=0.1")
    for k in (0.05, 0.1):
        x, w, lam = wave_explicit(f, lambda x: 0*x, 1.0, 0.1, k, 1.0)
        print(f"  k={k:4.2f} (lambda={lam:4.2f}): max error {np.max(abs(w - np.cos(np.pi*round(1/k)*k)*f(x))):.2e}")
    x, w, lam = wave_explicit(tri, lambda x: 0*x, 1.0, 0.1, 0.12, 2.4)
    print(f"  k=0.12 (lambda={lam:4.2f}), triangle data, t=2.4: max|w| = {np.max(abs(w)):.2e}  (true solution stays below 1)")
