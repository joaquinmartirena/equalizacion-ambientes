# 🎵 Ecualización Automática de Ambientes

**Proyecto de Procesamiento de Señales - Universidad**

Sistema automático para compensar la acústica de una sala mediante ruido rosa, análisis espectral y ecualización adaptativa.

---

## 📋 Descripción

Este sistema:
1. **Genera ruido rosa** (energía constante por octava)
2. **Reproduce y graba** simultáneamente para medir la respuesta de la sala
3. **Analiza el espectro** usando método de Welch
4. **Diseña un ecualizador** con filtros IIR por octava
5. **Compensa el audio** para reproducción óptima en ese ambiente

---

## 🏗️ Estructura del Proyecto

```
equalizacion-ambientes/
├── funciones/              # 📦 Módulos de Python
│   ├── __init__.py
│   ├── generar_ruido.py    # Generación de ruido rosa
│   ├── audio_io.py         # Reproducción y grabación
│   ├── analisis.py         # Análisis espectral (FFT, Welch)
│   ├── ecualizador.py      # Diseño y aplicación del EQ
│   └── visualizacion.py    # Gráficos y reportes
│
├── data/                   # 💾 Archivos de audio generados
│   ├── ruido_rosa.wav
│   ├── grabacion_sala.wav
│   └── audio_ecualizado.wav
│
├── main.ipynb              # 📓 Notebook principal (workflow completo)
├── requirements.txt        # Dependencias
└── README.md               # Este archivo
```

---

## 🚀 Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/joaquinmartirena/equalizacion-ambientes.git
cd equalizacion-ambientes
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

**Dependencias:**
- `numpy` - Operaciones numéricas
- `scipy` - Procesamiento de señales (filtros, FFT, Welch)
- `matplotlib` - Visualización
- `sounddevice` - Audio I/O en tiempo real
- `jupyter` - Notebooks interactivos

---

## 📖 Uso

### Opción A: Notebook Interactivo (Recomendado)

```bash
jupyter notebook main.ipynb
```

Ejecuta las celdas paso a paso siguiendo las instrucciones.

### Opción B: Usar funciones desde Python

```python
from funciones.generar_ruido import generar_ruido_rosa
from funciones.audio_io import reproducir_y_grabar, guardar_wav
from funciones.analisis import comparar_espectros, espectro_por_octavas
from funciones.ecualizador import diseñar_ecualizador_octavas, aplicar_ecualizador

# 1. Generar ruido rosa
ruido, fs = generar_ruido_rosa(duracion=5.0, fs=44100)

# 2. Medir sala
grabacion, fs = reproducir_y_grabar(ruido, fs)

# 3. Analizar
freqs, respuesta_db = comparar_espectros(ruido, grabacion, fs)
fc, resp_oct = espectro_por_octavas(freqs, respuesta_db)

# 4. Diseñar ecualizador
from funciones.ecualizador import calcular_ganancias_compensacion
ganancias = calcular_ganancias_compensacion(fc, resp_oct)
filtros, _, _ = diseñar_ecualizador_octavas(fc, ganancias, fs)

# 5. Aplicar a audio
audio_eq = aplicar_ecualizador(tu_audio, filtros)
guardar_wav('data/audio_ecualizado.wav', audio_eq, fs)
```

---

## 🎓 Teoría

### ¿Por qué Ruido Rosa?

El **ruido rosa** tiene densidad espectral $S(f) \propto 1/f$, lo que significa:
- **Energía constante por octava** (banda logarítmica)
- Cubre todo el espectro audible de forma balanceada
- Similar a la respuesta del oído humano
- Ideal para mediciones acústicas

### ¿Cómo funciona?

1. **Medición:**  
   $H(\omega) = \frac{Y(\omega)}{X(\omega)}$  
   donde $X$ es ruido rosa ideal y $Y$ es ruido grabado

2. **Compensación:**  
   $G(\omega) = -H(\omega)$ (ganancia inversa)

3. **Ecualización:**  
   $Y_{eq}(\omega) = X(\omega) \cdot G(\omega)$

### Método de Welch

Usamos el **método de Welch** para estimar la densidad espectral de potencia (PSD):
- Divide la señal en segmentos con solapamiento
- Aplica ventana de Hann a cada segmento
- Promedia los periodogramas para reducir varianza

