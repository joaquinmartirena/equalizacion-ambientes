# 🎵 Sistema de Ecualización Automática en Salón Real

**Proyecto de Procesamiento de Señales - Universidad de Montevideo**

Sistema completo de medición y ecualización de salas usando banco de filtros (filterbank) en **tercios de octava** según norma IEC 61260-1:2014.

---

## 📋 Descripción

Este sistema implementa un método profesional de medición acústica y ecualización automática:

1. **Genera ruido rosa** de prueba (energía constante por octava)
2. **Reproduce y graba simultáneamente** en el salón real (audio I/O)
3. **Filtra** la señal en 25 bandas de tercios de octava (63 Hz - 16 kHz)
4. **Calcula potencia** en cada banda: $P_i = \frac{1}{N} \sum_{n=1}^{N} x_i[n]^2$
5. **Calcula ganancias** de compensación: $G_i = \sqrt{\frac{P_k}{P_i}}$ (referencia: 1 kHz)
6. **Aplica ecualización** filtrando y sumando bandas con sus ganancias
7. **Valida** reproduciendo la señal ecualizada y midiendo mejora

### ⚡ Características Principales

- ✅ **Audio I/O en tiempo real** con `sounddevice` (reproducción y grabación simultánea)
- ✅ **25 bandas de tercios de octava** según IEC 61260-1:2014
- ✅ **Filtros Butterworth SOS** para estabilidad numérica en graves
- ✅ **Verificación automática de Nyquist** con auto-switch a 48 kHz si es necesario
- ✅ **Exportación automática a WAV** de todas las señales intermedias
- ✅ **Visualizaciones espectrales** en cada etapa del proceso
- ✅ **Arquitectura modular** con 6 módulos independientes

---

## 🏗️ Estructura del Proyecto

```
equalizacion-ambientes/
├── funciones/              # 📦 Módulos de Python
│   ├── __init__.py
│   ├── generar_ruido.py    # Generación de ruido rosa (IIR)
│   ├── filtros.py          # Banco de filtros Butterworth (SOS) + Tercios de octava
│   ├── analisis_potencia.py # Cálculo de potencia por banda
│   ├── ganancias.py        # Cálculo de ganancias G = √(Pk/Pi)
│   ├── ecualizacion.py     # Aplicación de ecualización
│   └── audio_io.py         # I/O de audio en tiempo real (sounddevice)
│
├── data/                   # 💾 Archivos de audio exportados
│   ├── ruido_rosa.wav      # Señal de prueba original
│   ├── señal_salon.wav     # Grabación del salón sin ecualización
│   ├── señal_ecualizada.wav # Señal pre-compensada
│   ├── señal_final.wav     # Validación con ecualización
│   └── README.md           # Documentación de archivos
│
├── main.ipynb              # 📓 Notebook principal (medición real en salón)
├── requirements.txt        # Dependencias Python
└── README.md               # Este archivo
```

---

## 🚀 Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/joaquinmartirena/equalizacion-ambientes.git
cd equalizacion-ambientes

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Iniciar Jupyter Notebook
jupyter notebook main.ipynb
```

### Dependencias

| Paquete | Versión | Uso |
|---------|---------|-----|
| `numpy` | 1.26.4 | Operaciones numéricas, arrays |
| `scipy` | 1.13.1 | Filtros digitales (SOS), señales |
| `matplotlib` | 3.10.0 | Visualización de espectros |
| `sounddevice` | 0.5.3 | Audio I/O en tiempo real |
| `jupyter` | latest | Notebook interactivo |

---

## 📖 Uso

### Notebook Interactivo (Recomendado)

```bash
jupyter notebook main.ipynb
```

El notebook `main.ipynb` incluye el flujo completo de medición real:
- ✅ **Paso 0:** Importación de módulos y configuración de dispositivos de audio
- ✅ **Paso 1:** Configuración del sistema (25 bandas tercios de octava)
- ✅ **Paso 2:** Generación de ruido rosa + exportación a WAV
- ✅ **Paso 2bis:** Reproducción y grabación simultánea en el salón
- ✅ **Paso 3:** Diseño del banco de filtros (25 bandas SOS)
- ✅ **Paso 4:** Análisis de potencia de la respuesta del salón
- ✅ **Paso 5:** Cálculo de ganancias de ecualización
- ✅ **Paso 6:** Aplicación de ecualización (pre-compensación)
- ✅ **Paso 7:** Validación (reproducir señal ecualizada y medir mejora)
- ✅ **Visualizaciones:** Comparación espectral completa antes/después

### Uso desde Python

```python
from funciones.generar_ruido import generar_ruido_rosa
from funciones.filtros import diseñar_banco_filtros, generar_bandas_tercios_octava
from funciones.analisis_potencia import analizar_potencia_por_banda
from funciones.ganancias import calcular_ganancias_ecualizacion
from funciones.ecualizacion import aplicar_ecualizacion
from funciones.audio_io import reproducir_y_grabar_simultaneo
from scipy.io import wavfile

