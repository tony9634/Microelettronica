function dq = sistema(t,q)
global A

C = [zeros(2) eye(2); [A, zeros(2)]];
%C=[zeros(2) eye(2,2);A eye(2,2)];
%La matriche C è ottenuta mediante l'introduzione di due variabili
%ausiliere poste uguali alla derivata prima delle funzioni incognite y1 e y2
%Si determinano le pulsazioni naturali del sistema

%L'equaziond si scrive come:
dq=C*q;
end

