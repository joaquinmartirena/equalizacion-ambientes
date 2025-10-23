"""
Módulo para diseño y aplicación de ecualizadores.

Proporciona funciones para:
- Diseñar ecualizadores paramétricos y por bandas
- Filtros FIR/IIR para ecualización
- Aplicar corrección espectral
- Invertir respuesta en frecuencia
"""

import numpy as np
from scipy import signal


def diseñar_ecualizador_octavas(frecuencias_centrales, ganancias_db, fs, orden=4):
    """
    Diseña un ecualizador basado en banco de filtros IIR por octavas.
    
    Crea un filtro pasa-banda Butterworth para cada banda de octava
    y aplica la ganancia correspondiente.
    
    Parámetros
    ----------
    frecuencias_centrales : numpy.ndarray
        Frecuencias centrales de cada banda (Hz).
    ganancias_db : numpy.ndarray
        Ganancia deseada en dB para cada banda (valores negativos atenúan).
    fs : int
        Frecuencia de muestreo en Hz.
    orden : int, optional
        Orden de los filtros Butterworth (default: 4).
        
    Retorna
    -------
    filtros : list of tuples
        Lista de (b, a) coeficientes de filtros IIR para cada banda.
    ganancias_lineales : numpy.ndarray
        Ganancias en escala lineal.
        
    Ejemplos
    --------
    >>> fc = np.array([125, 250, 500, 1000, 2000, 4000, 8000])
    >>> ganancias = np.array([+3, +2, 0, -2, -3, +1, +2])
    >>> filtros, gains = diseñar_ecualizador_octavas(fc, ganancias, fs=44100)
    """
    filtros = []
    ganancias_lineales = 10 ** (ganancias_db / 20)  # Convertir dB a lineal
    
    for i, fc in enumerate(frecuencias_centrales):
        # Límites de la banda (octava: fc/√2 a fc*√2)
        f_low = fc / np.sqrt(2.0)
        f_high = fc * np.sqrt(2.0)
        
        # Normalizar frecuencias (0 a 1, donde 1 = Nyquist)
        nyquist = fs / 2.0
        low_norm = f_low / nyquist
        high_norm = f_high / nyquist
        
        # Diseñar filtro pasa-banda Butterworth
        try:
            if low_norm > 0.01 and high_norm < 0.99:
                b, a = signal.butter(
                    orden, 
                    [low_norm, high_norm], 
                    btype='band'
                )
                filtros.append((b, a))
            else:
                # Frecuencia fuera de rango válido - usar filtro bypass
                filtros.append((np.array([1.0]), np.array([1.0])))
        except Exception as e:
            # Error en el diseño, filtro bypass
            filtros.append((np.array([1.0]), np.array([1.0])))
    
    return filtros, ganancias_lineales


def aplicar_ecualizador_octavas(señal, filtros, ganancias):
    """
    Aplica un banco de filtros ecualizador a una señal.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de entrada.
    filtros : list of tuples
        Lista de (b, a) coeficientes de filtros.
    ganancias : numpy.ndarray
        Ganancias lineales para cada banda.
        
    Retorna
    -------
    señal_ecualizada : numpy.ndarray
        Señal con ecualización aplicada.
    """
    # Inicializar señal de salida
    señal_ecualizada = np.zeros_like(señal)
    
    # Aplicar cada filtro con su ganancia
    for (b, a), ganancia in zip(filtros, ganancias):
        # Verificar si es un filtro bypass (b=[1], a=[1])
        if len(b) == 1 and len(a) == 1 and b[0] == 1.0 and a[0] == 1.0:
            # Filtro bypass - pasar señal directamente con ganancia
            banda_filtrada = señal
        else:
            # Filtrar la señal normalmente
            banda_filtrada = signal.filtfilt(b, a, señal)
        
        # Aplicar ganancia
        banda_ecualizada = banda_filtrada * ganancia
        
        # Sumar a la salida
        señal_ecualizada += banda_ecualizada
    
    # Normalizar para evitar clipping
    max_val = np.max(np.abs(señal_ecualizada))
    if max_val > 1.0:
        señal_ecualizada = señal_ecualizada / max_val * 0.95
    
    return señal_ecualizada