# 1. Generar ruido rosa
ruido, fs = generar_ruido_rosa(duracion=5.0, fs=44100)

# 2. Reproducir y grabar en el salón real
señal_salon = reproducir_y_grabar_simultaneo(ruido, fs, volumen=0.6)

# 3. Diseñar banco de filtros (25 tercios de octava según IEC 61260)
bandas = generar_bandas_tercios_octava(f_min=63, f_max=16000)
filtros, fc = diseñar_banco_filtros(bandas, fs=fs, orden=4, usar_sos=True)

# 4. Analizar potencia de la respuesta REAL del salón
potencias, potencias_db = analizar_potencia_por_banda(señal_salon, filtros, fc)

# 5. Calcular ganancias (referencia: 1 kHz)
ganancias, ganancias_db = calcular_ganancias_ecualizacion(potencias, fc)

# 6. Aplicar ecualización
señal_ecualizada = aplicar_ecualizacion(ruido, filtros, ganancias)

# 7. Validar: reproducir señal ecualizada y medir mejora
señal_final = reproducir_y_grabar_simultaneo(señal_ecualizada, fs, volumen=0.6)

# 8. Exportar a WAV
wavfile.write('data/señal_ecualizada.wav', fs, (señal_ecualizada * 32767).astype('int16'))

print(f"✓ Ecualización completada y exportada")
```

---

## 🎓 Fundamento Teórico

### Método de Banco de Filtros (Filterbank)

A diferencia del método clásico de FFT + Welch, este sistema usa un **banco de filtros digitales**:

#### 1. División Espectral
Cada banda de frecuencia se aísla con un filtro pasa-banda Butterworth:

$$f_{low} = \frac{f_c}{2^{1/6}}, \quad f_{high} = f_c \cdot 2^{1/6}$$

Donde $f_c$ es la frecuencia central de la banda (ancho de banda = 1/3 de octava según norma IEC 61260-1:2014).

#### 2. Cálculo de Potencia
Para cada banda filtrada $x_i[n]$:

$$P_i = \frac{1}{N} \sum_{n=1}^{N} x_i[n]^2$$

#### 3. Cálculo de Ganancias
Usando 1 kHz como referencia ($P_k$):

$$G_i = \sqrt{\frac{P_k}{P_i}}$$

Esta ganancia compensa las diferencias espectrales para lograr respuesta plana.

#### 4. Aplicación de Ecualización
La señal ecualizada es la suma ponderada de todas las bandas:

$$y[n] = \sum_{i=1}^{M} G_i \cdot x_i[n]$$

Con normalización para evitar clipping: $\max(|y[n]|) \leq 0.95$

### ¿Por qué Ruido Rosa?

El **ruido rosa** tiene densidad espectral $S(f) \propto 1/f$:
- ✅ **Energía constante por octava** (ideal para análisis logarítmico)
- ✅ Cubre todo el espectro audible uniformemente
- ✅ Similar a la percepción del oído humano
- ✅ Estándar en mediciones acústicas profesionales

### Second-Order Sections (SOS)

Para frecuencias graves (<125 Hz), los filtros IIR tradicionales (forma $b, a$) sufren **inestabilidad numérica**.

**Solución:** Usar **Second-Order Sections (SOS)**:
- Descompone filtros de orden alto en cascada de secciones de orden 2
- Evita overflow numérico en 63 Hz y 125 Hz
- Compatible con `scipy.signal.sosfiltfilt()`

```python
# ✅ Recomendado (SOS)
sos = signal.butter(orden, wn, btype='band', output='sos')
señal_filtrada = signal.sosfiltfilt(sos, señal)

