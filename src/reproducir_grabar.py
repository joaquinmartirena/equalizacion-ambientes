"""
Módulo para reproducción y grabación de señales de audio.

Proporciona funcionalidades para:
- Reproducir señales a través de dispositivos de audio
- Grabar señales desde micrófonos
- Guardar y cargar archivos WAV
"""

import numpy as np
import sounddevice as sd
from scipy.io import wavfile
import time


def listar_dispositivos():
    """
    Lista todos los dispositivos de audio disponibles en el sistema.
    
    Retorna
    -------
    dispositivos : list
        Lista de dispositivos con información de entrada/salida.
    """
    print("Dispositivos de audio disponibles:\n")
    print(sd.query_devices())
    return sd.query_devices()


def reproducir_audio(señal, fs, dispositivo=None, esperar=True):
    """
    Reproduce una señal de audio a través del dispositivo de salida.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a reproducir (mono o estéreo).
    fs : int
        Frecuencia de muestreo en Hz.
    dispositivo : int, optional
        ID del dispositivo de salida (default: dispositivo por defecto).
    esperar : bool, optional
        Si True, espera a que termine la reproducción (default: True).
        
    Ejemplos
    --------
    >>> reproducir_audio(ruido_rosado, fs=44100)
    """
    print(f"Reproduciendo audio ({len(señal)/fs:.2f} segundos a {fs} Hz)...")
    
    try:
        sd.play(señal, samplerate=fs, device=dispositivo)
        
        if esperar:
            sd.wait()  # Esperar hasta que termine la reproducción
            print("Reproducción completada.")
        
    except Exception as e:
        print(f"Error al reproducir audio: {e}")
        raise


def grabar_audio(duracion, fs=44100, canales=1, dispositivo=None):
    """
    Graba audio desde el micrófono.
    
    Parámetros
    ----------
    duracion : float
        Duración de la grabación en segundos.
    fs : int, optional
        Frecuencia de muestreo en Hz (default: 44100 Hz).
    canales : int, optional
        Número de canales a grabar (1=mono, 2=estéreo) (default: 1).
    dispositivo : int, optional
        ID del dispositivo de entrada (default: dispositivo por defecto).
        
    Retorna
    -------
    grabacion : numpy.ndarray
        Señal grabada de forma (n_samples,) si mono o (n_samples, 2) si estéreo.
    fs : int
        Frecuencia de muestreo utilizada.
        
    Ejemplos
    --------
    >>> grabacion, fs = grabar_audio(duracion=5.0, fs=44100, canales=1)
    """
    print(f"Iniciando grabación ({duracion} segundos)...")
    print("3...")
    time.sleep(1)
    print("2...")
    time.sleep(1)
    print("1...")
    time.sleep(1)
    print("¡Grabando!")
    
    try:
        # Grabar audio
        grabacion = sd.rec(
            int(duracion * fs), 
            samplerate=fs, 
            channels=canales,
            device=dispositivo,
            dtype='float32'
        )
        sd.wait()  # Esperar hasta que termine la grabación
        
        print("Grabación completada.")
        
        # Si es mono, aplanar a 1D
        if canales == 1:
            grabacion = grabacion.flatten()
        
        return grabacion, fs
        
    except Exception as e:
        print(f"Error al grabar audio: {e}")
        raise


def reproducir_y_grabar(señal_salida, fs, duracion_grabacion=None, 
                        dispositivo_salida=None, dispositivo_entrada=None,
                        delay=0.5):
    """
    Reproduce una señal y simultáneamente graba la respuesta del ambiente.
    
    Esta función es útil para medir la respuesta acústica de una sala
    reproduciendo un estímulo (ruido rosado) y grabando el resultado.
    
    Parámetros
    ----------
    señal_salida : numpy.ndarray
        Señal a reproducir.
    fs : int
        Frecuencia de muestreo en Hz.
    duracion_grabacion : float, optional
        Duración de la grabación en segundos. Si None, usa la duración de la señal.
    dispositivo_salida : int, optional
        ID del dispositivo de salida.
    dispositivo_entrada : int, optional
        ID del dispositivo de entrada.
    delay : float, optional
        Delay en segundos antes de iniciar (default: 0.5).
        
    Retorna
    -------
    grabacion : numpy.ndarray
        Señal grabada.
    fs : int
        Frecuencia de muestreo.
    """
    if duracion_grabacion is None:
        duracion_grabacion = len(señal_salida) / fs
    
    print(f"Iniciando reproducción y grabación simultánea...")
    print(f"Duración: {duracion_grabacion:.2f} segundos")
    time.sleep(delay)
    
    try:
        # Configurar grabación
        grabacion = sd.playrec(
            señal_salida,
            samplerate=fs,
            channels=1,
            device=(dispositivo_entrada, dispositivo_salida),
            dtype='float32'
        )
        sd.wait()
        
        print("Reproducción y grabación completadas.")
        
        return grabacion.flatten(), fs
        
    except Exception as e:
        print(f"Error en reproducción/grabación simultánea: {e}")
        raise


def guardar_wav(nombre_archivo, señal, fs):
    """
    Guarda una señal de audio en formato WAV.
    
    Parámetros
    ----------
    nombre_archivo : str
        Ruta del archivo a guardar (incluir extensión .wav).
    señal : numpy.ndarray
        Señal de audio a guardar.
    fs : int
        Frecuencia de muestreo en Hz.
        
    Ejemplos
    --------
    >>> guardar_wav("data/ruido_rosado.wav", ruido, fs=44100)
    """
    # Normalizar y convertir a int16
    señal_normalizada = señal / np.max(np.abs(señal))
    señal_int16 = np.int16(señal_normalizada * 32767)
    
    try:
        wavfile.write(nombre_archivo, fs, señal_int16)
        print(f"Archivo guardado: {nombre_archivo}")
    except Exception as e:
        print(f"Error al guardar archivo: {e}")
        raise


def cargar_wav(nombre_archivo):
    """
    Carga una señal de audio desde un archivo WAV.
    
    Parámetros
    ----------
    nombre_archivo : str
        Ruta del archivo a cargar (incluir extensión .wav).
        
    Retorna
    -------
    señal : numpy.ndarray
        Señal de audio cargada (normalizada entre -1 y 1).
    fs : int
        Frecuencia de muestreo en Hz.
        
    Ejemplos
    --------
    >>> señal, fs = cargar_wav("data/grabacion.wav")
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
        
        # Si es estéreo, convertir a mono (promedio de canales)
        if len(señal.shape) > 1:
            señal = np.mean(señal, axis=1)
        
        print(f"Archivo cargado: {nombre_archivo}")
        print(f"  Duración: {len(señal)/fs:.2f} s")
        print(f"  Frecuencia de muestreo: {fs} Hz")
        
        return señal, fs
        
    except Exception as e:
        print(f"Error al cargar archivo: {e}")
        raise


if __name__ == "__main__":
    # Ejemplo de uso
    print("=== Prueba de módulo reproducir_grabar ===\n")
    
    # Listar dispositivos
    listar_dispositivos()
    
    # Generar señal de prueba (tono de 440 Hz)
    fs = 44100
    duracion = 2.0
    t = np.linspace(0, duracion, int(fs * duracion))
    señal_prueba = 0.3 * np.sin(2 * np.pi * 440 * t)
    
    print("\nReproduciendo tono de 440 Hz...")
    reproducir_audio(señal_prueba, fs)
