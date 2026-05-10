import os
import warnings

import numpy as np
import pandas as pd
import pretty_midi
import pymc as pm

warnings.filterwarnings("ignore")


class MotorTeoriaGeneral:
    def __init__(self, midi_path):
        self.midi_path = midi_path
        self.nombre_archivo = os.path.basename(midi_path)
        self.midi = pretty_midi.PrettyMIDI(midi_path)
        self.notas = self._extraer_matriz_notas()
        self.bpm = self.midi.estimate_tempo()
        self.dt = 60.0 / self.bpm / 4.0 if self.bpm > 0 else 0.05
        self.fs = 50  # Frecuencia de muestreo estricta para la ODE (50 Hz)
        self.dt_ode = 1.0 / self.fs

    def _extraer_matriz_notas(self):
        notas = []
        for instrument in self.midi.instruments:
            if not instrument.is_drum:
                for note in instrument.notes:
                    notas.append(
                        {
                            "pitch": note.pitch,
                            "start": note.start,
                            "end": note.end,
                            "velocity": note.velocity,
                        }
                    )
        return sorted(notas, key=lambda x: x["start"])

    def calcular_friccion_lambda(self):
        duracion = self.midi.get_end_time()
        if duracion <= 0 or not self.notas:
            return 0.0
        tiempos_activos = np.zeros(int(duracion / self.dt) + 2)
        for nota in self.notas:
            idx_start = int(nota["start"] / self.dt)
            idx_end = int(nota["end"] / self.dt)
            tiempos_activos[idx_start:idx_end] += 1
        densidad_media = (
            np.mean(tiempos_activos[tiempos_activos > 0])
            if np.any(tiempos_activos > 0)
            else 0
        )
        return (1.0 / (densidad_media + 1e-5)) * (self.bpm / 120.0)

    def calcular_vector_acoplamiento(self):
        if len(self.notas) < 2:
            return 0.0, 0.0
        simultaneidad = 0
        separacion_vertical = []
        duracion = self.midi.get_end_time()
        time_steps = np.arange(0, duracion, self.dt * 4)
        for t in time_steps:
            activas = [n["pitch"] for n in self.notas if n["start"] <= t <= n["end"]]
            if len(activas) > 1:
                simultaneidad += len(activas)
                separacion_vertical.append(max(activas) - min(activas))
        Kh = (simultaneidad / len(time_steps)) if len(time_steps) > 0 else 0
        var_topologica = np.var(separacion_vertical) if separacion_vertical else 0.0
        Kt = 100.0 / (var_topologica + 1.0) if var_topologica > 0 else 0.0
        return Kh, Kt

    def extraer_curva_tension_Z(self):
        duracion = self.midi.get_end_time()
        if duracion <= 0:
            return np.array([0.0])
        time_steps = np.arange(0, duracion, self.dt)
        Z_t = np.zeros_like(time_steps)
        for i, t in enumerate(time_steps):
            notas_activas = [
                n["pitch"] for n in self.notas if n["start"] <= t <= n["end"]
            ]
            if len(notas_activas) > 1:
                Z_t[i] = np.std(notas_activas)
            elif len(notas_activas) == 1:
                Z_t[i] = 1.0
        return np.convolve(Z_t, np.ones(10) / 10, mode="same")

    def inferencia_bayesiana(self, Z_t, lambda_base):
        if len(Z_t) == 0 or np.max(Z_t) == np.min(Z_t):
            return 2.0, lambda_base
        Z_norm = (Z_t - np.min(Z_t)) / (np.max(Z_t) - np.min(Z_t) + 1e-5)
        with pm.Model() as modelo_vet:
            n = pm.Normal("n", mu=2.0, sigma=0.5)
            lambd = pm.Normal("lambda", mu=lambda_base, sigma=0.05)
            sigma = pm.Exponential("sigma", 1.0)
            mu_estimado = pm.math.abs(lambd) * pm.math.exp(n * 0.5)
            pm.Normal("Z_obs", mu=mu_estimado, sigma=sigma, observed=np.mean(Z_norm))
            trace = pm.sample(
                500, tune=500, progressbar=False, compute_convergence_checks=False
            )
        n_inf = float(trace.posterior["n"].mean().item())
        lambda_inf = float(trace.posterior["lambda"].mean().item())
        return n_inf, lambda_inf

    def integrar_ecuacion_onda(self, n_empirico):
        """Resuelve la ODE usando el n_empirico de la época y extrae el Clímax Energético."""
        duracion = self.midi.get_end_time()
        if duracion <= 0:
            return 0.0, 0.0

        time_steps = np.arange(0, duracion, self.dt_ode)
        num_steps = len(time_steps)
        V_t = np.zeros(num_steps)

        for instrument in self.midi.instruments:
            if instrument.is_drum:
                continue
            for note in instrument.notes:
                start_idx = int(note.start / self.dt_ode)
                end_idx = int(note.end / self.dt_ode)
                if start_idx < num_steps and end_idx <= num_steps:
                    V_t[start_idx:end_idx] += note.pitch

        densidad = np.zeros(num_steps)
        for instrument in self.midi.instruments:
            if instrument.is_drum:
                continue
            for note in instrument.notes:
                start_idx = int(note.start / self.dt_ode)
                end_idx = int(note.end / self.dt_ode)
                if start_idx < num_steps and end_idx <= num_steps:
                    densidad[start_idx:end_idx] += 1

        densidad[densidad == 0] = 1
        V_absoluto = V_t / densidad

        window_size = int(5.0 / self.dt_ode)
        V_centro = (
            pd.Series(V_absoluto)
            .rolling(window=window_size, min_periods=1, center=True)
            .mean()
            .to_numpy()
        )
        V_relativo = V_absoluto - V_centro

        dV_dt = np.gradient(V_relativo, self.dt_ode)
        Energia_Cinetica = 0.5 * (dV_dt**2)
        Energia_Potencial = (1.0 / (n_empirico + 1.0)) * (
            np.abs(V_relativo) ** (n_empirico + 1.0)
        )
        E_total = Energia_Cinetica + Energia_Potencial
        dE_dt = np.gradient(E_total, self.dt_ode)

        # Extraer el pico de la singularidad
        E_max = np.max(E_total) if len(E_total) > 0 else 0
        dE_max = np.max(dE_dt) if len(dE_dt) > 0 else 0
        return E_max, dE_max


