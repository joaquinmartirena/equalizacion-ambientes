"""
Tests unitarios para el proyecto de ecualización automática.

Ejecutar con: python -m pytest test_ecualizacion.py -v
o simplemente: python test_ecualizacion.py
"""

import numpy as np
import sys
sys.path.append('src')

from generar_ruido import generar_ruido_rosado, generar_ruido_rosado_fft, verificar_espectro_rosado
from analizar_espectro import calcular_espectro, calcular_fft, comparar_espectros
from disenar_ecualizador import diseñar_ecualizador_octavas, aplicar_ecualizador_octavas


def test_generar_ruido_rosado():
    """Test de generación de ruido rosado."""
    print("\n[TEST] Generación de ruido rosado...")
    
    duracion = 2.0
    fs = 44100
    
    ruido, fs_out = generar_ruido_rosado(duracion, fs)
    
    # Verificaciones
    assert len(ruido) == int(duracion * fs), "Longitud incorrecta"
    assert fs_out == fs, "Frecuencia de muestreo incorrecta"
    assert np.max(np.abs(ruido)) <= 1.0, "Amplitud excede límite"
    assert np.max(np.abs(ruido)) > 0.1, "Señal muy débil"
    
    print("  ✓ Longitud correcta")
    print("  ✓ Amplitud dentro de límites")
    print("  ✓ Test PASSED")


def test_espectro_rosado():
    """Test de verificación del espectro rosado."""
    print("\n[TEST] Verificación de espectro rosado...")
    
    fs = 44100
    ruido, _ = generar_ruido_rosado_fft(duracion=3.0, fs=fs)
    
    # Verificar espectro por octavas
    freqs, energias = verificar_espectro_rosado(ruido, fs, n_octavas=8)
    
    # Las energías por octava deberían ser similares (±3 dB)
    variacion = np.std(energias[:6])  # Primeras 6 octavas
    
    assert variacion < 5.0, f"Variación muy alta: {variacion:.2f} dB"
    
    print(f"  ✓ Variación espectral: {variacion:.2f} dB (esperado < 5 dB)")
    print("  ✓ Test PASSED")


def test_calcular_espectro():
    """Test de cálculo de espectro."""
    print("\n[TEST] Cálculo de espectro...")
    
    # Generar señal de prueba (tono puro)
    fs = 44100
    f0 = 1000  # Hz
    duracion = 1.0
    t = np.linspace(0, duracion, int(fs * duracion))
    señal = np.sin(2 * np.pi * f0 * t)
    
    # Calcular espectro
    freqs, psd = calcular_espectro(señal, fs)
    
    # Encontrar el pico
    idx_max = np.argmax(psd)
    freq_max = freqs[idx_max]
    
    # El pico debe estar cerca de f0
    error_freq = np.abs(freq_max - f0)
    
    assert error_freq < 10, f"Frecuencia detectada incorrecta: {freq_max:.1f} Hz (esperado {f0} Hz)"
    assert len(freqs) == len(psd), "Longitudes inconsistentes"
    
    print(f"  ✓ Frecuencia detectada: {freq_max:.1f} Hz (error: {error_freq:.1f} Hz)")
    print("  ✓ Test PASSED")


def test_calcular_fft():
    """Test de FFT."""
    print("\n[TEST] Cálculo de FFT...")
    
    fs = 44100
    duracion = 0.5
    t = np.linspace(0, duracion, int(fs * duracion))
    
    # Señal con múltiples componentes
    señal = (np.sin(2 * np.pi * 440 * t) +
             0.5 * np.sin(2 * np.pi * 880 * t))
    
    freqs, magnitud, fase = calcular_fft(señal, fs)
    
    # Verificaciones básicas
    assert len(freqs) == len(magnitud) == len(fase), "Longitudes inconsistentes"
    assert freqs[0] == 0, "Primera frecuencia debe ser DC"
    assert freqs[-1] < fs/2, "Frecuencia máxima debe ser menor que Nyquist"
    
    print(f"  ✓ {len(freqs)} puntos de frecuencia calculados")
    print(f"  ✓ Rango: {freqs[0]:.1f} - {freqs[-1]:.1f} Hz")
    print("  ✓ Test PASSED")


def test_comparar_espectros():
    """Test de comparación de espectros."""
    print("\n[TEST] Comparación de espectros...")
    
    fs = 44100
    duracion = 1.0
    t = np.linspace(0, duracion, int(fs * duracion))
    
    # Señal original
    señal1 = np.random.randn(len(t))
    
    # Señal filtrada (simulando ambiente)
    from scipy import signal as sp_signal
    b, a = sp_signal.butter(2, 5000, btype='low', fs=fs)
    señal2 = sp_signal.filtfilt(b, a, señal1)
    
    # Comparar
    freqs, diferencia_db, psd1, psd2 = comparar_espectros(señal1, señal2, fs)
    
    # En frecuencias altas (>5 kHz) debe haber atenuación
    mask_high = freqs > 5000
    if np.any(mask_high):
        diff_high = np.mean(diferencia_db[mask_high])
        assert diff_high < 0, "Debería haber atenuación en altas frecuencias"
        print(f"  ✓ Atenuación detectada en altas frecuencias: {diff_high:.2f} dB")
    
    print("  ✓ Test PASSED")


