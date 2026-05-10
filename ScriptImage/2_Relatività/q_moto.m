%%Studio della quantità di moto nel limite classico e secondo la teoria
%%della relatività ristretta di Einstein
close all 
clear all

%%Definizione dei parametri
me=9.11e-13; %Massa dell'elettrone
c=3e8; %Velocità della luce lievemente approssimata

v=linspace(0,0.99*c,1000); %Si crea un vettore delle velocità da 0
%a 0.999c molto prossimo alla velocità della luce. Il vettore contiee 1000
%elementi
b=v/c; %parametro b presente nella relatività ristretta dato dal rapporto 
%della velocità con cui si muove la particella rispetto a quella della luce
gamma=1./sqrt(1-b.^2); %Parametro gamma nelle trasformazioni di Lorentz

%%Si scrivono le leggi della quantità di moto
p_class=me*v; %quantità di moto secondo l'approssimazione classica
p_rel=gamma.*v*me; %quantità di moto nella teoria della relatività generale

%%Si eseue il plot di confronto tra le due quantità di moto
hf=figure
plot(v,p_class,'r--',linewidth=3)
hold
plot(v,p_rel,'b',[c,c],[0,p_rel(end)],'k--', linewidth=3)
xlabel('velocità in m/s', FontSize=14)
ylabel('quantità di moto in kg*m/s', FontSize=14)
ti=title('confronto tra quantità di moto classica con quella relativistica')
set(ti,'fontsize',14) %si è definito un puntatore ti al titolo così da poter
%la dimensione del carattere tramite il comando di set
%legend('quantità di moto classica','quantità di modo relativistiva','limite velocità della luce')
axis tight
set(gca,'xlim',[0 1.1*c]) %in questo modo sposto il liminte di visualizzazione dell'asse x a 1.1*c
text(1.5e8,1.1e-4,'approssimazione classica', FontSize=14)
text(1.6e8,5e-4,'previsione relativistica', FontSize=14) 
%con queesto comando si pone un testo nel punto [2e8,.1e-21]
%Tale soluzione può essere utilizzata come alternativa a legend che non fa
%vedere bene la figura da generare

% --- Salvataggio della figura ---
set(gcf, 'Units', 'normalized', 'OuterPosition', [0 0 1 1]);
set(gcf, 'Renderer', 'painters');   % ensures vector output
set(gcf, 'Color', 'white');
print(gcf, '../../media/2_Relatività/2_qMotoRelativistica.eps', '-depsc', '-vector');

