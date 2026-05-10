%% Si vuole risovere l'equazioni di bloch mediante risolutore ode45. in 
%particolare si osserva l'andamento degli spin in presenza di un campo
%magnetico costante diretto lungo z e un campo a radiofrequenza.

close all 
clear all

global tipoB %serve a selezionare il tipo di campo in una funzione apposita
global gamma %rapporto giromagnetico
global T1 %tempo di rilassamento longitudinale
global T2 %tempo di rilassamento trasversale
global Na %densit� protonica di spin
global h_cut %costante di plank
global kb %costante di planck
global T %temperatura in K
global B0 %campo principale
global t0 %tempo di applicazione dell'impulso a RF
global t1 %tempo in cui l'impulso a RF � interrotto
global dteta %rotazione della magnetizzazione per l'impulso a RF

%% Si procede con la definizione dei parametri del sistema
gammacut=42.2e1; %in realt� sarebbe MHz tuttavia per ottenere immagine chiare 
%e ben visibili si selezione un valore fitizzio non reale
gamma=gammacut*2*pi;
T1 = 0.050; %in s. Analogo discorso per gammacut. Il valore reale � 
%dell'ordine dei secondi.
T2 = 0.010; %in s. Il valore reale � di circa 0.5-1s.
ang1=90; %angolo di inclinazione rispetto all'asse z in gradi
ang2=0; %angolo in gradi
tipoB=0; %tipo del campo: 0 costante 1, radiofrequenza.
Na=6.022e23;
h_cut=1.053-34; 
kb=1.38e-23;
T_c=25; %Temperatura ambiente
B0=1.5; %in T
dteta = pi/2; % angolo di cui si vuole inclinare lo spin
%siano t0 l'instante di applicazione dell'impulso a radiofrequenza e t1 il
%tempo di fine
t0 = 1.5e-3;%10e-9;
t1 = 3.5e-3;%150e-9;

%%Condizioni iniziali
teta=ang1*pi/180; %si passa in radianti
T=273.15+T_c;
tspan = [0 80]*1e-3; %istante iniziale e finale in cui saranno risolte le 
%equazioni differenziali. tspan � in s. Si osservi che la funzione ode45,
%in base a particolari algoritmi, decide il numero di punti su cui
%effettuare il calco della soluzione in base alla velocit� di variazione
%della funzione
y0=[sin(teta) 0 cos(teta)]'; %vettore colonna delle condizioni iniziali

%% Si risolve l'equazione differenziale mediante comando ode45
fun=@eq_bloch_f;
[t,sol]=ode45(fun,tspan,y0);

%% si plottano i diagrammi di interesse
hf=figure;
subplot(1,2,1)
plot(t,sol(:,[1 3]),'-',t([1 end]),[0 0],':') %si plottano le componeti lungo
%x e z. Si diagramma anche la retta y=0 tratteggiata.
xlabel('tempo in s')
ylabel('Magnetizzazione')
legend('camponente x','componente z')
title ('rilassamento dopo impulso a RF')
subplot(1,2,2)
plot3(sol(:,1),sol(:,2),sol(:,3),'-') %si diagramma la curva descritta dal vettore M nel tempo
axis([-1 1 -1 1 0 1]) %per ottenere un'ottima immagine si restrigono gli assi a [-1,1]x[-1,1]x[-1,1]
axis equal
xlabel('x [a.u.]')
ylabel('y [a.u.]')
zlabel('z [a.u.]')

pause(5)
%saveas(hf,'eq_bloch_rilassamento','jpg')
% --- Salvataggio della figura ---
hf = figure
plot3(sol(:,1),sol(:,2),sol(:,3),'-',  LineWidth=2) %si diagramma la curva descritta dal vettore M nel tempo
axis([-1 1 -1 1 0 1]) %per ottenere un'ottima immagine si restrigono gli assi a [-1,1]x[-1,1]x[-1,1]
axis equal
xlabel('x [a.u.]', FontSize=14)
ylabel('y [a.u.]', FontSize=14)
zlabel('z [a.u.]', FontSize=14)
set(gcf, 'Units', 'normalized', 'OuterPosition', [0 0 1 1]);
set(gcf, 'Renderer', 'painters');   % ensures vector output
set(gcf, 'Color', 'white');
print(gcf, '../../media\6_IntroMRI/eq_bloch_rilassamento.eps', '-depsc', '-vector');
close all

%% si diagramma ora la risposta all'impulso a radiofrequenza del vettore M e il rilassamento
tipoB=1; %si sceglie il campo variabile
teta=ang2*pi/180; %angolo rispetto alla verticale

%% si risolve l'eequazione differenziale
y0=[sin(teta) 0 cos(teta)]'; %condizione iniziale
odefun = @eq_bloch_f;
[t, sol] = ode45(odefun,tspan,y0);

%% si diagrammano le informazioni di interesse
hf=figure
subplot(1,2,1)
plot(t,sol(:,[1 3]),'-') %andamento delle componenti lungo x e z
xlabel('tempo [s]')
ylabel('a.u.')
legend('x','z')

subplot(1,2,2)
plot3(sol(:,1),sol(:,2),sol(:,3))
axis equal
axis([-1 1 -1 1 0 1])

pause(5)
% saveas(hf,'eq_bloch_impulso_rilassamento','jpg')
close all

%% si diagramma la sola risposta all'impulso 
tipoB=1; %si sceglie il campo variabile
teta=ang2*pi/180; %angolo rispetto alla verticale
tspan = [0 4]*1e-3;

%% si risolve l'eequazione differenziale
y0=[sin(teta) 0 cos(teta)]'; %condizione iniziale
odefun = @eq_bloch_f;
[t, sol] = ode45(odefun,tspan,y0);

%% si diagrammano le informazioni di interesse
hf=figure
subplot(1,2,1)
plot(t,sol(:,[1 3]),'-') %andamento delle componenti lungo x e z
xlabel('tempo [s]')
ylabel('a.u.')
legend('x','z')

subplot(1,2,2)
plot3(sol(:,1),sol(:,2),sol(:,3))
axis equal
axis([-1 1 -1 1 0 1])

pause(5)
%saveas(hf,'eq_bloch_impulso','jpg')
close all

%% si osserva l'andamento temporale della soluzione
animazione(sol)





