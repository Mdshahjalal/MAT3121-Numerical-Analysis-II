"""MAT3121 Lab 2: Nonlinear systems of equations."""
import numpy as np

def newton(F, J, x0, tol=1e-12, maxit=50):
    x = np.array(x0, float); hist = []
    for k in range(1, maxit + 1):
        y = np.linalg.solve(J(x), -F(x)); x = x + y; hist.append(np.linalg.norm(y, np.inf))
        if hist[-1] < tol:
            return x, hist
    raise RuntimeError("Newton: no convergence")

def broyden(F, J, x0, tol=1e-12, maxit=100):
    x = np.array(x0, float); Ainv = np.linalg.inv(J(x)); Fx = F(x); s = -Ainv @ Fx; x = x + s
    hist = [np.linalg.norm(s, np.inf)]
    for k in range(2, maxit + 1):
        Fn = F(x); y = Fn - Fx; Ay = Ainv @ y
        Ainv = Ainv + np.outer(s - Ay, s @ Ainv) / (s @ Ay)
        Fx = Fn; s = -Ainv @ Fx; x = x + s; hist.append(np.linalg.norm(s, np.inf))
        if hist[-1] < tol:
            return x, hist
    raise RuntimeError("Broyden: no convergence")

def steepest_descent(F, J, x0, tol=1e-2, maxit=200):
    x = np.array(x0, float); g = lambda v: F(v) @ F(v)
    for k in range(1, maxit + 1):
        g1 = g(x); z = 2 * J(x).T @ F(x); z0 = np.linalg.norm(z)
        if z0 == 0: return x, k
        z = z / z0; a3 = 1.0; g3 = g(x - a3 * z)
        while g3 >= g1:
            a3 /= 2; g3 = g(x - a3 * z)
            if a3 < 1e-12: return x, k
        a2 = a3 / 2; g2 = g(x - a2 * z)
        h1 = (g2 - g1) / a2; h2 = (g3 - g2) / (a3 - a2); h3 = (h2 - h1) / a3
        a0 = 0.5 * (a2 - h1 / h3); g0 = g(x - a0 * z)
        a = a0 if g0 < g3 else a3; x = x - a * z
        if abs(g(x) - g1) < tol: return x, k
    return x, maxit

# Burden-Faires test system: 3x1 - cos(x2 x3) - 1/2 = 0, x1^2 - 81(x2+0.1)^2 + sin x3 + 1.06 = 0, exp(-x1 x2) + 20 x3 + (10 pi - 3)/3 = 0
def F(v):
    x1, x2, x3 = v
    return np.array([3*x1 - np.cos(x2*x3) - 0.5, x1**2 - 81*(x2 + 0.1)**2 + np.sin(x3) + 1.06,
                     np.exp(-x1*x2) + 20*x3 + (10*np.pi - 3)/3])
def J(v):
    x1, x2, x3 = v
    return np.array([[3, x3*np.sin(x2*x3), x2*np.sin(x2*x3)], [2*x1, -162*(x2 + 0.1), np.cos(x3)],
                     [-x2*np.exp(-x1*x2), -x1*np.exp(-x1*x2), 20]])

if __name__ == "__main__":
    exact = np.array([0.5, 0.0, -np.pi/6])
    x, h = newton(F, J, [0.1, 0.1, -0.1]); print(f"Task 1 Newton : {len(h)} iterations, root {np.round(x, 8)}, error {np.max(abs(x-exact)):.1e}")
    print("  step sizes:", " ".join(f"{s:.1e}" for s in h))
    x, h = broyden(F, J, [0.1, 0.1, -0.1]); print(f"Task 2 Broyden: {len(h)} iterations, root {np.round(x, 8)}, error {np.max(abs(x-exact)):.1e}")
    print("  step sizes:", " ".join(f"{s:.1e}" for s in h))
    x, k = steepest_descent(F, J, [0, 0, 0], tol=0.05); print(f"Task 3 Steepest descent: {k} iterations to x={np.round(x, 4)}")
    x2, h = newton(F, J, x); print(f"  then Newton: {len(h)} iterations, error {np.max(abs(x2-exact)):.1e}")
    G = lambda v: np.array([v[0]**2 - 2*v[0] - v[1] + 0.5, v[0]**2 + 4*v[1]**2 - 4])
    JG = lambda v: np.array([[2*v[0] - 2, -1], [2*v[0], 8*v[1]]])
    print("Task 4 basins (Newton on x^2-2x-y+0.5=0, x^2+4y^2=4):")
    for s in [(2, 0.25), (0, 1), (1, 1), (-1, -1)]:
        try:
            r, h = newton(G, JG, s); print(f"  start {s} -> {np.round(r, 6)} in {len(h)} iterations")
        except Exception as e:
            print(f"  start {s} -> {e}")
