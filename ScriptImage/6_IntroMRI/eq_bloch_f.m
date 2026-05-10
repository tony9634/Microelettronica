function dM = eq_bloch_f(t,M)
global gamma
global T
global B0
global h_cut
global kb
global Na
global T1
global T2

M0=(gamma^2*h_cut^2*Na*B0)/(4*kb*T);
M0=1;
B=eq_bloch_campoB(t);
%%si implementa l'equazione di bloch durante il rilassamento ovvero
%%comprendente i due tempi di rilassamento

dM= gamma*cross(M,B) + [-M(1)/T2, -M(2)/T2, (M0-M(3))/T1]';
%in pratica si è scritto che dM=MxB-1/T2*(Mx+My)+(M0-Mz)/T1 che corrisponde
%all'equazione di bloch con i tempi di rilassamento
end

