# Prueba de estrés en la planta real (lab 8, tarea 61; lab 7, tareas 49 y 54; lab 8, tarea 59)

App del gemelo en modo local con la pasarela Modbus TCP (`gemelo_brazo.py --modo local --modbus`), programa
`brazo_gemelo_con_pi` en el PLC (el PI por interrupción corre en paralelo sin mover el brazo).

    python3 prueba_estres.py --movimientos 20 --modbus 127.0.0.1:5020

Registro: `salida_estres_20261215_134611.txt` y `.csv` (semilla 750703, para repetir la misma secuencia).

| Medida | Resultado |
|---|---|
| Movimientos aceptados | **20 de 20** |
| Errores del PLC | 0 |
| Lecturas sin conexión | 0 |
| Rango recorrido | base −58,6° a +56,1°; carros 16,9 a 159,7 mm; 1000 a 4000 Hz |
| Duración | 157 s (3,1 a 19,5 s por movimiento) |
| Modbus TCP en paralelo (cada 0,2 s) | **777 lecturas, 777 correctas**, 0 sin respuesta, 0 con error; mediana 1,1 ms |
| Pérdida de pasos (medida a mano) | **ninguna visible**: la punta volvió a la misma marca de cinta |

**Pérdida de pasos.** Sin sensor de posición, la cuenta del PLC no la detecta. Antes de la prueba se llevó el brazo a la
pose base 0°, X = Y = 85 mm (17 000 pulsos por carro) y se marcó con cinta la punta de la garra; después de los
20 movimientos se volvió a la misma pose y la punta quedó sobre la marca, sin corrimiento apreciable a simple vista
(resolución de la marca ≈ 1 mm, equivalente a ≈ 200 pulsos). Conclusión: en el rango 1000–4000 Hz no hubo pérdida de
pasos medible.

**Dashboard con datos de la planta** (lab 7, tarea 54): `../lab07_lqr_dashboard_y_rbac/fotos/dashboard_planta_estres_20261215.jpg`,
con la eficiencia homeostática visible (30,30 % en los últimos 7 días; incluye los paros provocados a propósito en
la prueba B) y las series de tiempo de los carros, la base y los trenes de pulsos durante las pruebas.
