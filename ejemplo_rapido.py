"""
Script de ejemplo rápido para ecualización de ambientes.

Uso: python ejemplo_rapido.py
"""

import numpy as np
import matplotlib.pyplot as plt
from src.generar_ruido import generar_ruido_rosado_fft
from src.analizar_espectro import calcular_espectro, comparar_espectros
from src.disenar_ecualizador import (diseñar_ecualizador_inverso, diseñar_ecualizador_octavas,aplicar_ecualizador_octavas)
from src.visualizacion import (configurar_estilo_graficos, graficar_espectro,graficar_ecualizador, graficar_antes_despues)
from src.reproducir_grabar import guardar_wav, cargar_wav

def main():
    """Función principal del script de ejemplo."""
    
    print("=" * 70)
    print("ECUALIZACIÓN AUTOMÁTICA DE AMBIENTES - Ejemplo Rápido")
    print("=" * 70)
    
    # Parámetros
    fs = 44100
    duracion = 5.0
    
    # 1. Generar ruido rosado
    print("\n[1/5] Generando ruido rosado...")
    ruido_rosado, fs = generar_ruido_rosado_fft(duracion=duracion, fs=fs)
    guardar_wav('data/ruido_rosado.wav', ruido_rosado, fs)
    print(f"      ✓ {len(ruido_rosado)} muestras generadas")
    
    # 2. Simular respuesta del ambiente (para demo)
    print("\n[2/5] Simulando respuesta del ambiente...")
    # Simular una sala con énfasis en graves y atenuación en agudos
    from scipy import signal
    
    # Filtro paso-bajo para simular absorción de agudos
    b_low, a_low = signal.butter(2, 8000, btype='low', fs=fs)
    señal_amb = signal.filtfilt(b_low, a_low, ruido_rosado)
    
    # Añadir resonancia en 250 Hz
    b_peak, a_peak = signal.iirpeak(250, Q=2, fs=fs)
    señal_amb = signal.filtfilt(b_peak, a_peak, señal_amb)
    
    # Añadir un poco de ruido
    señal_amb = señal_amb + 0.02 * np.random.randn(len(señal_amb))
    
    guardar_wav('data/grabacion_simulada.wav', señal_amb, fs)
    print("      ✓ Ambiente simulado (absorción de agudos + resonancia 250 Hz)")
    
    # 3. Análisis espectral
    print("\n[3/5] Analizando diferencia espectral...")
    freqs, diferencia_db, psd_ref, psd_med = comparar_espectros(
        ruido_rosado, señal_amb, fs
    )
    print(f"      ✓ Diferencia max: {np.max(diferencia_db):.1f} dB")
    print(f"      ✓ Diferencia min: {np.min(diferencia_db):.1f} dB")
    
    # 4. Diseñar ecualizador
    print("\n[4/5] Diseñando ecualizador compensador...")
    frecuencias_eq, ganancias_eq_db = diseñar_ecualizador_inverso(
        freqs, diferencia_db, fs, suavizado=True
    )
    filtros, ganancias = diseñar_ecualizador_octavas(
        frecuencias_eq, ganancias_eq_db, fs
    )
    print(f"      ✓ Ecualizador de {len(filtros)} bandas creado")
    print("\n      Ganancias por banda:")
    for f, g in zip(frecuencias_eq, ganancias_eq_db):
        print(f"        {f:6.0f} Hz: {g:+6.2f} dB")
    
    # 5. Aplicar ecualización
    print("\n[5/5] Aplicando ecualización...")
    señal_ecualizada = aplicar_ecualizador_octavas(señal_amb, filtros, ganancias)
    guardar_wav('data/señal_ecualizada.wav', señal_ecualizada, fs)
    
    # Calcular mejora
    freqs_eq, psd_eq = calcular_espectro(señal_ecualizada, fs)
    psd_ref_db = 10 * np.log10(psd_ref + 1e-10)
    psd_med_db = 10 * np.log10(psd_med + 1e-10)
    psd_eq_db = 10 * np.log10(psd_eq + 1e-10)
    
    max_db = np.max(psd_ref_db)
    error_antes = np.sqrt(np.mean((psd_med_db - psd_ref_db)**2))
    error_despues = np.sqrt(np.mean((psd_eq_db - psd_ref_db)**2))
    mejora = ((error_antes - error_despues) / error_antes) * 100
    
    print(f"      ✓ Error RMS antes: {error_antes:.2f} dB")
    print(f"      ✓ Error RMS después: {error_despues:.2f} dB")
    print(f"      ✓ Mejora: {mejora:.1f}%")
    
    # Visualización
    print("\n[*] Generando gráficos...")
    configurar_estilo_graficos()
    
    # Gráfico 1: Espectros comparados
    psd_ref_db -= max_db
    psd_med_db -= max_db
    psd_eq_db -= max_db
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(freqs, psd_ref_db, 'b-', linewidth=2, alpha=0.8, label='Ideal')
    ax.plot(freqs, psd_med_db, 'r-', linewidth=1.5, alpha=0.7, label='Ambiente')
    ax.plot(freqs_eq, psd_eq_db, 'g-', linewidth=1.5, alpha=0.7, label='Ecualizado')
    ax.set_xscale('log')
    ax.set_xlim(20, 20000)
    ax.set_xlabel('Frecuencia (Hz)')
    ax.set_ylabel('Magnitud (dB)')
    ax.set_title('Resultado de Ecualización Automática')
    ax.legend()
    ax.grid(True, alpha=0.3, which='both')
    ax.set_ylim(-60, 5)
    plt.tight_layout()
    plt.savefig('resultado_ecualizacion.png', dpi=150)
    print("      ✓ Gráfico guardado: resultado_ecualizacion.png")
    
    # Gráfico 2: Curva del ecualizador
    from src.visualizacion import graficar_ecualizador
    fig2, ax2 = graficar_ecualizador(frecuencias_eq, ganancias_eq_db,
                                    titulo="Ecualizador Diseñado")
    plt.savefig('curva_ecualizador.png', dpi=150)
    print("      ✓ Gráfico guardado: curva_ecualizador.png")
    
    print("\n" + "=" * 70)
    print("✓ PROCESO COMPLETADO")
    print("=" * 70)
    print("\nArchivos generados:")
    print("  - data/ruido_rosado.wav")
    print("  - data/grabacion_simulada.wav")
    print("  - data/señal_ecualizada.wav")
    print("  - resultado_ecualizacion.png")
    print("  - curva_ecualizador.png")
    print("\n¡Listo! Abre las imágenes para ver los resultados.")
    
    # Mostrar gráficos
    plt.show()


if __name__ == "__main__":
    main()
