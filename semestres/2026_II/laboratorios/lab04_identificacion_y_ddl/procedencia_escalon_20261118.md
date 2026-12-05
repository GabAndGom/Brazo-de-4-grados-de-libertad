# Procedencia de los registros de escalón · eje X

El equipo confirma que las cuatro corridas del **18/11/2026** se hicieron con el brazo físico. Sus nombres y cabeceras originales dicen `SIMULADO` / `PLC SIMULADO`. Se conservan como se registraron. La confirmación del equipo documenta la procedencia declarada; todavía falta contrastar el modo de adquisición con un registro, foto o video de la sesión. No se ha determinado la causa del rótulo.

| Frecuencia (Hz) | Archivo original | Filas | Mediana entre filas (ms) | Primera bandera de movimiento (s) | Duración por bandera (s) |
|---:|---|---:|---:|---:|---:|
| 1000 | `escalon_X_1000Hz_SIMULADO_20261118_222823.csv` | 1525 | 23 | 0,027 | 34,008 |
| 2000 | `escalon_X_2000Hz_SIMULADO_20261118_222849.csv` | 771 | 23 | 0,050 | 17,012 |
| 3000 | `escalon_X_3000Hz_SIMULADO_20261118_222910.csv` | 522 | 23 | 0,027 | 11,342 |
| 4000 | `escalon_X_4000Hz_SIMULADO_20261118_222928.csv` | 395 | 23 | 0,027 | 8,514 |

En los cuatro CSV el conteo final es 34 000 pulsos, equivalente a 170 mm con la conversión nominal de 200 pulsos/mm. La posición se deriva del conteo. La primera bandera de movimiento es un tiempo registrado en la telemetría. El intervalo de 23 ms entre filas difiere de los 155 ms informados para una lectura PPI y no permite confirmar la cadencia efectiva del PLC ni el retardo mecánico.

- [Datos del 18/11](datos/) y análisis en la sección 3.3 del informe IV.
- [Datos sintéticos](datos/sintetico/): ejemplo generado con el modelo, documentado por separado en la sección 3.5.
- [Movimientos del 28/11](datos/tramos_PLANTA_20261128.csv): 26 tramos de operación normal, documentados en la sección 3.4.
- El ajuste NRMSE de Simulink del informe V compara contra el conteo de los cuatro registros del 18/11. La fidelidad contra una medición independiente sigue pendiente.
