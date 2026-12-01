% MAT3121 Lab 4, Task 1 (finite-difference part)
ex = @(x) exp(2)/(exp(4)-1)*(exp(2*x) - exp(-2*x)) + x;
p = @(x) 0*x; q = @(x) 4 + 0*x; r = @(x) -4*x;
for N = [4 8 16]
    [x, w] = fd_linear(p, q, r, 0, 1, 0, 2, N); fprintf('h=1/%-3d FD max error %.2e\n', N, max(abs(w - ex(x))));
end
