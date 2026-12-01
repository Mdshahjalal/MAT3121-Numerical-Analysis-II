"""MAT3121 Lab 1: Iterative techniques in matrix algebra."""
import numpy as np

def jacobi(A, b, x0, tol=1e-8, maxit=10000):
    D = np.diag(A); R = A - np.diag(D); x = np.array(x0, float)
    for k in range(1, maxit + 1):
        xn = (b - R @ x) / D
        if np.linalg.norm(xn - x, np.inf) / np.linalg.norm(xn, np.inf) < tol:
            return xn, k
        x = xn
    raise RuntimeError("Jacobi: maximum iterations exceeded")

def sor(A, b, x0, omega=1.0, tol=1e-8, maxit=10000):
    """SOR; omega=1 gives Gauss-Seidel."""
    n = len(b); x = np.array(x0, float)
    for k in range(1, maxit + 1):
        xo = x.copy()
        for i in range(n):
            s = b[i] - A[i, :i] @ x[:i] - A[i, i + 1:] @ xo[i + 1:]
            x[i] = (1 - omega) * xo[i] + omega * s / A[i, i]
        if np.linalg.norm(x - xo, np.inf) / np.linalg.norm(x, np.inf) < tol:
            return x, k
    raise RuntimeError("SOR: maximum iterations exceeded")

def spectral_radius(T):
    return max(abs(np.linalg.eigvals(T)))

def power_method(A, x0, tol=1e-10, maxit=1000):
    x = np.array(x0, float); p = int(np.argmax(abs(x))); x = x / x[p]
    for k in range(1, maxit + 1):
        y = A @ x; mu = y[p]
        p = int(np.argmax(abs(y)))
        err = np.linalg.norm(x - y / y[p], np.inf); x = y / y[p]
        if err < tol:
            return mu, x, k
    raise RuntimeError("power method did not converge")

def householder(A):
    """Reduce a symmetric matrix to a similar tridiagonal matrix."""
    A = np.array(A, float); n = len(A)
    for k in range(n - 2):
        q = A[k + 1:, k] @ A[k + 1:, k]
        if np.allclose(A[k + 2:, k], 0):
            continue
        a = A[k + 1, k]; alpha = -np.sign(a) * np.sqrt(q) if a != 0 else -np.sqrt(q)
        r = np.sqrt((alpha**2 - alpha * a) / 2)
        w = np.zeros(n); w[k + 1] = (a - alpha) / (2 * r); w[k + 2:] = A[k + 2:, k] / (2 * r)
        u = A @ w; K = w @ u; z = u - K * w
        A = A - 2 * np.outer(w, z) - 2 * np.outer(z, w)
    return A

def qr_eigs(T, tol=1e-12, maxit=500):
    """Eigenvalues of a symmetric tridiagonal matrix by shifted QR (Givens) with deflation."""
    T = np.array(T, float); eigs = []
    while len(T) > 1:
        for _ in range(maxit):
            if abs(T[-1, -2]) < tol:
                break
            a, b, c = T[-2, -2], T[-1, -2], T[-1, -1]; d = (a - c) / 2
            mu = c - np.sign(d if d != 0 else 1) * b * b / (abs(d) + np.hypot(d, b))
            n = len(T); R = T - mu * np.eye(n); Q = np.eye(n)
            for k in range(n - 1):
                x, y = R[k, k], R[k + 1, k]; h = np.hypot(x, y); cs, sn = x / h, y / h
                G = np.eye(n); G[k, k] = cs; G[k, k + 1] = sn; G[k + 1, k] = -sn; G[k + 1, k + 1] = cs
                R = G @ R; Q = Q @ G.T
            T = R @ Q + mu * np.eye(n)
        eigs.append(T[-1, -1]); T = T[:-1, :-1]
    eigs.append(T[0, 0])
    return np.sort(eigs)[::-1]

if __name__ == "__main__":
    n = 20
    A = 2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1); b = A @ np.ones(n); x0 = np.zeros(n)
    D = np.diag(np.diag(A)); L = -np.tril(A, -1); U = -np.triu(A, 1)
    rj = spectral_radius(np.linalg.solve(D, L + U)); wopt = 2 / (1 + np.sqrt(1 - rj**2))
    print(f"Task 1: n={n}, rho(Tj)={rj:.6f}, omega_opt={wopt:.6f}")
    x, k = jacobi(A, b, x0); print(f"  Jacobi        {k:5d} iterations, error {np.max(abs(x-1)):.2e}")
    for w in (1.0, 1.5, wopt):
        x, k = sor(A, b, x0, w); print(f"  SOR w={w:.4f} {k:5d} iterations, error {np.max(abs(x-1)):.2e}")
    print("Task 2: rho(T_omega) for omega = 1.0, 1.2, ..., 1.8")
    for w in np.arange(1.0, 1.81, 0.2):
        Tw = np.linalg.solve(D - w * L, (1 - w) * D + w * U); print(f"  omega={w:.1f}  rho={spectral_radius(Tw):.6f}")
    print("Task 3: eigenvalues of B = tridiag(-1,2,-1) (n=6) with b13=b31=0.5")
    B = 2 * np.eye(6) - np.eye(6, k=1) - np.eye(6, k=-1); B[0, 2] = B[2, 0] = 0.5   # make it non-tridiagonal
    T = householder(B); ev = qr_eigs(T)
    print("  Householder+QR:", np.round(ev, 8)); print("  numpy eigvalsh :", np.round(np.sort(np.linalg.eigvalsh(B))[::-1], 8))
    mu, v, k = power_method(B, np.ones(6)); print(f"  power method: lambda1={mu:.8f} after {k} iterations")
