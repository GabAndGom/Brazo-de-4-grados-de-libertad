# Sesión en la planta para la Fase III (paso a paso)

Una sola sesión con el brazo, de unos **85 minutos**, para cerrar lo de los laboratorios 6, 7 y 8 que necesita la
planta. Está ordenada de menor a mayor riesgo: primero lo que **no cambia el programa del PLC**, después lo que sí.

| # | Qué | Para qué (guía) | Cambia el PLC | Tiempo |
|---|---|---|---|---|
| A | Telemetría, dashboard en vivo y prueba de estrés con Modbus TCP (**hecho**: `lab08/resultados_estres_planta.md`) | Lab 7 (49, 54), lab 8 (59, 61) | no | ≈ 25 min |
| B | Corte del tren de pulsos ante falla y paro (**hecho**: `lab06/resultados_corte_tren.md`) | Lab 6, tarea 35 | no | ≈ 10 min |
| C | Corriente de los drivers al conmutar (pendiente: falta la pinza) | Lab 7, tarea 51 (auxiliar) | no | ≈ 5 min |
| D | PI por interrupción en lazo flotante, Ts y jitter con osciloscopio (**hecho** salvo el jitter: `lab06/resultados_pi_plc.md`) | Lab 6, tareas 32, 38 y 40; entregable 42 | **sí** | ≈ 30 min |
| E | Esclavo Modbus RTU en el S7-200 (opcional) | Lab 8, tareas 58 y 59 | **sí** | ≈ 15 min |
| F | Certificado RBAC con los roles nuevos (**hecho**: no necesita el brazo) | Lab 7, tarea 52 | no | — |
| G | Guardar y subir todo | Que los datos queden versionados | no | ≈ 5 min |

> **Seguridad (obligatorio):** siempre **dos personas**: una en la PC y otra junto a la **seta de emergencia**,
> mirando el brazo. Nadie con las manos dentro del recorrido mientras haya un movimiento ordenado. Ante ruido raro,
> golpe o motor que vibra sin avanzar: seta. Los movimientos de la prueba de estrés están dentro de los límites
> probados (base ±60°, carros 10–160 mm, 1000–4000 Hz). Los pasos **D** y **E** cambian el programa del PLC:
> se hacen **con los drivers desenergizados** y con el respaldo del programa guardado antes.

![Partes del brazo](img_toma_datos/f1_partes_del_brazo.jpg)

---

## 0. Antes de ir

1. Actualizar el repositorio: `git pull` en la rama `main` (con los PR de la Fase III fusionados).
2. En la PC del laboratorio: **Python 3**, la app del gemelo (`programas/gemelo-digital/app`), PostgreSQL con la base
   `brazo4gdl` y `psycopg` (ya instalados), y la máquina virtual con **STEP 7-Micro/WIN** para los pasos D y E.
3. Llevar: **cable USB-PPI**, **osciloscopio** (auxiliar), **pinza amperimétrica** o multímetro con pinza,
   **multímetro**, cinta de papel y marcador, y el celular para fotos.
4. Para el paso E: la librería **Modbus Protocol** de Micro/WIN instalada en la máquina virtual.

## 1. Conectar y dejar el brazo listo (≈ 5 min)

1. Energizar el tablero. Conectar el cable USB-PPI al **puerto 0** del PLC.
2. Comprobar el enlace **sin mover nada**: `python3 probar_plc.py` (Windows: `Probar conexion PLC.bat`).
   Debe reconocer el programa `brazo_gemelo`.
3. Selector del panel en **automático (I0.5)**.
4. Abrir la app **con la pasarela Modbus TCP**, desde `programas/gemelo-digital/app`:

```bash
python3 gemelo_brazo.py --modo local --modbus
```

5. En la pestaña **Conexión**, marcar **Habilitar el mando** y hacer **homing**.

![Botonera: seta QS y selector QA en Auto](img_toma_datos/f2_botonera.jpg)

## A. Telemetría, dashboard en vivo y prueba de estrés (≈ 25 min)

1. Abrir el **dashboard** desde el menú de la app (o `http://localhost:8050/dashboard`) y dejarlo a la vista:
   las curvas deben moverse con el brazo. **Captura de pantalla** del dashboard con datos de la planta, con el
   indicador de **eficiencia homeostática** visible (lab 7, tarea 54).
