"""
Módulo para generación de ruido rosado (pink noise).

El ruido rosado tiene una densidad espectral de potencia proporcional a 1/f,
lo que significa que tiene igual energía por octava, siendo ideal para 
caracterización acústica de ambientes.
"""

import numpy as np
from scipy import signal


def generar_ruido_rosado(duracion, fs=44100, amplitud=0.5):
    """
    Genera una señal de ruido rosado.
    
    El ruido rosado se genera filtrando ruido blanco con un filtro pinking
    que atenúa -3 dB/octava (aproximadamente -10 dB/década).
    
    Parámetros
    ----------
    duracion : float
        Duración del ruido en segundos.
    fs : int, optional
        Frecuencia de muestreo en Hz (default: 44100 Hz).
    amplitud : float, optional
        Amplitud máxima de la señal normalizada (default: 0.5).
        
    Retorna
    -------
    ruido_rosado : numpy.ndarray
        Señal de ruido rosado de forma (n_samples,).
    fs : int
        Frecuencia de muestreo utilizada.
        
    Ejemplos
    --------
    >>> ruido, fs = generar_ruido_rosado(duracion=5.0, fs=44100)
    >>> print(f"Señal generada: {len(ruido)} muestras a {fs} Hz")
    """
    # Número de muestras
    n_samples = int(duracion * fs)
    
    # Generar ruido blanco
    ruido_blanco = np.random.randn(n_samples)
    
    # Diseñar filtro pinking usando Voss-McCartney algorithm simplificado
    # Usamos un filtro IIR que aproxima la respuesta 1/f
    b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786])
    a = np.array([1, -2.494956002, 2.017265875, -0.522189400])
    
    # Aplicar el filtro
    ruido_rosado = signal.lfilter(b, a, ruido_blanco)
    
    # Normalizar a la amplitud deseada
    ruido_rosado = ruido_rosado / np.max(np.abs(ruido_rosado)) * amplitud
    
    return ruido_rosado, fs


def generar_ruido_rosado_fft(duracion, fs=44100, amplitud=0.5):
    """
    Genera ruido rosado usando el método de FFT (más preciso espectralmente).
    
    Este método genera ruido blanco en el dominio de la frecuencia y aplica
    un filtro 1/sqrt(f) para obtener ruido rosado perfecto.
    
    Parámetros
    ----------
    duracion : float
        Duración del ruido en segundos.
    fs : int, optional
        Frecuencia de muestreo en Hz (default: 44100 Hz).
    amplitud : float, optional
        Amplitud máxima de la señal normalizada (default: 0.5).
        
    Retorna
    -------
    ruido_rosado : numpy.ndarray
        Señal de ruido rosado de forma (n_samples,).
    fs : int
        Frecuencia de muestreo utilizada.
    """
    # Número de muestras (potencia de 2 para FFT eficiente)
    n_samples = int(duracion * fs)
    n_fft = 2 ** int(np.ceil(np.log2(n_samples)))
    
    # Generar ruido blanco en frecuencia (complejo)
    espectro_blanco = np.random.randn(n_fft // 2 + 1) + 1j * np.random.randn(n_fft // 2 + 1)
    
    # Vector de frecuencias
    freqs = np.fft.rfftfreq(n_fft, 1/fs)
    
    # Evitar división por cero en DC
    freqs[0] = 1.0
    
    # Aplicar filtro 1/sqrt(f) para obtener ruido rosado
    filtro_pinking = 1.0 / np.sqrt(freqs)
    espectro_rosado = espectro_blanco * filtro_pinking
    
    # Transformada inversa para obtener señal temporal
    ruido_rosado = np.fft.irfft(espectro_rosado, n_fft)
    
    # Truncar a la duración deseada
    ruido_rosado = ruido_rosado[:n_samples]
    
    # Normalizar
    ruido_rosado = ruido_rosado / np.max(np.abs(ruido_rosado)) * amplitud
    
    return ruido_rosado, fs


def verificar_espectro_rosado(ruido, fs, n_octavas=10):
    """
    Verifica que el espectro generado sea efectivamente rosado.
    
    Calcula la energía por octava y verifica que sea aproximadamente constante.
    
    Parámetros
    ----------
    ruido : numpy.ndarray
        Señal de ruido a verificar.
    fs : int
        Frecuencia de muestreo en Hz.
    n_octavas : int, optional
        Número de octavas a analizar (default: 10).
        
    Retorna
    -------
    frecuencias_centrales : numpy.ndarray
        Frecuencias centrales de cada octava (Hz).
    energias : numpy.ndarray
        Energía normalizada por octava (dB).
    """
    # Calcular FFT
    n = len(ruido)
    fft = np.fft.rfft(ruido)
    freqs = np.fft.rfftfreq(n, 1/fs)
    potencia = np.abs(fft) ** 2
    
    # Definir bandas de octava
    f_min = 20  # Hz, frecuencia mínima audible
    frecuencias_centrales = f_min * (2 ** np.arange(n_octavas))
    energias = np.zeros(n_octavas)
    
    for i in range(n_octavas):
        # Límites de la octava (f_c / sqrt(2) a f_c * sqrt(2))
        f_low = frecuencias_centrales[i] / np.sqrt(2)
        f_high = frecuencias_centrales[i] * np.sqrt(2)
        
        # Seleccionar componentes espectrales en esta octava
        mask = (freqs >= f_low) & (freqs < f_high)
        
        # Calcular energía en la octava
        if np.any(mask):
            energias[i] = np.sum(potencia[mask])
    
    # Convertir a dB (normalizado respecto a la primera octava)
    energias_db = 10 * np.log10(energias / energias[0] + 1e-10)
    
    return frecuencias_centrales, energias_db


if __name__ == "__main__":
    # Ejemplo de uso
    print("Generando ruido rosado de 3 segundos...")
    ruido, fs = generar_ruido_rosado(duracion=3.0, fs=44100)
    print(f"Señal generada: {len(ruido)} muestras a {fs} Hz")
    
    # Verificar espectro
    freqs, energias = verificar_espectro_rosado(ruido, fs)
    print("\nEnergía por octava (debe ser aproximadamente constante):")
    for f, e in zip(freqs, energias):
        print(f"  {f:6.0f} Hz: {e:+6.2f} dB")
