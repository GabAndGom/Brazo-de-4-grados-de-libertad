"""
Exporta la telemetría REAL de la planta guardada por la app en brazo4gdl, para cargarla en otra PC
(por ejemplo, la del dashboard) sin copiar la base entera.

Qué exporta: los ciclos de operación con la planta real (modos 'local' y 'red', con el PLC físico)
y todo lo que cuelga de ellos: muestra, estado_io, orden, orden_parametro y evento_alarma.
Qué NO exporta:
  - usuario y sesion (nombres, hashes de contraseña e IP): las órdenes quedan con usuario_id NULL;
  - los ciclos de simulación (modo 'simulacion') y los datos sintéticos de datos_sinteticos.sql
    (se reconocen porque sus horas son exactas, sin fracción de segundo).

El archivo .sql generado:
  - lee los datos en tablas temporales y los inserta con ids NUEVOS (no choca con datos existentes);
  - se niega a cargarse dos veces (compara la hora de inicio de los ciclos);
  - corre en una transacción: o entra todo o nada.

Uso (en la PC que tiene los datos; solo lee la base):
  python3 exportar_datos_planta.py                      # todos los días con planta real
  python3 exportar_datos_planta.py --desde 2026-11-28 --hasta 2026-11-29
Carga (en la otra PC, con la base creada con brazo_4gdl.sql):
  psql -d brazo4gdl -f ../datos/datos_planta_AAAAMMDD.sql
"""
import argparse, os, subprocess, sys
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, '..', 'datos')

# ciclos con la planta real: no simulación y no sintéticos (los sintéticos tienen inicio con segundos exactos)
CICLOS = ("SELECT id FROM ciclo_operacion WHERE modo IN ('local', 'red') "
          "AND date_trunc('second', inicio) <> inicio AND inicio >= %(desde)s AND inicio < %(hasta)s")

TABLAS = [  # (tabla temporal, columnas, consulta)
    ('t_ciclo', 'id bigint, sistema_id smallint, programa_id smallint, modo varchar(12), inicio timestamptz, fin timestamptz',
     'SELECT id, sistema_id, programa_id, modo, inicio, fin FROM ciclo_operacion WHERE id IN ({c}) ORDER BY id'),
    ('t_orden', 'id bigint, ciclo_id bigint, instante timestamptz, tipo varchar(16), aceptada boolean, motivo varchar(200)',
     'SELECT id, ciclo_id, instante, tipo, aceptada, motivo FROM orden WHERE ciclo_id IN ({c}) ORDER BY id'),
    ('t_orden_parametro', 'orden_id bigint, eje_id smallint, valor double precision',
     'SELECT p.orden_id, p.eje_id, p.valor FROM orden_parametro p JOIN orden o ON o.id = p.orden_id '
     'WHERE o.ciclo_id IN ({c}) ORDER BY 1, 2'),
    ('t_muestra', 'ciclo_id bigint, variable_id smallint, instante timestamptz, valor double precision',
     'SELECT ciclo_id, variable_id, instante, valor FROM muestra WHERE ciclo_id IN ({c}) ORDER BY id'),
    ('t_estado_io', 'ciclo_id bigint, punto_id smallint, instante timestamptz, valor boolean',
     'SELECT ciclo_id, punto_id, instante, valor FROM estado_io WHERE ciclo_id IN ({c}) ORDER BY id'),
    ('t_evento_alarma', 'alarma_id smallint, ciclo_id bigint, instante timestamptz, activa boolean, detalle varchar(200)',
     'SELECT alarma_id, ciclo_id, instante, activa, detalle FROM evento_alarma WHERE ciclo_id IN ({c}) ORDER BY id'),
]

