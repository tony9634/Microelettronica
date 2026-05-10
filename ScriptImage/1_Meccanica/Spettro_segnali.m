clear all
close all

Ts = 0.01; % intervallo di campionamento [s]
tspan = 0:Ts:200; % intervallo totale [s]
odefun = @sistema_f; % sistema da risolvere
y0 = [.5,.5,0,0]'; % condizioni iniziali

global A

A = [-5.5 1.1; 1.1 -1.2];

[t,s] = ode45(odefun,tspan,y0);

figure;

% Primo subplot: segnali nel dominio del tempo
subplot(2,1,1)
plot(t, [s(:,1) s(:,2)], LineWidth=3)
set(gca, 'xlim', [0 50])
xlabel('Tempo (s)', FontSize=14)
ylabel('Ampiezza', FontSize=14)
title('Segnali nel dominio del tempo', FontSize=14)
legend('s_1', 's_2', FontSize=14)

% Secondo subplot: spettro in frequenza
subplot(2,1,2)
L = length(t);
fax = (1/Ts) * (0:L-1) / L;
plot(fax, abs(fft(s(:,1:2))), LineWidth=3)
set(gca, 'xlim', [0 1])
xlabel('Frequenza (Hz)', FontSize=14)
ylabel('|FFT|', FontSize=14)
title('Spettro in frequenza', FontSize=14)
legend('FFT(s_1)', 'FFT(s_2)', FontSize=14)

% --- Salvataggio della figura ---
set(gcf, 'Units', 'normalized', 'OuterPosition', [0 0 1 1]);
set(gcf, 'Renderer', 'painters');   % ensures vector output
set(gcf, 'Color', 'white');
print(gcf, '../../media/1_Meccanica/spettro_segnali.eps', '-depsc', '-vector');

% le frequenze sono date dalle soluzioni del polinomio
omega2 = roots([1, A(1,1)+A(2,2), A(1,1)*A(2,2)-A(2,1)*A(1,2)])
frequenze = sqrt(omega2)/2/pi

