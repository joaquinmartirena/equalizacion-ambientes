"""
Módulo para visualización de resultados: espectros, ecualizadores, comparaciones.
"""

import numpy as np
import matplotlib.pyplot as plt


def configurar_estilo():
    """Configura el estilo de las gráficas."""
    plt.style.use('seaborn-v0_8-darkgrid')
    plt.rcParams['figure.figsize'] = (12, 6)
    plt.rcParams['font.size'] = 10


def graficar_señal_temporal(señal, fs, titulo="Señal de Audio", duracion_max=1.0):
    """
    Grafica la forma de onda en el dominio temporal.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio
    fs : int
        Frecuencia de muestreo
    titulo : str
        Título de la gráfica
    duracion_max : float
        Duración máxima a mostrar (segundos)
    """
    configurar_estilo()
    
    # Limitar duración para visualización
    n_muestras = min(len(señal), int(duracion_max * fs))
    tiempo = np.arange(n_muestras) / fs
    
    plt.figure(figsize=(12, 4))
    plt.plot(tiempo, señal[:n_muestras], linewidth=0.5)
    plt.xlabel('Tiempo (s)')
    plt.ylabel('Amplitud')
    plt.title(titulo)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def graficar_espectro(frecuencias, magnitud_db, titulo="Espectro de Potencia"):
    """
    Grafica el espectro de frecuencia.
    
    Parámetros
    ----------
    frecuencias : numpy.ndarray
        Vector de frecuencias (Hz)
    magnitud_db : numpy.ndarray
        Magnitud en dB
    titulo : str
        Título de la gráfica
    """
    configurar_estilo()
    
    plt.figure(figsize=(12, 6))
    plt.semilogx(frecuencias, magnitud_db, linewidth=1.5)
    plt.xlabel('Frecuencia (Hz)')
    plt.ylabel('Magnitud (dB)')
    plt.title(titulo)
    plt.grid(True, which='both', alpha=0.3)
    plt.xlim([20, 20000])
    
    # Marcas en frecuencias estándar
    freq_ticks = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000]
    plt.xticks(freq_ticks, [str(f) if f < 1000 else f"{f//1000}k" for f in freq_ticks])
    
    plt.tight_layout()
    plt.show()


def graficar_comparacion_espectros(frecuencias, espectro1_db, espectro2_db,label1="Original", label2="Medido", titulo="Comparación Espectral"):
    """
    Grafica dos espectros superpuestos para comparación.
    
    Parámetros
    ----------
    frecuencias : numpy.ndarray
        Vector de frecuencias
    espectro1_db, espectro2_db : numpy.ndarray
        Magnitudes en dB
    label1, label2 : str
        Etiquetas de cada espectro
    titulo : str
        Título de la gráfica
    """
    configurar_estilo()
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    
    # Subplot 1: Espectros superpuestos
    ax1.semilogx(frecuencias, espectro1_db, label=label1, linewidth=2, alpha=0.8)
    ax1.semilogx(frecuencias, espectro2_db, label=label2, linewidth=2, alpha=0.8)
    ax1.set_xlabel('Frecuencia (Hz)')
    ax1.set_ylabel('Magnitud (dB)')
    ax1.set_title(titulo)
    ax1.legend()
    ax1.grid(True, which='both', alpha=0.3)
    ax1.set_xlim([20, 20000])
    
    # Subplot 2: Diferencia (respuesta de la sala)
    diferencia = espectro2_db - espectro1_db
    ax2.semilogx(frecuencias, diferencia, color='red', linewidth=2)
    ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5)
    ax2.set_xlabel('Frecuencia (Hz)')
    ax2.set_ylabel('Diferencia (dB)')
    ax2.set_title('Respuesta de la Sala (Diferencia)')
    ax2.grid(True, which='both', alpha=0.3)
    ax2.set_xlim([20, 20000])
    
    plt.tight_layout()
    plt.show()


def graficar_ecualizador_octavas(fc_octavas, ganancias_db, titulo="Ecualizador Gráfico"):
    """
    Grafica el ecualizador en formato de barras (estilo gráfico).
    
    Parámetros
    ----------
    fc_octavas : array-like
        Frecuencias centrales de octava
    ganancias_db : array-like
        Ganancia en cada banda (dB)
    titulo : str
        Título de la gráfica
    """
    configurar_estilo()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Colores según ganancia
    colores = ['green' if g > 0 else 'red' if g < 0 else 'gray' for g in ganancias_db]
    
    # Barras
    x_pos = np.arange(len(fc_octavas))
    bars = ax.bar(x_pos, ganancias_db, color=colores, alpha=0.7, edgecolor='black')
    
    # Etiquetas de frecuencia
    labels = [f"{int(fc)} Hz" if fc < 1000 else f"{fc/1000:.0f}k Hz" for fc in fc_octavas]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=45, ha='right')
    
    # Línea de referencia en 0 dB
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    
    # Etiquetas
    ax.set_xlabel('Banda de Frecuencia')
    ax.set_ylabel('Ganancia (dB)')
    ax.set_title(titulo)
    ax.grid(True, axis='y', alpha=0.3)
    
    # Valores sobre barras
    for bar, ganancia in zip(bars, ganancias_db):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{ganancia:+.1f}',
                ha='center', va='bottom' if height > 0 else 'top',
                fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.show()


