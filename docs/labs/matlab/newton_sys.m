function [x, hist] = newton_sys(F, J, x0, tol, maxit)
% Newton's method for F(x) = 0; F and J are function handles.
x = x0(:); hist = [];
for k = 1:maxit
    y = -(J(x) \ F(x)); x = x + y; hist(end+1) = norm(y, inf); %#ok<AGROW>
    if hist(end) < tol, return; end
end
error('Newton: no convergence');
end
