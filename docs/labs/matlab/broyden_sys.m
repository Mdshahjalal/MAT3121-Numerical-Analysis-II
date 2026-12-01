function [x, hist] = broyden_sys(F, J, x0, tol, maxit)
% Broyden's method with the Sherman-Morrison inverse update.
x = x0(:); Ainv = inv(J(x)); Fx = F(x); s = -Ainv*Fx; x = x + s; hist = norm(s, inf);
for k = 2:maxit
    Fn = F(x); y = Fn - Fx; Ay = Ainv*y;
    Ainv = Ainv + ((s - Ay)*(s'*Ainv)) / (s'*Ay);
    Fx = Fn; s = -Ainv*Fx; x = x + s; hist(end+1) = norm(s, inf); %#ok<AGROW>
    if hist(end) < tol, return; end
end
error('Broyden: no convergence');
end
