function animazione(sol)
% vedi animazione

figure
plot3(sol(1,1),sol(1,2),sol(1,3),'.') %si diagrammano i primi punti del grafico 3D
set(gca,'zlim',[0 1])
set(gca,'xlim',[-1 1])
set(gca,'ylim',[-1 1])

hold on
for k = 2:length(sol)
    plot3([sol(k-1,1) sol(k,1)],[sol(k-1,2) sol(k,2)],[sol(k-1,3) sol(k,3)],'-b')
    %si uniscono i due punti all'instante k e k-1esimo medinate una retta
    pause(.01) %la piccola paura fornisce l'illusione del moto
end
end