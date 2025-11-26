# Sistema de Ecualización Automática en Salón Real

**Proyecto Final Muestreo y Procesamiento Digital - Universidad de Montevideo**

**Joaquín Martirena, Domenico Federico**

## Descripción

Este sistema implementa un método de medición acústica y ecualización automática:

1. Genera ruido rosa de prueba
2. Reproduce y graba simultáneamente en el salón real
3. Filtra la señal en 25 bandas de tercios de octava
4. Calcula potencia en cada banda
5. Calcula ganancias de compensación
6. Aplica ecualización filtrando y sumando bandas con sus ganancias
7. Valida reproduciendo la señal ecualizada y midiendo mejora