def diseñar_ecualizador_fir(diferencia_db, freqs, fs, n_taps=1024):
    """
    Diseña un filtro FIR para ecualización usando la respuesta en frecuencia deseada.
    
    Este método invierte la respuesta del ambiente en el dominio de la frecuencia
    y diseña un filtro FIR que la compensa.
    
    Parámetros
    ----------
    diferencia_db : numpy.ndarray
        Diferencia espectral medida en dB (ambiente - ideal).
    freqs : numpy.ndarray
        Vector de frecuencias correspondiente.
    fs : int
        Frecuencia de muestreo.
    n_taps : int, optional
        Número de coeficientes del filtro FIR (default: 1024).
        
    Retorna
    -------
    h_eq : numpy.ndarray
        Coeficientes del filtro FIR ecualizador.
    """
    # Crear respuesta en frecuencia deseada (inversa de la diferencia)
    # Limitamos la corrección a ±12 dB para estabilidad
    diferencia_limitada = np.clip(diferencia_db, -12, 12)
    
    # Invertir y convertir a lineal
    H_deseada_db = -diferencia_limitada
    H_deseada = 10 ** (H_deseada_db / 20)
    
    # Crear espectro complejo (fase mínima)
    n_freqs = len(H_deseada)
    H_compleja = H_deseada.astype(complex)
    
    # Calcular fase mínima usando transformada de Hilbert del log
    log_mag = np.log(H_deseada + 1e-10)
    fase_minima = -np.imag(signal.hilbert(log_mag))
    H_compleja = H_deseada * np.exp(1j * fase_minima)
    
    # Transformada inversa para obtener respuesta al impulso
    h_completa = np.fft.irfft(H_compleja)
    
    # Truncar y aplicar ventana
    if len(h_completa) > n_taps:
        h_eq = h_completa[:n_taps]
    else:
        h_eq = np.pad(h_completa, (0, n_taps - len(h_completa)))
    
    # Aplicar ventana de Hamming para suavizar
    ventana = signal.windows.hamming(n_taps)
    h_eq = h_eq * ventana
    
    # Normalizar energía
    h_eq = h_eq / np.sum(np.abs(h_eq))
    
    return h_eq


def diseñar_ecualizador_inverso(freqs, diferencia_db, fs, 
                                frecuencias_bandas=None,
                                suavizado=True):
    """
    Diseña un ecualizador que invierte la respuesta del ambiente.
    
    Toma la diferencia espectral medida y calcula las ganancias necesarias
    por banda de octava para compensarla.
    
    Parámetros
    ----------
    freqs : numpy.ndarray
        Vector de frecuencias del espectro.
    diferencia_db : numpy.ndarray
        Diferencia espectral en dB (medido - referencia).
    fs : int
        Frecuencia de muestreo.
    frecuencias_bandas : numpy.ndarray, optional
        Frecuencias centrales de las bandas a ecualizar.
        Si None, usa octavas estándar.
    suavizado : bool, optional
        Si True, suaviza las ganancias calculadas (default: True).
        
    Retorna
    -------
    frecuencias_centrales : numpy.ndarray
        Frecuencias centrales del ecualizador.
    ganancias_eq_db : numpy.ndarray
        Ganancias de ecualización en dB (inversas a la diferencia).
    """
    # Frecuencias de octava estándar si no se especifican
    if frecuencias_bandas is None:
        frecuencias_bandas = np.array([63, 125, 250, 500, 1000, 
                                       2000, 4000, 8000, 16000])
    
    ganancias_eq_db = np.zeros(len(frecuencias_bandas))
    
    for i, fc in enumerate(frecuencias_bandas):
        # Límites de la banda
        f_low = fc / np.sqrt(2.0)
        f_high = fc * np.sqrt(2.0)
        
        # Seleccionar componentes espectrales en esta banda
        mask = (freqs >= f_low) & (freqs < f_high)
        
        if np.any(mask):
            # Promediar la diferencia en esta banda
            diff_banda = np.mean(diferencia_db[mask])
            
            # La ganancia del ecualizador es la inversa (con signo opuesto)
            ganancias_eq_db[i] = -diff_banda
    
    # Suavizar ganancias (opcional)
    if suavizado:
        # Aplicar promedio móvil simple
        ventana = np.array([0.25, 0.5, 0.25])
        ganancias_suavizadas = np.convolve(
            np.pad(ganancias_eq_db, 1, mode='edge'),
            ventana,
            mode='valid'
        )
        ganancias_eq_db = ganancias_suavizadas
    
    # Limitar las ganancias para evitar inestabilidades
    ganancias_eq_db = np.clip(ganancias_eq_db, -15, 15)
    
    return frecuencias_bandas, ganancias_eq_db


def aplicar_filtro_fir(señal, h):
    """
    Aplica un filtro FIR a una señal.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de entrada.
    h : numpy.ndarray
        Coeficientes del filtro FIR.
        
    Retorna
    -------
    señal_filtrada : numpy.ndarray
        Señal filtrada.
    """
    # Usar convolución (equivalente a filtfilt para FIR)
    señal_filtrada = signal.filtfilt(h, [1.0], señal, padlen=len(h)-1)
    
    # Normalizar
    max_val = np.max(np.abs(señal_filtrada))
    if max_val > 1.0:
        señal_filtrada = señal_filtrada / max_val * 0.95
    
    return señal_filtrada


