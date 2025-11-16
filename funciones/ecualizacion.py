"""
Módulo para aplicación de ecualización mediante banco de filtros.

Aplica las ganancias calculadas a cada banda y reconstruye la señal.
"""

import numpy as np
from .filtros import aplicar_filtro


def aplicar_ecualizacion(señal, filtros, ganancias):
    """
    Aplica el banco de filtros con sus ganancias y reconstruye la señal.
    
    Proceso:
    1. Filtrar señal por cada banda
    2. Multiplicar por ganancia correspondiente
    3. Sumar todas las señales filtradas
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a ecualizar
    filtros : list of tuples
        Banco de filtros (b, a)
    ganancias : numpy.ndarray
        Ganancias lineales para cada banda
    
    Retorna
    -------
    señal_ecualizada : numpy.ndarray
        Señal después de ecualización
    
    Ejemplo
    -------
    >>> audio_eq = aplicar_ecualizacion(audio_original, filtros, ganancias)
    """
    señal_ecualizada = np.zeros_like(señal, dtype=float)
    
    for i, filtro_dict in enumerate(filtros):
        # Filtrar banda
        banda_filtrada = aplicar_filtro(señal, filtro_dict)
        
        # Aplicar ganancia
        banda_ganada = banda_filtrada * ganancias[i]
        
        # Acumular
        señal_ecualizada += banda_ganada
    
    # Normalizar para evitar clipping
    max_val = np.max(np.abs(señal_ecualizada))
    if max_val > 0.95:
        señal_ecualizada = señal_ecualizada / max_val * 0.95
    
    return señal_ecualizada


if __name__ == "__main__":
    # Prueba del módulo
    print("Probando aplicación de ecualización...")
    
    from funciones.generar_ruido import generar_ruido_rosa
    from funciones.filtros import diseñar_banco_filtros
    
    # Generar señal
    señal, fs = generar_ruido_rosa(duracion=2.0, fs=44100)
    
    # Diseñar filtros
    bandas = [250, 500, 1000, 2000, 4000, 8000]
    filtros, fc = diseñar_banco_filtros(bandas, fs=fs, orden=3)
    
    # Ganancias de prueba (todas unitarias)
    ganancias = np.ones(len(filtros))
    
    # Aplicar ecualización
    señal_eq = aplicar_ecualizacion(señal, filtros, ganancias)
    
    print(f"✓ Señal ecualizada: {len(señal_eq)} muestras")
    print(f"  Máximo: {np.max(np.abs(señal_eq)):.3f}")
