%% Multi-spin Echo: EPS/PDF vettoriali + MP4 raster
clear; close all; clc;

%% --- Parametri fisici ---
global gamma
gammacut = 42.6e6;           % Hz/T
gamma = 2*pi*gammacut;

T1 = 1;                      % s
T2 = 0.1;                    % s
M0 = 1;

%% --- Output ---
outDir = fullfile('..','..','media','7_MRISignal','MultiSpinEcho');
if ~exist(outDir, 'dir'); mkdir(outDir); end
pdfAll = fullfile(outDir, 'MultipleSpinEchoSequence_ALL.pdf'); % multipagina vettoriale
if exist(pdfAll, 'file'); delete(pdfAll); end                   % ricomincia da zero

%% --- Sistema di isocromati ---
N  = 150;
dw = 2*pi*(randn(N,1)*100); % distribuzione casuale
dw = [dw; -dw];             % simmetrico
N  = numel(dw);

tspan = linspace(-1e-3, 30e-3, 3000)';  % s
y0 = [0; 0; M0];

%% --- Risoluzione ODE (uno per isocromato) ---
sol  = nan(numel(tspan), 3, N);
opts = odeset('RelTol',1e-6,'AbsTol',1e-9);  % tolleranze ragionevoli
for k = 1:N
    odefun = @(t,M) spinEcho_bloch(t, M, dw(k), T1, T2, M0);
    [~, tmp] = ode45(odefun, tspan, y0, opts);
    sol(:,:,k) = tmp;
end

%% --- Figura/axes stabili (dimensioni fisse in pixel) ---
fig = figure('Color','w', 'Units','pixels', 'Position',[100 100 1200 900], ...
             'MenuBar','none','ToolBar','none','Resize','off','NumberTitle','off', ...
             'Renderer','opengl','Visible','on');
axs = axes('Parent',fig);
view(axs, 150, 10);
grid(axs, 'on'); axis(axs, 'equal');
axis(axs, [-1 1 -1 1 -1 1]);
xlabel(axs, 'x'); ylabel(axs, 'y'); zlabel(axs, 'z');
hold(axs, 'on');

% Disegna un sottoinsieme di isocromati per l'animazione (performance)
idxSel = 1:3:N;
nSel   = numel(idxSel);

hBlue = gobjects(nSel,1);
for j = 1:nSel
    k = idxSel(j);
    hBlue(j) = plot3(axs, [0 sol(1,1,k)], [0 sol(1,2,k)], [0 sol(1,3,k)], '-b');
end

mx = mean(sol(1,1,:),3); mx = mx(1);
my = mean(sol(1,2,:),3); my = my(1);
hRed = plot3(axs, [0 mx], [0 my], [0 0], '-r', 'LineWidth', 5);

%% --- Parametri salvataggio ---
saveEveryK = 3;          % salva/aggiorna ogni K step temporali
frameRate  = 30;         % fps del video
quality    = 95;         % qualità video

%% --- Video: inizializzazione e blocco risoluzione dal primo frame ---
vidName = fullfile(outDir, 'MultipleSpinEchoSequence.mp4');
useAVI  = false;
try
    v = VideoWriter(vidName, 'MPEG-4');
catch
    warning('MPEG-4 non disponibile. Uso Motion JPEG AVI.');
    vidName = fullfile(outDir, 'MultipleSpinEchoSequence.avi');
    v = VideoWriter(vidName, 'Motion JPEG AVI');
    useAVI = true;
end
v.FrameRate = frameRate;
v.Quality   = quality;
open(v);

% Primo frame: fissa la risoluzione target del video
drawnow;
fr0        = getframe(axs);           % cattura SOLO l'axes (più stabile)
targetSize = size(fr0.cdata);         % [rows cols 3]
writeVideo(v, fr0);                   % inizializza il video

%% --- Loop di animazione: EPS + PDF vettoriali, e video coerente ---
numFrame = 1;

for it = 1:saveEveryK:numel(tspan)

    % Aggiorna tutte le linee blu selezionate
    for j = 1:nSel
        k = idxSel(j);
        set(hBlue(j), 'XData', [0 sol(it,1,k)], ...
                      'YData', [0 sol(it,2,k)], ...
                      'ZData', [0 sol(it,3,k)]);
    end

    % Aggiorna vettore rosso (media Mx, My)
    mx = mean(sol(it,1,:),3); mx = mx(1);
    my = mean(sol(it,2,:),3); my = my(1);
    set(hRed, 'XData', [0 mx], 'YData', [0 my], 'ZData', [0 0], LineWidth=4);

    drawnow limitrate;

    % ======= Salvataggi vettoriali =======
    epsName = fullfile(outDir, sprintf('spin_%04d.eps', numFrame));
    if mod(numFrame, 25) == 1
       try
           % EPS vettoriale
           exportgraphics(fig, epsName, 'ContentType','vector');
       catch
           % Fallback per versioni < R2020a
           print(fig, epsName, '-depsc', '-painters');
       end
   
       % PDF multipagina vettoriale (append)
       try
           exportgraphics(fig, pdfAll, 'ContentType','vector', 'Append', true);
       catch
           % Fallback: se exportgraphics non supporta Append (versioni vecchie),
           % commenta questa riga e, se necessario, usa print -dpdf su file separati:
           % print(fig, strrep(epsName,'.eps','.pdf'), '-dpdf', '-painters');
       end
    end

    % ======= Video raster coerente =======
    fr = getframe(axs);                     % cattura axes (no toolbar/border)
    sz = size(fr.cdata);
    if ~isequal(sz, targetSize)
        % Uniforma le dimensioni al target per evitare l'errore "Frame must be ..."
        img = imresize(fr.cdata, [targetSize(1) targetSize(2)], 'bicubic');
        writeVideo(v, img);                 % array RGB accettato da VideoWriter
    else
        writeVideo(v, fr);
    end

    numFrame = numFrame + 1;
end

close(v);
disp(['[OK] Video (raster) salvato in: ', vidName]);
disp(['[OK] EPS salvati in: ', outDir]);
disp(['[OK] PDF multipagina vettoriale: ', pdfAll]);

%% --- Modulo M_ortogonale + confronto con spinEcho_campo ---
figure('Color','w');
t = tspan;
M_ort = hypot( mean(sol(:,1,:),3), mean(sol(:,2,:),3) ); % |<M_perp>|

bb = zeros(numel(t), 2);
for k = 1:numel(t)
    bb(k,:) = spinEcho_campo(t(k));   % <-- tua funzione
end
if max(abs(bb(:))) > 0
    bb = bb ./ max(abs(bb(:)));
end

plot(t, M_ort, 'b', ...
     t, bb(:,1), 'r', ...
     t, bb(:,2), 'g', ...
     t, exp(-t/T2), '--k', 'LineWidth', 1.5);
grid on;
legend('|\langle M_{\perp}\rangle|', 'b_1(t) (norm.)', 'b_2(t) (norm.)', 'exp(-t/T2)', ...
       'Location','best');
xlabel('Tempo [s]');
ylabel('Ampiezza [a.u.]');
title('Evoluzione di M_{\perp} e campi di rifocalizzazione');