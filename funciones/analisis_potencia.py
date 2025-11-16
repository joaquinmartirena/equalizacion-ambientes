"""
Módulo para análisis de potencia por banda de frecuencia.

Calcula la potencia contenida en cada banda del espectro.
"""

import numpy as np
from .filtros import aplicar_filtro


def calcular_potencia(señal):
    """
    Calcula la potencia de una señal.
    
    Potencia = (1/N) * Σ(x[n]²)
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de entrada
    
    Retorna
    -------
    potencia : float
        Potencia de la señal
    """
    N = len(señal)
    # Usar float64 para evitar overflow
    señal_64 = señal.astype(np.float64)
    potencia = np.sum(señal_64 ** 2) / N
    return potencia


def analizar_potencia_por_banda(señal, filtros, fc_bandas):
    """
    Analiza la potencia contenida en cada banda de frecuencia.
    
    Filtra la señal por cada filtro del banco y calcula la potencia
    de cada banda.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a analizar
    filtros : list of tuples
        Lista de (b, a) coeficientes de cada filtro
    fc_bandas : numpy.ndarray
        Frecuencias centrales de cada banda
    
    Retorna
    -------
    potencias : numpy.ndarray
        Potencia medida en cada banda
    potencias_db : numpy.ndarray
        Potencia en dB (referencia: banda de 1 kHz)
    
    Ejemplo
    -------
    >>> potencias, potencias_db = analizar_potencia_por_banda(ruido_grabado, filtros, fc)
    >>> for f, p in zip(fc, potencias_db):
    ...     print(f"{f} Hz: {p:+.2f} dB")
    """
    n_bandas = len(filtros)
    potencias = np.zeros(n_bandas)
    
    # Calcular potencia en cada banda
    for i, filtro_dict in enumerate(filtros):
        señal_filtrada = aplicar_filtro(señal, filtro_dict)
        potencias[i] = calcular_potencia(señal_filtrada)
    
    # Encontrar índice de la banda de 1 kHz (referencia)
    idx_1khz = np.argmin(np.abs(fc_bandas - 1000))
    P_k = potencias[idx_1khz]
    
    # Convertir a dB relativo a 1 kHz
    # dB = 10 * log10(P_i / P_k)
    potencias_db = 10 * np.log10(potencias / P_k + 1e-12)
    
    return potencias, potencias_db


if __name__ == "__main__":
    # Prueba del módulo
    print("Probando análisis de potencia...")
    
    from funciones.generar_ruido import generar_ruido_rosa
    from funciones.filtros import diseñar_banco_filtros
    
    # Generar ruido
    ruido, fs = generar_ruido_rosa(duracion=3.0, fs=44100)
    
    # Diseñar filtros
    bandas = [250, 500, 1000, 2000, 4000, 8000]
    filtros, fc = diseñar_banco_filtros(bandas, fs=fs, orden=3)
    
    # Analizar potencia
    potencias, potencias_db = analizar_potencia_por_banda(ruido, filtros, fc)
    
    print("\nPotencia por banda:")
    for f, p in zip(fc, potencias_db):
        print(f"  {f:5.0f} Hz: {p:+6.2f} dB")
