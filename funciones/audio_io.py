"""
Módulo para reproducción y grabación de audio en tiempo real.

Gestiona la entrada/salida de audio usando sounddevice para
mediciones acústicas en salas reales.
"""

import numpy as np
import sounddevice as sd
import time


def listar_dispositivos():
    """
    Lista todos los dispositivos de audio disponibles.
    
    Muestra dispositivos de entrada (micrófonos) y salida (parlantes)
    con sus índices, nombres y canales disponibles.
    
    Retorna
    -------
    dispositivos : list
        Lista de diccionarios con información de cada dispositivo
    """
    print("\n" + "="*70)
    print("                    DISPOSITIVOS DE AUDIO")
    print("="*70)
    
    dispositivos = sd.query_devices()
    
    print("\n🎤 DISPOSITIVOS DE ENTRADA (Micrófonos):")
    print("-" * 70)
    for i, dev in enumerate(dispositivos):
        if dev['max_input_channels'] > 0:
            default = " [DEFAULT]" if i == sd.default.device[0] else ""
            print(f"  [{i}] {dev['name']}{default}")
            print(f"      Canales: {dev['max_input_channels']} | "
                    f"Sample rate: {dev['default_samplerate']:.0f} Hz")
    
    print("\n🔊 DISPOSITIVOS DE SALIDA (Parlantes):")
    print("-" * 70)
    for i, dev in enumerate(dispositivos):
        if dev['max_output_channels'] > 0:
            default = " [DEFAULT]" if i == sd.default.device[1] else ""
            print(f"  [{i}] {dev['name']}{default}")
            print(f"      Canales: {dev['max_output_channels']} | "
                    f"Sample rate: {dev['default_samplerate']:.0f} Hz")
    
    print("="*70)
    return dispositivos


def configurar_dispositivos(input_device=None, output_device=None):
    """
    Configura los dispositivos de entrada/salida a usar.
    
    Parámetros
    ----------
    input_device : int, optional
        Índice del dispositivo de entrada. Si None, usa el default.
    output_device : int, optional
        Índice del dispositivo de salida. Si None, usa el default.
    """
    if input_device is not None:
        sd.default.device[0] = input_device
        print(f"✓ Entrada configurada: dispositivo {input_device}")
    
    if output_device is not None:
        sd.default.device[1] = output_device
        print(f"✓ Salida configurada: dispositivo {output_device}")


def reproducir_audio(señal, fs, volumen=0.7, bloquear=True):
    """
    Reproduce una señal de audio por los parlantes.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a reproducir
    fs : int
        Frecuencia de muestreo (Hz)
    volumen : float
        Nivel de volumen 0.0 a 1.0 (default: 0.7 = 70%)
    bloquear : bool
        Si True, espera a que termine la reproducción (default: True)
    
    Retorna
    -------
    None
    
    Ejemplo
    -------
    >>> ruido = generar_ruido_rosa(duracion=5.0, fs=44100)
    >>> reproducir_audio(ruido, fs=44100, volumen=0.7)
    """
    # Ajustar volumen y normalizar
    señal_normalizada = señal / np.max(np.abs(señal)) * volumen
    
    print(f"\n🔊 Reproduciendo audio...")
    print(f"   • Duración: {len(señal)/fs:.2f} s")
    print(f"   • Frecuencia de muestreo: {fs} Hz")
    print(f"   • Volumen: {volumen*100:.0f}%")
    
    # Reproducir
    sd.play(señal_normalizada, samplerate=fs)
    
    if bloquear:
        sd.wait()  # Esperar a que termine
        print("   ✓ Reproducción completada")


def grabar_audio(duracion, fs, canales=1, dispositivo=None):
    """
    Graba audio desde el micrófono.
    
    Parámetros
    ----------
    duracion : float
        Duración de la grabación en segundos
    fs : int
        Frecuencia de muestreo (Hz)
    canales : int
        Número de canales a grabar (1=mono, 2=estéreo)
    dispositivo : int, optional
        Índice del dispositivo de entrada. Si None, usa el default.
    
    Retorna
    -------
    grabacion : numpy.ndarray
        Señal de audio grabada
    
    Ejemplo
    -------
    >>> audio = grabar_audio(duracion=5.0, fs=44100, canales=1)
    """
    print(f"\n🎤 Grabando audio...")
    print(f"   • Duración: {duracion:.2f} s")
    print(f"   • Frecuencia de muestreo: {fs} Hz")
    print(f"   • Canales: {canales}")
    
    # Grabar
    grabacion = sd.rec(
        int(duracion * fs),
        samplerate=fs,
        channels=canales,
        device=dispositivo,
        dtype='float32'
    )
    
    sd.wait()  # Esperar a que termine
    
    # Convertir a mono si es estéreo
    if canales > 1:
        grabacion = np.mean(grabacion, axis=1)
    else:
        grabacion = grabacion.flatten()
    
    print(f"   ✓ Grabación completada")
    print(f"   • Muestras grabadas: {len(grabacion)}")
    print(f"   • Amplitud: min={np.min(grabacion):.3f}, max={np.max(grabacion):.3f}")
    
    return grabacion


