import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# --------------------------------------------------------
# EQUAZIONI DEL DOPPIO PENDOLO
# --------------------------------------------------------
def double_pendulum(t, y, m1, m2, L1, L2, g):
    th1, w1, th2, w2 = y
    delta = th2 - th1
    
    den1 = (m1 + m2)*L1 - m2*L1*np.cos(delta)**2
    den2 = (L2/L1) * den1

    th1_dot = w1
    th2_dot = w2

    w1_dot = (m2*L1*w1**2*np.sin(delta)*np.cos(delta) +
              m2*g*np.sin(th2)*np.cos(delta) +
              m2*L2*w2**2*np.sin(delta) -
              (m1 + m2)*g*np.sin(th1)) / den1

    w2_dot = (-m2*L2*w2**2*np.sin(delta)*np.cos(delta) +
              (m1 + m2)*(g*np.sin(th1)*np.cos(delta) -
                         L1*w1**2*np.sin(delta) -
                         g*np.sin(th2))) / den2

    return [th1_dot, w1_dot, th2_dot, w2_dot]


# --------------------------------------------------------
# PARAMETRI E SIMULAZIONE
# --------------------------------------------------------
g  = 9.81
L1 = 1.0
L2 = 1.0
m1 = 1.0
m2 = 1.0

# condizioni iniziali
y0 = [np.pi/2, 0, np.pi/4, 0]

tmax = 0.5
Ts = 0.005
t_eval = np.arange(0, tmax, Ts)

sol = solve_ivp(double_pendulum, [0, tmax], y0,
                args=(m1, m2, L1, L2, g),
                t_eval=t_eval)

t = sol.t
th1 = sol.y[0]
th2 = sol.y[2]

# --------------------------------------------------------
# POSIZIONI DELLE MASSE
# --------------------------------------------------------
x1 = L1 * np.sin(th1)
y1 = -L1 * np.cos(th1)

x2 = x1 + L2 * np.sin(th2)
y2 = y1 - L2 * np.cos(th2)

# --------------------------------------------------------
# FIGURA A GRIGLIA COME NELL’IMMAGINE
# --------------------------------------------------------
fig, axes = plt.subplots(2, 5, figsize=(12, 5))

indices = np.linspace(0, len(t)-1, 10).astype(int)

for ax, idx in zip(axes.flat, indices):
    # plot delle aste
    ax.plot([0, x1[idx]], [0, y1[idx]], 'k-', lw=3)
    ax.plot([x1[idx], x2[idx]], [y1[idx], y2[idx]], 'k-', lw=3)

    # masse
    ax.plot(x1[idx], y1[idx], 'o', color='red', markersize=10)
    ax.plot(x2[idx], y2[idx], 'o', color='blue', markersize=10)

    ax.set_title(f"t = {t[idx]:.2f}s")
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 1)
    ax.set_aspect('equal')
    ax.axis('off')

plt.tight_layout()
plt.savefig("../../media/1_Meccanica/doppio_pendolo.eps", format="eps")
plt.show()
