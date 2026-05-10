import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os
import imageio
import sys

# --- 1. Configurazione Percorsi e Parametri ---
base = os.path.dirname(os.path.abspath(__file__))

# Percorso di output finale
outdir = os.path.abspath(os.path.join(base, '..', '..', 'media', '7_MRISignal', 'HahnEcho'))

# --- Controllo e creazione cartella ---
if not os.path.exists(outdir):
    print(f"DEBUG: Cartella {outdir} non trovata. Creazione in corso...")
    os.makedirs(outdir, exist_ok=True)
else:
    print(f"DEBUG: Cartella di output già esistente: {outdir}")

video_path = os.path.join(outdir, '7_HahnEcho_White.mp4')

# Parametri Fisici
n_frames = 180
t_90, t_180, t_echo = 30, 90, 150
n_spins = 12
delta_omega = np.linspace(-0.07, 0.07, n_spins)
colors = ['#E6194B'] + ['#4363D8'] * (n_spins - 1) 

# --- AGGIORNAMENTO: Lista Frame Vettoriali Richiesti ---
frames_vettoriali = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 125, 130, 135, 140, 145, 150, 155, 160, 165, 170, 175, 180]

# --- DEBUG: Info Iniziali ---
print("-" * 60)
print("DEBUG: Avvio script Hahn Echo (Versione Vettoriale Estesa)")
print(f"DEBUG: Directory output: {outdir}")
print(f"DEBUG: Frame totali video: {n_frames}")
print(f"DEBUG: Frame programmati per SVG: {frames_vettoriali}")
print("-" * 60)

# --- 2. Funzioni Core ---

def get_spin_coords(frame, spin_idx):
    dw = delta_omega[spin_idx]
    if frame < t_90: 
        return 0, 0, 1
    elif frame < t_90 + 10:
        a = (frame - t_90) / 10 * (np.pi / 2)
        return 0, np.sin(a), np.cos(a)
    elif frame < t_180:
        p = dw * (frame - (t_90 + 10))
        return np.sin(p), np.cos(p), 0
    elif frame < t_180 + 10:
        p = dw * (t_180 - (t_90 + 10))
        flip = (frame - t_180) / 10 * np.pi
        return np.sin(p), np.cos(p) * np.cos(flip), np.cos(p) * np.sin(flip)
    else:
        p = dw * (t_180 - (t_90 + 10)) - dw * (frame - (t_180 + 10))
        return np.sin(p), -np.cos(p), 0

def create_full_frame(f):
    fig = make_subplots(
        rows=2, cols=1,
        row_heights=[0.7, 0.3],
        specs=[[{'type': 'scene'}], [{'type': 'xy'}]],
        vertical_spacing=0.05
    )

    # 1. SFERA (3D)
    u, v = np.mgrid[0:2*np.pi:30j, 0:np.pi:15j]
    xs, ys, zs = np.cos(u)*np.sin(v), np.sin(u)*np.sin(v), np.cos(v)
    fig.add_trace(go.Surface(
        x=xs, y=ys, z=zs, opacity=0.15, showscale=False,
        colorscale=[[0, '#ADD8E6'], [1, '#ADD8E6']],
        lighting=dict(ambient=0.6, diffuse=0.8)
    ), row=1, col=1)

    for i in range(n_spins):
        vx, vy, vz = get_spin_coords(f, i)
        is_main = (i == 0)
        fig.add_trace(go.Scatter3d(
            x=[0, vx*0.9], y=[0, vy*0.9], z=[0, vz*0.9],
            mode='lines', line=dict(color=colors[i], width=6 if is_main else 3)
        ), row=1, col=1)
        fig.add_trace(go.Cone(
            x=[vx], y=[vy], z=[vz], u=[vx*0.2], v=[vy*0.2], w=[vz*0.2],
            showscale=False, colorscale=[[0, colors[i]], [1, colors[i]]],
            sizemode="absolute", sizeref=0.12
        ), row=1, col=1)

    # 2. SEQUENZA (2D)
    fig.add_trace(go.Scatter(x=[0, n_frames], y=[0, 0], mode='lines', 
                             line=dict(color='black', width=1.5)), row=2, col=1)
    
    for t_start, label, ylabel, yval in [(t_90, r'$\dfrac{\pi}{2}$',1.4, 1), (t_180, r'$\pi$',2.2, 2)]:
        fig.add_trace(go.Scatter(
            x=[t_start, t_start, t_start+10, t_start+10], y=[0, yval, yval, 0],
            fill="toself", line=dict(color='#228B22'), showlegend=False
        ), row=2, col=1)
        fig.add_annotation(x=t_start+5, y=ylabel, text=label, showarrow=False, row=2, col=1, font=dict(size=20))

    t_range = np.linspace(0, n_frames, 200)
    echo_signal = np.exp(-((t_range - t_echo)**2) / 100)
    fig.add_trace(go.Scatter(x=t_range, y=echo_signal, 
                             line=dict(color='#4363D8', width=2), 
                             fill='tozeroy', opacity=0.3), row=2, col=1)

    curr_y = 1 if (t_90<=f<=t_90+10) else (2 if (t_180<=f<=t_180+10) else (np.exp(-((f-t_echo)**2)/100) if abs(f-t_echo)<30 else 0))
    fig.add_trace(go.Scatter(x=[f], y=[curr_y], mode='markers', 
                             marker=dict(color='red', size=10, line=dict(width=1, color='white'))), row=2, col=1)

    fig.update_layout(
        template="plotly_white",
        width=800, height=912,
        scene=dict(xaxis_visible=False, yaxis_visible=False, zaxis_visible=False,
                   camera=dict(eye=dict(x=1.5, y=1.5, z=1.2))),
        yaxis2=dict(range=[-0.2, 2.0], visible=False), 
        xaxis2=dict(range=[0, n_frames], visible=False),
        margin=dict(l=10, r=10, b=10, t=10), showlegend=False
    )
    return fig

# --- 3. Generazione e Log ---

video_writer = imageio.get_writer(video_path, fps=20, macro_block_size=16)
svg_count = 0

for f in range(0, n_frames, 1):
    # Debug eventi speciali durante il loop
    if f in frames_vettoriali:
        print(f"\n[DEBUG] Rilevato frame vettoriale richiesto: {f}")

    fig = create_full_frame(f)
    
    # PNG per Video
    img_byte = fig.to_image(format="png")
    video_writer.append_data(imageio.v2.imread(img_byte))

    # Esportazione SVG (se il frame è nella lista)
    if f in frames_vettoriali:
        svg_filename = os.path.join(outdir, f'HahnEcho_frame_{f}.pdf')
        fig.write_image(svg_filename,  format="pdf")
        svg_count += 1
        print(f"        -> [OK] Salvato SVG: {os.path.basename(svg_filename)}")

    # Barra avanzamento
    sys.stdout.write(f"\rElaborazione: [{f:3d}/{n_frames}] {'=' * (f//5)}")
    sys.stdout.flush()

video_writer.close()

print("\n\n" + "-" * 60)
print("FINISH: Processo completato!")
print(f"INFO: Video salvato in {video_path}")
print(f"INFO: Totale file SVG esportati: {svg_count}")
print("-" * 60)