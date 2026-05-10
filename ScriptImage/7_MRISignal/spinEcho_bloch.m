function dM = spinEcho_bloch(t,M,dw,T1,T2,M0)
% implementa l'equazione di bloch 
% per un isochromat off-resonance
% nel riferimento rotante
% dw = differenza dell'isocromato rispetto al sistema rotante
% T1, T2, M0 = parametri dell'isocromato
% dM/dt = gamma M x Beff + (M0-Mz)/T1 - [Mx, My]/T2
% dove Beff = (B0-Omega/gamma) * z + B1 * x = dw/gamma *z + B1*x
% Omega = frequenza sistema rotante, è la stessa per tutti gli isocromati
% B0 = campo locale di un certo isocromato


global gamma


R = - [ 1/T2 0 0
        0 1/T2 0
        0 0 1/T1];

B1 = spinEcho_campo(t);
B = [B1(1), B1(2) , dw/gamma]';% colonna
dM = gamma * cross(M,B) + R*M + [0 0 M0]';

