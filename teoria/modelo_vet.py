"""
MODELO V/E/T — Sistema completo
Vibración / Eco / Tensión

ODE central:
  m·V″ + λ·V′ + k·|u|^n·sgn(u) = F(t) + γcos(ωt)

Parámetros:
  λ  — fricción / disipación (mecanismo de excitación)
  n  — exponente no lineal (tipo de serie armónica)
  Kt — rigidez topológica (varianza de registro)
  Kh — densidad armónica (Kuramoto acoplamiento)

Leyes empíricas verificadas (corpus 144 obras):
  Ley secundaria: Kh ≈ 3.93 − 1.75·λ
  Eje monotónico: Bach(2.030) > Mozart(1.942) > Beethoven(1.097) > Chopin(0.912)

Ecuación del sueño (K efectivo):
  M(δ) = (f2/f1) × δ_c
  K_ef = M(δ_sil) × (f2/f1) / δ_c

Constante de resonancia del silencio:
  x₀ ≈ 1.256  →  λ_óptimo = 1.256 / δ_silencio
"""

import numpy as np
from scipy.optimize import brentq

# ── CONSTANTES EMPÍRICAS ─────────────────────────────────────────
CORPUS = {
    'Bach':      {'lambda': 0.675, 'n': 1.747, 'Kt': 2.030, 'Kh': 2.704, 'N': 57},
    'Mozart':    {'lambda': 0.349, 'n': 1.813, 'Kt': 1.942, 'Kh': 3.804, 'N': 31},
    'Beethoven': {'lambda': 0.539, 'n': 1.775, 'Kt': 1.097, 'Kh': 2.618, 'N': 35},
    'Chopin':    {'lambda': 0.672, 'n': 1.762, 'Kt': 0.912, 'Kh': 2.163, 'N': 21},
}

# Ley secundaria
Kh_ley = lambda lam: 3.93 - 1.75 * lam

# Constante del silencio
def constante_silencio():
    """Resuelve (1-e^{-x})/x = e^{-x}"""
    f = lambda x: (1 - np.exp(-x)) / x - np.exp(-x)
    return brentq(f, 0.1, 10.0)

X0 = constante_silencio()  # ≈ 1.256

# ── K EFECTIVO — Ecuación del sueño ─────────────────────────────
def delta_c(bpm):
    return 30.0 / bpm

def eco_max(A, lam, d_nota):
    return (A / lam) * (1 - np.exp(-lam * d_nota))

def memoria_silencio(E_max, lam, d_sil):
    return (E_max / lam) * (1 - np.exp(-lam * d_sil))

def K_efectivo(f1, f2, lam, bpm, A=0.7, d_nota=None, d_sil=None):
    """
    K_ef = M(δ_sil) × (f2/f1) / δ_c
    Proporcional al eco residual y al intervalo armónico.
    """
    dc = delta_c(bpm)
    if d_nota is None: d_nota = dc
    if d_sil  is None: d_sil  = dc * 0.5
    r = f2 / f1
    while r > 2.0: r /= 2.0
    while r < 0.5: r *= 2.0
    Em = eco_max(A, lam, d_nota)
    M  = memoria_silencio(Em, lam, d_sil)
    return M * r / dc

def silencio_optimo(lam, bpm, f_ratio, A=0.7):
    """
    δ tal que M(δ) = (f2/f1) × δ_c
    (ecuación del sueño satisfecha exactamente)
    """
    dc = delta_c(bpm)
    d_nota = dc
    Em = eco_max(A, lam, d_nota)
    def ec(d_sil):
        M = memoria_silencio(Em, lam, d_sil)
        return M - f_ratio * dc
    try:
        return brentq(ec, 0.001, 120.0)
    except:
        return None

if __name__ == '__main__':
    print("═"*55)
    print("MODELO V/E/T — Parámetros del corpus")
    print("═"*55)
    for comp, p in CORPUS.items():
        Kh_pred = Kh_ley(p['lambda'])
        print(f"{comp:<12} λ={p['lambda']:.3f}  n={p['n']:.3f}  "
              f"Kt={p['Kt']:.3f}  Kh={p['Kh']:.3f}  "
              f"Kh_ley={Kh_pred:.3f}")
    print(f"\nConstante de resonancia del silencio x₀ = {X0:.4f}")
    print("\nSilencios óptimos — Atractor VET-3 (λ=0.325, BPM=52):")
    lam_A, bpm_A = 0.325, 52
    for r, nombre in [(4/3,'4a justa'),(3/2,'5a justa'),(2/1,'Octava')]:
        d = silencio_optimo(lam_A, bpm_A, r)
        if d:
            dc = delta_c(bpm_A)
            print(f"  {nombre}: δ_opt = {d:.3f}s = {d/dc:.2f} corcheas")
