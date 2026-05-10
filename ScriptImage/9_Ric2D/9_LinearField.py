import numpy as np
import matplotlib.pyplot as plt
import os

def magnetic_field(x, y, z, B0=1.0, alpha=0.5, beta=0.3, gamma=0.2):
    """
    Funzione lineare del campo magnetico B(x,y,z) = B0 + alpha*x + beta*y + gamma*z
    """
    return B0 + alpha * x + beta * y + gamma * z

# 1. Definizione dei parametri
c = 1.5 # Valore della quota z

# Creiamo una griglia più rada per rendere le frecce leggibili
x_values = np.linspace(-10, 10, 15)
y_values = np.linspace(-10, 10, 15)
X, Y = np.meshgrid(x_values, y_values)

# 2. Calcolo dei valori del campo z-dimensionale sulla sezione
B_z = magnetic_field(X, Y, z=c)

# 3. Definizione dei componenti del vettore nel piano (U, V)
# Poiché il campo è solo lungo z, usiamo V = B_z per visualizzare l'intensità/verso
U = np.zeros_like(X)
V = B_z

# 4. Visualizzazione
plt.figure(figsize=(9, 6))

# Creazione del quiver plot
quiver = plt.quiver(X, Y, U, V, V, cmap='plasma', scale=50, width=0.006)
cbar = plt.colorbar(quiver)
cbar.set_label('Intensità del campo $B_z$', fontsize=14)

# Personalizzazione del grafico
plt.title(f'Gradiente lineare del campo magnetico', fontsize=14, fontweight='bold')
plt.xlabel('$x$', fontsize=14)
plt.ylabel('$y$', fontsize=14)
plt.axhline(0, color='gray', linewidth=0.8, linestyle='--')
plt.axvline(0, color='gray', linewidth=0.8, linestyle='--')
plt.grid(True, linestyle='--', alpha=0.3)


# Mostra il grafico
plt.tight_layout()

# Salvataggio dell'immagine
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..','..', 'media', '9_Ric2D')
os.makedirs(outdir, exist_ok=True)
print("Working dir:", os.getcwd())
print("Absolute save path:",
      os.path.abspath(outdir))
outfile = os.path.join(outdir, '9_LinearField.eps')

plt.savefig(outfile, bbox_inches='tight')

plt.show()