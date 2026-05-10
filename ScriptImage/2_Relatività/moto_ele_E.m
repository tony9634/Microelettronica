%Si vuole rappresentare il moto di un elettrone in un campo elettrico
%uniforme nello spazione e costante nel tempo, mostrando le differenze tra
%meccanica relativistica e previsioni classiche.

close all 
clear all

%%Definizione dei dati 
q=1.60e-19; %carica dell'elettrone in C
me=9.11e-31; %massa dell'elettrone in kg
c=3e8; %velocità della luce in m/s
E=2; %modulo del campo elettrico in V/m
Ts=0.0001; %tempo di campionamento del vettore temporale

%%Definizione delle funzioni
t=0:Ts:0.01;
v_clas=q*E/me*t; %velocità classica
v_rel=(c*q*E*t)./(sqrt((me*c)^2+(q*E*t).^2)); %velocità relativistica

%%Si diagrammano le velocità di interesse
hf=figure
plot(t,v_clas,'b--', LineWidth=3)
hold
plot(t,v_rel,'k',[t(1) t(end)],[c c],'r--', LineWidth=3) %con[t(1) t(end)],[c c] si diagramma la retta orizzontale y=c
xlabel('asse dei tempi in s', FontSize=14)
ylabel('velocità in m/s', FontSize=14)
title('confronto tra previsione classica e relativistica', FontSize=14)
set(gca,'ylim',[0 1.1*c]) %si limita l'asse y nell'intervallo [0 1.1*c]
text(t(end-30),1.04*c,'velocità della luce', FontSize=14)%si mette una descrizione nel punto [t(end-30),1.04*c]
text(0.0010,1.05*c,'approssimazione classica', FontSize=14)
text(0.0016,0.85*c,'andamento relativistico', FontSize=14)

% --- Salvataggio della figura ---
set(gcf, 'Units', 'normalized', 'OuterPosition', [0 0 1 1]);
set(gcf, 'Renderer', 'painters');   % ensures vector output
set(gcf, 'Color', 'white');
print(gcf, '../../media/2_Relatività/2_velocitaTempo.eps', '-depsc', '-vector');
