# Programas del PLC del gemelo digital (S7-200 CPU 224)

| Archivo | Qué es | Estado |
|---|---|---|
| `brazo_gemelo.mwp` / `.awl` | Programa de posicionamiento y vigilancia (watchdog) que usa la app | Cargado en el PLC |
| `pi_lazo_flotante.awl` | PI discreto por interrupción (SMB34 = 25 ms), Laboratorio 6 | Comparado con un emulador. No se cargó ni se probó en el PLC (informe del laboratorio 6) |
| `modbus_esclavo_rtu.awl` | Esclavo Modbus RTU en el puerto 0, Laboratorio 8 | No se probó en el PLC (informe del laboratorio 8) |

El programa original que tenía el PLC está en [`../../plc/ingenieria-inversa/`](../../plc/ingenieria-inversa/).