# ❌ Menos estable en graves
b, a = signal.butter(orden, wn, btype='band')
señal_filtrada = signal.filtfilt(b, a, señal)
```

---

## ⚙️ Configuración del Sistema

### Bandas de Frecuencia (IEC 61260-1:2014)

#### Tercios de Octava (Implementado)
```python
BANDAS = generar_bandas_tercios_octava(f_min=63, f_max=16000)
# Resultado: [63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800,
#             1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000,
#             10000, 12500, 16000]
```
- **Rango:** 63 Hz - 16 kHz
- **Resolución:** 25 bandas de 1/3 de octava
- **Norma:** IEC 61260-1:2014
- **fs:** Auto-switch a 48000 Hz si incluye 16 kHz
- **Uso:** Medición acústica profesional

#### Fórmula de Tercios de Octava
Las frecuencias centrales se calculan según:

$$f_c = 1000 \times 10^{x/10}$$

Donde $x$ son índices estándar de la norma IEC 61260. El ancho de banda es:

$$f_{low} = \frac{f_c}{2^{1/6}}, \quad f_{high} = f_c \times 2^{1/6}$$

### Verificación Automática de Nyquist

El sistema **verifica automáticamente** si las bandas exceden el límite de Nyquist:

```python
# Si usás 16 kHz con fs=44100, automáticamente cambia a fs=48000
filtros, fc = diseñar_banco_filtros(
    [63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000], 
    fs=44100, 
    usar_sos=True
)

# Output:
# ⚠️  AVISO: Frecuencia máxima requerida (22627 Hz) supera Nyquist (fs/2 = 22050 Hz)
#     Cambiando automáticamente de fs=44100 Hz a fs=48000 Hz
#     Nuevo límite de Nyquist: 24000 Hz
```

**Teorema de Nyquist:** $f_{max} < \frac{f_s}{2}$

| fs (Hz) | Nyquist | Banda máxima segura |
|---------|---------|---------------------|
| 44100 | 22050 Hz | 8 kHz (11.3 kHz límite superior) |
| 48000 | 24000 Hz | 16 kHz (22.6 kHz límite superior) |

### Métodos de Filtrado

#### MÉTODO 1: Butterworth SOS (✅ Recomendado)

```python
filtros, fc = diseñar_banco_filtros(
    bandas, 
    fs=44100, 
    orden=4,
    usar_sos=True,    # ← Second-Order Sections
    fir_graves=False
)
```

**Ventajas:**
- ✅ Funciona perfecto hasta 63 Hz
- ✅ Estable numéricamente (sin overflow)
- ✅ Rápido (menos operaciones que FIR)
- ✅ Simple de implementar

#### MÉTODO 2: Mixto (FIR + SOS)

```python
filtros, fc = diseñar_banco_filtros(
    bandas, 
    fs=44100, 
    orden=4,
    usar_sos=True,
    fir_graves=True    # ← FIR para <100 Hz
)
```

**Uso:** Solo si SOS falla en 63/125 Hz en tu sistema específico

---

## 📊 Resultados Esperados

### Ejemplo de Análisis (Ruido Rosa Ideal)

#### Antes de la ecualización
```
Potencias relativas a 1 kHz:
     63 Hz: P=0.001012,  +0.56 dB
    125 Hz: P=0.000901,  +0.05 dB
    250 Hz: P=0.000926,  +0.17 dB
    500 Hz: P=0.000978,  +0.41 dB
   1000 Hz: P=0.000890,  +0.00 dB  (Referencia)
   2000 Hz: P=0.000869,  -0.10 dB
   4000 Hz: P=0.000969,  +0.37 dB
   8000 Hz: P=0.000894,  +0.02 dB
```

**Rango espectral:** ±0.56 dB (excelente para ruido rosa)

#### Ganancias Calculadas
```
Fórmula: G_i = √(P_k / P_i)

     63 Hz: G=0.9377,  -0.56 dB
    125 Hz: G=0.9938,  -0.05 dB
    250 Hz: G=0.9806,  -0.17 dB
    500 Hz: G=0.9539,  -0.41 dB
   1000 Hz: G=1.0000,  -0.00 dB
   2000 Hz: G=1.0117,  +0.10 dB
   4000 Hz: G=0.9585,  -0.37 dB
   8000 Hz: G=0.9975,  -0.02 dB