def test_diseñar_ecualizador():
    """Test de diseño de ecualizador."""
    print("\n[TEST] Diseño de ecualizador...")
    
    fs = 44100
    
    # Definir bandas y ganancias
    frecuencias = np.array([125, 250, 500, 1000, 2000, 4000, 8000])
    ganancias_db = np.array([+3, +2, 0, -2, -3, +1, +2])
    
    # Diseñar
    filtros, ganancias_lin = diseñar_ecualizador_octavas(
        frecuencias, ganancias_db, fs
    )
    
    # Verificaciones
    assert len(filtros) == len(frecuencias), "Número de filtros incorrecto"
    assert len(ganancias_lin) == len(ganancias_db), "Número de ganancias incorrecto"
    
    # Verificar conversión dB -> lineal
    ganancia_esperada = 10 ** (ganancias_db[0] / 20)
    assert np.abs(ganancias_lin[0] - ganancia_esperada) < 0.01, "Conversión dB incorrecta"
    
    print(f"  ✓ {len(filtros)} filtros creados")
    print(f"  ✓ Conversión dB->lineal correcta")
    print("  ✓ Test PASSED")


def test_aplicar_ecualizador():
    """Test de aplicación de ecualizador."""
    print("\n[TEST] Aplicación de ecualizador...")
    
    fs = 44100
    duracion = 2.0
    
    # Generar señal de prueba
    ruido, _ = generar_ruido_rosado(duracion, fs, amplitud=0.3)
    
    # Diseñar ecualizador simple (todo bypass: 0 dB)
    frecuencias = np.array([125, 250, 500, 1000, 2000, 4000, 8000])
    ganancias_db = np.zeros(len(frecuencias))  # Sin cambios
    
    filtros, ganancias = diseñar_ecualizador_octavas(
        frecuencias, ganancias_db, fs
    )
    
    # Aplicar
    señal_ecualizada = aplicar_ecualizador_octavas(ruido, filtros, ganancias)
    
    # Verificaciones
    assert len(señal_ecualizada) == len(ruido), "Longitud alterada"
    assert np.max(np.abs(señal_ecualizada)) <= 1.0, "Clipping detectado"
    
    # Con ganancias 0 dB, la señal debería ser similar a la original
    # (permitimos algo de error por procesamiento)
    diferencia = np.sqrt(np.mean((señal_ecualizada - ruido)**2))
    assert diferencia < 0.5, f"Señal muy alterada con bypass: {diferencia:.3f}"
    
    print(f"  ✓ Longitud preservada: {len(señal_ecualizada)} muestras")
    print(f"  ✓ Sin clipping")
    print(f"  ✓ Diferencia con original (bypass): {diferencia:.3f}")
    print("  ✓ Test PASSED")


def test_integracion_completa():
    """Test de integración del flujo completo."""
    print("\n[TEST] Integración completa...")
    
    fs = 44100
    duracion = 2.0
    
    # 1. Generar ruido rosado
    ruido_rosado, _ = generar_ruido_rosado_fft(duracion, fs)
    print("  ✓ Ruido generado")
    
    # 2. Simular ambiente (filtro paso-bajo)
    from scipy import signal as sp_signal
    b, a = sp_signal.butter(2, 6000, btype='low', fs=fs)
    señal_ambiente = sp_signal.filtfilt(b, a, ruido_rosado)
    print("  ✓ Ambiente simulado")
    
    # 3. Comparar espectros
    freqs, diferencia_db, psd_ref, psd_med = comparar_espectros(
        ruido_rosado, señal_ambiente, fs
    )
    print("  ✓ Espectros comparados")
    
    # 4. Diseñar ecualizador inverso
    from disenar_ecualizador import diseñar_ecualizador_inverso
    fc, ganancias_db = diseñar_ecualizador_inverso(
        freqs, diferencia_db, fs
    )
    print("  ✓ Ecualizador diseñado")
    
    # 5. Crear banco de filtros
    filtros, ganancias = diseñar_ecualizador_octavas(fc, ganancias_db, fs)
    print("  ✓ Banco de filtros creado")
    
    # 6. Aplicar ecualización
    señal_ecualizada = aplicar_ecualizador_octavas(
        señal_ambiente, filtros, ganancias
    )
    print("  ✓ Ecualización aplicada")
    
    # 7. Verificar mejora
    # Calcular espectro de señal ecualizada
    _, psd_eq = calcular_espectro(señal_ecualizada, fs)
    
    # Calcular errores
    psd_ref_db = 10 * np.log10(psd_ref + 1e-10)
    psd_med_db = 10 * np.log10(psd_med + 1e-10)
    psd_eq_db = 10 * np.log10(psd_eq + 1e-10)
    
    error_antes = np.sqrt(np.mean((psd_med_db - psd_ref_db)**2))
    error_despues = np.sqrt(np.mean((psd_eq_db - psd_ref_db)**2))
    
    # Debe haber mejora
    assert error_despues < error_antes, "No hay mejora después de ecualizar"
    
    mejora_porcentual = ((error_antes - error_despues) / error_antes) * 100
    
    print(f"  ✓ Error antes: {error_antes:.2f} dB")
    print(f"  ✓ Error después: {error_despues:.2f} dB")
    print(f"  ✓ Mejora: {mejora_porcentual:.1f}%")
    print("  ✓ Test PASSED")


def run_all_tests():
    """Ejecuta todos los tests."""
    print("=" * 70)
    print("EJECUTANDO TESTS UNITARIOS - Ecualización Automática")
    print("=" * 70)
    
    tests = [
        test_generar_ruido_rosado,
        test_espectro_rosado,
        test_calcular_espectro,
        test_calcular_fft,
        test_comparar_espectros,
        test_diseñar_ecualizador,
        test_aplicar_ecualizador,
        test_integracion_completa
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"  ✗ Test FAILED: {e}")
            failed += 1
        except Exception as e:
            print(f"  ✗ Test ERROR: {e}")
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"RESULTADOS: {passed} passed, {failed} failed")
    print("=" * 70)
    
    if failed == 0:
        print("\n✓ TODOS LOS TESTS PASARON CORRECTAMENTE\n")
    else:
        print(f"\n✗ {failed} TESTS FALLARON\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