def reproducir_y_grabar_simultaneo(señal, fs, volumen=0.7, retardo_grabacion=0.5):
    """
    Reproduce audio y graba simultáneamente la respuesta del salón.
    
    Esta función es ideal para medir la respuesta acústica de un salón:
    reproduce ruido rosa por los parlantes y graba con el micrófono.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a reproducir (ej: ruido rosa)
    fs : int
        Frecuencia de muestreo (Hz)
    volumen : float
        Nivel de volumen 0.0 a 1.0 (default: 0.7 = 70%)
    retardo_grabacion : float
        Tiempo de retardo antes de iniciar grabación (segundos)
        Ayuda a sincronizar y evitar el "click" inicial
    
    Retorna
    -------
    grabacion : numpy.ndarray
        Señal grabada con la respuesta del salón
    
    Ejemplo
    -------
    >>> ruido = generar_ruido_rosa(duracion=5.0, fs=44100)
    >>> respuesta_salon = reproducir_y_grabar_simultaneo(ruido, fs=44100)
    """
    duracion = len(señal) / fs
    
    # Ajustar volumen y normalizar
    señal_normalizada = señal / np.max(np.abs(señal)) * volumen
    
    print(f"\n🔊🎤 Reproducción y grabación simultánea...")
    print(f"   • Duración: {duracion:.2f} s")
    print(f"   • Frecuencia de muestreo: {fs} Hz")
    print(f"   • Volumen: {volumen*100:.0f}%")
    print(f"   • Retardo inicial: {retardo_grabacion:.1f} s")
    
    # Iniciar grabación
    grabacion = sd.playrec(
        señal_normalizada,
        samplerate=fs,
        channels=1,
        dtype='float32'
    )
    
    sd.wait()  # Esperar a que termine
    
    grabacion = grabacion.flatten()
    
    print(f"   ✓ Proceso completado")
    print(f"   • Muestras grabadas: {len(grabacion)}")
    print(f"   • Amplitud: min={np.min(grabacion):.3f}, max={np.max(grabacion):.3f}")
    
    return grabacion


def ajustar_volumen_automatico(señal, nivel_objetivo=-20):
    """
    Ajusta automáticamente el volumen de una señal.
    
    Normaliza la señal para que su nivel RMS esté cerca del objetivo.
    Útil para evitar clipping o señales muy débiles.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio a ajustar
    nivel_objetivo : float
        Nivel RMS objetivo en dBFS (default: -20 dBFS)
    
    Retorna
    -------
    señal_ajustada : numpy.ndarray
        Señal con volumen ajustado
    ganancia_aplicada : float
        Factor de ganancia aplicado
    
    Ejemplo
    -------
    >>> señal_ajustada, ganancia = ajustar_volumen_automatico(señal)
    """
    # Calcular nivel RMS actual
    rms_actual = np.sqrt(np.mean(señal**2))
    rms_actual_db = 20 * np.log10(rms_actual + 1e-12)
    
    # Calcular ganancia necesaria
    ganancia_db = nivel_objetivo - rms_actual_db
    ganancia = 10 ** (ganancia_db / 20)
    
    # Aplicar ganancia
    señal_ajustada = señal * ganancia
    
    # Limitar a ±1.0 para evitar clipping
    señal_ajustada = np.clip(señal_ajustada, -0.95, 0.95)
    
    print(f"🎚️ Ajuste automático de volumen:")
    print(f"   • Nivel actual: {rms_actual_db:.1f} dBFS")
    print(f"   • Nivel objetivo: {nivel_objetivo:.1f} dBFS")
    print(f"   • Ganancia aplicada: {ganancia_db:+.1f} dB")
    
    return señal_ajustada, ganancia


if __name__ == "__main__":
    # Prueba del módulo
    print("Módulo audio_io - Prueba de dispositivos")
    listar_dispositivos()
