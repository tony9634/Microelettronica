function dM = eq_bloch_f_norelax(t,M)
global gamma

B=eq_bloch_campoB(t);
%%si implementa l'equazione di bloch durante il rilassamento ovvero
%%comprendente i due tempi di rilassamento

dM= gamma*cross(M,B);
%in pratica si è scritto che dM=MxB-1/T2*(Mx+My)+(M0-Mz)/T1 che corrisponde
%all'equazione di bloch con i tempi di rilassamento
end

