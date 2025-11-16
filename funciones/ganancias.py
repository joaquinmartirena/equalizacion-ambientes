"""
Módulo para cálculo de ganancias de ecualización.

Calcula las ganancias necesarias para compensar la respuesta acústica
según la fórmula: G_i = √(P_k / P_i)
"""

import numpy as np


def calcular_ganancias_ecualizacion(potencias, fc_bandas):
    """
    Calcula las ganancias necesarias para ecualizar la respuesta.
    
    Ganancia: G_i = √(P_k / P_i)
    donde P_k es la potencia de referencia (1 kHz)
    
    Parámetros
    ----------
    potencias : numpy.ndarray
        Potencias medidas en cada banda
    fc_bandas : numpy.ndarray
        Frecuencias centrales de cada banda
    
    Retorna
    -------
    ganancias : numpy.ndarray
        Ganancias lineales para cada banda
    ganancias_db : numpy.ndarray
        Ganancias en dB
    
    Ejemplo
    -------
    >>> ganancias, ganancias_db = calcular_ganancias_ecualizacion(potencias, fc)
    """
    # Potencia de referencia (1 kHz)
    idx_1khz = np.argmin(np.abs(fc_bandas - 1000))
    P_k = potencias[idx_1khz]
    
    # Calcular ganancias: G_i = √(P_k / P_i)
    ganancias = np.sqrt(P_k / (potencias + 1e-12))
    
    # Convertir a dB
    ganancias_db = 20 * np.log10(ganancias)
    
    return ganancias, ganancias_db


if __name__ == "__main__":
    # Prueba del módulo
    print("Probando cálculo de ganancias...")
    
    # Simular potencias medidas
    potencias = np.array([0.0008, 0.0009, 0.0010, 0.0009, 0.0011, 0.0008])
    fc_bandas = np.array([250, 500, 1000, 2000, 4000, 8000])
    
    ganancias, ganancias_db = calcular_ganancias_ecualizacion(potencias, fc_bandas)
    
    print("\nGanancias calculadas:")
    for f, g, g_db in zip(fc_bandas, ganancias, ganancias_db):
        print(f"  {f:5.0f} Hz: G={g:.4f}, {g_db:+6.2f} dB")
