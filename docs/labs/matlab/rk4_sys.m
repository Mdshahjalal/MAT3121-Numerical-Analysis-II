function [t, Y] = rk4_sys(f, a, b, y0, N)
% Classical RK4 for y' = f(t,y) (y may be a column vector). Rows of Y are the steps.
h = (b - a)/N; t = linspace(a, b, N+1)'; y = y0(:); Y = zeros(N+1, numel(y)); Y(1,:) = y';
for i = 1:N
    k1 = h*f(t(i), y); k2 = h*f(t(i)+h/2, y+k1/2); k3 = h*f(t(i)+h/2, y+k2/2); k4 = h*f(t(i)+h, y+k3);
    y = y + (k1 + 2*k2 + 2*k3 + k4)/6; Y(i+1,:) = y';
end
end
