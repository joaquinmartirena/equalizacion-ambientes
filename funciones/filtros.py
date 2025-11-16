"""
Módulo para diseño de banco de filtros digitales pasa-banda Butterworth.

Implementa filtros IIR Butterworth para dividir el espectro audible
en bandas de frecuencia específicas.
"""

import numpy as np
from scipy import signal


def generar_bandas_tercios_octava(f_min=20, f_max=20000, base=10):
    """
    Genera frecuencias centrales normalizadas para tercios de octava.
    
    Según norma IEC 61260-1:2014, las frecuencias centrales de tercios de octava
    se calculan como: f_c = f_r × 10^(x/10) o f_c = f_r × 2^(x/3)
    
    Parámetros
    ----------
    f_min : float
        Frecuencia mínima (Hz). Default: 20
    f_max : float
        Frecuencia máxima (Hz). Default: 20000
    base : int
        Base de cálculo: 10 (IEC estándar) o 2 (octavas). Default: 10
    
    Retorna
    -------
    bandas : numpy.ndarray
        Array con frecuencias centrales nominales de tercios de octava
    
    Notas
    -----
    Serie estándar de tercios de octava (base 10):
    ...25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630,
    800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000...
    """
    # Frecuencia de referencia (1000 Hz es el estándar)
    f_ref = 1000.0
    
    if base == 10:
        # IEC 61260: f_c = f_ref × 10^(x/10), donde x ∈ {..., -3, -2, -1, 0, 1, 2, 3, ...}
        # Para tercios de octava: cada banda es 10^(1/10) ≈ 1.2589
        indices = np.arange(-30, 15)  # Rango amplio para cubrir 20 Hz - 20 kHz
        bandas = f_ref * (10 ** (indices / 10))
    else:  # base == 2
        # Alternativa con base 2: f_c = f_ref × 2^(x/3)
        indices = np.arange(-18, 11)
        bandas = f_ref * (2 ** (indices / 3))
    
    # Filtrar bandas dentro del rango solicitado
    bandas = bandas[(bandas >= f_min) & (bandas <= f_max)]
    
    # Redondear a valores nominales estándar
    bandas_nominales = np.array([
        20, 25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630,
        800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000,
        12500, 16000, 20000
    ])
    
    # Seleccionar solo las bandas nominales que están en el rango calculado
    mask = (bandas_nominales >= bandas.min() * 0.9) & (bandas_nominales <= bandas.max() * 1.1)
    
    return bandas_nominales[mask]


def diseñar_banco_filtros(bandas_octava, fs=44100, orden=4, usar_sos=True, fir_graves=False):
    """
    Diseña un banco de filtros pasa-banda Butterworth.
    
    Los filtros IIR Butterworth presentan respuesta en magnitud suavemente
    monótona sin ondulaciones, ideal para análisis espectral de recintos.
    
    Parámetros
    ----------
    bandas_octava : array-like
        Frecuencias centrales de las bandas (Hz).
        Ejemplo: [63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
    fs : int
        Frecuencia de muestreo (Hz). Default: 44100
    orden : int
        Orden del filtro Butterworth. Default: 4
    usar_sos : bool
        Si True, usa Second-Order Sections (más estable numéricamente).
        Recomendado para graves (<125 Hz). Default: True
    fir_graves : bool
        Si True, usa filtros FIR para bandas <100 Hz (fase lineal, más estable).
        Default: False
    
    Retorna
    -------
    filtros : list of dict
        Lista de diccionarios con:
        - 'tipo': 'sos', 'ba', o 'fir'
        - 'coef': coeficientes (sos, (b,a), o h)
        - 'fc': frecuencia central
    fc_bandas : numpy.ndarray
        Frecuencias centrales efectivas de cada banda
    
    Notas
    -----
    - Si alguna banda supera fs/2 (Nyquist), automáticamente cambia a fs=48000 Hz
    - Las frecuencias normalizadas (wn) se recalculan con el fs efectivo
    - Mantiene compatibilidad con output='sos' de scipy.signal.butter
    
    Ejemplo
    -------
    >>> # Usando tercios de octava (recomendado)
    >>> from funciones.filtros import generar_bandas_tercios_octava
    >>> bandas = generar_bandas_tercios_octava(f_min=63, f_max=16000)
    >>> filtros, fc = diseñar_banco_filtros(bandas, fs=44100, orden=4, usar_sos=True)
    >>> # ⚠️  AVISO: Cambiando automáticamente de fs=44100 Hz a fs=48000 Hz
    >>> 
    >>> # Bandas personalizadas
    >>> bandas_custom = [100, 200, 400, 800, 1600, 3200, 6400]
    >>> filtros, fc = diseñar_banco_filtros(bandas_custom, fs=44100, usar_sos=True)
    >>> 
    >>> # Enfoque mixto para graves problemáticas
    >>> filtros, fc = diseñar_banco_filtros(bandas, fs=48000, fir_graves=True)
    """
    bandas_octava = np.asarray(bandas_octava)
    fs_original = fs  # Guardar fs original para comparación
    
    # Verificación automática de Nyquist para todas las bandas
    # Para tercios de octava: f_high = fc * 2^(1/6)
    max_freq_necesaria = np.max(bandas_octava) * (2 ** (1/6))
    if max_freq_necesaria >= fs / 2:
        print(f"\n⚠️  AVISO: Frecuencia máxima requerida ({max_freq_necesaria:.0f} Hz) supera Nyquist (fs/2 = {fs/2:.0f} Hz)")
        print(f"    Cambiando automáticamente de fs={fs} Hz a fs=48000 Hz")
        fs = 48000
        print(f"    Nuevo límite de Nyquist: {fs/2:.0f} Hz\n")
    
    filtros = []
    fc_bandas = []
    
    for fc in bandas_octava:
        # Límites de la banda: fc/2^(1/6) a fc*2^(1/6) (ancho de banda de 1/3 de octava)
        # Para tercios de octava según IEC 61260: factor = 2^(1/6) ≈ 1.122
        factor = 2 ** (1/6)
        f_low = fc / factor
        f_high = fc * factor
        
        # Verificar Nyquist (con margen de seguridad del 5%)
        if f_high >= fs / 2 * 0.95:
            print(f"⚠ Banda {fc} Hz demasiado alta para fs={fs}, omitida")
            continue
        
        # Normalizar frecuencias respecto a frecuencia de Nyquist (recalculado con fs actualizado)
        nyquist = fs / 2
        wn = [f_low / nyquist, f_high / nyquist]
        
        # Decidir tipo de filtro
        if fir_graves and fc < 100:
            # FIR para graves (fase lineal, más estable)
            numtaps = int(4 * fs / f_low)  # Ajustar según fc
            if numtaps > 2048:
                numtaps = 2048  # Limitar complejidad
            h = signal.firwin(numtaps, wn, pass_zero=False, window='hamming')
            
            filtros.append({
                'tipo': 'fir',
                'coef': h,
                'fc': fc
            })
            fc_bandas.append(fc)
            print(f"  FIR: {fc} Hz ({numtaps} taps)")
            
        elif usar_sos:
            # Butterworth en SOS (Second-Order Sections) - MÁS ESTABLE
            sos = signal.butter(orden, wn, btype='band', analog=False, output='sos')
            
            filtros.append({
                'tipo': 'sos',
                'coef': sos,
                'fc': fc
            })
            fc_bandas.append(fc)
            
        else:
            # Butterworth clásico (b, a) - menos estable en graves
            b, a = signal.butter(orden, wn, btype='band', analog=False)
            
            filtros.append({
                'tipo': 'ba',
                'coef': (b, a),
                'fc': fc
            })
            fc_bandas.append(fc)
    
    return filtros, np.array(fc_bandas)


