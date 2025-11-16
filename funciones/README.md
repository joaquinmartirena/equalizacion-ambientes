# 📦 Módulos del Sistema de Ecualización

Estructura modular separada por responsabilidad única.

---

## 📂 Módulos

### 1. **`generar_ruido.py`** - Generación de señales de prueba
**Responsabilidad:** Crear ruido rosa para mediciones acústicas

**Funciones principales:**
- `generar_ruido_rosa()` - Método IIR (rápido)
- `generar_ruido_rosa_fft()` - Método FFT (preciso)
- `verificar_espectro_rosa()` - Control de calidad espectral

**Uso:**
```python
from funciones.generar_ruido import generar_ruido_rosa
ruido, fs = generar_ruido_rosa(duracion=5.0, fs=44100)
```

---

### 2. **`filtros.py`** - Banco de filtros Butterworth
**Responsabilidad:** Diseñar y aplicar filtros pasa-banda IIR

**Funciones principales:**
- `diseñar_banco_filtros()` - Crea banco de filtros por octavas
- `aplicar_filtro()` - Aplica filtro con fase cero (filtfilt)
- `respuesta_frecuencia_filtro()` - Calcula respuesta H(f)

**Uso:**
```python
from funciones.filtros import diseñar_banco_filtros
bandas = [250, 500, 1000, 2000, 4000, 8000]
filtros, fc = diseñar_banco_filtros(bandas, fs=44100, orden=3)
```

---

### 3. **`analisis_potencia.py`** - Medición de potencia espectral
**Responsabilidad:** Calcular potencia por banda de frecuencia

**Funciones principales:**
- `calcular_potencia()` - P = (1/N) * Σ(x[n]²)
- `analizar_potencia_por_banda()` - Potencia en cada banda del banco

**Uso:**
```python
from funciones.analisis_potencia import analizar_potencia_por_banda
potencias, potencias_db = analizar_potencia_por_banda(señal, filtros, fc)
```

---

### 4. **`ganancias.py`** - Cálculo de compensación
**Responsabilidad:** Calcular ganancias de ecualización

**Funciones principales:**
- `calcular_ganancias_ecualizacion()` - G_i = √(P_k / P_i)

**Uso:**
```python
from funciones.ganancias import calcular_ganancias_ecualizacion
ganancias, ganancias_db = calcular_ganancias_ecualizacion(potencias, fc)
```

---

### 5. **`ecualizacion.py`** - Aplicación de ecualización
**Responsabilidad:** Aplicar banco de filtros con ganancias

**Funciones principales:**
- `aplicar_ecualizacion()` - Filtra, multiplica y suma bandas

**Uso:**
```python
from funciones.ecualizacion import aplicar_ecualizacion
señal_eq = aplicar_ecualizacion(señal, filtros, ganancias)
```

---

## 🔄 Flujo Completo

```python
# 1. Generar ruido rosa
from funciones.generar_ruido import generar_ruido_rosa
ruido, fs = generar_ruido_rosa(duracion=5.0, fs=44100)

# 2. Diseñar banco de filtros
from funciones.filtros import diseñar_banco_filtros
bandas = [250, 500, 1000, 2000, 4000, 8000]
filtros, fc = diseñar_banco_filtros(bandas, fs=fs, orden=3)

# 3. Medir potencias (después de grabar en sala)
from funciones.analisis_potencia import analizar_potencia_por_banda
potencias, potencias_db = analizar_potencia_por_banda(grabacion, filtros, fc)

# 4. Calcular ganancias
from funciones.ganancias import calcular_ganancias_ecualizacion
ganancias, ganancias_db = calcular_ganancias_ecualizacion(potencias, fc)

# 5. Aplicar ecualización a música/audio
from funciones.ecualizacion import aplicar_ecualizacion
audio_eq = aplicar_ecualizacion(audio_original, filtros, ganancias)
```

---

## 🎯 Principios de Diseño

### Separación de responsabilidades
- Cada módulo hace **una cosa** bien
- Fácil de testear individualmente
- Fácil de reutilizar

### Independencia
- Cada módulo puede usarse por separado
- Mínimas dependencias entre módulos
- Imports explícitos

### Claridad
- Nombres descriptivos
- Docstrings completos
- Ejemplos en cada función

---

## ✅ Testing Individual

Cada módulo tiene un `if __name__ == "__main__":` para prueba rápida:

```bash
python funciones/filtros.py
python funciones/analisis_potencia.py
python funciones/ganancias.py
python funciones/ecualizacion.py
```
