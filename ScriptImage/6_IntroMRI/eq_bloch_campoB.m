function B = eq_bloch_campoB(t)
global tipoB
global gamma
global B0
global t0
global t1
global dteta

%l'impulso a RF è applicato per una durata dt data da:
dt=t1-t0;
%In questo perido, il vettore di magnetizzazione ruota di un angolo dteta.
%è noto che il campo necessario per ottenere la rotazione è:
B1=dteta/(gamma*dt);
%la pulsazione di rotazione è
w = gamma * B0;

%% in base al valore della variabile tipoB si decide se si vuole un campo costante
%oppure un campo a radiofrequenza

if tipoB==0 %il campo applicato è solamente il principale, dunque
    B=[0;0;B0];
end

if tipoB==1 %il campo applicato è dato dalla sovrapposizione di Rf e B0
    if (t<t0 | t>t1) % se t<t0 o t>t1 ovvero fuori dalla finestra di applicazione dell'impulso
        B=[0;0;B0];
    end
    if (t>=t0 & t<=t1) % se to<t<t1 in cui è applicato l'impulso a RF. & AND
        B=[B1*cos(w*t); -B1*sin(w*t);  B0]; % si suppone che il campo abbia
        %una polarizzazione circolare.
    end
end

end