def aplicar_filtro(señal, filtro_dict):
    """
    Aplica un filtro digital a una señal (soporta SOS, b/a, y FIR).
    
    Usa filtfilt para fase cero (evita desfasaje temporal).
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de entrada
    filtro_dict : dict
        Diccionario con 'tipo' y 'coef':
        - tipo='sos': coef es matriz SOS
        - tipo='ba': coef es tupla (b, a)
        - tipo='fir': coef es vector h
    
    Retorna
    -------
    señal_filtrada : numpy.ndarray
        Señal después de aplicar el filtro
    """
    tipo = filtro_dict['tipo']
    coef = filtro_dict['coef']
    
    if tipo == 'sos':
        # Second-Order Sections (más estable)
        señal_filtrada = signal.sosfiltfilt(coef, señal)
        
    elif tipo == 'ba':
        # Forma clásica (b, a)
        b, a = coef
        señal_filtrada = signal.filtfilt(b, a, señal)
        
    elif tipo == 'fir':
        # FIR (fase lineal)
        h = coef
        señal_filtrada = signal.filtfilt(h, [1.0], señal)
        
    else:
        raise ValueError(f"Tipo de filtro desconocido: {tipo}")
    
    return señal_filtrada


def respuesta_frecuencia_filtro(b, a, fs=44100, n_puntos=1024):
    """
    Calcula la respuesta en frecuencia de un filtro.
    
    Parámetros
    ----------
    b, a : numpy.ndarray
        Coeficientes del filtro
    fs : int
        Frecuencia de muestreo
    n_puntos : int
        Número de puntos de frecuencia a calcular
    
    Retorna
    -------
    freqs : numpy.ndarray
        Vector de frecuencias (Hz)
    H_mag : numpy.ndarray
        Magnitud de la respuesta (lineal)
    H_db : numpy.ndarray
        Magnitud en dB
    """
    w, h = signal.freqz(b, a, worN=n_puntos, fs=fs)
    H_mag = np.abs(h)
    H_db = 20 * np.log10(H_mag + 1e-12)
    
    return w, H_mag, H_db


if __name__ == "__main__":
    # Prueba del módulo
    print("Diseñando banco de filtros Butterworth...")
    
    bandas = [250, 500, 1000, 2000, 4000, 8000]
    filtros, fc = diseñar_banco_filtros(bandas, fs=44100, orden=3)
    
    print(f"✓ Banco diseñado: {len(filtros)} filtros")
    print(f"  Frecuencias centrales: {fc}")