2. En otra terminal, desde `documentos/laboratorios/lab08_modbus_api_y_cierre`:

```bash
python3 prueba_estres.py --movimientos 20 --modbus 127.0.0.1:5020
```

   - 20 poses aleatorias a frecuencias aleatorias (1000–4000 Hz), mientras otra parte del script lee la pasarela
     Modbus TCP cada 0,2 s y cuenta tramas correctas y con error.
   - Deja `salida_estres_<fecha>.txt` y `.csv` (sin `_SIMULADO`: si aparece, la app estaba en simulación).
   - **Ctrl+C** detiene la prueba y manda «detener». La seta sigue mandando sobre todo.
3. **Pérdida de pasos** (la única forma de verla sin sensor): antes de la prueba, con la garra en una pose fija
   (por ejemplo base 0°, X 85 mm, Y 85 mm), marcar con cinta dónde queda la punta; al terminar, volver a la misma
   pose y medir cuánto se corrió la punta respecto de la marca. Anotar los milímetros.
4. Fotos: terminal con el resumen, dashboard y la marca de cinta.

## B. Corte del tren de pulsos ante falla y paro (≈ 10 min)

Verifica que la lógica de eventos corta el tren de pulsos (lab 6, tarea 35). En cada caso, mandar desde la app un
movimiento largo del carro X (0 → 170 mm a 1000 Hz) y, a mitad de camino:

| Prueba | Qué hacer | Qué debe pasar |
|---|---|---|
| Botón **Stop** (I0.6) | pulsarlo | el carro se detiene (red «Paro» del programa); la app lo muestra |
| **Seta** de emergencia | pulsarla (después rearmarla) | se corta todo; la app avisa; hace falta homing |
| Selector a **manual** (I0.5) | pasar QA a manual | el cambio de selector también es paro y el PLC deja de aceptar órdenes de la PC |
| **Cable** desconectado | desconectar el USB-PPI | el watchdog del PLC detiene el movimiento: el latido de la PC debe cambiar cada 2 s |

Anotar en una tabla qué pasó en cada una y si hizo falta homing. Video corto con el celular de la seta.

## C. Corriente de los drivers al conmutar (≈ 5 min, auxiliar)

Con la pinza en la alimentación de los drivers (24–48 V DC), repetir dos o tres movimientos de la prueba de estrés,
con cambios bruscos de frecuencia (1000 → 4000 Hz). Anotar la corriente máxima y compararla con la nominal del driver
y del motor (2M542: hasta 4,2 A; NEMA 23 57J1854-828: 2,8 A). No debe superar la nominal.

## D. PI por interrupción en lazo flotante (≈ 30 min, cambia el programa del PLC)

Implementa la rutina de interrupción con la ecuación de diferencias (lab 6, entregable 42) y la prueba que pide el
docente antes de conectar el actuador (tarea 40). **El PI no mueve el brazo**: calcula u(k) y lo publica en memoria.

1. **Respaldo del programa actual:** en Micro/WIN, *Subir* (Upload) el programa del PLC y guardarlo como
   `brazo_gemelo_respaldo.mwp`. Sin este archivo no se sigue.
2. **Desenergizar los drivers** (su breaker o fuente). El PLC sigue energizado.
3. Comprobar con el multímetro que **Q1.0 no tiene carga** (en el plano v2.0 figura libre: SUPUESTO).
4. Abrir `programas/gemelo-digital/plc/brazo_gemelo.mwp`, *Archivo → Importar*
   `programas/gemelo-digital/plc/pi_lazo_flotante.awl`, copiar la red «Arranque de la interrupción» al final de MAIN,
   compilar y **descargar** (el PLC pasa a STOP y vuelve a RUN). Guardar el proyecto.
5. **Cerrar la app** (el puerto lo usa la prueba) y, desde `documentos/laboratorios/lab06_control_discreto_y_middleware`:

