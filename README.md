# Ecualización Automática de Ambientes

## Descripción del Proyecto

Sistema de compensación automática de la respuesta acústica de una sala mediante generación de ruido rosado, análisis espectral y diseño de filtros ecualizadores.

**Materia**: Muestreo y Procesamiento de Señales

## Características

- Generación y reproducción de ruido rosado
- Grabación y análisis de señales de audio
- Cálculo y comparación de espectros (FFT)
- Diseño de ecualizador multibanda
- Visualización de resultados

## Estructura del Proyecto

```
equalizacion-ambientes/
├── README.md
├── requirements.txt
├── ecualizacion_automatica.ipynb    # Notebook principal con el flujo completo
├── src/
│   ├── __init__.py
│   ├── generar_ruido.py             # Generación de ruido rosado
│   ├── reproducir_grabar.py         # I/O de audio
│   ├── analizar_espectro.py         # Análisis espectral (FFT)
│   ├── disenar_ecualizador.py       # Diseño de filtros
│   └── visualizacion.py             # Funciones de graficación
└── data/                            # Carpeta para archivos de audio
    ├── ruido_rosado.wav
    └── grabacion.wav
```

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

1. Abrir el notebook `ecualizacion_automatica.ipynb`
2. Ejecutar las celdas en orden
3. Seguir las instrucciones para grabar o importar audio

## Dependencias

- numpy
- scipy
- matplotlib
- sounddevice
- jupyter

## Autor

Joaquín Martirena
