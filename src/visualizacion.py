"""
Módulo para visualización de señales, espectros y resultados.

Proporciona funciones para graficar:
- Señales en el dominio temporal
- Espectros en el dominio de la frecuencia
- Comparaciones antes/después
- Respuesta en frecuencia de ecualizadores
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


def configurar_estilo_graficos():
    """
    Configura el estilo general de los gráficos para el proyecto.
    """
    plt.style.use('seaborn-v0_8-darkgrid')
    plt.rcParams['figure.figsize'] = (12, 6)
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.labelsize'] = 11
    plt.rcParams['axes.titlesize'] = 12
    plt.rcParams['xtick.labelsize'] = 9
    plt.rcParams['ytick.labelsize'] = 9
    plt.rcParams['legend.fontsize'] = 10
    plt.rcParams['figure.titlesize'] = 14


def graficar_señal_temporal(señal, fs, titulo="Señal de Audio", tiempo_max=None, color='b'):
    """
    Grafica una señal en el dominio temporal.
    
    Parámetros
    ----------
    señal : numpy.ndarray
        Señal de audio.
    fs : int
        Frecuencia de muestreo en Hz.
    titulo : str, optional
        Título del gráfico.
    tiempo_max : float, optional
        Tiempo máximo a mostrar en segundos. Si None, muestra todo.
    color : str, optional
        Color de la línea (default: 'b').
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    # Vector de tiempo
    t = np.arange(len(señal)) / fs
    
    # Limitar tiempo si se especifica
    if tiempo_max is not None:
        mask = t <= tiempo_max
        t = t[mask]
        señal = señal[mask]
    
    # Crear figura
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(t, señal, color=color, linewidth=0.5, alpha=0.8)
    ax.set_xlabel('Tiempo (s)')
    ax.set_ylabel('Amplitud')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(t[0], t[-1])
    
    plt.tight_layout()
    return fig, ax


def graficar_espectro(freqs, psd, titulo="Espectro de Potencia",
                      escala_log=True, rango_db=60, color='b'):
    """
    Grafica el espectro de potencia de una señal.
    
    Parámetros
    ----------
    freqs : numpy.ndarray
        Vector de frecuencias (Hz).
    psd : numpy.ndarray
        Densidad espectral de potencia.
    titulo : str, optional
        Título del gráfico.
    escala_log : bool, optional
        Si True, usa escala logarítmica en frecuencia (default: True).
    rango_db : float, optional
        Rango dinámico en dB (default: 60).
    color : str, optional
        Color de la línea.
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    # Convertir a dB
    psd_db = 10 * np.log10(psd + 1e-10)
    psd_db = psd_db - np.max(psd_db)  # Normalizar a 0 dB máximo
    
    # Limitar rango dinámico
    psd_db = np.maximum(psd_db, -rango_db)
    
    # Crear figura
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(freqs, psd_db, color=color, linewidth=1.5, alpha=0.8)
    
    if escala_log:
        ax.set_xscale('log')
        ax.set_xlim(20, 20000)
        ax.set_xticks([20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000])
        ax.get_xaxis().set_major_formatter(FuncFormatter(lambda x, p: f'{int(x)}'))
    
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Magnitud (dB)')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3, which='both')
    ax.set_ylim(-rango_db, 5)
    
    plt.tight_layout()
    return fig, ax


def comparar_espectros(freqs, psd1, psd2, labels=['Referencia', 'Medido'],
                      titulo="Comparación de Espectros"):
    """
    Compara dos espectros en un mismo gráfico.
    
    Parámetros
    ----------
    freqs : numpy.ndarray
        Vector de frecuencias.
    psd1, psd2 : numpy.ndarray
        Densidades espectrales de potencia a comparar.
    labels : list of str
        Etiquetas para cada espectro.
    titulo : str
        Título del gráfico.
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    # Convertir a dB
    psd1_db = 10 * np.log10(psd1 + 1e-10)
    psd2_db = 10 * np.log10(psd2 + 1e-10)
    
    # Normalizar al máximo de psd1
    max_db = np.max(psd1_db)
    psd1_db = psd1_db - max_db
    psd2_db = psd2_db - max_db
    
    # Crear figura
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(freqs, psd1_db, color='blue', linewidth=1.5, alpha=0.7, label=labels[0])
    ax.plot(freqs, psd2_db, color='red', linewidth=1.5, alpha=0.7, label=labels[1])
    
    ax.set_xscale('log')
    ax.set_xlim(20, 20000)
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Magnitud (dB)')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3, which='both')
    ax.legend(loc='best')
    ax.set_ylim(-60, 5)
    
    plt.tight_layout()
    return fig, ax


