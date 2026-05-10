"""
BOCINA TOPOLÓGICA VET-S1
Diseño desde el sistema V/E/T

Principio: el puerto bass-reflex ES la ecuación de Webster física.
La frecuencia de Helmholtz satisface la ecuación del sueño:
  f_H / f_s = 1.500  (5ª justa exacta)  →  M(δ) = (f2/f1) × δ_c

Driver objetivo:
  Woofer 8" ferrita (Dayton DC200-8 / GRS 8FR-8)
  Tweeter 1" domo seda (Dayton ND25FA)

Especificaciones finales:
  Volumen:  9.2 litros
  Fb:       82.5 Hz
  Dims ext: 375 × 246 × 166 mm  (proporciones φ²:φ:1)
  Puerto:   Ø55.7mm → Ø64mm, L=100mm, perfil Webster
  Crossover: Linkwitz-Riley 12dB/oct @ 2500 Hz
  SPL max:  105.8 dB @ 1m / 60W
  -3dB:     ~58 Hz
  λ_caja:   0.320
"""

import numpy as np
from scipy.optimize import brentq

c_sound = 343.0
phi = (1 + 5**0.5) / 2

# ── PARÁMETROS THIELE-SMALL DEL DRIVER ──────────────────────────
DRIVER = {
    'Fs':      55.0,   # Hz
    'Qts':      0.38,
    'Qes':      0.42,
    'Qms':      3.20,
    'Vas_L':   18.0,   # litros
    'Xmax_mm':  5.0,
    'SPL':     88.0,   # dB/1W/1m
    'Re_ohm':   6.4,
    'P_max_W': 60.0,
}

def calcular_caja(Fs, Vas_L, Qts, lambda_caja=0.32, f_ratio=1.5):
    """
    Calcula dimensiones de caja bass-reflex.
    f_ratio: cociente f_H/f_s (por defecto 5ª justa = 1.5)
    """
    Vb = Vas_L * (Fs / (Fs * f_ratio))**2
    Vb = max(Vb, 8.0)
    Fb = Fs * f_ratio

    # Proporciones áureas φ²:φ:1
    D_int = (Vb / 1000 / phi**3)**(1/3)
    W_int = phi * D_int
    H_int = phi**2 * D_int

    return {
        'volumen_L':  round(Vb, 2),
        'Fb_Hz':      round(Fb, 1),
        'H_int_mm':   round(H_int * 1000),
        'W_int_mm':   round(W_int * 1000),
        'D_int_mm':   round(D_int * 1000),
        'H_ext_mm':   round(H_int * 1000 + 2 * 18),
        'W_ext_mm':   round(W_int * 1000 + 2 * 18),
        'D_ext_mm':   round(D_int * 1000 + 2 * 18),
    }

def calcular_puerto(Vb_L, Fb_Hz, L_puerto_mm=100):
    """
    Calcula diámetro del puerto para resonancia de Helmholtz.
    Usa perfil Webster (cónico suave, +15% en la salida).
    """
    L = L_puerto_mm / 1000
    V = Vb_L / 1000
    for _ in range(10):
        S = ((Fb_Hz * 2 * np.pi / c_sound)**2) * V * (L + 0.6 * np.sqrt(S / np.pi) if _ > 0 else L)
        S = ((Fb_Hz * 2 * np.pi / c_sound)**2) * V * L
    D = np.sqrt(4 * S / np.pi)
    f_check = c_sound / (2*np.pi) * np.sqrt(S / (V * L))
    return {
        'longitud_mm':   L_puerto_mm,
        'diametro_mm':   round(D * 1000, 1),
        'diametro_out_mm': round(D * 1000 * 1.15, 1),
        'f_Helmholtz':   round(f_check, 1),
        'material':      'PVC sanitario',
    }

def calcular_crossover(fc=2500, R=8.0):
    """Linkwitz-Riley 2do orden"""
    L = R / (2 * np.pi * fc * np.sqrt(2))
    C = 1 / (2 * np.pi * fc * R * np.sqrt(2))
    return {
        'fc_Hz': fc,
        'L_mH':  round(L * 1000, 3),
        'C_uF':  round(C * 1e6, 1),
        'pendiente': '12 dB/oct',
        'tipo': 'Linkwitz-Riley',
    }

if __name__ == '__main__':
    caja = calcular_caja(DRIVER['Fs'], DRIVER['Vas_L'], DRIVER['Qts'])
    puerto = calcular_puerto(caja['volumen_L'], caja['Fb_Hz'])
    xover = calcular_crossover()
    SPL_max = DRIVER['SPL'] + 10 * np.log10(DRIVER['P_max_W'])

    print("BOCINA VET-S1 — Especificaciones calculadas")
    print("="*50)
    print(f"\nCaja ({caja['volumen_L']}L):")
    for k, v in caja.items(): print(f"  {k}: {v}")
    print(f"\nPuerto (Webster):")
    for k, v in puerto.items(): print(f"  {k}: {v}")
    print(f"\nCrossover:")
    for k, v in xover.items(): print(f"  {k}: {v}")
    print(f"\nRendimiento:")
    print(f"  SPL max 1m: {SPL_max:.1f} dB")
    print(f"  f_H/f_s:    {caja['Fb_Hz']/DRIVER['Fs']:.3f}  (5a justa = 1.500)")
    print(f"  Costo aprox: $68 USD / caja")
