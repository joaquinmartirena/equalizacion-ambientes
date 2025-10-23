"""
Módulo para análisis espectral de señales de audio.

Proporciona funciones para:
- Calcular la FFT y espectro de potencia
- Análisis por bandas de octava/tercio de octava
- Comparación de espectros
- Cálculo de respuesta en frecuencia
"""

import numpy as np
from scipy import signal


def calcular_espectro(señal, fs, ventana='hann', nperseg=4096):
    """
    Calcula el espectro de potencia de una señal usando el método de Welch.
    
    El método de Welch divide la señal en segmentos superpuestos, calcula
    el periodograma de cada segmento y promedia para reducir varianza.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio en el dominio temporal.
    fs : int
        Frecuencia de muestreo en Hz.
    ventana : str, optional
        Tipo de ventana para el periodograma (default: 'hann').
    nperseg : int, optional
        Longitud de cada segmento (default: 4096).
        
    Retorna
    -------
    freqs : numpy.ndarray
        Vector de frecuencias (Hz).
    psd : numpy.ndarray
        Densidad espectral de potencia (V^2/Hz).
        
    Ejemplos
    --------
    >>> freqs, psd = calcular_espectro(señal, fs=44100)
    """
    freqs, psd = signal.welch(
        señal, 
        fs=fs, 
        window=ventana,
        nperseg=nperseg,
        scaling='density'
    )
    
    return freqs, psd


def calcular_fft(señal, fs):
    """
    Calcula la FFT (Fast Fourier Transform) de una señal.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio en el dominio temporal.
    fs : int
        Frecuencia de muestreo en Hz.
        
    Retorna
    -------
    freqs : numpy.ndarray
        Vector de frecuencias (Hz).
    magnitud : numpy.ndarray
        Magnitud del espectro (lineal).
    fase : numpy.ndarray
        Fase del espectro (radianes).
    """
    n = len(señal)
    
    # Calcular FFT (solo frecuencias positivas)
    fft = np.fft.rfft(señal)
    freqs = np.fft.rfftfreq(n, 1/fs)
    
    # Magnitud y fase
    magnitud = np.abs(fft) / n  # Normalizar por longitud
    fase = np.angle(fft)
    
    return freqs, magnitud, fase


def espectro_por_octavas(señal, fs, bandas='octava', f_min=20, f_max=20000):
    """
    Calcula el nivel de presión sonora (SPL) por bandas de octava o tercio de octava.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio en el dominio temporal.
    fs : int
        Frecuencia de muestreo en Hz.
    bandas : str, optional
        Tipo de bandas: 'octava' o 'tercio' (default: 'octava').
    f_min : float, optional
        Frecuencia mínima de análisis (default: 20 Hz).
    f_max : float, optional
        Frecuencia máxima de análisis (default: 20000 Hz).
        
    Retorna
    -------
    frecuencias_centrales : numpy.ndarray
        Frecuencias centrales de cada banda (Hz).
    niveles_db : numpy.ndarray
        Nivel en dB por banda.
    """
    # Calcular espectro
    freqs, psd = calcular_espectro(señal, fs)
    
    # Definir frecuencias centrales según norma IEC 61260
    if bandas == 'octava':
        # Octavas estándar: 31.5, 63, 125, 250, 500, 1k, 2k, 4k, 8k, 16k Hz
        frecuencias_centrales = np.array([31.5, 63, 125, 250, 500, 1000, 
                                          2000, 4000, 8000, 16000])
        factor = 2.0  # Una octava = factor 2
    elif bandas == 'tercio':
        # Tercios de octava (simplificado)
        frecuencias_centrales = np.array([
            25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400,
            500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000,
            6300, 8000, 10000, 12500, 16000, 20000
        ])
        factor = 2.0 ** (1/3)  # Un tercio de octava
    else:
        raise ValueError("bandas debe ser 'octava' o 'tercio'")
    
    # Filtrar frecuencias en el rango especificado
    mask = (frecuencias_centrales >= f_min) & (frecuencias_centrales <= f_max)
    frecuencias_centrales = frecuencias_centrales[mask]
    
    niveles_db = np.zeros(len(frecuencias_centrales))
    
    for i, fc in enumerate(frecuencias_centrales):
        # Límites de la banda
        f_low = fc / np.sqrt(factor)
        f_high = fc * np.sqrt(factor)
        
        # Seleccionar componentes espectrales en esta banda
        mask_banda = (freqs >= f_low) & (freqs < f_high)
        
        if np.any(mask_banda):
            # Integrar potencia en la banda
            potencia_banda = np.trapz(psd[mask_banda], freqs[mask_banda])
            
            # Convertir a dB (referencia: 1.0)
            if potencia_banda > 0:
                niveles_db[i] = 10 * np.log10(potencia_banda)
            else:
                niveles_db[i] = -100  # Silencio
    
    return frecuencias_centrales, niveles_db