def graficar_respuesta_ecualizador(frecuencias, magnitud_db, titulo="Respuesta del Ecualizador"):
    """
    Grafica la respuesta en frecuencia del ecualizador.
    
    Parámetros
    ----------
    frecuencias : numpy.ndarray
        Vector de frecuencias
    magnitud_db : numpy.ndarray
        Magnitud de la respuesta (dB)
    titulo : str
        Título de la gráfica
    """
    configurar_estilo()
    
    plt.figure(figsize=(12, 6))
    plt.semilogx(frecuencias, magnitud_db, linewidth=2, color='blue')
    plt.axhline(y=0, color='black', linestyle='--', alpha=0.5)
    plt.xlabel('Frecuencia (Hz)')
    plt.ylabel('Magnitud (dB)')
    plt.title(titulo)
    plt.grid(True, which='both', alpha=0.3)
    plt.xlim([20, 20000])
    plt.ylim([np.min(magnitud_db) - 5, np.max(magnitud_db) + 5])
    
    # Marcas de frecuencia
    freq_ticks = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000]
    plt.xticks(freq_ticks, [str(f) if f < 1000 else f"{f//1000}k" for f in freq_ticks])
    
    plt.tight_layout()
    plt.show()


def informe_visual_completo(ruido_original, ruido_grabado, audio_ecualizado, fs, fc_octavas, ganancias_db, freqs_eq, mag_eq):
    """
    Genera un informe visual completo con todas las gráficas.
    
    Parámetros
    ----------
    ruido_original : numpy.ndarray
        Ruido rosa original
    ruido_grabado : numpy.ndarray
        Ruido grabado en sala
    audio_ecualizado : numpy.ndarray
        Audio procesado
    fs : int
        Frecuencia de muestreo
    fc_octavas : array
        Frecuencias de octava
    ganancias_db : array
        Ganancias del ecualizador
    freqs_eq, mag_eq : arrays
        Respuesta del ecualizador
    """
    configurar_estilo()
    
    fig = plt.figure(figsize=(16, 12))
    
    # 1. Formas de onda
    ax1 = plt.subplot(3, 2, 1)
    n_samples = min(len(ruido_original), int(0.5 * fs))
    t = np.arange(n_samples) / fs
    ax1.plot(t, ruido_original[:n_samples], linewidth=0.5)
    ax1.set_title('1. Ruido Rosa Original')
    ax1.set_xlabel('Tiempo (s)')
    ax1.set_ylabel('Amplitud')
    ax1.grid(True, alpha=0.3)
    
    ax2 = plt.subplot(3, 2, 2)
    n_samples = min(len(ruido_grabado), int(0.5 * fs))
    ax2.plot(t[:len(ruido_grabado[:n_samples])], ruido_grabado[:n_samples], linewidth=0.5, color='orange')
    ax2.set_title('2. Ruido Grabado (con Acústica de Sala)')
    ax2.set_xlabel('Tiempo (s)')
    ax2.set_ylabel('Amplitud')
    ax2.grid(True, alpha=0.3)
    
    # 3. Ecualizador gráfico
    ax3 = plt.subplot(3, 2, 3)
    colores = ['green' if g > 0 else 'red' if g < 0 else 'gray' for g in ganancias_db]
    x_pos = np.arange(len(fc_octavas))
    bars = ax3.bar(x_pos, ganancias_db, color=colores, alpha=0.7, edgecolor='black')
    labels = [f"{int(fc)}" if fc < 1000 else f"{fc/1000:.0f}k" for fc in fc_octavas]
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels(labels, rotation=45, ha='right')
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax3.set_title('3. Ajustes del Ecualizador')
    ax3.set_ylabel('Ganancia (dB)')
    ax3.grid(True, axis='y', alpha=0.3)
    
    # 4. Respuesta del ecualizador
    ax4 = plt.subplot(3, 2, 4)
    ax4.semilogx(freqs_eq, mag_eq, linewidth=2, color='blue')
    ax4.axhline(y=0, color='black', linestyle='--', alpha=0.5)
    ax4.set_title('4. Respuesta del Ecualizador')
    ax4.set_xlabel('Frecuencia (Hz)')
    ax4.set_ylabel('Magnitud (dB)')
    ax4.grid(True, which='both', alpha=0.3)
    ax4.set_xlim([20, 20000])
    
    # 5. Audio ecualizado
    ax5 = plt.subplot(3, 2, 5)
    n_samples = min(len(audio_ecualizado), int(0.5 * fs))
    ax5.plot(t[:len(audio_ecualizado[:n_samples])], audio_ecualizado[:n_samples], linewidth=0.5, color='green')
    ax5.set_title('5. Audio Ecualizado')
    ax5.set_xlabel('Tiempo (s)')
    ax5.set_ylabel('Amplitud')
    ax5.grid(True, alpha=0.3)
    
    # 6. Resumen de texto
    ax6 = plt.subplot(3, 2, 6)
    ax6.axis('off')
    
    resumen = f"""
    RESUMEN DE ECUALIZACIÓN
    {'='*40}
    
    Frecuencia de muestreo: {fs} Hz
    Duración ruido original: {len(ruido_original)/fs:.2f} s
    Duración grabación: {len(ruido_grabado)/fs:.2f} s
    
    Bandas de ecualizador: {len(fc_octavas)}
    Ganancia máxima: {np.max(ganancias_db):+.1f} dB
    Ganancia mínima: {np.min(ganancias_db):+.1f} dB
    
    Audio ecualizado: ✓ Listo
    """
    
    ax6.text(0.1, 0.5, resumen, fontsize=11, verticalalignment='center', family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # Prueba del módulo
    print("Probando visualización...")
    
    # Datos de prueba
    fs = 44100
    freqs = np.logspace(np.log10(20), np.log10(20000), 1000)
    magnitud = np.random.randn(len(freqs)) * 5
    
    graficar_espectro(freqs, magnitud, "Espectro de Prueba")
    print("✓ Visualización funcionando")
