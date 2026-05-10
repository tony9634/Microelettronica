import numpy as np
import matplotlib.pyplot as plt
import os

# Tempo
t = np.linspace(0, 5, 1000)

# Parametri
omega = 2 * np.pi
T2 = 1.3

# Magnetizzazione trasversa
Mx = np.exp(-t/T2) * np.cos(omega * t)
My = np.exp(-t/T2) * np.sin(omega * t)

fig, ax = plt.subplots(figsize=(7,7))

# Traiettoria
ax.plot(Mx, My, color='C0', lw=2)

# Frecce lungo la spirale (verso di percorrenza)
n_arrows = 3  # numero di frecce
indices = np.linspace(0, len(Mx)-2, n_arrows, dtype=int)

for i in indices:
    dx = Mx[i+1] - Mx[i]
    dy = My[i+1] - My[i]
    ax.arrow(Mx[i], My[i], dx, dy, shape='full', lw=0, length_includes_head=True,
             head_width=0.05, head_length=0.05, fc='C0', ec='C0')

# Limiti
lim = 1.1
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim)

# Assi con frecce
ax.annotate(
    "", xy=(lim, 0), xytext=(-lim, 0),
    arrowprops=dict(arrowstyle="->", linewidth=1)
)
ax.annotate(
    "", xy=(0, lim), xytext=(0, -lim),
    arrowprops=dict(arrowstyle="->", linewidth=1)
)

# Label alla fine degli assi
ax.text(lim, -0.07, r"$\mathrm{Re}(M_\perp)$", ha='right', va='top', fontsize=11)
ax.text(0.07, lim, r"$\mathrm{Im}(M_\perp)$", ha='left', va='bottom', fontsize=11)

# Titolo più alto
plt.title("Soluzione di Bloch nel piano trasverso (Re–Im)", pad=25)

# Pulizia grafica
ax.set_aspect('equal')
ax.axis('off')

# Salvataggio dell'immagine
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..','..', 'media', '6_IntroMRI')
os.makedirs(outdir, exist_ok=True)
print("Working dir:", os.getcwd())
print("Absolute save path:",
      os.path.abspath(outdir))

outfile = os.path.join(outdir, '6_ComplexMagRelax.eps')
fig.savefig(outfile, bbox_inches='tight')
plt.show()