```

#### Después de la ecualización
```
Potencias compensadas:
     63 Hz:  +0.56 dB →  -0.26 dB  (Δ=-0.82 dB)
    125 Hz:  +0.05 dB →  +0.03 dB  (Δ=-0.03 dB)
    250 Hz:  +0.17 dB →  -0.00 dB  (Δ=-0.17 dB)
    500 Hz:  +0.41 dB →  +0.04 dB  (Δ=-0.37 dB)
   1000 Hz:  +0.00 dB →  +0.00 dB  (Referencia)
   2000 Hz:  -0.10 dB →  -0.00 dB  (Δ=+0.10 dB)
   4000 Hz:  +0.37 dB →  +0.08 dB  (Δ=-0.29 dB)
   8000 Hz:  +0.02 dB →  +0.25 dB  (Δ=+0.23 dB)
```

**Rango espectral final:** ±0.26 dB (mejora significativa)

### Validación del Sistema

✅ **Filtros SOS funcionando:** 8/8 bandas diseñadas  
✅ **Graves estables:** 63 Hz y 125 Hz sin overflow  
✅ **Potencias balanceadas:** Rango <2 dB ideal para ruido rosa  
✅ **Ecualización efectiva:** Reducción de desviación espectral  
✅ **Sin clipping:** Normalización automática a 0.95 máximo

---

## 📚 Módulos del Sistema

### `funciones/generar_ruido.py`
Generación de ruido rosa con dos métodos:

- **`generar_ruido_rosa(duracion, fs, metodo='iir')`**  
  Método rápido usando coeficientes IIR de Paul Kellett
  
- **`generar_ruido_rosa_fft(duracion, fs)`**  
  Método preciso usando transformada de Fourier
  
- **`verificar_espectro_rosa(señal, fs)`**  
  Valida que el espectro tenga pendiente -3 dB/octava

### `funciones/filtros.py`
Diseño del banco de filtros Butterworth:

- **`diseñar_banco_filtros(bandas, fs, orden, usar_sos, fir_graves)`**  
  Crea banco de filtros pasa-banda con verificación automática de Nyquist
  - Soporta SOS (Second-Order Sections) para estabilidad en graves
  - Opción de FIR para bandas <100 Hz
  - Auto-switch a fs=48000 si es necesario
  
- **`aplicar_filtro(señal, filtro_dict)`**  
  Aplica filtro (SOS/b,a/FIR) con fase cero (`filtfilt`)

### `funciones/analisis_potencia.py`
Cálculo de potencia espectral por banda:

- **`calcular_potencia(señal)`**  
  Calcula $P = \frac{1}{N} \sum x[n]^2$ con `float64` para evitar overflow
  
- **`analizar_potencia_por_banda(señal, filtros, fc_bandas)`**  
  Filtra señal en cada banda y calcula potencia relativa a 1 kHz

### `funciones/ganancias.py`
Cálculo de ganancias de ecualización:

- **`calcular_ganancias_ecualizacion(potencias, fc_bandas)`**  
  Calcula $G_i = \sqrt{\frac{P_k}{P_i}}$ donde $P_k$ es la potencia en 1 kHz

### `funciones/ecualizacion.py`
Aplicación de ecualización:

- **`aplicar_ecualizacion(señal, filtros, ganancias)`**  
  Filtra cada banda, aplica ganancia, suma y normaliza
  - Normalización a 0.95 para evitar clipping
  - Suma coherente de todas las bandas filtradas

### `funciones/audio_io.py`
Reproducción y grabación de audio en tiempo real:

- **`listar_dispositivos()`**  
  Lista todos los dispositivos de audio disponibles (entrada/salida)
  
- **`reproducir_y_grabar_simultaneo(señal, fs, volumen)`**  
  Reproduce por parlantes y graba con micrófono simultáneamente
  - Usa `sounddevice.playrec()` para capturar respuesta del salón
  - Esencial para medición acústica real
  
- **`ajustar_volumen_automatico(señal, nivel_objetivo)`**  
  Normaliza señal a nivel RMS objetivo para evitar clipping

---

## 🛠️ Troubleshooting

### Error: "No module named 'sounddevice'"
```bash
pip install sounddevice scipy numpy matplotlib
```

### Error: No se escucha audio durante medición
**Verificar:**
1. Dispositivos de audio configurados correctamente
2. Volumen del sistema no en mute
3. Parlantes conectados y encendidos
4. Permisos de micrófono habilitados (macOS/Windows)

```python
# Listar dispositivos disponibles
from funciones.audio_io import listar_dispositivos
listar_dispositivos()