# --- Ejecución Automática Corpus Completo ---

if __name__ == "__main__":
    base_path = os.path.join(os.path.expanduser("~"), "Proyectos", "music3D", "MIDI")
    resultados = []

    print("--- INICIANDO PROCESAMIENTO GENERAL: TEORÍA V/E/T UNIFICADA ---")

    for root, dirs, files in os.walk(base_path):
        for file in files:
            if file.lower().endswith((".mid", ".midi")):
                midi_path = os.path.join(root, file)
                lower_root = root.lower()
                lower_file = file.lower()

                # Clasificador de Metadata
                if "beethoven" in lower_root:
                    compositor = "Beethoven"
                    seccion = "Romántico Temprano"
                elif "mozart" in lower_root:
                    compositor = "Mozart"
                    seccion = "Clásico"
                elif "chopin" in lower_root:
                    compositor = "Chopin"
                    seccion = "Romántico Pleno"
                else:
                    compositor = "Bach"
                    seccion = "Barroco"

                print(f"[{compositor}] Extrayendo Topología y Ecuación de Onda: {file}")

                try:
                    motor = MotorTeoriaGeneral(midi_path)

                    # 1. Tensores Estadísticos
                    lb = motor.calcular_friccion_lambda()
                    Kh, Kt = motor.calcular_vector_acoplamiento()
                    Z_t = motor.extraer_curva_tension_Z()
                    n_inf, lambda_inf = motor.inferencia_bayesiana(Z_t, lb)

                    # 2. Integración Dinámica de Onda usando el tensor n
                    E_max, dE_max = motor.integrar_ecuacion_onda(n_empirico=n_inf)

                    resultados.append(
                        {
                            "Compositor": compositor,
                            "Seccion": seccion,
                            "Archivo": file,
                            "Lambda": round(lambda_inf, 4),
                            "n": round(n_inf, 4),
                            "Kh": round(Kh, 4),
                            "Kt": round(Kt, 4),
                            "E_Max_Julios": round(E_max, 2),
                            "Flujo_Tension_Max": round(dE_max, 2),
                        }
                    )
                except Exception as e:
                    print(f"Error topológico en {file}: {e}")

    if resultados:
        df = pd.DataFrame(resultados)
        output_csv = os.path.join(
            os.path.expanduser("~"), "Proyectos", "music3D", "datos_teoria_general.csv"
        )
        df.to_csv(output_csv, index=False)
        print(f"\nMatriz de Estado Universal generada con éxito: '{output_csv}'.")