CARGA = """
-- No cargar dos veces: si ya existe un ciclo con la misma hora de inicio, se detiene sin cambiar nada.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM ciclo_operacion c JOIN t_ciclo t ON t.inicio = c.inicio) THEN
        RAISE EXCEPTION 'estos datos de la planta ya están cargados en esta base';
    END IF;
END $$;

-- ids nuevos para ciclos y órdenes; el resto toma su id por defecto
ALTER TABLE t_ciclo ADD COLUMN nuevo bigint;
UPDATE t_ciclo SET nuevo = nextval('ciclo_operacion_id_seq');
ALTER TABLE t_orden ADD COLUMN nuevo bigint;
UPDATE t_orden SET nuevo = nextval('orden_id_seq');

INSERT INTO ciclo_operacion (id, sistema_id, programa_id, modo, inicio, fin)
SELECT nuevo, sistema_id, programa_id, modo, inicio, fin FROM t_ciclo ORDER BY id;
INSERT INTO orden (id, ciclo_id, usuario_id, instante, tipo, aceptada, motivo)
SELECT o.nuevo, c.nuevo, NULL, o.instante, o.tipo, o.aceptada, o.motivo FROM t_orden o JOIN t_ciclo c ON c.id = o.ciclo_id ORDER BY o.id;
INSERT INTO orden_parametro (orden_id, eje_id, valor)
SELECT o.nuevo, p.eje_id, p.valor FROM t_orden_parametro p JOIN t_orden o ON o.id = p.orden_id;
INSERT INTO muestra (ciclo_id, variable_id, instante, valor)
SELECT c.nuevo, m.variable_id, m.instante, m.valor FROM t_muestra m JOIN t_ciclo c ON c.id = m.ciclo_id;
INSERT INTO estado_io (ciclo_id, punto_id, instante, valor)
SELECT c.nuevo, e.punto_id, e.instante, e.valor FROM t_estado_io e JOIN t_ciclo c ON c.id = e.ciclo_id;
INSERT INTO evento_alarma (alarma_id, ciclo_id, instante, activa, detalle)
SELECT e.alarma_id, c.nuevo, e.instante, e.activa, e.detalle FROM t_evento_alarma e JOIN t_ciclo c ON c.id = e.ciclo_id;

SELECT (SELECT count(*) FROM t_ciclo) AS ciclos, (SELECT count(*) FROM t_muestra) AS muestras,
       (SELECT count(*) FROM t_estado_io) AS cambios_io, (SELECT count(*) FROM t_orden) AS ordenes,
       (SELECT count(*) FROM t_evento_alarma) AS eventos_alarma;
COMMIT;
"""


def psql(base, sql):
    r = subprocess.run(['psql', '-X', '-d', base, '-v', 'ON_ERROR_STOP=1', '-c', sql],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='brazo4gdl')
    ap.add_argument('--desde', default='2000-01-01')
    ap.add_argument('--hasta', default='2100-01-01')
    ap.add_argument('--salida')
    a = ap.parse_args()
    lit = lambda s: "'" + s.replace("'", "''") + "'"
    ciclos = CICLOS % {'desde': lit(a.desde), 'hasta': lit(a.hasta)}
    ids = [l for l in psql(a.base, f'COPY ({ciclos} ORDER BY id) TO STDOUT').split('\n') if l]
    if not ids:
        sys.exit('no hay ciclos con la planta real en ese rango')
    dias = psql(a.base, f"COPY (SELECT DISTINCT to_char(inicio, 'YYYYMMDD') FROM ciclo_operacion WHERE id IN ({ciclos}) ORDER BY 1) TO STDOUT").split()
    os.makedirs(SALIDA, exist_ok=True)
    salida = a.salida or os.path.join(SALIDA, f'datos_planta_{"_".join(dias)}.sql')
    with open(salida, 'w', encoding='utf-8') as f:
        f.write(f'-- Telemetría REAL del brazo XK-JS1-1 (planta física, modos local y red), días {", ".join(dias)}\n'
                f'-- Generado por database/scripts/exportar_datos_planta.py el {datetime.now():%Y-%m-%d %H:%M}.\n'
                '-- Sin usuarios ni sesiones; sin simulación ni datos sintéticos.\n'
                '-- Cargar en una base creada con brazo_4gdl.sql:  psql -d brazo4gdl -f este_archivo.sql\n\n'
                'BEGIN;\n')
        for tabla, columnas, consulta in TABLAS:
            f.write(f'\nCREATE TEMP TABLE {tabla} ({columnas}) ON COMMIT DROP;\n')
            f.write(f'COPY {tabla} FROM stdin;\n')
            f.write(psql(a.base, f'COPY ({consulta.format(c=ciclos)}) TO STDOUT'))
            f.write('\\.\n')
        f.write(CARGA)
    print(salida, f'{os.path.getsize(salida) / 1e6:.1f} MB', f'{len(ids)} ciclos')


if __name__ == '__main__':
    main()
