function [x, w, t] = heat_cn(f, h, k, T)
% Crank-Nicolson for u_t = u_xx on [0,1], u = 0 at both ends, u(x,0) = f(x).
x = linspace(0, 1, round(1/h)+1)'; w = f(x); w([1 end]) = 0; lam = k/h^2; m = numel(x) - 2; n = round(T/k);
e = ones(m-1,1);
A = (1+lam)*eye(m) - lam/2*(diag(e,1) + diag(e,-1));
B = (1-lam)*eye(m) + lam/2*(diag(e,1) + diag(e,-1));
for j = 1:n, w(2:end-1) = A \ (B*w(2:end-1)); end
t = n*k;
end
