"""
Módulo para entrada/salida de audio: reproducción, grabación y archivos WAV.
"""

import numpy as np
import sounddevice as sd
from scipy.io import wavfile
import time


def listar_dispositivos():
    """
    Lista todos los dispositivos de audio disponibles.
    
    Retorna
    -------
    dispositivos : DeviceList
        Información de dispositivos de audio
    """
    print("Dispositivos de audio disponibles:\n")
    dispositivos = sd.query_devices()
    print(dispositivos)
    print()
    return dispositivos


def reproducir(señal, fs, dispositivo_id=None):
    """
    Reproduce una señal de audio.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a reproducir
    fs : int
        Frecuencia de muestreo en Hz
    dispositivo_id : int, optional
        ID del dispositivo de salida (None = por defecto)
    
    Ejemplo
    -------
    >>> reproducir(ruido_rosa, fs=44100, dispositivo_id=2)
    """
    duracion = len(señal) / fs
    print(f"Reproduciendo {duracion:.1f} segundos...")
    
    try:
        sd.play(señal, samplerate=fs, device=dispositivo_id)
        sd.wait()  # Esperar hasta que termine
        print("✓ Reproducción completada")
    except Exception as e:
        print(f"✗ Error al reproducir: {e}")
        raise


def grabar(duracion, fs=44100, canales=1, dispositivo_id=None):
    """
    Graba audio desde el micrófono.
    
    Parámetros
    ----------
    duracion : float
        Duración de la grabación en segundos
    fs : int
        Frecuencia de muestreo en Hz
    canales : int
        Número de canales (1=mono, 2=estéreo)
    dispositivo_id : int, optional
        ID del dispositivo de entrada (None = por defecto)
    
    Retorna
    -------
    grabacion : numpy.ndarray
        Señal grabada
    fs : int
        Frecuencia de muestreo
    
    Ejemplo
    -------
    >>> grabacion, fs = grabar(duracion=5.0, fs=44100)
    """
    print(f"Grabando {duracion} segundos...")
    print("3... 2... 1... ¡Grabando!")
    
    try:
        grabacion = sd.rec(
            int(duracion * fs),
            samplerate=fs,
            channels=canales,
            device=dispositivo_id,
            dtype='float32'
        )
        sd.wait()
        
        print("✓ Grabación completada")
        
        # Si es mono, aplanar a 1D
        if canales == 1:
            grabacion = grabacion.flatten()
        
        return grabacion, fs
        
    except Exception as e:
        print(f"✗ Error al grabar: {e}")
        raise


def reproducir_y_grabar(señal_salida, fs, 
                        dispositivo_salida=None, 
                        dispositivo_entrada=None,
                        duracion_grabacion=None):
    """
    Reproduce una señal y graba simultáneamente (medición de sala).
    
    Esta es la función clave para medir la respuesta acústica de la sala.
    
    Parámetros
    ----------
    señal_salida : numpy.ndarray
        Señal a reproducir (ej: ruido rosa)
    fs : int
        Frecuencia de muestreo
    dispositivo_salida : int, optional
        ID del parlante
    dispositivo_entrada : int, optional
        ID del micrófono
    duracion_grabacion : float, optional
        Duración de grabación (None = usar duración de señal_salida)
    
    Retorna
    -------
    grabacion : numpy.ndarray
        Señal grabada
    fs : int
        Frecuencia de muestreo
    
    Ejemplo
    -------
    >>> grabacion, fs = reproducir_y_grabar(ruido_rosa, fs=44100)
    """
    if duracion_grabacion is None:
        duracion_grabacion = len(señal_salida) / fs
    
    print(f"Reproduciendo Y grabando simultáneamente ({duracion_grabacion:.1f}s)...")
    print("Mantén silencio durante la medición...")
    
    # Countdown
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    print("¡MIDIENDO!")
    
    try:
        # Reproducir y grabar simultáneamente
        grabacion = sd.playrec(
            señal_salida,
            samplerate=fs,
            channels=1,
            device=(dispositivo_entrada, dispositivo_salida),
            dtype='float32'
        )
        sd.wait()
        
        print("✓ Medición completada")
        
        return grabacion.flatten(), fs
        
    except Exception as e:
        print(f"✗ Error durante la medición: {e}")
        raise


def guardar_wav(nombre_archivo, señal, fs):
    """
    Guarda señal de audio en formato WAV.
    
    Parámetros
    ----------
    nombre_archivo : str
        Ruta del archivo .wav
    señal : numpy.ndarray
        Señal de audio
    fs : int
        Frecuencia de muestreo
    
    Ejemplo
    -------
    >>> guardar_wav('data/ruido_rosa.wav', ruido, fs=44100)
    """
    # Normalizar y convertir a int16
    señal_norm = señal / np.max(np.abs(señal))
    señal_int16 = np.int16(señal_norm * 32767)
    
    try:
        wavfile.write(nombre_archivo, fs, señal_int16)
        print(f"✓ Guardado: {nombre_archivo}")
    except Exception as e:
        print(f"✗ Error al guardar: {e}")
        raise


def cargar_wav(nombre_archivo):
    """
    Carga señal de audio desde archivo WAV.
    
    Parámetros
    ----------
    nombre_archivo : str
        Ruta del archivo .wav
    
    Retorna
    -------
    señal : numpy.ndarray
        Señal de audio (normalizada -1 a 1)
    fs : int
        Frecuencia de muestreo
    
    Ejemplo
    -------
    >>> señal, fs = cargar_wav('data/grabacion.wav')
    """
    try:
        fs, señal = wavfile.read(nombre_archivo)
        
        # Convertir a float y normalizar
        if señal.dtype == np.int16:
            señal = señal.astype(np.float32) / 32768.0
        elif señal.dtype == np.int32:
            señal = señal.astype(np.float32) / 2147483648.0
        else:
            señal = señal.astype(np.float32)
        
        # Si es estéreo, convertir a mono
        if len(señal.shape) > 1:
            señal = np.mean(señal, axis=1)
        
        print(f"✓ Cargado: {nombre_archivo}")
        print(f"  Duración: {len(señal)/fs:.2f}s @ {fs} Hz")
        
        return señal, fs
        
    except Exception as e:
        print(f"✗ Error al cargar: {e}")
        raise


if __name__ == "__main__":
    # Prueba del módulo
    print("Listando dispositivos...")
    listar_dispositivos()
