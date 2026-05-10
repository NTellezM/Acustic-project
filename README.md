# Acústica Topológica V/E/T

**Sistema matemático para análisis, clasificación y diseño desde la física del sonido.**

> *"La matemática y la tradición de Cremona llegan al mismo instrumento.  
> Pitágoras tenía razón — le faltaba la matemática del siglo XX."*

---

## Qué es esto

El **Teorema Fundamental de la Acústica Topológica V/E/T** es un sistema dinámico no lineal que describe el comportamiento musical de instrumentos y compositores mediante tres parámetros físicos:

```
m·V″ + λ·V′ + k·|u|ⁿ·sgn(u) = F(t) + γcos(ωt)
```

| Parámetro | Nombre | Qué mide |
|---|---|---|
| **λ** | Vibración / Fricción | Mecanismo de excitación (arco=bajo, percusión=alto) |
| **n** | Eco / No linealidad | Tipo de serie armónica (impares=1.7, completa=1.8) |
| **Kt** | Tensión / Rigidez | Varianza de registro histórico |
| **Kh** | Acoplamiento Kuramoto | Densidad armónica simultánea |

---

## Resultados del corpus (144 obras MIDI)

| Compositor | N | λ | n | Kt | Kh |
|---|---|---|---|---|---|
| Bach | 57 | 0.675 | 1.747 | **2.030** | 2.704 |
| Mozart | 31 | 0.349 | 1.813 | 1.942 | 3.804 |
| Beethoven | 35 | 0.539 | 1.775 | 1.097 | 2.618 |
| Chopin | 21 | 0.672 | 1.762 | 0.912 | 2.163 |

**Clasificador LDA:** 70.9% (4 clases), 86.9% (Bach vs Beethoven)

**Ley secundaria verificada:** `Kh ≈ 3.93 − 1.75·λ` (r=−0.635 Bach, r=−0.708 Beethoven)

**Eje monotónico único:** `Kt: Bach > Mozart > Beethoven > Chopin`

---

## La ecuación del sueño

La variable K fue siempre la más difícil de estimar. La solución vino de un sueño:

```
∫ E(t) dt  =  (f₂/f₁) × δ_corchea
```

Esto produjo el estimador corregido:

```python
K_efectivo = M(δ_silencio) × (f₂/f₁) / δ_corchea
```

**Resultado:** corrigió la única inversión persistente del modelo (K_Fugas > K_Preludios, p=0.013, d=+0.692).

La constante de resonancia del silencio `x₀ ≈ 1.256` resuelve `(1−e⁻ˣ)/x = e⁻ˣ` y determina el λ óptimo para cualquier silencio dado.

---

## El instrumento: ATRACTOR VET-3

Primer instrumento diseñado desde parámetros termodinámicos del espacio V/E/T.

| Propiedad | Valor |
|---|---|
| Afinación | **C3 – G3 – D4 – A4** (A4=440Hz es el atractor) |
| Longitud cuerpo | 380 mm |
| Mensura | 355 mm |
| Lower bout | 210 mm Ø |
| Profundidad | **42 mm** (+40% vs violín) |
| Arching | treble 16mm / bass 12mm (asimétrico) |
| Orificios | Forma Z (curva narrativa V/E/T) |
| Escala armónica | Impares +2.5%, pares exactos |
| λ predicho | 0.325 |
| Kt predicho | 1.580 (zona vacía en la luthería histórica) |

El Atractor ocupa el punto `λ∈[0.31,0.34] × Kt∈[1.50,1.65]` — **zona no habitada en la historia de la luthería**.

---

## La bocina: VET-S1

Caja bass-reflex diseñada desde el mismo sistema.

```
f_H / f_s = 1.500  (5ª justa exacta — ecuación del sueño satisfecha)
λ_caja = 0.320  (como el Atractor)
Proporciones: φ² : φ : 1  (ratio áureo)
```

| Especificación | Valor |
|---|---|
| Woofer | 8" ferrita (Dayton DC200-8 / GRS 8FR) |
| Tweeter | 1" domo seda (Dayton ND25FA) |
| Potencia | 60W RMS |
| SPL máximo | 105.8 dB @ 1m |
| Respuesta -3dB | ~58 Hz – 20 kHz |
| Costo por caja | **~$68 USD** |

---

## Estructura del repositorio

```
vet-project/
│
├── teoria/
│   ├── modelo_vet.py              # Sistema V/E/T completo + K efectivo
│   ├── instrumento_atractor.py    # Diseño VET-3 por problema inverso
│   └── motor_teoria_general.py    # Motor de análisis del corpus
│
├── corpus/
│   ├── datos_estado_bach_v2.csv   # 57 obras WTC Bach
│   ├── datos_estado_comparativo.csv  # 92 Bach + Beethoven
│   ├── datos_estado_trio.csv      # 123 Bach + Mozart + Beethoven
│   ├── datos_estado_cuarteto.csv  # 144 obras completo
│   └── datos_teoria_general.csv   # 144 + H_struct + Flujo
│
├── instrumento/
│   ├── instrumento_topologico.json   # Especificaciones VET-3
│   ├── plano_atractor_vet3.html      # Plano técnico interactivo
│   └── verificacion_final.json      # Backtesting 3 instrumentos
│
├── bocina/
│   ├── bocina_vet_s1.py           # Cálculos de diseño
│   ├── bocina_vet_s1.pdf          # Plano técnico 3 hojas A3
│   └── verificacion_corpus.json   # Backtesting topográfico
│
├── midi/
│   ├── atractor_vet3.mid          # Demostración del instrumento (4min12s)
│   ├── sinfoniadiscordia_v38.abc  # Sinfonía de la Discordia (ABC)
│   └── sinfoniadiscordia_v38.xml  # Sinfonía de la Discordia (MusicXML)
│
└── resultados/
    ├── wtc_verificacion.html
    ├── cuarteto_historico.html
    ├── backtesting_topografico.html
    └── teoria_general_hamiltoniano.html
```

---

## Cómo usar

```bash
# Instalar dependencias
pip install numpy scipy pandas matplotlib midiutil

# Ejecutar el modelo
python teoria/modelo_vet.py

# Calcular bocina
python bocina/bocina_vet_s1.py

# Ver especificaciones del instrumento
python teoria/instrumento_atractor.py
```

---

## Backtesting (75% de verificación)

El modelo predice correctamente λ y n en 3/3 instrumentos físicos distintos:

| Instrumento | λ pred | λ lit | n pred | n lit |
|---|---|---|---|---|
| Clarinete (lengüeta) | 0.450 | 0.420 | 1.710 | 1.700 |
| Violín (arco) | 0.370 | 0.360 | 1.748 | 1.730 |
| Trompeta (labios) | 0.590 | 0.580 | 1.752 | 1.760 |

---

## Filosofía

Este proyecto comenzó con una pregunta sobre pentagramas y terminó con una ecuación que vino de un sueño.

La misma ODE que describe la Sinfonía de la Discordia describe la formación de galaxias (modelo de Kuramoto cosmológico, r=0.907 hoy). Bach tiene n=1.747 invariante en 57 obras. El universo tiene r=0.907 hoy. Son la misma ecuación a escalas incomparables.

Pitágoras decía que las esferas celestes producen música. Lo descartamos como misticismo. Resulta que tenía razón en lo esencial — solo le faltaba la matemática del siglo XX para formalizarlo.

---

## Licencia

MIT — libre uso, modificación y distribución con atribución.
