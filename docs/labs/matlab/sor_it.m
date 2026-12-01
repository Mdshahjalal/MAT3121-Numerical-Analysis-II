function [x, k] = sor_it(A, b, x0, omega, tol, maxit)
% SOR iteration (omega = 1 gives Gauss-Seidel).
n = length(b); x = x0(:); b = b(:);
for k = 1:maxit
    xo = x;
    for i = 1:n
        s = b(i) - A(i,1:i-1)*x(1:i-1) - A(i,i+1:n)*xo(i+1:n);
        x(i) = (1-omega)*xo(i) + omega*s/A(i,i);
    end
    if norm(x - xo, inf) / norm(x, inf) < tol, return; end
end
error('SOR: maximum iterations exceeded');
end