---

## 🔧 Configuración de Hardware

### Opción 1: Computadora sola
- **Parlante:** Bocinas integradas de la Mac
- **Micrófono:** Micrófono integrado
- ⚠️ Limitación: Acoplamiento acústico directo

### Opción 2: Setup externo (Recomendado)
- **Parlante:** Bluetooth/AUX speaker separado
- **Micrófono:** iPhone o micrófono USB externo
- ✅ Mejor separación espacial

### Opción 3: Profesional
- **Parlante:** Monitor de estudio en posición final
- **Micrófono:** Micrófono de medición calibrado (ej: Behringer ECM8000)
- ✅ Máxima precisión

---

## 📊 Resultados Esperados

### Antes de la ecualización
```
Respuesta de la sala:
  63 Hz:   +5.2 dB  (Refuerzo de graves)
  250 Hz:  +2.1 dB
  1 kHz:    0.0 dB  (Referencia)
  4 kHz:   -3.8 dB  (Atenuación de agudos)
  16 kHz:  -6.5 dB
```

### Después de la ecualización
```
Respuesta compensada:
  63 Hz:   -0.3 dB  (±0.5 dB)
  250 Hz:  +0.1 dB
  1 kHz:    0.0 dB
  4 kHz:   -0.2 dB
  16 kHz:  +0.4 dB
```

---

## 📚 Módulos

### `generar_ruido.py`
- `generar_ruido_rosa()` - Método IIR (rápido)
- `generar_ruido_rosa_fft()` - Método FFT (preciso)
- `verificar_espectro_rosa()` - Validación

### `audio_io.py`
- `listar_dispositivos()` - Enumerar dispositivos
- `reproducir()`, `grabar()` - I/O básico
- `reproducir_y_grabar()` - **Clave para medición**
- `guardar_wav()`, `cargar_wav()` - Archivos

### `analisis.py`
- `calcular_espectro()` - Welch PSD
- `comparar_espectros()` - Respuesta de sala
- `espectro_por_octavas()` - Agrupación en bandas
- `suavizar_respuesta()` - Promediado 1/3 octava

### `ecualizador.py`
- `calcular_ganancias_compensacion()` - Inversión de respuesta
- `diseñar_ecualizador_octavas()` - Filtros IIR peaking
- `aplicar_ecualizador()` - Procesamiento
- `respuesta_ecualizador()` - Validación

### `visualizacion.py`
- `graficar_espectro()` - Gráficas de frecuencia
- `graficar_ecualizador_octavas()` - Vista de bandas
- `informe_visual_completo()` - Reporte final

---

## 🛠️ Troubleshooting

### Error: "No module named 'sounddevice'"
```bash
pip install sounddevice
```

### Error: "PortAudio library not found"
**macOS:**
```bash
brew install portaudio
```

**Linux:**
```bash
sudo apt-get install portaudio19-dev
```

### No escucho el ruido rosa
1. Verifica que los dispositivos estén correctos:
   ```python
   from funciones.audio_io import listar_dispositivos
   listar_dispositivos()
   ```
2. Ajusta `DISPOSITIVO_SALIDA` en el notebook

### La grabación está muy baja
- Aumenta el volumen del parlante
- Acerca el micrófono
- Ajusta `AMPLITUD = 0.7` en el notebook

---

## 📈 Mejoras Futuras

- [ ] Ecualización en bandas de 1/3 de octava
- [ ] Filtros FIR de fase lineal
- [ ] Corrección de fase (all-pass filters)
- [ ] Medición de tiempo de reverberación (RT60)
- [ ] Detección automática de resonancias
- [ ] Exportar configuración del ecualizador

---

## 📝 Autor

**Joaquín Martirena**  
Materia: Muestreo y Procesamiento de Señales  
Universidad: [Tu Universidad]  
Año: 2025

---

## 📄 Licencia

MIT License - Libre para uso académico y personal.

---

## 🙏 Agradecimientos

- **scipy.signal** por las herramientas de DSP
- **sounddevice** por el audio I/O simplificado
- Comunidad de procesamiento de señales en Python

---

**¡Buena suerte con tu proyecto! 🎉**
