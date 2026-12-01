"""MAT3121 Lab 4: Boundary-value problems for ODEs."""
import numpy as np

def rk4_system(f, a, b, u0, N):
    h = (b - a) / N; t = a; u = np.array(u0, float); U = [u.copy()]
    for i in range(N):
        k1 = h*f(t, u); k2 = h*f(t + h/2, u + k1/2); k3 = h*f(t + h/2, u + k2/2); k4 = h*f(t + h, u + k3)
        u = u + (k1 + 2*k2 + 2*k3 + k4)/6; t += h; U.append(u.copy())
    return np.array(U)

def linear_shooting(p, q, r, a, b, alpha, beta, N):
    f1 = lambda x, u: np.array([u[1], p(x)*u[1] + q(x)*u[0] + r(x)])
    f2 = lambda x, u: np.array([u[1], p(x)*u[1] + q(x)*u[0]])
    U = rk4_system(f1, a, b, [alpha, 0], N); V = rk4_system(f2, a, b, [0, 1], N)
    c = (beta - U[-1, 0]) / V[-1, 0]
    return np.linspace(a, b, N + 1), U[:, 0] + c * V[:, 0]

def nonlinear_shooting(f, fy, fyp, a, b, alpha, beta, N, tol=1e-10):
    """Newton's method on the slope t, using the variational equation."""
    t = (beta - alpha) / (b - a)
    for k in range(50):
        g = lambda x, u: np.array([u[1], f(x, u[0], u[1]), u[3], fy(x, u[0], u[1])*u[2] + fyp(x, u[0], u[1])*u[3]])
        U = rk4_system(g, a, b, [alpha, t, 0, 1], N)
        dt = (U[-1, 0] - beta) / U[-1, 2]; t -= dt
        if abs(dt) < tol: break
    return np.linspace(a, b, N + 1), U[:, 0], t, k + 1

def thomas(lo, di, up, rhs):
    n = len(di); c = np.zeros(n); d = np.zeros(n)
    c[0] = up[0]/di[0]; d[0] = rhs[0]/di[0]
    for i in range(1, n):
        m = di[i] - lo[i]*c[i-1]; c[i] = up[i]/m if i < n-1 else 0; d[i] = (rhs[i] - lo[i]*d[i-1])/m
    x = np.zeros(n); x[-1] = d[-1]
    for i in range(n - 2, -1, -1): x[i] = d[i] - c[i]*x[i+1]
    return x

def fd_linear(p, q, r, a, b, alpha, beta, N):
    h = (b - a)/N; x = np.linspace(a, b, N + 1); xi = x[1:-1]
    lo = -(1 + h/2*p(xi)); di = 2 + h*h*q(xi); up = -(1 - h/2*p(xi)); rhs = -h*h*r(xi)
    rhs[0] -= lo[0]*alpha; rhs[-1] -= up[-1]*beta
    return x, np.r_[alpha, thomas(lo, di, up, rhs), beta]

def fd_nonlinear(f, fy, fyp, a, b, alpha, beta, N, tol=1e-10):
    h = (b - a)/N; x = np.linspace(a, b, N + 1); w = alpha + (beta - alpha)*(x - a)/(b - a)
    for k in range(50):
        t = (w[2:] - w[:-2])/(2*h); y = w[1:-1]; xi = x[1:-1]
        F = -w[:-2] + 2*y - w[2:] + h*h*f(xi, y, t)
        di = 2 + h*h*fy(xi, y, t); lo = -1 - h/2*fyp(xi, y, t); up = -1 + h/2*fyp(xi, y, t)
        v = thomas(lo, di, up, -F); w[1:-1] += v
        if np.max(abs(v)) < tol: break
    return x, w, k + 1

def ritz_linear(p, q, f, N, quad=20):
    """Piecewise-linear Rayleigh-Ritz for -(p y')' + q y = f, y(0)=y(1)=0 (Gauss-Legendre quadrature)."""
    h = 1/N; x = np.linspace(0, 1, N + 1); gx, gw = np.polynomial.legendre.leggauss(quad)
    A = np.zeros((N - 1, N - 1)); bb = np.zeros(N - 1)
    for e in range(N):
        s = x[e] + h*(gx + 1)/2; ws = gw*h/2; phiL = (x[e+1] - s)/h; phiR = (s - x[e])/h
        loc = [(e - 1, phiL, -1/h), (e, phiR, 1/h)]
        for i, pi, dpi in loc:
            if 0 <= i < N - 1:
                bb[i] += ws @ (f(s)*pi)
                for j, pj, dpj in loc:
                    if 0 <= j < N - 1: A[i, j] += ws @ (p(s)*dpi*dpj + q(s)*pi*pj)
    return x, np.r_[0, np.linalg.solve(A, bb), 0]

if __name__ == "__main__":
    ex = lambda x: np.exp(2)/(np.exp(4) - 1)*(np.exp(2*x) - np.exp(-2*x)) + x
    p0 = lambda x: 0*x; q4 = lambda x: 4 + 0*x; r = lambda x: -4*x
    print("Task 1: y''=4(y-x), y(0)=0, y(1)=2: max nodal error")
    for N in (4, 8, 16):
        xs, ws = linear_shooting(p0, q4, r, 0, 1, 0, 2, N); xf, wf = fd_linear(p0, q4, r, 0, 1, 0, 2, N)
        print(f"  h=1/{N:<3d} shooting {np.max(abs(ws-ex(xs))):.2e}   finite differences {np.max(abs(wf-ex(xf))):.2e}")
    print("Task 2: y''=-(y')^2-y+ln x, y(1)=0, y(2)=ln 2 (exact ln x)")
    f = lambda x, y, yp: -yp**2 - y + np.log(x); fy = lambda x, y, yp: -1 + 0*y; fyp = lambda x, y, yp: -2*yp
    xs, ws, t, k = nonlinear_shooting(f, fy, fyp, 1, 2, 0, np.log(2), 4)
    print(f"  shooting, h=0.25: slope t={t:.6f} after {k} Newton steps, max error {np.max(abs(ws-np.log(xs))):.2e}")
    xf, wf, k = fd_nonlinear(f, fy, fyp, 1, 2, 0, np.log(2), 4)
    print(f"  nonlinear FD, h=0.25: {k} Newton steps, max error {np.max(abs(wf-np.log(xf))):.2e}")
    print("Task 3: Rayleigh-Ritz for -y''+y=x, y(0)=y(1)=0 (exact x - sinh x/sinh 1)")
    for N in (4, 8, 16):
        x, c = ritz_linear(lambda s: 1 + 0*s, lambda s: 1 + 0*s, lambda s: s, N)
        print(f"  h=1/{N:<3d} max nodal error {np.max(abs(c - (x - np.sinh(x)/np.sinh(1)))):.2e}")
