"""
Módulo de funciones para ecualización automática de ambientes.

Estructura modular:
- generar_ruido: Generación de ruido rosa (IIR y FFT)
- filtros: Diseño de banco de filtros Butterworth pasa-banda
- analisis_potencia: Cálculo de potencia por banda
- ganancias: Cálculo de ganancias de ecualización (G_i = √(P_k/P_i))
- ecualizacion: Aplicación de ecualización a señales
"""

__version__ = "2.1.0"
__author__ = "Joaquín Martirena"