def graficar_diferencia_espectral(freqs, diferencia_db, 
                                  titulo="Diferencia Espectral (Ambiente - Ideal)"):
    """
    Grafica la diferencia entre dos espectros.
    
    Parámetros
    ----------
    freqs : numpy.ndarray
        Vector de frecuencias.
    diferencia_db : numpy.ndarray
        Diferencia espectral en dB.
    titulo : str
        Título del gráfico.
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    fig, ax = plt.subplots(figsize=(12, 5))
    
    # Colorear según sea positivo o negativo
    colores = np.where(diferencia_db >= 0, 'red', 'blue')
    
    # Graficar con barras o línea
    ax.plot(freqs, diferencia_db, color='purple', linewidth=1.5, alpha=0.8)
    ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
    ax.fill_between(freqs, 0, diferencia_db, 
                     where=(diferencia_db >= 0), 
                     color='red', alpha=0.2, label='Realce')
    ax.fill_between(freqs, 0, diferencia_db, 
                     where=(diferencia_db < 0), 
                     color='blue', alpha=0.2, label='Atenuación')
    
    ax.set_xscale('log')
    ax.set_xlim(20, 20000)
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Diferencia (dB)')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3, which='both')
    ax.legend(loc='best')
    ax.set_ylim(-20, 20)
    
    plt.tight_layout()
    return fig, ax


def graficar_ecualizador(frecuencias_centrales, ganancias_db,
                        titulo="Curva del Ecualizador"):
    """
    Grafica la curva de ecualización por bandas.
    
    Parámetros
    ----------
    frecuencias_centrales : numpy.ndarray
        Frecuencias centrales de cada banda.
    ganancias_db : numpy.ndarray
        Ganancias en dB por banda.
    titulo : str
        Título del gráfico.
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    fig, ax = plt.subplots(figsize=(12, 5))
    
    # Graficar como barras
    colores = ['red' if g > 0 else 'blue' for g in ganancias_db]
    ax.bar(range(len(frecuencias_centrales)), ganancias_db, 
           color=colores, alpha=0.6, edgecolor='black')
    
    # También mostrar línea interpolada
    ax.plot(range(len(frecuencias_centrales)), ganancias_db, 
            'o-', color='green', linewidth=2, markersize=8, alpha=0.8)
    
    ax.axhline(y=0, color='black', linestyle='--', linewidth=1)
    ax.set_xticks(range(len(frecuencias_centrales)))
    ax.set_xticklabels([f'{int(f)}' for f in frecuencias_centrales])
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Ganancia (dB)')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_ylim(-18, 18)
    
    plt.tight_layout()
    return fig, ax


