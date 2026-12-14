# Mapa de registros Modbus del brazo XK-JS1-1 (guía 8, tarea 58)

Registros de retención (función 03; también se aceptan con la 04), dirección base **40001** = registro 0.
Los enteros de 32 bits van en dos registros, palabra alta primero. Es el mismo mapa en los dos caminos:

- **Modbus TCP** (implementado y probado con el PLC simulado): pasarela PPI → Modbus TCP de la app,
  [`programas/gemelo-digital/app/modbus.py`](../../../programas/gemelo-digital/app/modbus.py), opción `--modbus`, puerto 5020.
- **Modbus RTU** en el puerto 0 del S7-200 (escrito, sin probar en el PLC):
  [`programas/gemelo-digital/plc/modbus_esclavo_rtu.awl`](../../../programas/gemelo-digital/plc/modbus_esclavo_rtu.awl),
  9600 bit/s, paridad par, esclavo 1, registros desde `VW2000`.

| Registro | Tag ISA | Variable | Unidad / formato | Tipo (guía) | Memoria del PLC (RTU) |
|---|---|---|---|---|---|
| 40001–40002 | ZI-101 | posición de la base | pulsos, int32 | PV | VD2000 ← VD1124 |
| 40003–40004 | ZI-102 | posición del carro X | pulsos, int32 | PV | VD2004 ← VD1128 |
| 40005–40006 | ZI-103 | posición del carro Y | pulsos, int32 | PV | VD2008 ← VD1132 |
| 40007 | SY-100 | frecuencia del tren X/Y | Hz | MV | VW2012 |
| 40008 | SY-101 | frecuencia del tren de la base | Hz | MV | VW2014 |
| 40009 | — | entradas I0.0 … I1.5 (bit 0 = I0.0) | bits | estado | VW2016 ← IB0, IB1 |
| 40010 | — | salidas Q0.0 … Q0.7 (bit 0 = Q0.0) | bits | estado | VW2018 ← QB0 |
| 40011 | ZI-101 | base | 0,1 °, int16 | PV escalada | solo pasarela TCP |
| 40012 | ZI-102 | carro X | 0,1 mm, int16 | PV escalada | solo pasarela TCP |
| 40013 | ZI-103 | carro Y | 0,1 mm, int16 | PV escalada | solo pasarela TCP |
| 40014 | — | estado: bit 0 conectado, 1 referenciado, 2 en movimiento, 3 garra cerrada, 4 automático, 5 error del PLC | bits | estado | solo pasarela TCP |
| 40015 | — | contador de lecturas del PLC (cambia si la pasarela está viva) | cuenta | diagnóstico | solo pasarela TCP |

**Por qué no es 40001 = PV, 40002 = MV, 40003 = DV como en el ejemplo de la guía:** el brazo tiene tres PV y dos MV, y
las posiciones en pulsos (hasta 34 000 en un carro y ±50 000 en la base) no caben siempre en 16 bits con signo,
por eso usan dos registros. El brazo **no tiene DV medible** (no hay sensor de perturbación).

**Solo lectura:** las escrituras (funciones 05, 06, 15, 16) responden con la excepción 01. Nadie puede mover el brazo
desde la red industrial sin pasar por el mando y el watchdog de la app.

**Estadísticas de tramas (tarea 59):** [`salida_modbus_tcp.txt`](salida_modbus_tcp.txt): 1000 lecturas, 0 errores de CRC.
