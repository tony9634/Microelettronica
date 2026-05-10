import numpy as np
import os
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

# 1. Definizione della funzione modello (esponenziale decrescente)
# f(x) = a * exp(-b * x)
def modello_esponenziale(x, a, b):
    return a * np.exp(-b * x)

# 2. Generazione dati sintetici
np.random.seed(42) # Per rendere i risultati riproducibili
x_data = np.linspace(0, 5, 20)
a_vero, b_vero = 10.0, 0.6

# Calcoliamo i valori "puliti" e aggiungiamo rumore gaussiano
y_pulito = modello_esponenziale(x_data, a_vero, b_vero)
rumore = np.random.normal(0, 0.8, size=len(x_data)) # media 0, deviazione standard 0.8
y_data = y_pulito + rumore

# 3. Esecuzione del Fitting
# p0 sono le stime iniziali per [a, b]
popt, pcov = curve_fit(modello_esponenziale, x_data, y_data, p0=[10, 0.5])

# Estrazione dei parametri ottimizzati
a_fit, b_fit = popt
print(f"Parametri stimati: a = {a_fit:.3f}, b = {b_fit:.3f}")
print(f"Parametri reali:   a = {a_vero}, b = {b_vero}")

# 4. Creazione del grafico
plt.figure(figsize=(8, 5))
plt.scatter(x_data, y_data, color='blue', label=r'$s_n$', alpha=0.7)

# Generiamo una curva fluida per il fit
x_curve = np.linspace(0, 5, 100)
y_fit = modello_esponenziale(x_curve, *popt)

plt.plot(x_curve, y_fit, color='red', linewidth=2, 
         label=r'Fit: $M_0 \exp{\!\left(-\dfrac{nT_E}{T_2}\right)}$')

plt.title('Fitting Esponenziale Decrescente')
plt.ylabel(r'$s\left(t\right)$')
plt.xlabel(r'$t$')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)

# Salvataggio dell'immagine
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..','..', 'media', '7_MRISignal')
os.makedirs(outdir, exist_ok=True)
print("Working dir:", os.getcwd())
print("Absolute save path:",
      os.path.abspath(outdir))

outfile = os.path.join(outdir, '7_expFitting.eps')
plt.savefig(outfile, bbox_inches='tight')

# Mostra il grafico
plt.show()