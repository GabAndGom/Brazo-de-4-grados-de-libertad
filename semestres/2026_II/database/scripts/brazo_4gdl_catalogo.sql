-- =====================================================================
-- Catálogo estático de la planta: componentes, características eléctricas,
-- documentos (manuales, hojas de datos, planos) e intervenciones.
-- Extensión de brazo_4gdl.sql (PostgreSQL 13 o superior). Se ejecuta DESPUÉS de él:
--   psql -d brazo4gdl -f brazo_4gdl.sql
--   psql -d brazo4gdl -f brazo_4gdl_catalogo.sql
--
-- brazo_4gdl.sql guarda lo que cambia con la operación (ciclos, muestras, órdenes, alarmas).
-- Este script guarda lo que NO cambia con la operación: qué equipos hay, de qué modelo son,
-- con qué código se identifican en los planos y qué dicen sus hojas de datos.
--
-- Decisiones de diseño (3FN):
--   * modelo y componente van separados: las características eléctricas dependen del MODELO
--     (dos drivers 2M542 tienen la misma hoja de datos), no de la unidad instalada. Guardarlas en
--     componente repetiría los datos en cada unidad (dependencia transitiva componente -> modelo -> dato).
--   * especificacion es una fila por (modelo, magnitud): sin columnas «tension», «corriente»...
--     que quedarían vacías para la mitad de los equipos (1FN, sin grupos repetidos); la unidad vive en
--     magnitud, no en cada fila (3FN).
--   * documento <-> modelo es M:N (una hoja de datos sirve a un modelo; un modelo tiene hoja de
--     datos y manual): tabla intermedia documento_modelo.
--   * punto_io.componente_id enlaza cada señal del PLC con el equipo de campo que la recibe o la
--     produce, así la telemetría (estado_io) llega hasta el equipo y su hoja de datos.
--   * sistema.plc (texto) queda por compatibilidad con la app (API /api/v1/plantas); el dato
--     normalizado es el componente -A4 de tipo PLC.
-- Designaciones según IEC 81346 (como en el esquema eléctrico v2.0); tags según ISA-5.1.
-- =====================================================================

BEGIN;

