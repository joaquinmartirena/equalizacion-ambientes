"""
Módulo para diseño y aplicación de ecualizadores.
"""

import numpy as np
from scipy import signal


def diseñar_ecualizador_octavas(fc_octavas, ganancias_db, fs, Q=1.0):
    """
    Diseña un ecualizador gráfico basado en bandas de octava.
    
    Crea un filtro paso-banda IIR (Butterworth) para cada octava,
    con ganancia ajustable según la respuesta medida de la sala.
    
    Parámetros
    ----------
    fc_octavas : array-like
        Frecuencias centrales de octava (Hz)
    ganancias_db : array-like
        Ganancia deseada para cada banda (dB)
        Nota: Para compensar la sala, usar valores NEGATIVOS
            (ganancias_db = -respuesta_sala)
    fs : int
        Frecuencia de muestreo
    Q : float
        Factor de calidad (ancho de banda). Q=1.0 para octava completa
    
    Retorna
    -------
    filtros : list of tuples
        Lista de (b, a) coeficientes para cada banda
    fc_octavas : array
        Frecuencias centrales
    ganancias_db : array
        Ganancias aplicadas
    
    Ejemplo
    -------
    >>> filtros, fc, ganancias = diseñar_ecualizador_octavas(
    ...     [125, 500, 2000], [-3, +2, -1], fs=44100
    ... )
    """
    fc_octavas = np.asarray(fc_octavas)
    ganancias_db = np.asarray(ganancias_db)
    
    # Limitar ganancias para evitar inestabilidad
    MAX_GAIN = 15.0  # ±15 dB máximo
    ganancias_db = np.clip(ganancias_db, -MAX_GAIN, MAX_GAIN)
    
    filtros = []
    
    for fc, ganancia_db in zip(fc_octavas, ganancias_db):
        # Verificar que la frecuencia sea válida
        if fc <= 0 or fc >= fs / 2:
            # Filtro bypass para frecuencias inválidas
            filtros.append(([1.0], [1.0]))
            continue
        
        # Convertir ganancia de dB a lineal
        ganancia_lineal = 10 ** (ganancia_db / 20)
        
        if np.abs(ganancia_db) < 0.1:  # Ganancia despreciable
            # Filtro bypass (no modifica señal)
            filtros.append(([1.0], [1.0]))
        else:
            # Diseñar filtro peaking (realce/atenuación paramétrica)
            # Ancho de banda: BW = fc / Q
            # Para octava completa: Q ≈ 1.0
            b, a = signal.iirpeak(fc, Q, fs=fs)
            
            # Escalar por ganancia
            # Nota: iirpeak ya aplica ganancia, ajustar si es necesario
            # Para control fino, usamos peaking filter manual:
            b_peak, a_peak = _diseñar_peaking(fc, ganancia_db, Q, fs)
            filtros.append((b_peak, a_peak))
    
    return filtros, fc_octavas, ganancias_db


def _diseñar_peaking(fc, ganancia_db, Q, fs):
    """
    Diseña un filtro peaking (bell) paramétrico.
    
    Implementación del filtro biquad peaking estándar.
    """
    # Normalizar frecuencia
    w0 = 2 * np.pi * fc / fs
    
    # Ganancia lineal
    A = 10 ** (ganancia_db / 40)  # Raíz cuadrada de ganancia de potencia
    
    # Ancho de banda
    alpha = np.sin(w0) / (2 * Q)
    
    # Coeficientes biquad
    b0 = 1 + alpha * A
    b1 = -2 * np.cos(w0)
    b2 = 1 - alpha * A
    a0 = 1 + alpha / A
    a1 = -2 * np.cos(w0)
    a2 = 1 - alpha / A
    
    # Normalizar por a0
    b = np.array([b0, b1, b2]) / a0
    a = np.array([a0, a1, a2]) / a0
    
    return b, a


