# Toma de los datos que faltan para cerrar la Fase II (paso a paso)

Una sola sesión en el laboratorio, de unos **60 minutos**, cierra lo que la Fase II no puede cerrar sin la planta:

| # | Qué | Para qué (guía) | Tiempo |
|---|---|---|---|
| A | Ensayo escalón con el brazo real | Lab 4, entregable 14 y 30 % de la defensa; reemplaza los datos SINTÉTICOS y aclara las corridas del 18/11 | ≈ 10 min |
| B | Medición de la garra en 11 poses | Lab 5, tareas 24 y 27: índice de fidelidad frente a la planta real (**40 % de la defensa**) | ≈ 30 min |
| C | Base de datos en la PC del laboratorio | Lab 4, tarea 8: ejecutar el script en la PC asignada a la planta | ≈ 5 min |
| D | Guardar y subir todo | Que los datos queden versionados y los informes se regeneren | ≈ 10 min |

> **Seguridad (obligatorio):** siempre **dos personas**: una en la PC y otra junto a la **seta de emergencia**, mirando
> el brazo. Nadie con las manos dentro del recorrido mientras haya un movimiento ordenado. Ante cualquier ruido raro,
> golpe o motor que vibra sin avanzar: seta. Las frecuencias del ensayo están entre 1000 y 4000 Hz, dentro del rango
> probado sin pérdida de pasos (500–5000 Hz); el script no acepta otras.

![Partes del brazo](img_toma_datos/f1_partes_del_brazo.jpg)

---

## 0. Antes de ir (en casa)

1. Actualizar el repositorio: `git pull` en la rama `main`.
2. Comprobar que la PC tiene **Python 3**, la app del gemelo (`semestres/2026_II/gemelo-digital/app`) y, para el
   paso C, **PostgreSQL 16**. Para que la app guarde telemetría en la base: `pip install "psycopg[binary]"`.
3. Llevar: **cable USB-PPI**, **flexómetro metálico** (el alcance llega a ≈ 670 mm y la altura a ≈ 520 mm, más que un
   calibre), una **escuadra** o nivel, **cinta de papel** y un marcador, y el celular para fotos.
4. Imprimir o tener a mano [`lab05_gemelo_y_triggers/medicion_calibre.csv`](lab05_gemelo_y_triggers/medicion_calibre.csv)
   (las 11 poses).

## 1. Conectar y dejar el brazo listo (≈ 5 min)

1. Energizar el tablero. Conectar el cable USB-PPI al **puerto 0** del PLC.
2. Comprobar el enlace **sin mover nada**: `python3 probar_plc.py` (Windows: `Probar conexion PLC.bat`).
   Debe leer el PLC y reconocer el programa `brazo_gemelo`. Si dice *programa desconocido*, repetir: a veces
   la primera lectura falla.
3. Poner el **selector del panel en automático (I0.5)**: si no, el PLC rechaza las órdenes de la PC.
4. Abrir la app en **Operación local**. En la pestaña **Conexión**, marcar **Habilitar el mando**.
5. Hacer **homing** desde la app y esperar a que termine (los tres ejes en su final de carrera).

![Botonera: seta QS y selector QA en Auto](img_toma_datos/f2_botonera.jpg)

## A. Ensayo escalón (≈ 10 min)

Con la app abierta en Operación local, en otra terminal, desde `semestres/2026_II/laboratorios/lab04_identificacion_y_ddl`:

```bash
python3 prueba_escalon.py --eje X --frecuencias 1000 2000 3000 4000
```

- El script toma el mando, lleva el carro X a 0 mm, aplica el escalón de frecuencia y lo manda a 170 mm,
  registrando **cada lectura del PLC** hasta que se detiene. Repite para cada frecuencia (≈ 2 min en total de movimiento).
- **Verificar que es planta real:** los archivos nuevos en `datos/` deben llamarse `escalon_X_<f>Hz_<fecha>_<hora>.csv`
  **sin** `_SIMULADO`, y su primera línea debe decir `planta real`. El script lo decide solo, preguntando a la app si
  el PLC es el simulado.
- Señal de que son lecturas reales: las filas van cada **≈ 0,155 s** (lectura PPI), no cada 0,02 s.
- Al terminar, el propio script imprime la tabla K y t_d. Para repetir el análisis:
  `python3 prueba_escalon.py --analizar datos/escalon_X_*Hz_2026120*.csv` (ajustar la fecha).
- Opcional, si sobra tiempo: lo mismo con `--eje Y`.
- **Foto** de la terminal con la tabla y del brazo en 170 mm.

## B. Medición de la garra en 11 poses (≈ 30 min)

Es la medición **independiente** que pide la firma del docente: compara dónde está de verdad la garra con lo que
calcula el gemelo.

![TCP: centro entre las mordazas](img_toma_datos/f3_tcp_garra.jpg)

![Qué medir: r y z](img_toma_datos/f4_que_medir_r_z.png)

