import os
import numpy as np
import matplotlib.pyplot as plt

# Impostazioni stile per colori più vividi
plt.rcParams['figure.dpi'] = 120
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10

# Dati (puoi sostituirli con i tuoi se ne hai di reali)
numero_spin = np.arange(1000, 10001, 1000)
configurazioni = [35, 50, 65, 70, 80, 90, 95, 100, 110, 115]  # altezza delle campane
fluttuazione = [0.023, 0.018, 0.014, 0.012, 0.010, 0.009, 0.0085, 0.008, 0.0075, 0.007]

# Tavolozza colori più vivida
colori = [
    '#fb6a4a',  # rosso acceso
    '#6a51a3',  # viola profondo
    '#31a354',  # verde brillante
    '#1f78b4',  # blu vivace
    '#b30000',  # rosso scuro
    '#ff7f00',  # arancione
    '#e7298a',  # magenta
    '#66c2a5',  # verde acqua
    '#ffd92f',  # giallo
    '#8c564b'   # marrone
]

# Generazione delle curve a campana (gaussiane) con ampiezza diversa
x = np.linspace(500, 10500, 3000)
fig, ax1 = plt.subplots(figsize=(9.5, 6.5))

picchi_x = []
picchi_y = []

for i, mu in enumerate(numero_spin):
    altezza = configurazioni[i]
    sigma = 3000 / altezza  # più alta = più stretta (inversamente proporzionale)
    y = altezza * np.exp(-0.5 * ((x - mu) / sigma) ** 2)
    ax1.plot(x, y, color=colori[i], linewidth=2.5)
    picchi_x.append(mu)
    picchi_y.append(altezza)

# Etichette sui picchi
for i, (px, py) in enumerate(zip(picchi_x, picchi_y)):
    ax1.scatter([px], [py], color=colori[i], s=22, zorder=3)
    ax1.annotate(f"{py}",
                 xy=(px, py), xytext=(0, 6), textcoords='offset points',
                 ha='center', va='bottom', color=colori[i], fontsize=14,
                 fontweight='bold')

# Assi
ax1.set_xlabel('numero di spin', fontsize=14)
ax1.set_ylabel('numero di configurazioni', color='black', fontsize=14)
ax1.set_ylim(0, 150)
ax1.set_xlim(0, 10400)

# Secondo asse per la fluttuazione (linea verde)
ax2 = ax1.twinx()
ax2.plot(numero_spin, fluttuazione, color='#2ca25f', marker='o', markersize=5,
         linewidth=3, label='fluttuazione')
ax2.set_ylabel('fluttuazione', color='red', fontsize=14)
ax2.set_ylim(0.006, 0.024)
ax2.legend(loc='upper right', fontsize=14)

# Titolo
ax1.set_title('Distribuzioni di configurazioni e fluttuazione in funzione del numero di spin')

# Salvataggio dell'immagine
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..','..', 'media', '5_MecStatistica')
os.makedirs(outdir, exist_ok=True)
print("Working dir:", os.getcwd())
print("Absolute save path:",
      os.path.abspath(outdir))

outfile = os.path.join(outdir, '5_DistribuzioneNumPart.eps')
fig.savefig(outfile, bbox_inches='tight')
plt.show()