```bash
python3 pi_discreto.py flotante --puerto /dev/ttyUSB0
```

   (Windows: `--puerto COM3`). Ejecuta 60 pasos con error simulado y compara u(k) del PLC con la ecuación.
   Debe dar diferencia ≈ 0 Hz. Deja `lazo_flotante_PLC_<fecha>.csv`. **Foto** del resultado.
6. **Osciloscopio en Q1.0** (auxiliar, tarea 38): Q1.0 cambia en cada interrupción, así que la onda cuadrada tiene
   **periodo 2·Ts = 50 ms**. Medir el periodo y su variación (jitter) con el cursor o la medición automática; **foto**
   de la pantalla. Repetir con la app abierta y leyendo el PLC, para ver si la comunicación PPI afecta el jitter.
7. Volver a abrir la app: `probar_plc.py` debe reconocer el programa y el homing debe funcionar igual. Si algo
   no funciona como antes, **descargar `brazo_gemelo_respaldo.mwp`** y seguir sin el PI.
8. Re-energizar los drivers solo al terminar y con la app funcionando normal.

## E. Esclavo Modbus RTU en el S7-200 (opcional, ≈ 15 min, cambia el programa del PLC)

Solo si sobra tiempo y el paso D salió bien. **Mientras el esclavo Modbus está activo, el puerto 0 no habla PPI:**
la app y Micro/WIN pierden la comunicación. **Para recuperarla: pasar el interruptor del PLC a STOP**
(el puerto vuelve a PPI) y descargar el programa sin el esclavo.

1. Con el respaldo del paso D a mano, importar `programas/gemelo-digital/plc/modbus_esclavo_rtu.awl`, asignar la
   memoria de la librería (desde VB3000), compilar y descargar.
2. Cerrar la app. Habilitar el esclavo forzando **M10.0 = 1** desde Micro/WIN (será lo último que Micro/WIN pueda
   hacer por ese puerto).
3. Desde `programas/gemelo-digital/app`:

```bash
python3 modbus.py cliente --rtu /dev/ttyUSB0 --baudios 9600 --esclavo 1 --repetir 200
```

   Anotar lecturas correctas, sin respuesta y con error de CRC. Comparar 40001–40006 con la posición de la app.
4. Interruptor del PLC a **STOP**, descargar el programa sin el esclavo (o el respaldo), volver a **RUN** y comprobar
   con `probar_plc.py` que la app vuelve a comunicarse.

## F. Certificado RBAC con los roles nuevos (hecho)

> **Ya hecho** fuera de la sesión, porque no necesita el brazo: 23 de 23 pruebas aprobadas
> (`lab07_lqr_dashboard_y_rbac/certificado_rbac_20261215_0731.md`). Repetirlo solo si cambia el código de acceso.

Con la app en **modo red y PLC simulado** (para que ninguna orden de prueba mueva el brazo), crear tres usuarios de
prueba desde el menú de la app (*Usuarios*): uno **operador**, uno **investigador** y uno **público**. Después:

```bash
python3 prueba_rbac.py --url https://localhost:8443 --inseguro --operador OPERADOR --observador INVESTIGADOR --publico PUBLICO
```

(desde `documentos/laboratorios/lab07_lqr_dashboard_y_rbac`). Deja un `certificado_rbac_<fecha>.md` con 23 pruebas.
Al terminar, quitar los usuarios de prueba.

## G. Guardar y subir todo (≈ 5 min)

Desde la raíz del repositorio, en una rama nueva:

```bash
git switch -c datos/sesion-fase3
git add documentos/laboratorios
git commit -m "Sesión en la planta: estrés, corte del tren, PI en lazo flotante y RBAC"
git push -u origin datos/sesion-fase3
```

y abrir el PR. Las fotos van a `documentos/laboratorios/labNN_*/fotos/` (`.jpg`, máximo ~1600 px).
Con esos datos se actualizan los informes 6, 7 y 8 y la sección de avance de la página.

---

**Lo que esta sesión no puede cerrar** (falta hardware): el lazo cerrado con medición real de posición (bitácora
lazo abierto frente a cerrado), el LQR de tres ejes en el PLC (X e Y comparten el tren de pulsos) y la red con las
otras plantas. Se presentan como límite del hardware, con la propuesta de mejora calculada en
`lab07_lqr_dashboard_y_rbac/salida_lqr.txt`.
