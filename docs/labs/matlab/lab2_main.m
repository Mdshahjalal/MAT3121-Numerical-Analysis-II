% MAT3121 Lab 2, Tasks 1-2
F = @(v) [3*v(1) - cos(v(2)*v(3)) - 0.5; v(1)^2 - 81*(v(2)+0.1)^2 + sin(v(3)) + 1.06; ...
          exp(-v(1)*v(2)) + 20*v(3) + (10*pi - 3)/3];
J = @(v) [3, v(3)*sin(v(2)*v(3)), v(2)*sin(v(2)*v(3)); 2*v(1), -162*(v(2)+0.1), cos(v(3)); ...
          -v(2)*exp(-v(1)*v(2)), -v(1)*exp(-v(1)*v(2)), 20];
[x, h] = newton_sys(F, J, [0.1; 0.1; -0.1], 1e-12, 50);  fprintf('Newton : %d iterations, x = [%.8f %.8f %.8f]\n', numel(h), x);
[x, h] = broyden_sys(F, J, [0.1; 0.1; -0.1], 1e-12, 100); fprintf('Broyden: %d iterations, x = [%.8f %.8f %.8f]\n', numel(h), x);
