# PI discreto por interrupción en el S7-200: lazo flotante y Ts (lab 6, tareas 32, 38 y 40; entregable 42)

## Qué se cargó en el PLC

- **Respaldo previo:** se subió el programa del PLC con STEP 7-Micro/WIN (`programas/gemelo-digital/plc/brazo_gemelo_respaldo.mwp`,
  exportado también como `brazo_gemelo_respaldo.awl`). Comparado con `brazo_gemelo.awl` del repositorio coincide
  instrucción por instrucción; solo cambian los títulos (el PLC no guarda comentarios) y la forma de escribir las
  redes 4 a 7 (Micro/WIN omite `LPS/LPP`, con el mismo efecto).
- **Programa nuevo:** `brazo_gemelo_con_pi.awl` = `brazo_gemelo.awl` sin cambios + la red 14 de MAIN (en el primer
  ciclo: `SMB34 = 25`, `ATCH INT0, 10`, `ENI` y memoria del PI en cero) + la rutina `INT0` de `pi_lazo_flotante.awl`.
  Se importó en un proyecto nuevo (`brazo_gemelo_con_pi.mwp`), compiló con **0 errores** y se descargó **solo el
  bloque de programa** (no el de datos ni el de sistema, para no cambiar la configuración del PLC), con los drivers
  desenergizados.
- Después de la descarga, `probar_plc.py` reconoce el programa (`brazo_gemelo`) y la app se conecta igual que antes.

## Lazo flotante (tarea 40, entregable 42)

`pi_discreto.py flotante --puerto /dev/ttyUSB0` → `lazo_flotante_PLC_20261215_132838.csv`.

La PC escribe b₀ = 1600 y b₁ = −1520 Hz/mm, pone r = 0 e y = −e (error simulado), pide un paso a la vez y compara el
u(k) que publica el PLC (VD1316) con la ecuación de diferencias calculada en Python con la misma aritmética f32.

| Tramo | e simulado | u(k) del PLC | Comentario |
|---|---|---|---|
| k = 0–9 | 1 mm | 1600, 1680, …, 2320 Hz | sube 80 Hz por paso = Ki·Ts (acción integral) |
| k = 10–19 | 0 | 800 Hz constante | la integral queda guardada en u(k−1) |
| k = 50–59 | 20 mm | 5000 Hz | saturación a ±5000 Hz (antiwindup por recorte) |

**Diferencia máxima |u_PLC − u_esperado| en los 60 pasos: 0,0000 Hz → APROBADO.** La rutina del PLC calcula
exactamente la ecuación de diferencias diseñada.

## Período de muestreo Ts (tarea 38, parcial)

Sin osciloscopio, `medir_ts_plc.py` pone la rutina en modo continuo con error cero y cuenta las interrupciones
(contador VW1334) en 11 ventanas de ≈ 5,1 s medidas con el reloj de la PC, mientras la PC lee el PLC por PPI sin parar
(`ts_plc_20261215.txt`):

- **2246 interrupciones en 56,14 s → Ts medio = 24,997 ms** (programado 25 ms; diferencia 0,01 %).
- Cada ventana dio 204 o 205 interrupciones (25,02 / 24,90 ms): la variación es del redondeo de contar enteros
  en ventanas medidas con la latencia de una lectura PPI (≈ 160 ms), no del PLC.
- La comunicación PPI continua no cambia el Ts medio.
- **No medido:** el jitter de cada período individual. Requiere el osciloscopio en Q1.0 (la salida cambia en cada
  interrupción: onda cuadrada de 50 ms). Queda pendiente para cuando haya instrumento.

El PI no mueve el brazo: u(k) solo se publica en memoria. Cerrar el lazo exige medir la posición (sensor).
