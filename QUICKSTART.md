# 🎵 Ecualización Automática de Ambientes - Quick Start

## 📋 Resumen del Proyecto

Sistema completo de compensación automática de respuesta acústica de salas mediante DSP (Digital Signal Processing) en Python.

**Desarrollado para:** Muestreo y Procesamiento de Señales

---

## 🚀 Inicio Rápido (3 pasos)

### 1️⃣ Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2️⃣ Ejecutar ejemplo de demostración

```bash
python ejemplo_rapido.py
```

Esto generará:
- ✅ Ruido rosado de prueba
- ✅ Simulación de ambiente
- ✅ Ecualizador compensador
- ✅ Gráficos de resultados

### 3️⃣ Usar con mediciones reales

```bash
jupyter notebook ecualizacion_automatica.ipynb
```

---

## 📁 Estructura del Proyecto

```
equalizacion-ambientes/
│
├── 📓 ecualizacion_automatica.ipynb    # Notebook principal (EMPEZAR AQUÍ)
├── 🐍 ejemplo_rapido.py                # Demo rápida con ambiente simulado
├── 🧪 test_ecualizacion.py            # Tests unitarios
│
├── 📦 src/                             # Módulos de código
│   ├── generar_ruido.py               # Generación de ruido rosado
│   ├── reproducir_grabar.py           # I/O de audio
│   ├── analizar_espectro.py           # FFT y análisis espectral
│   ├── disenar_ecualizador.py         # Diseño de filtros
│   └── visualizacion.py               # Gráficos
│
├── 📂 data/                            # Archivos de audio generados
│
├── 📖 README.md                        # Documentación principal
├── 📘 GUIA_DE_USO.md                  # Guía detallada
└── 📄 requirements.txt                 # Dependencias
```

---

## 🎯 Flujo de Trabajo

### A) Demo Rápida (Sin Hardware)

```bash
python ejemplo_rapido.py
```

Perfecto para:
- ✅ Verificar instalación
- ✅ Entender el concepto
- ✅ Ver resultados inmediatos

### B) Medición Real (Con Hardware)

1. **Abrir notebook:**
   ```bash
   jupyter notebook ecualizacion_automatica.ipynb
   ```

2. **Seguir paso a paso:**
   - Generar ruido rosado
   - Configurar hardware (parlante + micrófono)
   - Reproducir y grabar simultáneamente
   - Analizar y diseñar ecualizador
   - Ver resultados

---

## 🔧 Configuración de Hardware

### Verificar Dispositivos

```python
from src.reproducir_grabar import listar_dispositivos
listar_dispositivos()
```

### Setup Físico Recomendado

```
     🔊 Parlante
        │
        │ 1-2 metros
        │
     🎤 Micrófono
```

- **Distancia:** 1-2 metros
- **Altura:** Nivel de los oídos
- **Ambiente:** Lo más silencioso posible
- **Volumen:** 60-70% del máximo

---

## 📊 Resultados Esperados

### Antes de Ecualizar:
- Graves realzados (+5 a +8 dB)
- Agudos atenuados (-5 a -10 dB)
- Resonancias de sala visibles

### Después de Ecualizar:
- Respuesta más plana (±3 dB)
- Mejora del 40-70% en error RMS
- Espectro cercano al ideal

---

## 🧪 Validar Instalación

```bash
python test_ecualizacion.py
```

Debe mostrar:
```
✓ TODOS LOS TESTS PASARON CORRECTAMENTE
```

---

## 📚 Documentación

| Archivo | Contenido |
|---------|-----------|
| `README.md` | Descripción general y características |
| `GUIA_DE_USO.md` | Instrucciones detalladas y troubleshooting |
| `ecualizacion_automatica.ipynb` | Tutorial interactivo completo |

---

## 🎓 Conceptos Clave

### Ruido Rosado (Pink Noise)
Señal con densidad espectral $\propto 1/f$
- Energía constante por octava
- Ideal para caracterización acústica

### Respuesta en Frecuencia
$$Y(f) = H(f) \cdot X(f)$$

Donde:
- $X(f)$: Señal de entrada (ruido rosado)
- $H(f)$: Función de transferencia del ambiente
- $Y(f)$: Señal medida

### Ecualización
$$E(f) \approx \frac{1}{H(f)}$$

Compensación inversa limitada a ±12-15 dB

---

## 🛠️ Tecnologías Utilizadas

- **NumPy**: Operaciones numéricas
- **SciPy**: Procesamiento de señales (FFT, filtros)
- **Matplotlib**: Visualización
- **sounddevice**: I/O de audio en tiempo real

---

## 💡 Casos de Uso

1. **Home Studios**: Compensar acústica de sala de grabación
2. **Auditorios**: Ajustar sistemas de sonido
3. **Educación**: Demostración de DSP y acústica
4. **Investigación**: Análisis de respuesta de ambientes

---

## ⚠️ Solución Rápida de Problemas

| Problema | Solución |
|----------|----------|
| No reproduce audio | Verificar dispositivo de salida con `listar_dispositivos()` |
| No graba audio | Verificar permisos de micrófono |
| Grabación muy baja | Aumentar volumen o acercar micrófono |
| Grabación saturada | Reducir volumen o alejar micrófono |
| Import error | Ejecutar `pip install -r requirements.txt` |

---

## 📞 Ayuda

Para más detalles, consulta:
- `GUIA_DE_USO.md`: Guía completa paso a paso
- Comentarios en el código fuente (todos los módulos están documentados)
- Docstrings de cada función

---

## 🎯 Próximos Pasos

1. ✅ Ejecutar `ejemplo_rapido.py` para ver una demo
2. ✅ Abrir y explorar el notebook completo
3. ✅ Realizar tu propia medición con hardware real
4. ✅ Experimentar con diferentes ambientes
5. ✅ Modificar parámetros y personalizar

---

## 📝 Licencia y Créditos

Desarrollado como proyecto académico para la materia **Muestreo y Procesamiento de Señales**.

**Autor:** Joaquín Martirena  
**Año:** 2024

---

**¡Listo para empezar!** 🚀

```bash
python ejemplo_rapido.py
```

o

```bash
jupyter notebook ecualizacion_automatica.ipynb
```
