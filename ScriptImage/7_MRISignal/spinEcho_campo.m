function B = spinEcho_campo(t)
% campo magnetico all'istante t
% simula una sequenza spin echo
% nel riferimento rotante

global gamma

% durata impulso pi/2 e pi
tauPI_2 = 0.8e-3;%s
tauPI = 0.8e-3;%s

% tempo di Echo
TE = 10e-3; % s
tau = TE/2;


B1_1 = (pi/2) / (gamma * tauPI_2) ;%5.9e-6; % T
B1_2 = (pi) / (gamma * tauPI) ;%5.9e-6; % T


xx= false;

% impulso PI/2x + PIx + 
if (xx == true)
if (t<-(tauPI_2/2)) , B=[0 0]; return; end
if (t>=-(tauPI_2/2) & t<(tauPI_2/2)), B = [B1_1,0] ; return; end
if (t>=(tauPI_2/2) & t<(tau-tauPI/2)), B = [0 0] ; return; end
if (t>=(tau-tauPI/2) & t<(tau+tauPI/2)), B = [B1_2,0] ; return; end
if (t>=(tau+tauPI/2)), B = [0,0] ; return; end
B = nan;
else
% impulso PI/2x + PIy + PIy
if (t<-(tauPI_2/2)) , B=[0 0]; return; end
if (t>=-(tauPI_2/2) & t<(tauPI_2/2)), B = [B1_1,0] ; return; end
if (t>=(tauPI_2/2) & t<(tau-tauPI/2)), B = [0 0] ; return; end
if (t>=(tau-tauPI/2) & t<(tau+tauPI/2)), B = [0 B1_2] ; return; end
if (t>=(tau+tauPI/2) & t<(3*tau-tauPI/2)), B = [0,0] ; return; end
if (t>=(3*tau-tauPI/2) & t<(3*tau+tauPI/2)), B = [0,B1_2] ; return; end
if (t>=(3*tau+tauPI/2) & t<(5*tau-tauPI/2)), B = [0,0] ; return; end
if (t>=(5*tau-tauPI/2) & t<(5*tau+tauPI/2)), B = [0,B1_2] ; return; end
if (t>=(5*tau+tauPI/2)), B = [0,0] ; return; end
B = nan;
end