# Cambiar dispositivo manualmente
import sounddevice as sd
sd.default.device = [input_id, output_id]
```

### Error: "ValueError: The truth value of an array..."
✅ **Solución:** Ya está corregido en el notebook. Asegurate de usar:

```python
ganancias, ganancias_db = calcular_ganancias_ecualizacion(potencias, fc)
```

### Warning: "Banda 16000 Hz demasiado alta para fs=44100"
✅ **Solución:** El sistema cambia automáticamente a fs=48000

```python
bandas = generar_bandas_tercios_octava(f_min=63, f_max=16000)
filtros, fc = diseñar_banco_filtros(bandas, fs=44100, usar_sos=True)
# → Output: ⚠️  AVISO: Cambiando automáticamente de fs=44100 Hz a fs=48000 Hz
```

### Feedback (acople) durante medición
**Solución:**
1. Reducir volumen: `volumen=0.4` en vez de `0.6`
2. Separar parlantes y micrófono físicamente
3. Usar audífonos para monitoreo en vez de parlantes

---

## � Próximos Pasos

### Integración con Audio Real

El siguiente paso es integrar grabación/reproducción para medir salas reales:

```python
# TODO: Agregar funciones/audio_io.py
from funciones.audio_io import reproducir_y_grabar, guardar_wav

# 1. Generar ruido rosa
ruido, fs = generar_ruido_rosa(duracion=5.0, fs=44100)

# 2. Reproducir y grabar en sala real
grabacion, fs = reproducir_y_grabar(ruido, fs, duracion=5.0)

# 3. Analizar respuesta de sala
filtros, fc = diseñar_banco_filtros(bandas, fs=fs, usar_sos=True)
potencias_sala, _ = analizar_potencia_por_banda(grabacion, filtros, fc)

# 4. Calcular ganancias basadas en sala
ganancias = calcular_ganancias_ecualizacion(potencias_sala, fc)

# 5. Aplicar a tu música
audio_ecualizado = aplicar_ecualizacion(tu_audio, filtros, ganancias)
guardar_wav('output/musica_ecualizada.wav', audio_ecualizado, fs)
```

### Mejoras Futuras

- [ ] **Audio I/O:** Reproducción/grabación simultánea con `sounddevice`
- [ ] **Visualización:** Gráficos de espectro y respuesta del ecualizador
- [ ] **Tercios de octava:** Mayor resolución espectral
- [ ] **Corrección de fase:** All-pass filters para phase matching
- [ ] **RT60:** Medición de tiempo de reverberación
- [ ] **Exportar EQ:** Guardar configuración para otros sistemas

---

## 📖 Referencias Técnicas

### Documentación
- [scipy.signal.butter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.butter.html) - Diseño de filtros Butterworth
- [scipy.signal.sosfiltfilt](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.sosfiltfilt.html) - Filtrado con SOS
- [Second-Order Sections](https://www.dsprelated.com/freebooks/filters/Second_Order_Sections.html) - Explicación técnica

### Papers y Libros
- **"Digital Signal Processing" - Steven W. Smith**  
  Capítulo 33: The Laplace Transform (filtros IIR)
  
- **"Introduction to Digital Filters" - Julius O. Smith III**  
  [Online Book](https://ccrma.stanford.edu/~jos/filters/) - Filtros digitales y SOS

### Recursos Adicionales
- **Pink Noise Generation:** [Paul Kellett IIR Method](http://www.firstpr.com.au/dsp/pink-noise/)
- **Octave Band Analysis:** ISO 266:1997 (Acoustics - Preferred frequencies)

---

## 📝 Autor

**Joaquín Martirena**  
Materia: Procesamiento de Señales  
Universidad de Montevideo  
Año: 2025

---

## 📄 Licencia

MIT License - Libre para uso académico y personal.

```
Copyright (c) 2025 Joaquín Martirena

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so.
```

---

## 🙏 Agradecimientos

- **SciPy Community** - Por las herramientas de procesamiento digital de señales
- **NumPy Developers** - Por las operaciones numéricas eficientes
- **Paul Kellett** - Por el algoritmo IIR de ruido rosa
- **Comunidad de Audio DSP** - Por compartir conocimiento sobre filtros y ecualización

---

**✨ Sistema listo para experimentar con ecualización automática! �**
