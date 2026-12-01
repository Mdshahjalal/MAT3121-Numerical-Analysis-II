% MAT3121 Lab 3, Tasks 1-2 (RK4 part)
f = @(t,y) y - t^2 + 1; exact = 9 - 0.5*exp(2);
for N = [10 20 40 80]
    [t, Y] = rk4_sys(f, 0, 2, 0.5, N); fprintf('N=%3d  RK4 error %.2e\n', N, abs(Y(end) - exact));
end
fs = @(t,u) [u(2); -2*u(2) - 2*u(1)]; [t, U] = rk4_sys(fs, 0, 1, [1; 0], 10);
fprintf('u(1) = %.8f, exact %.8f\n', U(end,1), exp(-1)*(cos(1)+sin(1)));
