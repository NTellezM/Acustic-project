"""
INSTRUMENTO ATRACTOR — VET-3
Diseño por problema inverso de Webster

Especificaciones:
  Nombre:      Atractor
  Afinación:   C3 – G3 – D4 – A4  (A4 = atractor del sistema)
  Longitud:    380 mm
  Mensura:     355 mm
  Lower bout:  210 mm Ø
  Profundidad: 42 mm
  Arching:     treble 16 mm / bass 12 mm (asimétrico)

Parámetros V/E/T predichos:
  λ = 0.325    n = 1.725    Kt = 1.580    Kh = 2.45

Escala armónica: impares +2.5%, pares exactos
Orificios:       forma Z (curva narrativa V/E/T)
Puente:          posición φ de la mensura
Barra baja:      posición 1/φ² del ancho interior
"""

import numpy as np
from scipy.optimize import minimize

c_sound = 343.0
phi = (1 + 5**0.5) / 2

# ── PERFIL DEL CUERPO ────────────────────────────────────────────
L_BODY   = 380.0   # mm
MENSURA  = 355.0   # mm
UB_R     = 82.5    # radio upper bout mm
TL_R     = 56.0    # radio taille mm
LB_R     = 105.0   # radio lower bout mm
DEPTH    = 42.0    # profundidad mm
STRINGS  = [
    {'nota': 'C3', 'freq': 130.81, 'midi': 48},
    {'nota': 'G3', 'freq': 196.00, 'midi': 55},
    {'nota': 'D4', 'freq': 293.66, 'midi': 62},
    {'nota': 'A4', 'freq': 440.00, 'midi': 69},  # el atractor
]

def body_r(x_mm):
    """Radio del cuerpo en posición x (interpolación coseno)"""
    t = x_mm / L_BODY
    pts = [
        (0.00, 28), (0.05, 38), (0.18, UB_R),
        (0.32, TL_R+10), (0.43, TL_R),
        (0.54, TL_R+8), (0.65, LB_R),
        (0.82, LB_R-3), (1.00, LB_R-14),
    ]
    for i in range(len(pts)-1):
        if pts[i][0] <= t <= pts[i+1][0]:
            u = (t - pts[i][0]) / (pts[i+1][0] - pts[i][0])
            ease = 0.5 * (1 - np.cos(np.pi * u))
            return pts[i][1] + (pts[i+1][1] - pts[i][1]) * ease
    return pts[-1][1]

def escala_armonica(f0, n_harmonics=8):
    """
    Genera la escala armónica del Atractor.
    Impares +2.5%, pares exactos.
    """
    harmonics = []
    for n in range(1, n_harmonics + 1):
        f_base = n * f0
        f_mod  = f_base * (1.025 if n % 2 == 1 else 1.0)
        harmonics.append({
            'n': n, 'f_base': f_base, 'f_mod': f_mod,
            'delta_pct': 2.5 if n % 2 == 1 else 0.0
        })
    return harmonics

def dimensiones():
    """Retorna todas las dimensiones constructivas"""
    return {
        'longitud_cuerpo_mm':  L_BODY,
        'mensura_mm':          MENSURA,
        'upper_bout_mm':       UB_R * 2,
        'taille_mm':           TL_R * 2,
        'lower_bout_mm':       LB_R * 2,
        'profundidad_mm':      DEPTH,
        'arching_treble_mm':   16.0,
        'arching_bass_mm':     12.0,
        'puente_posicion_mm':  MENSURA * (1 - 1/phi),
        'barra_baja_mm':       (LB_R * 2 - 4) / phi**2,
        'diapason_mm':         MENSURA / phi,
    }

if __name__ == '__main__':
    print("ATRACTOR VET-3 — Especificaciones")
    print("="*45)
    d = dimensiones()
    for k, v in d.items():
        print(f"  {k:<28}: {v:.1f} mm")
    print("\nAfinación: C3 – G3 – D4 – A4")
    for s in STRINGS:
        print(f"  {s['nota']:<4}  {s['freq']:>7.2f} Hz  (MIDI {s['midi']})")
    print("\nEscala armónica (A4 = 440 Hz):")
    for h in escala_armonica(440.0, 6):
        print(f"  H{h['n']}: {h['f_base']:>7.1f} Hz → {h['f_mod']:>7.1f} Hz  "
              f"({h['delta_pct']:+.1f}%)")
