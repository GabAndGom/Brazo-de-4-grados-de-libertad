-- Auditoría de inserción del middleware (guía 6, tarea 39): ¿la telemetría de la planta real entró completa,
-- sin duplicados ni registros truncados?
--   psql -d brazo4gdl -f auditoria_insercion.sql > salida_auditoria_insercion.txt
-- Ciclos 10 a 24 = operación con la planta real el 28/11/2026 (modos local y red); el resto de la base es
-- simulación o datos sintéticos y no entra en esta auditoría.
\pset footer off
\echo '1. Muestras por ciclo de la planta real (insertadas por programas/gemelo-digital/app/telemetria.py)'
SELECT c.id AS ciclo, c.modo, count(m.id) AS muestras, min(m.instante)::time(0) AS desde, max(m.instante)::time(0) AS hasta
FROM ciclo_operacion c LEFT JOIN muestra m ON m.ciclo_id = c.id
WHERE c.id BETWEEN 10 AND 24 GROUP BY c.id, c.modo ORDER BY c.id;

\echo '2. Muestras por variable'
SELECT v.tag_isa, v.nombre, v.unidad, count(*) AS muestras, round(min(m.valor)::numeric, 2) AS minimo, round(max(m.valor)::numeric, 2) AS maximo
FROM muestra m JOIN variable v ON v.id = m.variable_id WHERE m.ciclo_id BETWEEN 10 AND 24 GROUP BY 1, 2, 3 ORDER BY 1;

\echo '3. Registros duplicados (mismo ciclo, variable e instante): debe ser 0'
SELECT count(*) AS duplicados FROM (SELECT 1 FROM muestra WHERE ciclo_id BETWEEN 10 AND 24
  GROUP BY ciclo_id, variable_id, instante HAVING count(*) > 1) d;

\echo '4. Valores truncados o inválidos (NaN, infinito, fuera del rango de la variable): debe ser 0'
SELECT count(*) FILTER (WHERE m.valor = 'NaN' OR m.valor IN ('Infinity', '-Infinity')) AS no_finitos,
       count(*) FILTER (WHERE m.valor < v.rango_min OR m.valor > v.rango_max) AS fuera_de_rango
FROM muestra m JOIN variable v ON v.id = m.variable_id WHERE m.ciclo_id BETWEEN 10 AND 24;

\echo '5. Periodo de registro (segundos entre muestras consecutivas de una variable)'
WITH d AS (SELECT extract(epoch FROM instante - lag(instante) OVER (PARTITION BY ciclo_id, variable_id ORDER BY instante)) AS s
           FROM muestra WHERE ciclo_id BETWEEN 10 AND 24)
SELECT count(*) AS intervalos, round(percentile_cont(0.5) WITHIN GROUP (ORDER BY s)::numeric, 3) AS mediana,
       round(percentile_cont(0.99) WITHIN GROUP (ORDER BY s)::numeric, 3) AS p99,
       count(*) FILTER (WHERE s > 2) AS pausas_mayores_a_2s
FROM d WHERE s IS NOT NULL;
\echo 'Las pausas son tramos sin brazo referenciado (homing, desconexión): el registrador solo guarda posiciones válidas.'