def comparar_espectros(señal_ref, señal_med, fs, metodo='welch'):
    """
    Compara dos espectros y calcula la diferencia (respuesta del sistema).
    
    Parámetros
    ----------
    señal_ref : numpy.ndarray
        Señal de referencia (ej: ruido rosado original).
    señal_med : numpy.ndarray
        Señal medida (ej: grabación del ambiente).
    fs : int
        Frecuencia de muestreo en Hz.
    metodo : str, optional
        Método de cálculo: 'welch' o 'fft' (default: 'welch').
        
    Retorna
    -------
    freqs : numpy.ndarray
        Vector de frecuencias (Hz).
    diferencia_db : numpy.ndarray
        Diferencia espectral en dB (medido - referencia).
    psd_ref : numpy.ndarray
        Espectro de referencia.
    psd_med : numpy.ndarray
        Espectro medido.
    """
    if metodo == 'welch':
        # Usar método de Welch
        freqs, psd_ref = calcular_espectro(señal_ref, fs)
        _, psd_med = calcular_espectro(señal_med, fs)
    elif metodo == 'fft':
        # Usar FFT directa
        freqs, mag_ref, _ = calcular_fft(señal_ref, fs)
        _, mag_med, _ = calcular_fft(señal_med, fs)
        psd_ref = mag_ref ** 2
        psd_med = mag_med ** 2
    else:
        raise ValueError("metodo debe ser 'welch' o 'fft'")
    
    # Evitar divisiones por cero
    psd_ref_safe = np.where(psd_ref > 1e-10, psd_ref, 1e-10)
    psd_med_safe = np.where(psd_med > 1e-10, psd_med, 1e-10)
    
    # Calcular diferencia en dB
    diferencia_db = 10 * np.log10(psd_med_safe / psd_ref_safe)
    
    return freqs, diferencia_db, psd_ref, psd_med


def suavizar_espectro(freqs, espectro_db, factor=10):
    """
    Suaviza un espectro usando promedio móvil.
    
    Parámetros
    ----------
    freqs : numpy.ndarray
        Vector de frecuencias.
    espectro_db : numpy.ndarray
        Espectro en dB.
    factor : int, optional
        Factor de suavizado (tamaño de ventana) (default: 10).
        
    Retorna
    -------
    espectro_suavizado : numpy.ndarray
        Espectro suavizado.
    """
    ventana = np.ones(factor) / factor
    espectro_suavizado = np.convolve(espectro_db, ventana, mode='same')
    return espectro_suavizado


def calcular_respuesta_impulso(señal_excitacion, señal_respuesta, fs):
    """
    Calcula la respuesta al impulso del sistema usando deconvolución.
    
    Parámetros
    ----------
    señal_excitacion : numpy.ndarray
        Señal de excitación (ej: ruido rosado reproducido).
    señal_respuesta : numpy.ndarray
        Respuesta del sistema (grabación).
    fs : int
        Frecuencia de muestreo.
        
    Retorna
    -------
    h : numpy.ndarray
        Respuesta al impulso estimada.
    """
    # Usar deconvolución en frecuencia (más estable)
    H_exc = np.fft.rfft(señal_excitacion)
    H_resp = np.fft.rfft(señal_respuesta, n=len(señal_excitacion))
    
    # Evitar división por cero (regularización)
    epsilon = 1e-10 * np.max(np.abs(H_exc))
    H_sistema = H_resp / (H_exc + epsilon)
    
    # Transformada inversa
    h = np.fft.irfft(H_sistema)
    
    return h


if __name__ == "__main__":
    # Ejemplo de uso
    print("=== Prueba de módulo analizar_espectro ===\n")
    
    # Generar señal de prueba
    fs = 44100
    duracion = 2.0
    t = np.linspace(0, duracion, int(fs * duracion))
    
    # Señal con múltiples frecuencias
    señal = (0.5 * np.sin(2 * np.pi * 100 * t) +
             0.3 * np.sin(2 * np.pi * 500 * t) +
             0.2 * np.sin(2 * np.pi * 2000 * t))
    
    # Calcular espectro
    freqs, psd = calcular_espectro(señal, fs)
    print(f"Espectro calculado: {len(freqs)} puntos de frecuencia")
    
    # Análisis por octavas
    fc, niveles = espectro_por_octavas(señal, fs)
    print("\nNiveles por octava:")
    for f, n in zip(fc, niveles):
        print(f"  {f:6.1f} Hz: {n:+6.2f} dB")
