"""
Módulo para generación de ruido rosa (pink noise).

El ruido rosa tiene densidad espectral de potencia proporcional a 1/f,
con energía constante por octava, ideal para mediciones acústicas.
"""

import numpy as np
from scipy import signal


def generar_ruido_rosa(duracion=5.0, fs=44100, amplitud=0.5):
    """
    Genera ruido rosa usando filtro IIR.
    
    Parámetros
    ----------
    duracion : float
        Duración en segundos (default: 5.0)
    fs : int
        Frecuencia de muestreo en Hz (default: 44100)
    amplitud : float
        Amplitud máxima normalizada 0-1 (default: 0.5)
    
    Retorna
    -------
    ruido_rosa : numpy.ndarray
        Señal de ruido rosa
    fs : int
        Frecuencia de muestreo
    
    Ejemplo
    -------
    >>> ruido, fs = generar_ruido_rosa(duracion=3.0, fs=44100)
    >>> print(f"Generado: {len(ruido)} muestras")
    """
    # Número de muestras
    n_samples = int(duracion * fs)
    
    # Generar ruido blanco gaussiano
    ruido_blanco = np.random.randn(n_samples)
    
    # Coeficientes del filtro pinking (aproximación 1/f)
    # Basado en el algoritmo de Paul Kellett
    b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786])
    a = np.array([1.0, -2.494956002, 2.017265875, -0.522189400])
    
    # Aplicar filtro
    ruido_rosa = signal.lfilter(b, a, ruido_blanco)
    
    # Normalizar a la amplitud deseada
    ruido_rosa = ruido_rosa / np.max(np.abs(ruido_rosa)) * amplitud
    
    return ruido_rosa, fs


def generar_ruido_rosa_fft(duracion=5.0, fs=44100, amplitud=0.5):
    """
    Genera ruido rosa usando método FFT (más preciso espectralmente).
    
    Este método crea el espectro 1/sqrt(f) directamente en frecuencia
    y luego transforma a dominio temporal.
    
    Parámetros
    ----------
    duracion : float
        Duración en segundos
    fs : int
        Frecuencia de muestreo en Hz
    amplitud : float
        Amplitud máxima normalizada
    
    Retorna
    -------
    ruido_rosa : numpy.ndarray
        Señal de ruido rosa
    fs : int
        Frecuencia de muestreo
    """
    # Número de muestras (potencia de 2 para FFT eficiente)
    n_samples = int(duracion * fs)
    n_fft = 2 ** int(np.ceil(np.log2(n_samples)))
    
    # Generar ruido blanco complejo en frecuencia
    espectro_blanco = (np.random.randn(n_fft // 2 + 1) + 
                       1j * np.random.randn(n_fft // 2 + 1))
    
    # Vector de frecuencias
    freqs = np.fft.rfftfreq(n_fft, 1/fs)
    freqs[0] = 1.0  # Evitar división por cero en DC
    
    # Aplicar filtro 1/sqrt(f) para ruido rosa
    filtro_rosa = 1.0 / np.sqrt(freqs)
    espectro_rosa = espectro_blanco * filtro_rosa
    
    # Transformada inversa
    ruido_rosa = np.fft.irfft(espectro_rosa, n_fft)
    
    # Truncar a duración deseada
    ruido_rosa = ruido_rosa[:n_samples]
    
    # Normalizar
    ruido_rosa = ruido_rosa / np.max(np.abs(ruido_rosa)) * amplitud
    
    return ruido_rosa, fs


def verificar_espectro_rosa(ruido, fs, n_octavas=10):
    """
    Verifica que el espectro sea efectivamente rosa.
    
    Calcula energía por octava, que debería ser aproximadamente constante.
    
    Parámetros
    ----------
    ruido : numpy.ndarray
        Señal de ruido a verificar
    fs : int
        Frecuencia de muestreo
    n_octavas : int
        Número de octavas a analizar
    
    Retorna
    -------
    frecuencias_centrales : numpy.ndarray
        Frecuencias centrales de cada octava (Hz)
    energias_db : numpy.ndarray
        Energía normalizada por octava (dB)
    """
    # FFT
    n = len(ruido)
    fft = np.fft.rfft(ruido)
    freqs = np.fft.rfftfreq(n, 1/fs)
    potencia = np.abs(fft) ** 2
    
    # Bandas de octava (centradas en frecuencias estándar)
    f_min = 20  # Hz
    frecuencias_centrales = f_min * (2 ** np.arange(n_octavas))
    energias = np.zeros(n_octavas)
    
    for i in range(n_octavas):
        # Límites de la octava: fc/√2 a fc*√2
        f_low = frecuencias_centrales[i] / np.sqrt(2)
        f_high = frecuencias_centrales[i] * np.sqrt(2)
        
        # Seleccionar frecuencias en esta banda
        mask = (freqs >= f_low) & (freqs < f_high)
        
        if np.any(mask):
            energias[i] = np.sum(potencia[mask])
    
    # Convertir a dB (normalizado a primera octava)
    energias_db = 10 * np.log10(energias / energias[0] + 1e-10)
    
    return frecuencias_centrales, energias_db


if __name__ == "__main__":
    # Prueba del módulo
    print("Generando ruido rosa...")
    ruido, fs = generar_ruido_rosa(duracion=3.0)
    print(f"✓ Generado: {len(ruido)} muestras a {fs} Hz")
    
    # Verificar espectro
    fc, energias = verificar_espectro_rosa(ruido, fs, n_octavas=8)
    print("\nEnergía por octava (debe ser ~constante):")
    for f, e in zip(fc, energias):
        print(f"  {f:6.0f} Hz: {e:+6.2f} dB")
