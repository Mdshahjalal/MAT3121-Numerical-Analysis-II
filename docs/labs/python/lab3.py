"""MAT3121 Lab 3: Initial-value problems for ODEs."""
import numpy as np

def euler(f, a, b, y0, N):
    h = (b - a) / N; t = a; y = np.array(y0, float)
    for i in range(N): y = y + h * f(t, y); t += h
    return y

def heun(f, a, b, y0, N):
    h = (b - a) / N; t = a; y = np.array(y0, float)
    for i in range(N):
        k1 = f(t, y); k2 = f(t + h, y + h * k1); y = y + h / 2 * (k1 + k2); t += h
    return y

def rk4(f, a, b, y0, N, history=False):
    h = (b - a) / N; t = a; y = np.array(y0, float); H = [(t, y.copy())]
    for i in range(N):
        k1 = h*f(t, y); k2 = h*f(t + h/2, y + k1/2); k3 = h*f(t + h/2, y + k2/2); k4 = h*f(t + h, y + k3)
        y = y + (k1 + 2*k2 + 2*k3 + k4) / 6; t += h; H.append((t, y.copy()))
    return H if history else y

def ab4_am3(f, a, b, y0, N):
    """Adams-Bashforth 4 predictor / Adams-Moulton 3 corrector, RK4 start."""
    h = (b - a) / N; H = rk4(f, a, a + 3*h, y0, 3, history=True)
    t = [s[0] for s in H]; w = [s[1] for s in H]; fs = [f(t[i], w[i]) for i in range(4)]
    for i in range(3, N):
        wp = w[i] + h/24 * (55*fs[i] - 59*fs[i-1] + 37*fs[i-2] - 9*fs[i-3])
        tn = a + (i + 1) * h
        wc = w[i] + h/24 * (9*f(tn, wp) + 19*fs[i] - 5*fs[i-1] + fs[i-2])
        t.append(tn); w.append(wc); fs.append(f(tn, wc))
    return w[-1]

if __name__ == "__main__":
    f = lambda t, y: y - t**2 + 1; exact = 9 - 0.5*np.exp(2)
    print("Task 1: order of accuracy, y'=y-t^2+1, y(0)=0.5, error at t=2")
    print(f"  {'N':>5} {'Euler':>10} {'Heun':>10} {'RK4':>10} {'AB4-AM3':>10}")
    prev = None
    for N in (10, 20, 40, 80):
        e = [abs(m(f, 0, 2, 0.5, N) - exact) for m in (euler, heun, rk4, ab4_am3)]
        print(f"  {N:5d} " + " ".join(f"{x:10.2e}" for x in e) + ("" if prev is None else "   ratios " + " ".join(f"{p/x:5.1f}" for p, x in zip(prev, e))))
        prev = e
    print("Task 2: second-order IVP u''+2u'+2u=0, u(0)=1, u'(0)=0 as a system (RK4, h=0.1)")
    fs = lambda t, u: np.array([u[1], -2*u[1] - 2*u[0]]); u = rk4(fs, 0, 1, [1, 0], 10)
    print(f"  u(1)={u[0]:.8f}, exact {np.exp(-1)*(np.cos(1)+np.sin(1)):.8f}")
    print("Task 3: stiffness, y'=-50(y-cos t), y(0)=0 on [0,1]")
    ft = lambda t, y: -50*(y - np.cos(t))
    ex = lambda t: (2500/2501)*np.cos(t) + (50/2501)*np.sin(t) - (2500/2501)*np.exp(-50*t)
    for N in (20, 30, 100):
        h = 1/N; ye = euler(ft, 0, 1, 0.0, N); yb = 0.0; t = 0
        for i in range(N): t += h; yb = (yb + 50*h*np.cos(t)) / (1 + 50*h)
        print(f"  h={h:.4f}: Euler error {abs(ye-ex(1)):.2e}   backward Euler error {abs(yb-ex(1)):.2e}")