def calcular_respuesta_ecualizador(filtros, ganancias, fs, n_freqs=8192):
    """
    Calcula la respuesta en frecuencia del ecualizador diseñado.
    
    Parámetros
    ----------
    filtros : list of tuples
        Lista de (b, a) coeficientes de filtros.
    ganancias : numpy.ndarray
        Ganancias lineales para cada banda.
    fs : int
        Frecuencia de muestreo.
    n_freqs : int, optional
        Número de puntos de frecuencia (default: 8192).
        
    Retorna
    -------
    freqs : numpy.ndarray
        Vector de frecuencias.
    H_total : numpy.ndarray
        Respuesta en frecuencia total (magnitud).
    """
    # Vector de frecuencias
    freqs = np.linspace(0, fs/2, n_freqs)
    H_total = np.zeros(n_freqs, dtype=complex)
    
    # Sumar respuestas de todas las bandas
    for (b, a), ganancia in zip(filtros, ganancias):
        # Calcular respuesta en frecuencia del filtro
        w, h = signal.freqz(b, a, worN=freqs, fs=fs)
        
        # Aplicar ganancia y sumar
        H_total += h * ganancia
    
    # Retornar magnitud
    return freqs, np.abs(H_total)


def diseñar_filtro_parametrico(fc, ganancia_db, Q, fs, tipo='peak'):
    """
    Diseña un filtro paramétrico (peaking, shelving) para ecualización.
    
    Parámetros
    ----------
    fc : float
        Frecuencia central en Hz.
    ganancia_db : float
        Ganancia en dB (positiva = realce, negativa = atenuación).
    Q : float
        Factor de calidad (ancho de banda). Típicamente 0.5-5.
    fs : int
        Frecuencia de muestreo.
    tipo : str, optional
        Tipo de filtro: 'peak', 'lowshelf', 'highshelf' (default: 'peak').
        
    Retorna
    -------
    b, a : numpy.ndarray
        Coeficientes del filtro IIR.
    """
    # Convertir ganancia a lineal
    A = 10 ** (ganancia_db / 40)
    
    # Frecuencia normalizada
    w0 = 2 * np.pi * fc / fs
    
    # Coeficientes según tipo de filtro (ecuaciones del Audio EQ Cookbook)
    if tipo == 'peak':
        alpha = np.sin(w0) / (2 * Q)
        
        b0 = 1 + alpha * A
        b1 = -2 * np.cos(w0)
        b2 = 1 - alpha * A
        a0 = 1 + alpha / A
        a1 = -2 * np.cos(w0)
        a2 = 1 - alpha / A
        
    elif tipo == 'lowshelf':
        alpha = np.sin(w0) / 2 * np.sqrt((A + 1/A) * (1/Q - 1) + 2)
        
        b0 = A * ((A+1) - (A-1)*np.cos(w0) + 2*np.sqrt(A)*alpha)
        b1 = 2*A * ((A-1) - (A+1)*np.cos(w0))
        b2 = A * ((A+1) - (A-1)*np.cos(w0) - 2*np.sqrt(A)*alpha)
        a0 = (A+1) + (A-1)*np.cos(w0) + 2*np.sqrt(A)*alpha
        a1 = -2 * ((A-1) + (A+1)*np.cos(w0))
        a2 = (A+1) + (A-1)*np.cos(w0) - 2*np.sqrt(A)*alpha
        
    elif tipo == 'highshelf':
        alpha = np.sin(w0) / 2 * np.sqrt((A + 1/A) * (1/Q - 1) + 2)
        
        b0 = A * ((A+1) + (A-1)*np.cos(w0) + 2*np.sqrt(A)*alpha)
        b1 = -2*A * ((A-1) + (A+1)*np.cos(w0))
        b2 = A * ((A+1) + (A-1)*np.cos(w0) - 2*np.sqrt(A)*alpha)
        a0 = (A+1) - (A-1)*np.cos(w0) + 2*np.sqrt(A)*alpha
        a1 = 2 * ((A-1) - (A+1)*np.cos(w0))
        a2 = (A+1) - (A-1)*np.cos(w0) - 2*np.sqrt(A)*alpha
    else:
        raise ValueError("tipo debe ser 'peak', 'lowshelf' o 'highshelf'")
    
    # Normalizar
    b = np.array([b0, b1, b2]) / a0
    a = np.array([a0, a1, a2]) / a0
    
    return b, a


if __name__ == "__main__":
    # Ejemplo de uso
    print("=== Prueba de módulo disenar_ecualizador ===\n")
    
    # Definir bandas y ganancias de ejemplo
    frecuencias_centrales = np.array([125, 250, 500, 1000, 2000, 4000, 8000])
    ganancias_db = np.array([+3, +2, 0, -2, -3, +1, +2])
    
    fs = 44100
    
    # Diseñar ecualizador
    print("Diseñando ecualizador por octavas...")
    filtros, ganancias = diseñar_ecualizador_octavas(
        frecuencias_centrales, 
        ganancias_db, 
        fs
    )
    print(f"Ecualizador creado con {len(filtros)} bandas")
    
    # Mostrar ganancias
    print("\nGanancias por banda:")
    for fc, g_db, g_lin in zip(frecuencias_centrales, ganancias_db, ganancias):
        print(f"  {fc:5.0f} Hz: {g_db:+5.1f} dB (×{g_lin:.3f})")