-- ---------------------------------------------------------------- catálogos
CREATE TABLE fabricante (
    id          SMALLSERIAL PRIMARY KEY,
    nombre      VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE tipo_componente (
    id          SMALLSERIAL PRIMARY KEY,
    nombre      VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE modelo (                                     -- lo que dice el catálogo del fabricante
    id              SMALLSERIAL PRIMARY KEY,
    fabricante_id   SMALLINT     NOT NULL REFERENCES fabricante(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    tipo_id         SMALLINT     NOT NULL REFERENCES tipo_componente(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    referencia      VARCHAR(40)  NOT NULL,                -- código de pedido o de placa
    descripcion     VARCHAR(160) NOT NULL,
    UNIQUE (fabricante_id, referencia)
);

CREATE TABLE magnitud (                                   -- qué se especifica y en qué unidad
    id          SMALLSERIAL PRIMARY KEY,
    nombre      VARCHAR(60) NOT NULL UNIQUE,
    unidad      VARCHAR(8)  NOT NULL
);

CREATE TABLE especificacion (                             -- características eléctricas y mecánicas
    modelo_id   SMALLINT         NOT NULL REFERENCES modelo(id) ON DELETE CASCADE ON UPDATE CASCADE,
    magnitud_id SMALLINT         NOT NULL REFERENCES magnitud(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    valor_min   DOUBLE PRECISION,
    valor_nom   DOUBLE PRECISION,
    valor_max   DOUBLE PRECISION,
    origen      VARCHAR(20)      NOT NULL CHECK (origen IN ('hoja de datos', 'placa', 'medición', 'informe 1')),
    PRIMARY KEY (modelo_id, magnitud_id),
    CHECK (COALESCE(valor_min, valor_nom, valor_max) IS NOT NULL),
    CHECK (valor_min IS NULL OR valor_max IS NULL OR valor_min <= valor_max)
);

-- ---------------------------------------------------------------- equipos instalados
CREATE TABLE componente (                                 -- cada unidad física del tablero o del brazo
    id              SMALLSERIAL PRIMARY KEY,
    sistema_id      SMALLINT     NOT NULL REFERENCES sistema(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    modelo_id       SMALLINT     NOT NULL REFERENCES modelo(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    eje_id          SMALLINT     REFERENCES eje(id) ON DELETE RESTRICT ON UPDATE CASCADE,   -- NULL: común a la planta
    designacion     VARCHAR(8)   NOT NULL,                -- IEC 81346: -A4, -M1, -K1 ...
    tag_isa         VARCHAR(16)  UNIQUE,                  -- ISA-5.1 del P&ID (NULL si el P&ID no lo dibuja)
    ubicacion       VARCHAR(12)  NOT NULL CHECK (ubicacion IN ('tablero', 'brazo', 'panel')),
    numero_serie    VARCHAR(40),
    estado          VARCHAR(18)  NOT NULL DEFAULT 'operativo'
                    CHECK (estado IN ('operativo', 'observado', 'fuera de servicio')),
    UNIQUE (sistema_id, designacion)
);

ALTER TABLE punto_io                                      -- señal del PLC -> equipo de campo
    ADD COLUMN componente_id SMALLINT REFERENCES componente(id) ON DELETE RESTRICT ON UPDATE CASCADE;

CREATE TABLE intervencion (                               -- mantenimiento, calibración, reemplazo
    id              SERIAL PRIMARY KEY,
    componente_id   SMALLINT     NOT NULL REFERENCES componente(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    usuario_id      INTEGER      REFERENCES usuario(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    fecha           DATE         NOT NULL,
    tipo            VARCHAR(14)  NOT NULL
                    CHECK (tipo IN ('auditoría', 'corrección', 'mantenimiento', 'calibración', 'reemplazo')),
    descripcion     VARCHAR(200) NOT NULL
);

-- ---------------------------------------------------------------- documentos
CREATE TABLE documento (
    id          SERIAL PRIMARY KEY,
    sistema_id  SMALLINT     REFERENCES sistema(id) ON DELETE RESTRICT ON UPDATE CASCADE,  -- NULL: documento de catálogo
    tipo        VARCHAR(14)  NOT NULL CHECK (tipo IN ('manual', 'hoja de datos', 'plano', 'informe', 'guía')),
    titulo      VARCHAR(120) NOT NULL,
    version     VARCHAR(12),
    idioma      CHAR(2)      NOT NULL DEFAULT 'es',
    ruta        VARCHAR(200) NOT NULL UNIQUE               -- ruta en el repositorio
);

CREATE TABLE documento_modelo (                            -- M:N documento <-> modelo
    documento_id INTEGER  NOT NULL REFERENCES documento(id) ON DELETE CASCADE ON UPDATE CASCADE,
    modelo_id    SMALLINT NOT NULL REFERENCES modelo(id) ON DELETE CASCADE ON UPDATE CASCADE,
    PRIMARY KEY (documento_id, modelo_id)
);

-- Vista: ficha técnica de cada equipo instalado (une las cinco tablas del catálogo)
CREATE VIEW v_ficha_tecnica AS
SELECT c.designacion, c.tag_isa, t.nombre AS tipo, f.nombre AS fabricante, m.referencia,
       g.nombre AS magnitud, e.valor_min, e.valor_nom, e.valor_max, g.unidad, e.origen
FROM componente c
JOIN modelo m           ON m.id = c.modelo_id
JOIN fabricante f       ON f.id = m.fabricante_id
JOIN tipo_componente t  ON t.id = m.tipo_id
LEFT JOIN especificacion e ON e.modelo_id = m.id
LEFT JOIN magnitud g    ON g.id = e.magnitud_id
ORDER BY c.designacion, g.nombre;

-- ---------------------------------------------------------------- datos de la planta
-- Fuentes: informe 1 (ficha técnica y hoja de datos de la CPU), esquema eléctrico v2.0,
-- manual técnico del gemelo (cap. 2) y las hojas de datos de global/datasheets/.
INSERT INTO fabricante (nombre) VALUES
    ('Siemens'), ('JMC'), ('Omron'), ('sin marca identificada');

INSERT INTO tipo_componente (nombre) VALUES
    ('PLC'), ('driver paso a paso'), ('motor paso a paso'), ('relé'), ('sensor inductivo'),
    ('final de carrera'), ('solenoide'), ('fuente de alimentación'), ('protección');

INSERT INTO modelo (fabricante_id, tipo_id, referencia, descripcion) VALUES
    (1, 1, '6ES7 214-1AD23-0XB8', 'S7-200 CPU 224 CN DC/DC/DC: 14 DI, 10 DO a transistor, 2 PTO, puerto PPI'),
    (2, 2, '2M542-N',            'driver bipolar de micropasos (compatible DM542), ejes X e Y'),
    (2, 2, '2M530',              'driver bipolar de micropasos, base'),
    (4, 3, '57J1854-828',        'motor NEMA 23, 1,8° por paso'),
    (4, 3, '42J1848-604',        'motor NEMA 17, 1,8° por paso'),
    (3, 4, 'MY2N-J 24VDC',       'relé de 2 contactos conmutados (DPDT)'),
    (4, 5, 'LJ12A3-4-Z/BX',      'sensor inductivo M12 NPN normalmente abierto'),
    (3, 6, 'V-156-1C25',         'microinterruptor; en la placa se leyó M102-011: modelo por confirmar'),
    (4, 7, 'solenoide 24 V DC',  'solenoide de la garra, todo o nada'),
    (4, 8, 'fuente 24 V / 5 V',  'fuente conmutada 220 V AC a 24 V y 5 V DC'),
    (4, 9, 'DZ47LE-63 C16',      'disyuntor diferencial, curva C');

INSERT INTO magnitud (nombre, unidad) VALUES
    ('tensión de alimentación', 'V'),            -- 1
    ('corriente de alimentación', 'A'),          -- 2
    ('corriente de arranque', 'A'),              -- 3
    ('corriente para sensores', 'A'),            -- 4
    ('tensión de entrada en 1 lógico', 'V'),     -- 5
    ('corriente por salida', 'A'),               -- 6
    ('frecuencia de pulsos', 'Hz'),              -- 7
    ('entradas digitales', '-'),                 -- 8
    ('salidas digitales', '-'),                  -- 9
    ('corriente de fase (pico)', 'A'),           -- 10
    ('corriente por fase', 'A'),                 -- 11
    ('ángulo de paso', 'deg'),                   -- 12
    ('tensión de bobina', 'V'),                  -- 13
    ('corriente de contacto', 'A'),              -- 14
    ('distancia de detección', 'mm'),            -- 15
    ('frecuencia de conmutación', 'Hz'),         -- 16
    ('tensión de entrada AC', 'V'),              -- 17
    ('tensión de salida', 'V'),                  -- 18
    ('corriente nominal', 'A'),                  -- 19
    ('corriente diferencial', 'A'),              -- 20
    ('tensión de salida auxiliar', 'V');         -- 21

INSERT INTO especificacion (modelo_id, magnitud_id, valor_min, valor_nom, valor_max, origen) VALUES
    (1, 1, 20.4, 24, 28.8, 'hoja de datos'),
    (1, 2, 0.110, NULL, 0.700, 'hoja de datos'),
    (1, 3, NULL, NULL, 12, 'hoja de datos'),
    (1, 4, NULL, NULL, 0.280, 'hoja de datos'),
    (1, 5, 15, NULL, NULL, 'hoja de datos'),
    (1, 6, NULL, NULL, 0.75, 'hoja de datos'),
    (1, 7, NULL, NULL, 20000, 'hoja de datos'),
    (1, 8, NULL, 14, NULL, 'hoja de datos'),
    (1, 9, NULL, 10, NULL, 'hoja de datos'),
    (2, 1, 20, NULL, 50, 'hoja de datos'),
    (2, 10, 1.0, NULL, 4.2, 'hoja de datos'),
    (3, 1, 18, NULL, 50, 'informe 1'),
    (3, 10, 0.5, NULL, 3.0, 'informe 1'),
    (4, 11, NULL, 2.8, NULL, 'placa'),
    (4, 12, NULL, 1.8, NULL, 'placa'),
    (5, 11, NULL, 1.2, NULL, 'placa'),
    (5, 12, NULL, 1.8, NULL, 'placa'),
    (6, 13, NULL, 24, NULL, 'placa'),
    (6, 14, NULL, NULL, 5, 'hoja de datos'),
    (7, 1, 6, NULL, 36, 'hoja de datos'),
    (7, 15, NULL, 4, NULL, 'hoja de datos'),
    (7, 16, NULL, NULL, 100, 'hoja de datos'),
    (9, 1, NULL, 24, NULL, 'informe 1'),
    (10, 17, NULL, 220, NULL, 'informe 1'),
    (10, 18, NULL, 24, NULL, 'informe 1'),
    (10, 21, NULL, 5, NULL, 'informe 1'),
    (11, 19, NULL, 16, NULL, 'placa'),
    (11, 20, NULL, 0.030, NULL, 'placa');

-- Equipos del esquema eléctrico v2.0 (designación IEC) con su tag del P&ID v2.0
INSERT INTO componente (sistema_id, modelo_id, eje_id, designacion, tag_isa, ubicacion) VALUES
    (1, 11, NULL, '-Q1',  NULL,      'tablero'),   -- 1 disyuntor
    (1, 10, NULL, '-G1',  NULL,      'tablero'),   -- 2 fuente
    (1, 1,  NULL, '-A4',  NULL,      'tablero'),   -- 3 PLC
    (1, 2,  3,    '-A1',  'ZY-103',  'tablero'),   -- 4 driver Y
    (1, 2,  2,    '-A2',  'ZY-102',  'tablero'),   -- 5 driver X
    (1, 3,  1,    '-A3',  'ZY-101',  'tablero'),   -- 6 driver base
    (1, 4,  3,    '-M1',  'M-103',   'brazo'),     -- 7 motor Y
    (1, 4,  2,    '-M2',  'M-102',   'brazo'),     -- 8 motor X
    (1, 5,  1,    '-M3',  'M-101',   'brazo'),     -- 9 motor base
    (1, 6,  2,    '-K1',  NULL,      'tablero'),   -- 10 relé K1 (tren a X)
    (1, 6,  3,    '-K2',  NULL,      'tablero'),   -- 11 relé K2 (tren a Y)
    (1, 7,  1,    '-B1',  NULL,      'brazo'),     -- 12 inductivo de la base
    (1, 8,  2,    '-S11', NULL,      'brazo'),     -- 13 final X atrás
    (1, 8,  2,    '-S12', NULL,      'brazo'),     -- 14 final X adelante
    (1, 8,  3,    '-S13', NULL,      'brazo'),     -- 15 final Y abajo
    (1, 8,  3,    '-S14', NULL,      'brazo'),     -- 16 final Y arriba
    (1, 9,  4,    '-Y1',  'XV-104',  'brazo');     -- 17 solenoide de la garra

-- Cada señal del PLC con el equipo que la recibe o la produce (la botonera no se cataloga aún;
-- Q0.1 va a los contactos de K1 y K2, no a un solo equipo)
UPDATE punto_io p SET componente_id = c.id
FROM (VALUES ('I0.0', '-B1'), ('I0.1', '-S11'), ('I0.2', '-S12'), ('I0.3', '-S13'), ('I0.4', '-S14'),
             ('Q0.0', '-A3'), ('Q0.2', '-A3'), ('Q0.3', '-A2'), ('Q0.4', '-A1'),
             ('Q0.5', '-K1'), ('Q0.6', '-K2'), ('Q0.7', '-Y1')) AS v(direccion, designacion)
JOIN componente c ON c.designacion = v.designacion AND c.sistema_id = 1
WHERE p.direccion = v.direccion AND p.sistema_id = 1;

INSERT INTO documento (sistema_id, tipo, titulo, version, idioma, ruta) VALUES
    (NULL, 'hoja de datos', 'S7-200 CPU 224, 6ES7 214-1AD23', NULL, 'en', 'global/datasheets/plc_s7-200_cpu224_6es7214-1ad23.pdf'),
    (NULL, 'hoja de datos', 'Driver DM542 (equivalente del 2M542-N)', NULL, 'en', 'global/datasheets/driver_leadshine_dm542.pdf'),
    (NULL, 'hoja de datos', 'Sensor inductivo LJ12A3-4-Z/BX', NULL, 'en', 'global/datasheets/sensor_inductivo_lj12a3-4-zbx.pdf'),
    (NULL, 'hoja de datos', 'Microinterruptor V-156-1C25', NULL, 'en', 'global/datasheets/final_de_carrera_v-156-1c25.pdf'),
    (NULL, 'manual', 'Posicionamiento con MAP SERV (S7-200)', NULL, 'es', 'global/manuales/siemens_map_serv_posicionamiento.pdf'),
    (NULL, 'manual', 'Referencia de instrucciones KOP (S7-200)', NULL, 'es', 'global/manuales/siemens_ladder_kop_referencia.pdf'),
    (1, 'manual', 'Manual del brazo XK-JS1-1', NULL, 'en', 'global/manuales/manual_xk-js1-1_en.pdf'),
    (1, 'plano', 'P&ID del brazo (ISA-5.1)', '2.0', 'es', 'semestres/2026_II/documentacion/planos_isa/pid/brazo_pid_v2.pdf'),
    (1, 'plano', 'Esquema eléctrico (IEC 60617)', '2.0', 'es', 'semestres/2026_II/documentacion/planos_isa/electrico/brazo_electrico_v2.pdf'),
    (1, 'plano', 'Plano mecánico', 'R08', 'es', 'semestres/2026_II/documentacion/plano mecanico/PLANO_MECANICO_R08.pdf'),
    (1, 'guía', 'Guía de lectura de los planos', NULL, 'es', 'semestres/2026_II/documentacion/planos_isa/guia_lectura_planos.pdf'),
    (1, 'informe', 'Informe 1: auditoría y requerimientos', NULL, 'es', 'semestres/2026_II/documentacion/manuales_inversa/informe_1_auditoria_y_requerimientos.pdf'),
    (1, 'manual', 'Manual técnico del gemelo digital', NULL, 'es', 'semestres/2026_II/gemelo-digital/manual/manual_tecnico.pdf');

INSERT INTO documento_modelo (documento_id, modelo_id) VALUES
    (1, 1), (2, 2), (3, 7), (4, 8), (5, 1), (6, 1);

COMMIT;
