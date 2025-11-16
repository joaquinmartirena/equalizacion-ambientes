# Carpeta de Datos

Esta carpeta almacena los archivos de audio generados durante el proceso de ecualización:

- `ruido_rosa.wav` - Ruido rosa original generado (señal de prueba)
- `señal_salon.wav` - Grabación del ruido rosa reproducido en el salón (respuesta acústica)
- `señal_ecualizada.wav` - Señal pre-compensada con ecualización aplicada
- `señal_final.wav` - Grabación de validación (señal ecualizada reproducida en el salón)

**Nota**: Los archivos se generan automáticamente al ejecutar `main.ipynb`.

## 📊 Flujo de Datos

1. **Generación**: `ruido_rosa.wav` se crea con espectro plano en tercios de octava
2. **Medición**: Se reproduce en el salón y se graba como `señal_salon.wav`
3. **Compensación**: Se calcula ecualización y se aplica, guardando `señal_ecualizada.wav`
4. **Validación**: Se reproduce la señal ecualizada y se graba como `señal_final.wav`

## 🔊 Formato de Audio

- **Sample Rate**: 44100 Hz (o 48000 Hz si es necesario para la banda de 16 kHz)
- **Formato**: WAV (PCM 16-bit)
- **Canales**: 1 (mono)
