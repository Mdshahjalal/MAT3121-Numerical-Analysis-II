"""Helpers that turn computed numbers into LaTeX fragments."""
import os
import numpy as np

OUT = None


def setout(d):
    global OUT
    OUT = d
    os.makedirs(d, exist_ok=True)


def f(x, d=6):
    """Format a number with d decimals, LaTeX minus."""
    if x is None:
        return "--"
    if isinstance(x, str):
        return x
    x = float(x)
    if abs(x) < 0.5 * 10 ** (-d):
        x = 0.0
    s = f"{x:.{d}f}"
    return s


def e(x, d=2):
    """scientific notation for errors"""
    if x is None:
        return "--"
    x = float(x)
    if x == 0:
        return "0"
    m, ex = f"{x:.{d}e}".split("e")
    return rf"${m}\times10^{{{int(ex)}}}$"


def table(name, headers, rows, align=None, caption=None, small=False):
    """Write a booktabs table fragment to OUT/name.tex.
    rows: list of lists of already-formatted strings."""
    n = len(headers)
    align = align or ("c" * n)
    lines = []
    lines.append(r"\begin{table}[H]\centering")
    if small:
        lines.append(r"\small")
    if caption:
        lines.append(rf"\caption{{{caption}}}")
    lines.append(r"\rowcolors{2}{rowgray}{white}")
    lines.append(r"\begin{adjustbox}{max width=\linewidth}")
    lines.append(rf"\begin{{tabular}}{{{align}}}")
    lines.append(r"\toprule")
    lines.append(r"\rowcolor{navy!10}" + " & ".join(headers) + r" \\")
    lines.append(r"\midrule")
    import re
    num = re.compile(r"^-?\d+(\.\d+)?$")
    for r in rows:
        r = [("$" + c + "$") if num.match(c) else c for c in r]
        lines.append(" & ".join(r) + r" \\")
    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\end{adjustbox}")
    lines.append(r"\end{table}")
    with open(os.path.join(OUT, name + ".tex"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


def raw(name, text):
    with open(os.path.join(OUT, name + ".tex"), "w") as fh:
        fh.write(text + "\n")


def bmat(M, d=4, env="bmatrix"):
    M = np.atleast_2d(np.array(M, dtype=float))
    rows = [" & ".join(f(v, d) for v in r) for r in M]
    return rf"\begin{{{env}}}" + r" \\ ".join(rows) + rf"\end{{{env}}}"


def bvec(v, d=4):
    v = np.array(v, dtype=float).ravel()
    return r"\begin{bmatrix}" + r" \\ ".join(f(x, d) for x in v) + r"\end{bmatrix}"


def rvec(v, d=4):
    v = np.array(v, dtype=float).ravel()
    return r"\left(" + r",\ ".join(f(x, d) for x in v) + r"\right)^{T}"
