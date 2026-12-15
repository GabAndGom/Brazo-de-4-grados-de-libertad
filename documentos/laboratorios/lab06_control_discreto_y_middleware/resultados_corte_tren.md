# Corte del tren de pulsos ante falla y paro (lab 6, tarea 35) — planta real

Prueba hecha con el brazo, el programa `brazo_gemelo` en el PLC y la app del gemelo en modo local
(`gemelo_brazo.py --modo local --modbus`). En cada caso se mandó desde la PC un movimiento del carro X de 0 a 160 mm a
1000 Hz (5 mm/s) y, a mitad de camino, se provocó la falla. El estado se leyó cada 0,1 s con
`registro_corte_tren.py`, que solo lee `/api/estado` (no manda órdenes); cada fila de los CSV es una lectura.

| Prueba | Archivo | Posición al cortar | ¿Se detuvo? | Cómo lo detecta el PLC | Tiempo | Homing |
|---|---|---|---|---|---|---|
| Pulsador rojo «Stop» (I1.0) | `corte_tren_stop_20261215_1252.csv` | — | **no**: el carro llegó a 160 mm | el programa no usa I1.0 en automático | — | no |
| Pulsador «Reset» (I0.6) | `corte_tren_paro_I06_20261215_1257.csv` | ≈ 88 mm | sí | red 3 «Paro» (flanco de subida de I0.6) | < 0,1 s (misma lectura) | sí |
| Seta de emergencia | `corte_tren_seta_20261215_1302.csv` | ≈ 80 mm | sí, al instante (observado) | no lo detecta: la seta deja al PLC sin energía | inmediato | sí |
| Selector a manual (I0.5) | `corte_tren_selector_20261215_1308.csv` | ≈ 88 mm | sí | red 3 «Paro» (flanco de bajada de I0.5) | < 0,1 s (misma lectura) | sí |
| Cable USB-PPI desconectado | `corte_tren_cable_20261215_1311.csv` | ≈ 81 mm | sí (observado) | watchdog: la PC deja de cambiar el latido | ≈ 2 s (programado; observado a simple vista) | sí |

## Qué se aprendió

1. **El pulsador rojo rotulado «Stop» no detiene un movimiento mandado desde la PC.** Está cableado a I1.0, en
   paralelo con S2 (jog de la base, como figura en el plano del lab 2: «Stop ∥ S2»). El programa `brazo_gemelo` usa
   I1.0 solo en manual (jog de la base). El paro del programa está en I0.6, el pulsador rotulado «Reset».
   Propuesta: agregar I1.0 a la red «Paro» en automático, o rotular los pulsadores según su función real.
2. **I0.6 y el selector cortan el tren en menos de 0,1 s**: en la misma lectura en que cambia la entrada, el PLC ya
   está en reposo, con frecuencia 0 y `error: paro`. Al cortar un tramo a medias el PLC marca la posición como
   incierta y pide homing (red 2 de la subrutina PARO), que es lo correcto sin sensor de posición.
3. **La seta corta la alimentación del PLC**, no solo de los drivers. El paro es por hardware y no depende del
   programa; la app lo ve como pérdida de comunicación («suma de control incorrecta», luego «no responde ningún PLC»)
   durante ≈ 29 s, hasta que se rearma, y no como «emergencia». Al volver la energía hay que hacer homing.
4. **El watchdog funciona**: al desconectar el cable, el carro se detuvo; al reconectar (8 s después) el PLC estaba
   en reposo con `watchdog: true` y `error: watchdog: se perdió la comunicación con la PC`. La app se reconectó
   sola. El tiempo de ≈ 2 s es el programado; con el cable desconectado no hay lecturas que lo midan.
5. Después de cada paro, el inductivo de la base (I0.0) suele quedar en 0 aunque la base no gire: el brazo se inclina
   y queda fuera del alcance del sensor (mecánico). El homing posterior lo encontró en 1,4–2 s en todos los casos.

Movimientos posteriores: homing desde la app después de cada paro (5–5,5 s cada uno, sin incidentes).
