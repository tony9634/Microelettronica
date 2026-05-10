import numpy as np
import os
import matplotlib.pyplot as plt
from scipy.fft import fft, fftfreq, fftshift

# Parametri della simulazione
A = 1.0
t_ms = np.linspace(-0.5, 0.5, 1000) # Tempo in millisecondi
t = t_ms * 1e-3                     # Conversione in secondi

# Frequenza del lobo principale (impostata a 25 kHz per avere la stessa larghezza dell'immagine)
f0 = 25e3 

# Calcolo del segnale B1(t) come funzione Sinc
# np.sinc(x) in numpy è definita come sin(pi*x)/(pi*x)
B1 = A * np.sinc(2 * f0 * t)

# Calcolo della Trasformata di Fourier
N = len(t)
dt = t[1] - t[0]
B1_fft = fftshift(fft(B1))
B1_fft = B1_fft / max(B1_fft) # Normalizzazione
freq = fftshift(fftfreq(N, dt))
freq_kHz = freq / 1e3 # Conversione delle frequenze in kHz

# Creazione della figura con i due grafici affiancati
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# 1. Grafico sinistro: Andamento di B1(t)
ax1.plot(t_ms, B1, label=r'$B_1(t)$', color='blue')

# Evidenziamo il primo lobo
limit = 1 / (2 * f0) * 1e3 # Limite in ms
ax1.axvspan(-limit, limit, color='orange', alpha=0.3, label='Primo lobo evidenziato')
ax1.axvline(x=-limit, color='red', linestyle='--')
ax1.axvline(x=limit, color='red', linestyle='--')

ax1.set_title(r'Andamento di $B_1\!\left(t \right) = A \, \operatorname{sinc}{\!\left(2\pi \gamma G_z z_0 t\right)}$', fontsize=14, fontweight='bold')
ax1.set_xlabel('Tempo $t$ (ms)', fontsize=14)
ax1.set_ylabel(r'$B_1\!\left(t \right)$', fontsize=14)
ax1.set_ylim(-0.25, 1.1)
ax1.set_xlim(min(t_ms), max(t_ms))
ax1.grid(True)
ax1.legend()

# 2. Grafico destro: Trasformata di Fourier
ax2.plot(freq_kHz, np.abs(B1_fft), label=r'$\left|\mathcal{F}\!\{B_1\!\left(t\right)\}\right|$', color='green')

ax2.set_title('Trasformata di Fourier', fontsize=14, fontweight='bold')
ax2.set_xlabel('Frequenza (kHz)', fontsize=14)
ax2.set_ylabel('Modulo', fontsize=14)
ax2.set_xlim(min(freq_kHz), max(freq_kHz))
ax2.set_ylim(-0.05, max(np.abs(B1_fft))+0.05)
ax2.grid(True)
ax2.legend()

# Impostazione del layout
plt.tight_layout()

# Salvataggio dell'immagine
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..','..', 'media', '9_Ric2D')
os.makedirs(outdir, exist_ok=True)
print("Working dir:", os.getcwd())
print("Absolute save path:",
      os.path.abspath(outdir))
outfile = os.path.join(outdir, '9_SincFTT.eps')

plt.savefig(outfile, bbox_inches='tight')

plt.show()