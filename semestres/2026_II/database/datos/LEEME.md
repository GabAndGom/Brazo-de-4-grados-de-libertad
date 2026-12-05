# Datos reales de la planta para el dashboard

[`datos_planta_20261128.sql`](datos_planta_20261128.sql) trae toda la telemetría **real** que la app guardó en
PostgreSQL el **28/11/2026** con el brazo físico (modos *Operación local* y *por red*):

| Contenido | Cantidad |
|---|---|
| Ciclos de operación | 15 |
| Muestras (ZI-101/102/103, SY-100/101, una por segundo) | 27 074 |
| Cambios de señales digitales (estado_io) | 946 |
| Órdenes (con sus parámetros) | 226 (191 aceptadas, 35 rechazadas) |
| Eventos de alarma (20 del trigger de límites) | 76 |

**No trae** usuarios ni sesiones (nombres, contraseñas, IP): las órdenes quedan sin usuario. Tampoco trae los ciclos
de simulación ni los datos sintéticos de `../scripts/datos_sinteticos.sql`.

El archivo se puede cargar aunque la base ya tenga otros datos: inserta todo con ids nuevos, corre en una sola
transacción (entra todo o nada) y **se niega a cargarse dos veces**.

## Cargarlo (una vez)

Hace falta PostgreSQL 16 y la base creada con el script del repositorio. Desde la carpeta `semestres/2026_II/database`:

**Linux**
```bash
createdb brazo4gdl                                    # si todavía no existe
psql -d brazo4gdl -f scripts/brazo_4gdl.sql           # solo si la base es nueva (crea tablas y catálogos)
psql -d brazo4gdl -f datos/datos_planta_20261128.sql
```

**Windows** (en «SQL Shell (psql)» o en una terminal donde `psql` esté en el PATH; pide la contraseña del usuario
`postgres` que se eligió al instalar PostgreSQL):
```bat
createdb -U postgres brazo4gdl
psql -U postgres -d brazo4gdl -f scripts\brazo_4gdl.sql
psql -U postgres -d brazo4gdl -f datos\datos_planta_20261128.sql
```
Al final `psql` muestra `ciclos 15 | muestras 27074 | ...` y `COMMIT`. Si dice *estos datos de la planta ya están
cargados*, ya estaban: no se cambió nada.

## Verlos en el dashboard

1. La app necesita `psycopg`: `pip install "psycopg[binary]"`.
2. En Windows, la app tiene que saber cómo entrar a la base: crear junto a `gemelo_brazo.py` un archivo
   `base_datos.json` con `{"conninfo": "dbname=brazo4gdl user=postgres password=SU_CONTRASEÑA host=localhost"}`
   (en Linux no hace falta: usa el usuario del sistema).
3. Abrir la app (cualquier modo, incluso *Simulación*) → botón **Dashboard**.
4. En **Período**, elegir **Últimos 30 días**: por defecto muestra la última hora y los datos son del 28/11.

> Si también se cargó `datos_sinteticos.sql`, el dashboard suma esos 18 000 puntos de prueba (10/11) y un ciclo
> que quedó abierto, que infla las horas de operación. Para ver solo la planta, use una base sin los sintéticos.

## Regenerar el archivo (en la PC que tiene los datos)

```bash
python3 scripts/exportar_datos_planta.py                         # todos los días con planta real
python3 scripts/exportar_datos_planta.py --desde 2026-12-10 --hasta 2026-12-11   # un día concreto
```
Solo lee la base. Reconoce la planta real por el modo del ciclo (`local` o `red`) y descarta los sintéticos (horas
exactas, sin fracción de segundo).
