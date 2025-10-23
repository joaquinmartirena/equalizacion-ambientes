# Guía de Uso - Ecualización Automática de Ambientes

## Instalación

1. **Clonar o descargar el repositorio**

2. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

3. **Verificar instalación:**
```bash
python -c "import numpy, scipy, matplotlib, sounddevice; print('✓ Todo instalado correctamente')"
```

## Uso Rápido - Script de Ejemplo

Para una demostración rápida con ambiente simulado:

```bash
python ejemplo_rapido.py
```

Este script:
- Genera ruido rosado
- Simula un ambiente (atenuación de agudos + resonancia)
- Diseña y aplica el ecualizador
- Genera gráficos de resultados

## Uso Completo - Notebook Interactivo

Para el proceso completo con grabación real:

1. **Abrir Jupyter:**
```bash
jupyter notebook ecualizacion_automatica.ipynb
```

2. **Seguir el flujo del notebook:**
   - **Celda 1-2**: Importar librerías y configurar
   - **Celda 3-5**: Generar y guardar ruido rosado
   - **Celda 6-8**: Reproducir y grabar (¡configurar hardware aquí!)
   - **Celda 9-11**: Análisis espectral
   - **Celda 12-14**: Diseño del ecualizador
   - **Celda 15-17**: Aplicación y resultados
   - **Celda 18**: Reproducción de audio

## Configuración de Hardware

### Listar Dispositivos de Audio

Ejecuta este código para ver tus dispositivos:

```python
from src.reproducir_grabar import listar_dispositivos
listar_dispositivos()
```

### Configurar Dispositivos Específicos

Si necesitas usar dispositivos específicos, modifica las llamadas:

```python
# Ejemplo: usar dispositivo 1 para salida y 2 para entrada
reproducir_y_grabar(
    ruido_rosado, 
    fs,
    dispositivo_salida=1,  # ID del parlante
    dispositivo_entrada=2   # ID del micrófono
)
```

## Consejos para Mejores Resultados

### 1. Configuración Física

- **Distancia**: Coloca el micrófono a 1-2 metros del parlante
- **Altura**: Ambos a la misma altura, idealmente a la altura de los oídos
- **Posición**: Punto medio del área de escucha habitual
- **Ambiente**: Reduce el ruido externo al mínimo

### 2. Niveles de Audio

- **Volumen de reproducción**: Moderado (60-70% del máximo)
- **Ganancia del micrófono**: Ajustar para evitar saturación
- **Verificar**: La amplitud grabada debe estar entre 0.3 y 0.8

### 3. Interpretación de Resultados

#### Espectro Ideal (Ruido Rosado)
- Energía constante por octava (~3 dB de variación máx)
- Pendiente de -3 dB/octava en escala lineal

#### Coloración del Ambiente (Diferencias Típicas)
- **Graves realzados**: +3 a +8 dB (resonancias de sala)
- **Medios atenuados**: -2 a -5 dB (absorción de mobiliario)
- **Agudos atenuados**: -5 a -10 dB (cortinas, alfombras)

#### Limitaciones del Ecualizador
- Corrección limitada a ±12-15 dB (estabilidad)
- No compensa efectos temporales (reverberación)
- Válido para la posición medida

### 4. Solución de Problemas

**Problema: No se reproduce audio**
- Verificar que el dispositivo de salida es correcto
- Verificar volumen del sistema
- Probar: `sd.play(np.sin(2*np.pi*440*np.arange(44100)/44100), 44100)`

**Problema: No se graba audio**
- Verificar permisos de micrófono
- Verificar que el dispositivo de entrada es correcto
- Probar: `sd.rec(int(2*44100), samplerate=44100, channels=1)`

**Problema: Grabación muy baja**
- Aumentar volumen de reproducción
- Aumentar ganancia del micrófono
- Acercar el micrófono al parlante

**Problema: Grabación saturada/distorsionada**
- Reducir volumen de reproducción
- Reducir ganancia del micrófono
- Alejar el micrófono del parlante

**Problema: Ecualizador no mejora**
- Verificar que la grabación captura bien todo el rango de frecuencias
- Revisar si hay demasiado ruido de fondo
- Intentar suavizado más agresivo: `suavizado=True` con `factor=30`