![Cómo se ve cada pose](img_toma_datos/f6_las_11_poses.png)

![Poses con la base girada](img_toma_datos/f5_vista_superior.png)

Para cada fila de `medicion_calibre.csv` (θ, s_X, s_Y):

1. Mandar la pose desde la app (θ en grados, s_X y s_Y en mm) y **esperar a que el brazo se detenga**.
2. Ubicar el **TCP**: el centro entre las dos mordazas de la garra.
3. Medir con el flexómetro, apoyándose en la escuadra para que la medida sea horizontal o vertical:
   - `r_medido_mm`: distancia **horizontal** desde el **eje de giro de la base** hasta el TCP. Marcar antes el eje de
     giro sobre la mesa con cinta (es el centro de la base giratoria).
   - `z_medido_mm`: **altura** del TCP sobre la **mesa donde apoya la base**.
4. Anotar los dos valores en la fila (en mm, con un decimal si se puede) y, en `observacion`, cualquier duda
   («medido dos veces», «garra inclinada», etc.). **Foto** de cada medida con el flexómetro visible.
5. Si una pose no se pudo medir, **dejarla vacía**: no inventar ni redondear a lo que «debería» dar.

Al terminar, desde `semestres/2026_II/laboratorios/lab05_gemelo_y_triggers`:
```bash
python3 indice_fidelidad.py --calibre medicion_calibre.csv
```
Da el error máximo y el índice de ajuste frente a la planta (la guía pide más de 95 %).

## C. Base de datos en la PC del laboratorio (≈ 5 min)

Desde `semestres/2026_II/database`, guardando la salida completa:

**Linux**
```bash
createdb brazo4gdl
psql -v ON_ERROR_STOP=1 -d brazo4gdl -f scripts/brazo_4gdl.sql > scripts/registro_pc_laboratorio.txt 2>&1
psql -d brazo4gdl -f scripts/prueba_reglas.sql >> scripts/registro_pc_laboratorio.txt 2>&1
```
**Windows**
```bat
createdb -U postgres brazo4gdl
psql -U postgres -v ON_ERROR_STOP=1 -d brazo4gdl -f scripts\brazo_4gdl.sql > scripts\registro_pc_laboratorio.txt 2>&1
psql -U postgres -d brazo4gdl -f scripts\prueba_reglas.sql >> scripts\registro_pc_laboratorio.txt 2>&1
```
- Abrir `registro_pc_laboratorio.txt` y comprobar: ningún `ERROR` en la primera parte y **8 líneas «prueba N correcta»**.
- Anotar al inicio del archivo el nombre o número de la PC y la fecha. **Foto** de la pantalla.
- Si la base ya existía en esa PC, no borrarla sin preguntar: usar otro nombre (`createdb brazo4gdl_prueba`).

## D. Guardar y subir (≈ 10 min)

1. Si la app guardó telemetría en PostgreSQL durante la sesión, exportarla para el dashboard:
   `python3 ../database/scripts/exportar_datos_planta.py --desde AAAA-MM-DD --hasta AAAA-MM-DD` (el día de la sesión).
2. Subir en una rama y abrir un PR:
   ```bash
   git checkout -b datos/sesion-laboratorio
   git add laboratorios/lab04_identificacion_y_ddl/datos/escalon_* laboratorios/lab05_gemelo_y_triggers/medicion_calibre.csv database/scripts/registro_pc_laboratorio.txt database/datos/
   git commit -m "Datos de la planta: ensayo escalón, medición de la garra y base en la PC del laboratorio"
   git push -u origin datos/sesion-laboratorio
   ```
   Las fotos, en la carpeta compartida del equipo (no en el repositorio).
3. Con eso se regeneran los resultados (lo puede hacer cualquiera del equipo):
   ```bash
   cd laboratorios/lab04_identificacion_y_ddl && python3 resumen_escalon.py     # reemplaza los SINTÉTICOS por los reales
   cd ../lab05_gemelo_y_triggers && python3 indice_fidelidad.py --calibre medicion_calibre.csv
   cd ../.. && python3 desarrollo/compilar_documentos.py lab04 && python3 desarrollo/compilar_documentos.py lab05
   ```
   `resumen_escalon.py` detecta solo los CSV de planta real y cambia la tabla, la figura y los rótulos del informe 4.

## Lista rápida para el día

- [ ] Dos personas, una en la seta
- [ ] Cable USB-PPI, flexómetro, escuadra, cinta, celular
- [ ] `probar_plc.py` reconoce `brazo_gemelo`
- [ ] Selector en automático, app en Operación local, «Habilitar el mando», homing
- [ ] A: 4 CSV `escalon_X_*Hz_*.csv` **sin** `_SIMULADO`, primera línea «planta real»
- [ ] B: 11 poses medidas (o vacías si no se pudo), fotos
- [ ] C: `registro_pc_laboratorio.txt` sin errores y con 8 «correcta»
- [ ] D: rama `datos/sesion-laboratorio` subida y PR abierto
