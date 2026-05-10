
import numpy as np
import matplotlib.pyplot as plt
from math import gcd
import os

# ------------------------------
# Parametri generali
# ------------------------------
fs = 100e6            # Hz
lambda_top = 2e-6     # s
lambda_bottom = 1e-6  # s
fc_top = 1e6          # Hz
fc_bottom = 2e6       # Hz
pre = 0.3e-6          # s
Tmax = 3.6e-6         # s

N = int(Tmax * fs)
t = np.arange(N) / fs

# ------------------------------
# Segnale finestrato
# ------------------------------
def windowed_sine(t, fc, t0, lam, use_hann=False):
    gate = ((t >= t0) & (t <= (t0 + lam))).astype(float)
    x = np.sin(2 * np.pi * fc * t) * gate
    if use_hann:
        idx = np.where(gate > 0)[0]
        if len(idx) > 0:
            w = 0.5 - 0.5 * np.cos(2*np.pi*np.arange(len(idx))/len(idx))
            x[idx] *= w
    return x

USE_HANN = False
sig_top = windowed_sine(t, fc_top, pre, lambda_top, use_hann=USE_HANN)
sig_bottom = windowed_sine(t, fc_bottom, pre, lambda_bottom, use_hann=USE_HANN)

# ------------------------------
# FFT con n_pad allineato e aumentato
# ------------------------------
def lcm(a, b):  # least common multiple
    return (a * b) // gcd(a, b)

