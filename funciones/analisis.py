"""
Módulo para análisis espectral: FFT, Welch, comparación de espectros.
"""

import numpy as np
from scipy import signal


def calcular_espectro(señal, fs, metodo='welch', nperseg=8192):
    """
    Calcula el espectro de potencia de una señal.
    
    Usa el método de Welch para reducir ruido estadístico.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio
    fs : int
        Frecuencia de muestreo
    metodo : str
        'welch' o 'fft' (default: 'welch')
    nperseg : int
        Longitud de segmento para Welch
    
    Retorna
    -------
    frecuencias : numpy.ndarray
        Vector de frecuencias (Hz)
    potencia_db : numpy.ndarray
        Densidad espectral de potencia (dB)
    
    Ejemplo
    -------
    >>> freqs, psd = calcular_espectro(grabacion, fs=44100)
    """
    if metodo == 'welch':
        frecuencias, potencia = signal.welch(
            señal, 
            fs=fs, 
            nperseg=nperseg,
            window='hann',
            scaling='density'
        )
    else:  # FFT directo
        n = len(señal)
        fft = np.fft.rfft(señal)
        frecuencias = np.fft.rfftfreq(n, 1/fs)
        potencia = (np.abs(fft) ** 2) / n
    
    # Convertir a dB
    potencia_db = 10 * np.log10(potencia + 1e-12)
    
    return frecuencias, potencia_db


def comparar_espectros(señal_referencia, señal_medida, fs, nperseg=8192):
    """
    Compara dos espectros y calcula la respuesta en frecuencia.
    
    Esta función compara el espectro del ruido rosa original con
    el ruido grabado en la sala para obtener la respuesta acústica.
    
    Parámetros
    ----------
    señal_referencia : numpy.ndarray
        Señal de referencia (ruido rosa ideal)
    señal_medida : numpy.ndarray
        Señal medida (ruido rosa grabado en sala)
    fs : int
        Frecuencia de muestreo
    nperseg : int
        Longitud de segmento para Welch
    
    Retorna
    -------
    frecuencias : numpy.ndarray
        Vector de frecuencias (Hz)
    respuesta_db : numpy.ndarray
        Diferencia espectral en dB (respuesta de la sala)
    
    Ejemplo
    -------
    >>> freqs, respuesta = comparar_espectros(ruido_original, grabacion, fs)
    """
    # Calcular ambos espectros
    freqs_ref, psd_ref = calcular_espectro(señal_referencia, fs, nperseg=nperseg)
    freqs_med, psd_med = calcular_espectro(señal_medida, fs, nperseg=nperseg)
    
    # Respuesta = Medida / Referencia (en dB es resta)
    respuesta_db = psd_med - psd_ref
    
    return freqs_ref, respuesta_db


def espectro_por_octavas(frecuencias, magnitud_db, bandas_octava=None):
    """
    Agrupa el espectro en bandas de octava estándar.
    
    Parámetros
    ----------
    frecuencias : numpy.ndarray
        Vector de frecuencias (Hz)
    magnitud_db : numpy.ndarray
        Magnitud en dB
    bandas_octava : list, optional
        Frecuencias centrales de octava (None = estándar)
    
    Retorna
    -------
    fc_octavas : numpy.ndarray
        Frecuencias centrales de octava
    mag_octavas : numpy.ndarray
        Magnitud promedio por octava (dB)
    
    Ejemplo
    -------
    >>> fc, mag = espectro_por_octavas(freqs, respuesta_db)
    """
    if bandas_octava is None:
        # Bandas de octava estándar (63 Hz a 16 kHz)
        bandas_octava = [63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
    
    fc_octavas = np.array(bandas_octava)
    mag_octavas = np.zeros(len(fc_octavas))
    
    for i, fc in enumerate(fc_octavas):
        # Límites de la banda: fc/√2 a fc*√2
        f_low = fc / np.sqrt(2)
        f_high = fc * np.sqrt(2)
        
        # Seleccionar frecuencias en esta banda
        mask = (frecuencias >= f_low) & (frecuencias < f_high)
        
        if np.any(mask):
            # Promedio en escala lineal, luego convertir a dB
            mag_lineal = 10 ** (magnitud_db[mask] / 10)
            mag_octavas[i] = 10 * np.log10(np.mean(mag_lineal))
        else:
            mag_octavas[i] = -80  # Banda vacía
    
    return fc_octavas, mag_octavas


def suavizar_respuesta(frecuencias, respuesta_db, suavizado=1/3):
    """
    Suaviza la respuesta en frecuencia usando promediado móvil.
    
    Parámetros
    ----------
    frecuencias : numpy.ndarray
        Vector de frecuencias
    respuesta_db : numpy.ndarray
        Respuesta en dB
    suavizado : float
        Fracción de octava para suavizado (1/3 = tercios de octava)
    
    Retorna
    -------
    respuesta_suavizada : numpy.ndarray
        Respuesta suavizada
    """
    # Ventana de suavizado proporcional en escala logarítmica
    octavas = np.log2(frecuencias / frecuencias[0])
    ventana_octavas = suavizado
    
    respuesta_suavizada = np.zeros_like(respuesta_db)
    
    for i in range(len(frecuencias)):
        # Ventana centrada en frecuencia actual
        oct_actual = octavas[i]
        mask = np.abs(octavas - oct_actual) <= ventana_octavas / 2
        
        if np.any(mask):
            # Promedio en escala lineal
            mag_lineal = 10 ** (respuesta_db[mask] / 10)
            respuesta_suavizada[i] = 10 * np.log10(np.mean(mag_lineal))
        else:
            respuesta_suavizada[i] = respuesta_db[i]
    
    return respuesta_suavizada


def estadisticas_espectro(frecuencias, respuesta_db, f_min=20, f_max=20000):
    """
    Calcula estadísticas de la respuesta espectral.
    
    Parámetros
    ----------
    frecuencias : numpy.ndarray
        Vector de frecuencias
    respuesta_db : numpy.ndarray
        Respuesta en dB
    f_min, f_max : float
        Rango de frecuencias para análisis
    
    Retorna
    -------
    stats : dict
        Diccionario con estadísticas
    """
    # Filtrar rango de interés
    mask = (frecuencias >= f_min) & (frecuencias <= f_max)
    resp_filtrada = respuesta_db[mask]
    
    stats = {
        'promedio_db': np.mean(resp_filtrada),
        'mediana_db': np.median(resp_filtrada),
        'desviacion_db': np.std(resp_filtrada),
        'min_db': np.min(resp_filtrada),
        'max_db': np.max(resp_filtrada),
        'rango_db': np.max(resp_filtrada) - np.min(resp_filtrada),
    }
    
    return stats


if __name__ == "__main__":
    # Prueba del módulo
    print("Probando análisis espectral...")
    
    # Señal de prueba
    fs = 44100
    t = np.linspace(0, 1, fs)
    señal = np.sin(2 * np.pi * 440 * t)  # 440 Hz (A4)
    
    freqs, psd = calcular_espectro(señal, fs)
    print(f"✓ Espectro calculado: {len(freqs)} frecuencias")
    
    # Bandas de octava
    fc, mag = espectro_por_octavas(freqs, psd)
    print(f"✓ Análisis por octavas: {len(fc)} bandas")
