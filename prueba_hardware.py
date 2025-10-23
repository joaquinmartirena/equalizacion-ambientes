"""
Script para prueba con hardware real (micrófono y parlante).

Este script te guía paso a paso para:
1. Listar dispositivos de audio disponibles
2. Reproducir ruido rosado por el parlante (Bluetooth/AUX)
3. Grabar con el micrófono (celular o compu)
4. Analizar y ecualizar

Uso: python prueba_hardware.py
"""

import numpy as np
import matplotlib.pyplot as plt
import time
from src.generar_ruido import generar_ruido_rosado_fft
from src.reproducir_grabar import (listar_dispositivos, reproducir_audio, 
                                   grabar_audio, reproducir_y_grabar,
                                   guardar_wav, cargar_wav)
from src.analizar_espectro import calcular_espectro, comparar_espectros
from src.disenar_ecualizador import (diseñar_ecualizador_inverso, 
                                     diseñar_ecualizador_octavas,
                                     aplicar_ecualizador_octavas)
from src.visualizacion import (configurar_estilo_graficos, 
                                graficar_antes_despues)

def main():
    print("=" * 70)
    print("ECUALIZACIÓN DE AMBIENTES - Prueba con Hardware Real")
    print("=" * 70)
    print()
    
    # Parámetros
    fs = 44100
    duracion = 5.0
    
    # PASO 1: Listar dispositivos
    print("\n" + "="*70)
    print("PASO 1: DISPOSITIVOS DE AUDIO DISPONIBLES")
    print("="*70)
    dispositivos = listar_dispositivos()
    print()
    
    input("Presiona ENTER para continuar...")
    
    # PASO 2: Generar ruido rosado
    print("\n" + "="*70)
    print("PASO 2: GENERANDO RUIDO ROSADO")
    print("="*70)
    print(f"Generando señal de prueba ({duracion} segundos)...")
    ruido_rosado, fs = generar_ruido_rosado_fft(duracion=duracion, fs=fs, amplitud=0.5)
    guardar_wav('data/ruido_rosado.wav', ruido_rosado, fs)
    print(f"✓ Ruido rosado generado: {len(ruido_rosado)} muestras")
    print("✓ Archivo guardado: data/ruido_rosado.wav")
    print()
    
    input("Presiona ENTER para continuar...")
    
    # PASO 3: Configurar dispositivos
    print("\n" + "="*70)
    print("PASO 3: CONFIGURACIÓN DE HARDWARE")
    print("="*70)
    print("\nOpciones para grabar:")
    print("  1. Automático (usa dispositivos por defecto)")
    print("  2. Manual (especificar IDs de dispositivos)")
    print()
    
    opcion = input("Elige una opción (1 o 2): ").strip()
    
    dispositivo_salida = None
    dispositivo_entrada = None
    
    if opcion == "2":
        print("\nMira la lista de arriba y anota los números (IDs) de:")
        dispositivo_salida = input("  ID del dispositivo de SALIDA (parlante): ").strip()
        dispositivo_entrada = input("  ID del dispositivo de ENTRADA (micrófono): ").strip()
        
        try:
            dispositivo_salida = int(dispositivo_salida) if dispositivo_salida else None
            dispositivo_entrada = int(dispositivo_entrada) if dispositivo_entrada else None
            print(f"\n✓ Configurado: Salida={dispositivo_salida}, Entrada={dispositivo_entrada}")
        except:
            print("✗ Error en los IDs. Usando dispositivos por defecto.")
            dispositivo_salida = None
            dispositivo_entrada = None
    else:
        print("✓ Usando dispositivos por defecto del sistema")
    
    print()
    input("Presiona ENTER para continuar...")
    
    # PASO 4: Prueba de reproducción
    print("\n" + "="*70)
    print("PASO 4: PRUEBA DE REPRODUCCIÓN")
    print("="*70)
    print("\n¡ATENCIÓN! Vamos a reproducir el ruido rosado como prueba.")
    print("Ajusta el volumen de tu parlante a un nivel moderado (50-70%).")
    print()
    
    respuesta = input("¿Listo para probar el parlante? (s/n): ").strip().lower()
    
    if respuesta == 's':
        print("\nReproduciendo ruido rosado (2 segundos)...")
        print("Si no escuchas nada, verifica:")
        print("  - El parlante está encendido y conectado")
        print("  - El volumen está adecuado")
        print("  - Elegiste el dispositivo de salida correcto")
        print()
        
        try:
            reproducir_audio(ruido_rosado[:int(2*fs)], fs, 
                           dispositivo=dispositivo_salida, esperar=True)
            print("✓ Reproducción completada")
        except Exception as e:
            print(f"✗ Error: {e}")
            print("\nSugerencia: Ejecuta el script de nuevo y elige otro dispositivo.")
            return
    
    print()
    input("Presiona ENTER para continuar...")
    
    # PASO 5: Configuración física
    print("\n" + "="*70)
    print("PASO 5: CONFIGURACIÓN FÍSICA")
    print("="*70)
    print("\nPrepara tu setup de la siguiente manera:")
    print()
    print("     🔊 PARLANTE/BOCINA")
    print("        │")
    print("        │  Distancia:")
    print("        │  1-2 metros")
    print("        │")
    print("     🎤 MICRÓFONO")
    print("        (celular o compu)")
    print()
    print("Consejos:")
    print("  ✓ Coloca ambos a la misma altura (altura de oídos)")
    print("  ✓ Apunta el micrófono hacia el parlante")
    print("  ✓ Reduce el ruido externo (cierra ventanas, apaga ventiladores)")
    print("  ✓ Si usas celular como mic, conéctalo a la compu (cable/bluetooth)")
    print("  ✓ Volumen del parlante: 60-70% del máximo")
    print()
    
    input("Presiona ENTER cuando todo esté listo...")
    
    # PASO 6: Grabación
    print("\n" + "="*70)
    print("PASO 6: REPRODUCCIÓN Y GRABACIÓN")
    print("="*70)
    print(f"\nSe va a reproducir el ruido rosado ({duracion} segundos)")
    print("y se grabará SIMULTÁNEAMENTE con el micrófono.")
    print()
    print("¡IMPORTANTE! Durante la grabación:")
    print("  • Mantén silencio")
    print("  • No te muevas")
    print("  • No toques el micrófono")
    print()
    
    respuesta = input("¿Listo para iniciar la medición? (s/n): ").strip().lower()
    
    if respuesta != 's':
        print("\nCancelado. Ejecuta el script de nuevo cuando estés listo.")
        return
    
    print("\nIniciando en...")
    for i in range(3, 0, -1):
        print(f"  {i}...")
        time.sleep(1)
    
    print("\n¡GRABANDO! (mantén silencio)")
    print("-" * 70)
    
    try:
        grabacion, fs_grab = reproducir_y_grabar(
            ruido_rosado,
            fs,
            duracion_grabacion=duracion,
            dispositivo_salida=dispositivo_salida,
            dispositivo_entrada=dispositivo_entrada,
            delay=0.5
        )
        
        print("-" * 70)
        print("✓ ¡Grabación completada exitosamente!")
        print(f"  Muestras grabadas: {len(grabacion)}")
        print(f"  Amplitud máxima: {np.max(np.abs(grabacion)):.3f}")
        
        # Verificar calidad de la grabación
        amp_max = np.max(np.abs(grabacion))
        if amp_max < 0.01:
            print("\n⚠️  ADVERTENCIA: Señal muy débil (casi silencio)")
            print("    Sugerencias:")
            print("    - Aumenta el volumen del parlante")
            print("    - Acerca el micrófono al parlante")
            print("    - Verifica que el micrófono esté funcionando")
        elif amp_max > 0.95:
            print("\n⚠️  ADVERTENCIA: Señal saturada (muy fuerte)")
            print("    Sugerencias:")
            print("    - Reduce el volumen del parlante")
            print("    - Aleja el micrófono del parlante")
        else:
            print("\n✓ Nivel de señal adecuado")
        
        # Guardar grabación
        guardar_wav('data/grabacion_real.wav', grabacion, fs_grab)
        print("✓ Archivo guardado: data/grabacion_real.wav")
        
    except Exception as e:
        print(f"\n✗ Error durante la grabación: {e}")
        print("\nPosibles causas:")
        print("  - Dispositivos de audio incorrectos")
        print("  - Permisos de micrófono denegados")
        print("  - Hardware no compatible")
        print("\nIntenta ejecutar el script de nuevo con opción manual (2)")
        return
    
    print()
    input("Presiona ENTER para continuar con el análisis...")
    
    # PASO 7: Análisis espectral
    print("\n" + "="*70)
    print("PASO 7: ANÁLISIS ESPECTRAL")
    print("="*70)
    print("\nComparando espectro ideal vs. ambiente...")
    
    # Asegurar misma longitud
    longitud_min = min(len(ruido_rosado), len(grabacion))
    ruido_recortado = ruido_rosado[:longitud_min]
    grabacion_recortada = grabacion[:longitud_min]
    
    # Comparar espectros
    freqs, diferencia_db, psd_ref, psd_med = comparar_espectros(
        ruido_recortado, grabacion_recortada, fs
    )
    
    print(f"✓ Análisis completado")
    print(f"  Diferencia máxima: {np.max(diferencia_db):+.1f} dB")
    print(f"  Diferencia mínima: {np.min(diferencia_db):+.1f} dB")
    print(f"  Desviación estándar: {np.std(diferencia_db):.1f} dB")
    
    # Identificar problemas
    print("\nCaracterísticas del ambiente detectadas:")
    mask_graves = (freqs >= 20) & (freqs < 200)
    mask_medios = (freqs >= 200) & (freqs < 2000)
    mask_agudos = (freqs >= 2000) & (freqs < 20000)
    
    if np.any(mask_graves):
        diff_graves = np.mean(diferencia_db[mask_graves])
        print(f"  Graves (20-200 Hz): {diff_graves:+.1f} dB", end="")
        print(" [REALZADOS]" if diff_graves > 2 else " [ATENUADOS]" if diff_graves < -2 else " [OK]")
    
    if np.any(mask_medios):
        diff_medios = np.mean(diferencia_db[mask_medios])
        print(f"  Medios (200-2000 Hz): {diff_medios:+.1f} dB", end="")
        print(" [REALZADOS]" if diff_medios > 2 else " [ATENUADOS]" if diff_medios < -2 else " [OK]")
    
    if np.any(mask_agudos):
        diff_agudos = np.mean(diferencia_db[mask_agudos])
        print(f"  Agudos (2-20 kHz): {diff_agudos:+.1f} dB", end="")
        print(" [REALZADOS]" if diff_agudos > 2 else " [ATENUADOS]" if diff_agudos < -2 else " [OK]")
    
    print()
    input("Presiona ENTER para diseñar el ecualizador...")
    
    # PASO 8: Diseño del ecualizador
    print("\n" + "="*70)
    print("PASO 8: DISEÑO DEL ECUALIZADOR")
    print("="*70)
    print("\nCalculando compensación...")
    
    from analizar_espectro import suavizar_espectro
    diferencia_suavizada = suavizar_espectro(freqs, diferencia_db, factor=20)
    
    frecuencias_eq, ganancias_eq_db = diseñar_ecualizador_inverso(
        freqs, diferencia_suavizada, fs, suavizado=True
    )
    
    print(f"✓ Ecualizador diseñado ({len(frecuencias_eq)} bandas)")
    print("\nGanancias por banda:")
    print("  Frecuencia | Ganancia")
    print("  " + "-"*25)
    for f, g in zip(frecuencias_eq, ganancias_eq_db):
        signo = "+" if g >= 0 else ""
        print(f"    {f:6.0f} Hz | {signo}{g:5.1f} dB")
    
    # Crear banco de filtros
    filtros, ganancias = diseñar_ecualizador_octavas(frecuencias_eq, ganancias_eq_db, fs)
    
    print()
    input("Presiona ENTER para aplicar el ecualizador...")
    
    # PASO 9: Aplicar ecualización
    print("\n" + "="*70)
    print("PASO 9: APLICACIÓN DEL ECUALIZADOR")
    print("="*70)
    print("\nAplicando corrección...")
    
    señal_ecualizada = aplicar_ecualizador_octavas(
        grabacion_recortada, filtros, ganancias
    )
    
    guardar_wav('data/señal_ecualizada_real.wav', señal_ecualizada, fs)
    print("✓ Ecualización aplicada")
    print("✓ Archivo guardado: data/señal_ecualizada_real.wav")
    
    # Calcular mejora
    _, psd_eq = calcular_espectro(señal_ecualizada, fs)
    
    psd_ref_db = 10 * np.log10(psd_ref + 1e-10)
    psd_med_db = 10 * np.log10(psd_med + 1e-10)
    psd_eq_db = 10 * np.log10(psd_eq + 1e-10)
    
    error_antes = np.sqrt(np.mean((psd_med_db - psd_ref_db)**2))
    error_despues = np.sqrt(np.mean((psd_eq_db - psd_ref_db)**2))
    mejora = ((error_antes - error_despues) / error_antes) * 100
    
    print("\nMétricas de mejora:")
    print(f"  Error RMS antes:    {error_antes:.2f} dB")
    print(f"  Error RMS después:  {error_despues:.2f} dB")
    print(f"  Mejora obtenida:    {mejora:+.1f}%")
    
    print()
    input("Presiona ENTER para generar gráficos...")
    
    # PASO 10: Visualización
    print("\n" + "="*70)
    print("PASO 10: GENERACIÓN DE RESULTADOS")
    print("="*70)
    print("\nCreando gráficos...")
    
    configurar_estilo_graficos()
    
    # Normalizar
    max_db = np.max(psd_ref_db)
    psd_ref_db -= max_db
    psd_med_db -= max_db
    psd_eq_db -= max_db
    
    # Gráfico comparativo
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(freqs, psd_ref_db, 'b-', linewidth=2, alpha=0.8, label='Ideal (Ruido Rosado)')
    ax.plot(freqs, psd_med_db, 'r-', linewidth=1.5, alpha=0.7, label='Medido (Tu Ambiente)')
    ax.plot(freqs, psd_eq_db, 'g-', linewidth=1.5, alpha=0.7, label='Ecualizado')
    ax.set_xscale('log')
    ax.set_xlim(20, 20000)
    ax.set_xlabel('Frecuencia (Hz)', fontsize=12)
    ax.set_ylabel('Magnitud (dB)', fontsize=12)
    ax.set_title('Resultado de Ecualización - Medición Real', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, which='both')
    ax.set_ylim(-60, 5)
    plt.tight_layout()
    plt.savefig('resultado_hardware_real.png', dpi=150)
    print("✓ Gráfico guardado: resultado_hardware_real.png")
    
    # Gráfico del ecualizador
    from visualizacion import graficar_ecualizador
    fig2, ax2 = graficar_ecualizador(frecuencias_eq, ganancias_eq_db,
                                     titulo="Ecualizador para Tu Ambiente")
    plt.savefig('ecualizador_hardware_real.png', dpi=150)
    print("✓ Gráfico guardado: ecualizador_hardware_real.png")
    
    # RESUMEN FINAL
    print("\n" + "="*70)
    print("✓ ¡PROCESO COMPLETADO EXITOSAMENTE!")
    print("="*70)
    print("\nArchivos generados:")
    print("  📊 resultado_hardware_real.png - Comparación de espectros")
    print("  📊 ecualizador_hardware_real.png - Curva de ecualización")
    print("  🔊 data/ruido_rosado.wav - Señal de prueba")
    print("  🔊 data/grabacion_real.wav - Tu grabación")
    print("  🔊 data/señal_ecualizada_real.wav - Resultado corregido")
    print()
    print("Para escuchar los resultados:")
    print("  open data/grabacion_real.wav")
    print("  open data/señal_ecualizada_real.wav")
    print()
    print("Para ver los gráficos:")
    print("  open resultado_hardware_real.png")
    print("  open ecualizador_hardware_real.png")
    print()
    print("¡Excelente trabajo! 🎉")
    print("="*70)
    
    # Mostrar gráficos
    plt.show()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✗ Proceso cancelado por el usuario.")
    except Exception as e:
        print(f"\n\n✗ Error inesperado: {e}")
        print("\nSi el error persiste:")
        print("  1. Verifica que los dispositivos estén conectados")
        print("  2. Revisa los permisos de micrófono")
        print("  3. Prueba con dispositivos por defecto (opción 1)")
