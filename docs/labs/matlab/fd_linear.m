function [x, w] = fd_linear(p, q, r, a, b, alpha, beta, N)
% Linear finite differences for y'' = p y' + q y + r, y(a)=alpha, y(b)=beta.
h = (b - a)/N; x = linspace(a, b, N+1)'; xi = x(2:end-1);
lo = -(1 + h/2*p(xi)); di = 2 + h^2*q(xi); up = -(1 - h/2*p(xi)); rhs = -h^2*r(xi);
rhs(1) = rhs(1) - lo(1)*alpha; rhs(end) = rhs(end) - up(end)*beta;
A = diag(di) + diag(up(1:end-1), 1) + diag(lo(2:end), -1);
w = [alpha; A \ rhs; beta];
end
