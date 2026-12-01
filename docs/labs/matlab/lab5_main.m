% MAT3121 Lab 5, Task 2 (Crank-Nicolson part)
f = @(x) sin(pi*x);
for k = [0.1 0.05 0.01]
    [x, w, t] = heat_cn(f, 0.1, k, 0.5);
    fprintf('CN k=%.2f: max error %.2e\n', k, max(abs(w - exp(-pi^2*t)*f(x))));
end