def aplicar_ecualizador(señal, filtros):
    """
    Aplica banco de filtros a una señal de audio.
    
    Procesa la señal a través de cada filtro del ecualizador
    y suma las salidas.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio de entrada
    filtros : list of tuples
        Lista de (b, a) coeficientes de filtros
    
    Retorna
    -------
    señal_ecualizada : numpy.ndarray
        Señal procesada
    
    Ejemplo
    -------
    >>> audio_eq = aplicar_ecualizador(audio_original, filtros)
    """
    señal_ecualizada = np.zeros_like(señal)
    
    for b, a in filtros:
        # Verificar si es filtro bypass
        if np.allclose(b, [1.0]) and np.allclose(a, [1.0]):
            # Bypass: pasar señal sin modificar
            señal_ecualizada += señal / len(filtros)
        else:
            # Aplicar filtro
            try:
                señal_filtrada = signal.filtfilt(b, a, señal)
                señal_ecualizada += señal_filtrada / len(filtros)
            except ValueError as e:
                print(f"⚠ Advertencia: filtro omitido ({e})")
                # En caso de error, pasar señal sin modificar
                señal_ecualizada += señal / len(filtros)
    
    # Normalizar para evitar clipping
    max_val = np.max(np.abs(señal_ecualizada))
    if max_val > 0.99:
        señal_ecualizada = señal_ecualizada / max_val * 0.99
    
    return señal_ecualizada


def calcular_ganancias_compensacion(fc_octavas, respuesta_sala_db, target_db=0.0):
    """
    Calcula las ganancias necesarias para compensar la respuesta de la sala.
    
    Parámetros
    ----------
    fc_octavas : array-like
        Frecuencias centrales de octava
    respuesta_sala_db : array-like
        Respuesta medida de la sala en cada octava (dB)
    target_db : float
        Nivel objetivo (default: 0 dB = plano)
    
    Retorna
    -------
    ganancias_compensacion : numpy.ndarray
        Ganancias del ecualizador para compensar (dB)
    
    Ejemplo
    -------
    >>> ganancias = calcular_ganancias_compensacion(fc, respuesta_sala)
    >>> # Si la sala tiene +5 dB en 1 kHz, ganancias será -5 dB en 1 kHz
    """
    respuesta_sala_db = np.asarray(respuesta_sala_db)
    
    # Compensación = Target - Respuesta
    # Si la sala amplifica +5 dB, compensamos con -5 dB
    ganancias_compensacion = target_db - respuesta_sala_db
    
    return ganancias_compensacion


def respuesta_ecualizador(filtros, fs, frecuencias=None):
    """
    Calcula la respuesta en frecuencia del ecualizador diseñado.
    
    Parámetros
    ----------
    filtros : list of tuples
        Lista de (b, a) coeficientes
    fs : int
        Frecuencia de muestreo
    frecuencias : array-like, optional
        Frecuencias donde calcular respuesta (None = automático)
    
    Retorna
    -------
    frecuencias : numpy.ndarray
        Vector de frecuencias (Hz)
    magnitud_db : numpy.ndarray
        Magnitud de la respuesta (dB)
    
    Ejemplo
    -------
    >>> freqs, mag = respuesta_ecualizador(filtros, fs=44100)
    """
    if frecuencias is None:
        frecuencias = np.logspace(np.log10(20), np.log10(20000), 1000)
    
    # Respuesta total (suma de todos los filtros)
    H_total = np.zeros(len(frecuencias), dtype=complex)
    
    for b, a in filtros:
        # Calcular respuesta en frecuencia de este filtro
        w, h = signal.freqz(b, a, worN=frecuencias, fs=fs)
        H_total += h / len(filtros)
    
    # Magnitud en dB
    magnitud_db = 20 * np.log10(np.abs(H_total) + 1e-12)
    
    return frecuencias, magnitud_db


if __name__ == "__main__":
    # Prueba del módulo
    print("Probando diseño de ecualizador...")
    
    # Simulación: sala con picos en graves y caída en agudos
    fc_octavas = np.array([63, 125, 250, 500, 1000, 2000, 4000, 8000])
    respuesta_sala = np.array([+5, +3, +1, 0, -1, -3, -5, -6])
    
    # Calcular compensación
    ganancias = calcular_ganancias_compensacion(fc_octavas, respuesta_sala)
    print(f"✓ Ganancias calculadas: {ganancias}")
    
    # Diseñar filtros
    filtros, fc, g = diseñar_ecualizador_octavas(fc_octavas, ganancias, fs=44100)
    print(f"✓ Ecualizador diseñado: {len(filtros)} filtros")
