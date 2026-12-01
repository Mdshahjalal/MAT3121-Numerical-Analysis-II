% MAT3121 Lab 1, Task 1 (compare with the Python output in the lab sheet)
n = 20; A = 2*eye(n) - diag(ones(n-1,1),1) - diag(ones(n-1,1),-1); b = A*ones(n,1); x0 = zeros(n,1);
D = diag(diag(A)); L = -tril(A,-1); U = -triu(A,1);
rj = max(abs(eig(D\(L+U)))); wopt = 2/(1+sqrt(1-rj^2));
fprintf('rho(Tj) = %.6f, omega_opt = %.6f\n', rj, wopt);
[x, k] = jacobi_it(A, b, x0, 1e-8, 10000); fprintf('Jacobi      %5d iterations\n', k);
for w = [1.0 1.5 wopt]
    [x, k] = sor_it(A, b, x0, w, 1e-8, 10000); fprintf('SOR w=%.4f %5d iterations\n', w, k);
end