## Estructura del Código

### Módulos Principales

**`generar_ruido.py`**
- `generar_ruido_rosado()`: Método IIR (rápido)
- `generar_ruido_rosado_fft()`: Método FFT (más preciso)
- `verificar_espectro_rosado()`: Validación del espectro

**`reproducir_grabar.py`**
- `listar_dispositivos()`: Ver hardware disponible
- `reproducir_audio()`: Reproducir señal
- `grabar_audio()`: Grabar desde micrófono
- `reproducir_y_grabar()`: Medir respuesta del ambiente
- `guardar_wav()`, `cargar_wav()`: I/O de archivos

**`analizar_espectro.py`**
- `calcular_espectro()`: PSD usando Welch
- `calcular_fft()`: FFT directa
- `espectro_por_octavas()`: Análisis por bandas
- `comparar_espectros()`: Diferencia espectral

**`disenar_ecualizador.py`**
- `diseñar_ecualizador_inverso()`: Calcular ganancias
- `diseñar_ecualizador_octavas()`: Banco de filtros IIR
- `aplicar_ecualizador_octavas()`: Filtrado multibanda
- `diseñar_filtro_parametrico()`: Filtros peak/shelf

**`visualizacion.py`**
- `graficar_señal_temporal()`: Forma de onda
- `graficar_espectro()`: Representación frecuencial
- `comparar_espectros()`: Gráficos comparativos
- `graficar_ecualizador()`: Curva de ecualización
- `crear_informe_visual()`: Informe completo

## Personalización

### Cambiar Frecuencias de Ecualización

Por defecto se usan octavas estándar (63, 125, 250, ... Hz). Para usar otras:

```python
# Ejemplo: tercios de octava
frecuencias_custom = np.array([50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 
                               500, 630, 800, 1000, 1250, 1600, 2000, 2500, 
                               3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000])

frecuencias_eq, ganancias_eq_db = diseñar_ecualizador_inverso(
    freqs, diferencia_db, fs,
    frecuencias_bandas=frecuencias_custom
)
```

### Ajustar Limitación de Corrección

Para permitir correcciones más agresivas (¡cuidado con inestabilidades!):

```python
# En disenar_ecualizador.py, línea ~214
ganancias_eq_db = np.clip(ganancias_eq_db, -20, 20)  # Era ±15 dB
```

### Usar Filtros FIR en lugar de IIR

Para fase lineal (mayor latencia):

```python
# Diseñar filtro FIR
h_eq = diseñar_ecualizador_fir(diferencia_db, freqs, fs, n_taps=2048)

# Aplicar
señal_ecualizada = aplicar_filtro_fir(señal, h_eq)
```

## Exportar Resultados

### Guardar Configuración del Ecualizador

```python
import json

config = {
    'frecuencias_hz': frecuencias_eq.tolist(),
    'ganancias_db': ganancias_eq_db.tolist(),
    'fs': fs,
    'fecha': '2024-10-23'
}

with open('data/config_ecualizador.json', 'w') as f:
    json.dump(config, f, indent=2)
```

### Cargar Configuración Guardada

```python
with open('data/config_ecualizador.json', 'r') as f:
    config = json.load(f)

frecuencias_eq = np.array(config['frecuencias_hz'])
ganancias_eq_db = np.array(config['ganancias_db'])
```

## Referencias y Recursos

### Teoría
- Oppenheim & Schafer: "Discrete-Time Signal Processing"
- Zölzer: "DAFX - Digital Audio Effects"
- IEC 61260: Filtros de octava y tercio de octava

### Herramientas Online
- Audio EQ Cookbook: https://www.w3.org/TR/audio-eq-cookbook/
- Room EQ Wizard (REW): Software de referencia para medición acústica

### Extensiones Posibles
- Usar barrido sinusoidal (sweep) en lugar de ruido rosado
- Implementar corrección de fase además de magnitud
- Agregar análisis de tiempo de reverberación (RT60)
- Medición multi-punto y promediado espacial

---

**¿Dudas o problemas?** Revisa el código fuente (está todo comentado) o consulta la documentación de las librerías.

**¡Buena suerte con tu proyecto!**