def graficar_antes_despues(freqs, psd_antes, psd_despues,
                          titulo="Comparación Antes/Después de Ecualización"):
    """
    Compara espectros antes y después de aplicar ecualización.
    
    Parámetros
    ----------
    freqs : numpy.ndarray
        Vector de frecuencias.
    psd_antes, psd_despues : numpy.ndarray
        Espectros antes y después de ecualizar.
    titulo : str
        Título del gráfico.
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    # Convertir a dB
    psd_antes_db = 10 * np.log10(psd_antes + 1e-10)
    psd_despues_db = 10 * np.log10(psd_despues + 1e-10)
    
    # Normalizar
    max_db = np.max(psd_antes_db)
    psd_antes_db -= max_db
    psd_despues_db -= max_db
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    
    # Subplot 1: Superposición
    ax1.plot(freqs, psd_antes_db, color='red', linewidth=1.5, 
             alpha=0.7, label='Antes (con coloración)')
    ax1.plot(freqs, psd_despues_db, color='green', linewidth=1.5, 
             alpha=0.7, label='Después (ecualizado)')
    ax1.set_xscale('log')
    ax1.set_xlim(20, 20000)
    ax1.set_ylabel('Magnitud (dB)')
    ax1.set_title('Espectros Antes/Después')
    ax1.grid(True, alpha=0.3, which='both')
    ax1.legend(loc='best')
    ax1.set_ylim(-60, 5)
    
    # Subplot 2: Diferencia
    mejora = psd_despues_db - psd_antes_db
    ax2.plot(freqs, mejora, color='purple', linewidth=1.5)
    ax2.axhline(y=0, color='black', linestyle='--', linewidth=1)
    ax2.fill_between(freqs, 0, mejora, alpha=0.3, color='purple')
    ax2.set_xscale('log')
    ax2.set_xlim(20, 20000)
    ax2.set_xlabel('Frecuencia (Hz)')
    ax2.set_ylabel('Mejora (dB)')
    ax2.set_title('Mejora Espectral')
    ax2.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    return fig, (ax1, ax2)


def graficar_respuesta_impulso(h, fs, titulo="Respuesta al Impulso"):
    """
    Grafica la respuesta al impulso de un filtro o sistema.
    
    Parámetros
    ----------
    h : numpy.ndarray
        Respuesta al impulso.
    fs : int
        Frecuencia de muestreo.
    titulo : str
        Título del gráfico.
        
    Retorna
    -------
    fig, ax : matplotlib figure y axes
    """
    t = np.arange(len(h)) / fs * 1000  # En milisegundos
    
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(t, h, color='green', linewidth=1)
    ax.set_xlabel('Tiempo (ms)')
    ax.set_ylabel('Amplitud')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, min(100, t[-1]))  # Mostrar primeros 100 ms
    
    plt.tight_layout()
    return fig, ax


def crear_informe_visual(datos):
    """
    Crea un informe visual completo con múltiples gráficos.
    
    Parámetros
    ----------
    datos : dict
        Diccionario con todas las señales y espectros para graficar.
        Claves esperadas: 'señal_ref', 'señal_med', 'freqs', 'psd_ref', 
        'psd_med', 'diferencia_db', 'fc', 'ganancias_eq', 'psd_final', 'fs'.
        
    Retorna
    -------
    fig : matplotlib figure
    """
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
    
    # 1. Señal temporal original
    ax1 = fig.add_subplot(gs[0, 0])
    t = np.arange(len(datos['señal_ref'])) / datos['fs']
    ax1.plot(t[:min(len(t), int(datos['fs']*0.5))], 
             datos['señal_ref'][:min(len(t), int(datos['fs']*0.5))], 
             'b-', linewidth=0.5)
    ax1.set_title('Señal de Referencia (Ruido Rosado)')
    ax1.set_xlabel('Tiempo (s)')
    ax1.set_ylabel('Amplitud')
    ax1.grid(True, alpha=0.3)
    
    # 2. Señal temporal medida
    ax2 = fig.add_subplot(gs[0, 1])
    t = np.arange(len(datos['señal_med'])) / datos['fs']
    ax2.plot(t[:min(len(t), int(datos['fs']*0.5))], 
             datos['señal_med'][:min(len(t), int(datos['fs']*0.5))], 
             'r-', linewidth=0.5)
    ax2.set_title('Señal Medida (Ambiente)')
    ax2.set_xlabel('Tiempo (s)')
    ax2.set_ylabel('Amplitud')
    ax2.grid(True, alpha=0.3)
    
    # 3. Comparación de espectros
    ax3 = fig.add_subplot(gs[1, :])
    psd_ref_db = 10 * np.log10(datos['psd_ref'] + 1e-10)
    psd_med_db = 10 * np.log10(datos['psd_med'] + 1e-10)
    psd_ref_db -= np.max(psd_ref_db)
    psd_med_db -= np.max(psd_ref_db)
    ax3.plot(datos['freqs'], psd_ref_db, 'b-', label='Ideal (Rosado)', linewidth=1.5)
    ax3.plot(datos['freqs'], psd_med_db, 'r-', label='Medido (Ambiente)', linewidth=1.5)
    ax3.set_xscale('log')
    ax3.set_xlim(20, 20000)
    ax3.set_xlabel('Frecuencia (Hz)')
    ax3.set_ylabel('Magnitud (dB)')
    ax3.set_title('Comparación Espectral')
    ax3.legend()
    ax3.grid(True, alpha=0.3, which='both')
    
    # 4. Curva del ecualizador
    ax4 = fig.add_subplot(gs[2, 0])
    colores = ['red' if g > 0 else 'blue' for g in datos['ganancias_eq']]
    ax4.bar(range(len(datos['fc'])), datos['ganancias_eq'], 
            color=colores, alpha=0.6)
    ax4.plot(range(len(datos['fc'])), datos['ganancias_eq'], 
             'go-', linewidth=2, markersize=6)
    ax4.axhline(y=0, color='black', linestyle='--', linewidth=1)
    ax4.set_xticks(range(len(datos['fc'])))
    ax4.set_xticklabels([f'{int(f)}' for f in datos['fc']], rotation=45)
    ax4.set_xlabel('Frecuencia (Hz)')
    ax4.set_ylabel('Ganancia (dB)')
    ax4.set_title('Ecualizador Diseñado')
    ax4.grid(True, alpha=0.3, axis='y')
    
    # 5. Resultado final
    ax5 = fig.add_subplot(gs[2, 1])
    psd_final_db = 10 * np.log10(datos['psd_final'] + 1e-10)
    psd_final_db -= np.max(psd_ref_db)
    ax5.plot(datos['freqs'], psd_med_db, 'r-', 
             label='Antes', linewidth=1.5, alpha=0.7)
    ax5.plot(datos['freqs'], psd_final_db, 'g-', 
             label='Después', linewidth=1.5, alpha=0.7)
    ax5.set_xscale('log')
    ax5.set_xlim(20, 20000)
    ax5.set_xlabel('Frecuencia (Hz)')
    ax5.set_ylabel('Magnitud (dB)')
    ax5.set_title('Resultado de la Ecualización')
    ax5.legend()
    ax5.grid(True, alpha=0.3, which='both')
    
    return fig


if __name__ == "__main__":
    # Ejemplo de uso
    print("=== Prueba de módulo visualizacion ===\n")
    configurar_estilo_graficos()
    
    # Generar datos de prueba
    fs = 44100
    freqs = np.logspace(np.log10(20), np.log10(20000), 1000)
    psd = 1.0 / freqs  # Espectro rosado ideal
    
    # Graficar
    fig, ax = graficar_espectro(freqs, psd, titulo="Espectro de Prueba")
    plt.show()
