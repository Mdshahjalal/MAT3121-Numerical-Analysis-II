function [x, k] = jacobi_it(A, b, x0, tol, maxit)
% Jacobi iteration; stops when the relative change is below tol.
D = diag(A); R = A - diag(D); x = x0(:); b = b(:);
for k = 1:maxit
    xn = (b - R*x) ./ D;
    if norm(xn - x, inf) / norm(xn, inf) < tol, x = xn; return; end
    x = xn;
end
error('Jacobi: maximum iterations exceeded');
end