def pad_len_aligned(N, fs, fcs, pad_factor=8):
    """
    Restituisce n_pad >= N*pad_factor e allineato affinché i bin cadano
    esattamente su tutte le fc in fcs.
    base_fc = fs / gcd(fs, fc) per ciascuna fc;
    n_pad sarà il più piccolo multiplo del LCM delle basi >= N*pad_factor.
    """
    bases = [int(fs // gcd(int(fs), int(fc))) for fc in fcs]
    base_lcm = 1
    for b in bases:
        base_lcm = lcm(base_lcm, b)
    target = int(np.ceil(N * pad_factor))
    # arrotonda al multiplo di base_lcm
    n_pad = ((target + base_lcm - 1) // base_lcm) * base_lcm
    return n_pad

# >>> Qui alza/abbassa il fattore di padding <<<
PAD_FACTOR = 16  # es.: 8, 16, 32 ...

n_pad = pad_len_aligned(N, fs, [fc_top, fc_bottom], pad_factor=PAD_FACTOR)
df = fs / n_pad  # risoluzione in frequenza (Hz)
print(f"n_pad = {n_pad:,} punti, risoluzione df = {df/1e3:.3f} kHz")

def spectrum_db(x, fs, n_pad):
    X = np.fft.rfft(x, n=n_pad)
    f = np.fft.rfftfreq(n_pad, d=1/fs)
    mag = np.abs(X)
    mag /= mag.max() + 1e-12
    db = 20 * np.log10(mag + 1e-12)
    return f, db

f_top, db_top = spectrum_db(sig_top, fs, n_pad)
f_bot, db_bot = spectrum_db(sig_bottom, fs, n_pad)
f_top_MHz = f_top / 1e6
f_bot_MHz = f_bot / 1e6

# ------------------------------
# Trova banda a -6 dB attorno al picco centrale
# ------------------------------
def find_minus6_band(f_MHz, db, fc_MHz):
    i_peak = np.argmin(np.abs(f_MHz - fc_MHz))
    left = None
    for i in range(i_peak, 0, -1):
        if db[i] <= -6:
            left = i
            break
    right = None
    for i in range(i_peak, len(db)):
        if db[i] <= -6:
            right = i
            break
    fL = f_MHz[left] if left is not None else fc_MHz - 0.2
    fR = f_MHz[right] if right is not None else fc_MHz + 0.2
    return fL, fR, i_peak

fL_top, fR_top, i_pk_top = find_minus6_band(f_top_MHz, db_top, fc_top/1e6)
fL_bot, fR_bot, i_pk_bot = find_minus6_band(f_bot_MHz, db_bot, fc_bottom/1e6)

# ------------------------------
# Plot 2x2 (come prima)
# ------------------------------
plt.rcParams.update({'font.size': 12, 'axes.edgecolor': 'black', 'axes.linewidth': 1.6})
fig = plt.figure(figsize=(8, 6), dpi=150)

# (a)
ax_a = fig.add_subplot(2, 2, 1)
ax_a.plot(t*1e6, sig_top, color='black', lw=1.5)
ax_a.axhline(0, color='black', lw=2.0)
ax_a.axvline(pre*1e6, color='black', lw=1.0, ls='--')
ax_a.axvline((pre+lambda_top)*1e6, color='black', lw=1.0, ls='--')
ax_a.set_xlim(0, Tmax*1e6); ax_a.set_ylim(-1.4, 1.4)
ax_a.set_xticks([]); ax_a.set_yticks([])
ax_a.spines['top'].set_visible(False); ax_a.spines['right'].set_visible(False)
ax_a.annotate('I', xy=(0, 1.3), xytext=(-0.1, 1.3), fontsize=13)
ax_a.annotate('t', xy=(Tmax*1e6, 0), xytext=(Tmax*1e6+0.1, -0.05), fontsize=13)
ax_a.text(Tmax*1e6*0.45, 1.15, r"$\lambda=2\,\mu s$", fontsize=14)
ax_a.text(0.02, -1.35, 'a')

# (b)
ax_b = fig.add_subplot(2, 2, 2)
ax_b.plot(f_top_MHz, db_top, color='black', lw=1.5)
ax_b.axhline(-6, color='black', lw=1.0, ls='--')
ax_b.set_xlim(0, 3.6); ax_b.set_ylim(-40, 2)
ax_b.set_xticks([]); ax_b.set_yticks([])
ax_b.spines['top'].set_visible(False); ax_b.spines['right'].set_visible(False)
ax_b.vlines([fL_top, fR_top], ymin=-40, ymax=2, colors='black', lw=1.0, linestyles=':')
ax_b.text(f_top_MHz[i_pk_top], 1.0, '1MHz', ha='center', va='bottom', fontsize=10)
ax_b.annotate('I', xy=(0, 2), xytext=(-0.15, 2), fontsize=13)
ax_b.annotate('f', xy=(3.6, -40), xytext=(3.62, -41.5), fontsize=13)
ax_b.text(0.02, -39.5, 'b')
ax_b.text(0.15, -6.0+0.8, '-6dB', fontsize=9)

# (c)
ax_c = fig.add_subplot(2, 2, 3)
ax_c.plot(t*1e6, sig_bottom, color='black', lw=1.5)
ax_c.axhline(0, color='black', lw=2.0)
ax_c.axvline(pre*1e6, color='black', lw=1.0, ls='--')
ax_c.axvline((pre+lambda_bottom)*1e6, color='black', lw=1.0, ls='--')
ax_c.set_xlim(0, Tmax*1e6); ax_c.set_ylim(-1.4, 1.4)
ax_c.set_xticks([]); ax_c.set_yticks([])
ax_c.spines['top'].set_visible(False); ax_c.spines['right'].set_visible(False)
ax_c.annotate('I', xy=(0, 1.3), xytext=(-0.1, 1.3), fontsize=13)
ax_c.annotate('t', xy=(Tmax*1e6, 0), xytext=(Tmax*1e6+0.1, -0.05), fontsize=13)
ax_c.text(Tmax*1e6*0.45, 1.15, r"$\lambda=1\,\mu s$", fontsize=14)
ax_c.text(0.02, -1.35, 'c')

# (d)
ax_d = fig.add_subplot(2, 2, 4)
ax_d.plot(f_bot_MHz, db_bot, color='black', lw=1.5)
ax_d.axhline(-6, color='black', lw=1.0, ls='--')
ax_d.set_xlim(0, 3.6); ax_d.set_ylim(-40, 2)
ax_d.set_xticks([]); ax_d.set_yticks([])
ax_d.spines['top'].set_visible(False); ax_d.spines['right'].set_visible(False)
ax_d.vlines([fL_bot, fR_bot], ymin=-40, ymax=2, colors='black', lw=1.0, linestyles=':')
ax_d.text(f_bot_MHz[i_pk_bot], 1.0, '2MHz', ha='center', va='bottom', fontsize=10)
ax_d.annotate('I', xy=(0, 2), xytext=(-0.15, 2), fontsize=13)
ax_d.annotate('f', xy=(3.6, -40), xytext=(3.62, -41.5), fontsize=13)
ax_d.text(0.02, -39.5, 'd')
ax_d.text(0.15, -6.0+0.8, '-6dB', fontsize=9)

fig.tight_layout()
base = os.path.dirname(os.path.abspath(__file__))  # cartella di script.py
outdir = os.path.join(base, '..','..', 'media', '4_Quantistica')
os.makedirs(outdir, exist_ok=True)
print("Working dir:", os.getcwd())
print("Absolute save path:",
      os.path.abspath(outdir))

outfile = os.path.join(outdir, '4_SpectrumFFT.eps')

fig.savefig(outfile, bbox_inches='tight')
fig.show()