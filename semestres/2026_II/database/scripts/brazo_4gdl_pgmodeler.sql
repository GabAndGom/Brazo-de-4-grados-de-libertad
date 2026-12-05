-- Database generated with pgModeler (PostgreSQL Database Modeler).
-- pgModeler version: 1.1.0-beta1
-- PostgreSQL version: 16.0
-- Project Site: pgmodeler.io
-- Model Author: ---
-- -- object: gabs | type: ROLE --
-- -- DROP ROLE IF EXISTS gabs;
-- CREATE ROLE gabs WITH 
-- 	SUPERUSER
-- 	CREATEDB
-- 	CREATEROLE
-- 	INHERIT
-- 	LOGIN;
-- -- ddl-end --
-- 

-- Database creation must be performed outside a multi lined SQL file. 
-- These commands were put in this file only as a convenience.
-- 
-- -- object: brazo4gdl | type: DATABASE --
-- -- DROP DATABASE IF EXISTS brazo4gdl;
-- CREATE DATABASE brazo4gdl
-- 	ENCODING = 'UTF8'
-- 	LC_COLLATE = 'en_US.UTF-8'
-- 	LC_CTYPE = 'en_US.UTF-8'
-- 	TABLESPACE = pg_default
-- 	OWNER = gabs;
-- -- ddl-end --
-- 

SET check_function_bodies = false;
-- ddl-end --

-- object: public.sistema_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.sistema_id_seq CASCADE;
CREATE SEQUENCE public.sistema_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.sistema_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.sistema | type: TABLE --
-- DROP TABLE IF EXISTS public.sistema CASCADE;
CREATE TABLE public.sistema (
	id smallint NOT NULL DEFAULT nextval('public.sistema_id_seq'::regclass),
	nombre character varying(60) NOT NULL,
	tipo character varying(40) NOT NULL,
	plc character varying(60) NOT NULL,
	en_operacion boolean NOT NULL DEFAULT true,
	CONSTRAINT sistema_pkey PRIMARY KEY (id),
	CONSTRAINT sistema_nombre_key UNIQUE (nombre)
);
-- ddl-end --
ALTER TABLE public.sistema OWNER TO gabs;
-- ddl-end --

-- object: public.eje_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.eje_id_seq CASCADE;
CREATE SEQUENCE public.eje_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.eje_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.eje | type: TABLE --
-- DROP TABLE IF EXISTS public.eje CASCADE;
CREATE TABLE public.eje (
	id smallint NOT NULL DEFAULT nextval('public.eje_id_seq'::regclass),
	sistema_id smallint NOT NULL,
	codigo character(1) NOT NULL,
	nombre character varying(40) NOT NULL,
	tipo_mov character varying(12) NOT NULL,
	unidad character varying(8) NOT NULL,
	pulsos_unidad numeric(10,4),
	lazo_isa smallint NOT NULL,
	CONSTRAINT eje_tipo_mov_check CHECK (((tipo_mov)::text = ANY ((ARRAY['rotacional'::character varying, 'lineal'::character varying, 'binario'::character varying])::text[]))),
	CONSTRAINT eje_pkey PRIMARY KEY (id),
	CONSTRAINT eje_sistema_id_codigo_key UNIQUE (sistema_id,codigo)
);
-- ddl-end --
ALTER TABLE public.eje OWNER TO gabs;
-- ddl-end --

-- object: public.punto_io_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.punto_io_id_seq CASCADE;
CREATE SEQUENCE public.punto_io_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.punto_io_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.punto_io | type: TABLE --
-- DROP TABLE IF EXISTS public.punto_io CASCADE;
CREATE TABLE public.punto_io (
	id smallint NOT NULL DEFAULT nextval('public.punto_io_id_seq'::regclass),
	sistema_id smallint NOT NULL,
	eje_id smallint,
	direccion character varying(8) NOT NULL,
	tag_isa character varying(16) NOT NULL,
	tipo_senal character varying(4) NOT NULL,
	descripcion character varying(120) NOT NULL,
	CONSTRAINT punto_io_tipo_senal_check CHECK (((tipo_senal)::text = ANY ((ARRAY['DI'::character varying, 'DO'::character varying, 'PTO'::character varying])::text[]))),
	CONSTRAINT punto_io_pkey PRIMARY KEY (id),
	CONSTRAINT punto_io_tag_isa_key UNIQUE (tag_isa),
	CONSTRAINT punto_io_sistema_id_direccion_key UNIQUE (sistema_id,direccion)
);
-- ddl-end --
ALTER TABLE public.punto_io OWNER TO gabs;
-- ddl-end --

-- object: public.variable_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.variable_id_seq CASCADE;
CREATE SEQUENCE public.variable_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.variable_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.variable | type: TABLE --
-- DROP TABLE IF EXISTS public.variable CASCADE;
CREATE TABLE public.variable (
	id smallint NOT NULL DEFAULT nextval('public.variable_id_seq'::regclass),
	eje_id smallint NOT NULL,
	tag_isa character varying(16) NOT NULL,
	clase character(2) NOT NULL,
	nombre character varying(80) NOT NULL,
	unidad character varying(8) NOT NULL,
	rango_min double precision NOT NULL,
	rango_max double precision NOT NULL,
	CONSTRAINT variable_clase_check CHECK ((clase = ANY (ARRAY['PV'::bpchar, 'MV'::bpchar, 'DV'::bpchar]))),
	CONSTRAINT variable_check CHECK ((rango_min < rango_max)),
	CONSTRAINT variable_pkey PRIMARY KEY (id),
	CONSTRAINT variable_tag_isa_key UNIQUE (tag_isa)
);
-- ddl-end --
ALTER TABLE public.variable OWNER TO gabs;
-- ddl-end --

-- object: public.programa_plc_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.programa_plc_id_seq CASCADE;
CREATE SEQUENCE public.programa_plc_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.programa_plc_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.programa_plc | type: TABLE --
-- DROP TABLE IF EXISTS public.programa_plc CASCADE;
CREATE TABLE public.programa_plc (
	id smallint NOT NULL DEFAULT nextval('public.programa_plc_id_seq'::regclass),
	nombre character varying(40) NOT NULL,
	perfil_app character varying(12) NOT NULL,
	firma character varying(40),
	descripcion character varying(160),
	CONSTRAINT programa_plc_pkey PRIMARY KEY (id),
	CONSTRAINT programa_plc_nombre_key UNIQUE (nombre),
	CONSTRAINT programa_plc_perfil_app_key UNIQUE (perfil_app)
);
-- ddl-end --
ALTER TABLE public.programa_plc OWNER TO gabs;
-- ddl-end --

-- object: public.alarma_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.alarma_id_seq CASCADE;
CREATE SEQUENCE public.alarma_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.alarma_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.alarma | type: TABLE --
-- DROP TABLE IF EXISTS public.alarma CASCADE;
CREATE TABLE public.alarma (
	id smallint NOT NULL DEFAULT nextval('public.alarma_id_seq'::regclass),
	codigo character varying(24) NOT NULL,
	severidad smallint NOT NULL,
	descripcion character varying(160) NOT NULL,
	CONSTRAINT alarma_severidad_check CHECK (((severidad >= 1) AND (severidad <= 3))),
	CONSTRAINT alarma_pkey PRIMARY KEY (id),
	CONSTRAINT alarma_codigo_key UNIQUE (codigo)
);
-- ddl-end --
ALTER TABLE public.alarma OWNER TO gabs;
-- ddl-end --

-- object: public.rol_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.rol_id_seq CASCADE;
CREATE SEQUENCE public.rol_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 32767
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.rol_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.rol | type: TABLE --
-- DROP TABLE IF EXISTS public.rol CASCADE;
CREATE TABLE public.rol (
	id smallint NOT NULL DEFAULT nextval('public.rol_id_seq'::regclass),
	nombre character varying(16) NOT NULL,
	CONSTRAINT rol_pkey PRIMARY KEY (id),
	CONSTRAINT rol_nombre_key UNIQUE (nombre)
);
-- ddl-end --
ALTER TABLE public.rol OWNER TO gabs;
-- ddl-end --

-- object: public.usuario_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.usuario_id_seq CASCADE;
CREATE SEQUENCE public.usuario_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.usuario_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.usuario | type: TABLE --
-- DROP TABLE IF EXISTS public.usuario CASCADE;
CREATE TABLE public.usuario (
	id integer NOT NULL DEFAULT nextval('public.usuario_id_seq'::regclass),
	nombre character varying(32) NOT NULL,
	rol_id smallint NOT NULL,
	clave_hash character varying(200) NOT NULL,
	creado_en timestamp with time zone NOT NULL DEFAULT now(),
	CONSTRAINT usuario_pkey PRIMARY KEY (id),
	CONSTRAINT usuario_nombre_key UNIQUE (nombre)
);
-- ddl-end --
ALTER TABLE public.usuario OWNER TO gabs;
-- ddl-end --

-- object: public.sesion_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.sesion_id_seq CASCADE;
CREATE SEQUENCE public.sesion_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 9223372036854775807
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.sesion_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.sesion | type: TABLE --
-- DROP TABLE IF EXISTS public.sesion CASCADE;
CREATE TABLE public.sesion (
	id bigint NOT NULL DEFAULT nextval('public.sesion_id_seq'::regclass),
	usuario_id integer,
	nombre_usado character varying(32) NOT NULL,
	ip inet NOT NULL,
	instante timestamp with time zone NOT NULL DEFAULT now(),
	exito boolean NOT NULL,
	fin timestamp with time zone,
	CONSTRAINT sesion_pkey PRIMARY KEY (id)
);
-- ddl-end --
ALTER TABLE public.sesion OWNER TO gabs;
-- ddl-end --

-- object: public.ciclo_operacion_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.ciclo_operacion_id_seq CASCADE;
CREATE SEQUENCE public.ciclo_operacion_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 9223372036854775807
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.ciclo_operacion_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.ciclo_operacion | type: TABLE --
-- DROP TABLE IF EXISTS public.ciclo_operacion CASCADE;
CREATE TABLE public.ciclo_operacion (
	id bigint NOT NULL DEFAULT nextval('public.ciclo_operacion_id_seq'::regclass),
	sistema_id smallint NOT NULL,
	programa_id smallint,
	modo character varying(12) NOT NULL,
	inicio timestamp with time zone NOT NULL DEFAULT now(),
	fin timestamp with time zone,
	CONSTRAINT ciclo_operacion_modo_check CHECK (((modo)::text = ANY ((ARRAY['simulacion'::character varying, 'local'::character varying, 'red'::character varying])::text[]))),
	CONSTRAINT ciclo_operacion_check CHECK (((fin IS NULL) OR (fin >= inicio))),
	CONSTRAINT ciclo_operacion_pkey PRIMARY KEY (id)
);
-- ddl-end --
ALTER TABLE public.ciclo_operacion OWNER TO gabs;
-- ddl-end --

-- object: public.muestra_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.muestra_id_seq CASCADE;
CREATE SEQUENCE public.muestra_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 9223372036854775807
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.muestra_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.muestra | type: TABLE --
-- DROP TABLE IF EXISTS public.muestra CASCADE;
CREATE TABLE public.muestra (
	id bigint NOT NULL DEFAULT nextval('public.muestra_id_seq'::regclass),
	ciclo_id bigint NOT NULL,
	variable_id smallint NOT NULL,
	instante timestamp with time zone NOT NULL,
	valor double precision NOT NULL,
	CONSTRAINT muestra_pkey PRIMARY KEY (id)
);
-- ddl-end --
ALTER TABLE public.muestra OWNER TO gabs;
-- ddl-end --

-- object: muestra_variable_instante | type: INDEX --
-- DROP INDEX IF EXISTS public.muestra_variable_instante CASCADE;
CREATE INDEX muestra_variable_instante ON public.muestra
USING btree
(
	variable_id,
	instante
)
WITH (FILLFACTOR = 90);
-- ddl-end --

-- object: public.estado_io_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.estado_io_id_seq CASCADE;
CREATE SEQUENCE public.estado_io_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 9223372036854775807
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.estado_io_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.estado_io | type: TABLE --
-- DROP TABLE IF EXISTS public.estado_io CASCADE;
CREATE TABLE public.estado_io (
	id bigint NOT NULL DEFAULT nextval('public.estado_io_id_seq'::regclass),
	ciclo_id bigint NOT NULL,
	punto_id smallint NOT NULL,
	instante timestamp with time zone NOT NULL,
	valor boolean NOT NULL,
	CONSTRAINT estado_io_pkey PRIMARY KEY (id)
);
-- ddl-end --
ALTER TABLE public.estado_io OWNER TO gabs;
-- ddl-end --

-- object: estado_io_punto_instante | type: INDEX --
-- DROP INDEX IF EXISTS public.estado_io_punto_instante CASCADE;
CREATE INDEX estado_io_punto_instante ON public.estado_io
USING btree
(
	punto_id,
	instante
)
WITH (FILLFACTOR = 90);
-- ddl-end --

-- object: public.orden_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.orden_id_seq CASCADE;
CREATE SEQUENCE public.orden_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 9223372036854775807
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.orden_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.orden | type: TABLE --
-- DROP TABLE IF EXISTS public.orden CASCADE;
CREATE TABLE public.orden (
	id bigint NOT NULL DEFAULT nextval('public.orden_id_seq'::regclass),
	ciclo_id bigint NOT NULL,
	usuario_id integer,
	instante timestamp with time zone NOT NULL DEFAULT now(),
	tipo character varying(16) NOT NULL,
	aceptada boolean NOT NULL,
	motivo character varying(200),
	CONSTRAINT orden_tipo_check CHECK (((tipo)::text = ANY ((ARRAY['homing'::character varying, 'mover'::character varying, 'garra'::character varying, 'detener'::character varying, 'velocidad'::character varying, 'iniciar'::character varying, 'emergencia'::character varying, 'rearmar'::character varying, 'mando'::character varying])::text[]))),
	CONSTRAINT orden_pkey PRIMARY KEY (id)
);
-- ddl-end --
ALTER TABLE public.orden OWNER TO gabs;
-- ddl-end --

-- object: public.orden_parametro | type: TABLE --
-- DROP TABLE IF EXISTS public.orden_parametro CASCADE;
CREATE TABLE public.orden_parametro (
	orden_id bigint NOT NULL,
	eje_id smallint NOT NULL,
	valor double precision NOT NULL,
	CONSTRAINT orden_parametro_pkey PRIMARY KEY (orden_id,eje_id)
);
-- ddl-end --
ALTER TABLE public.orden_parametro OWNER TO gabs;
-- ddl-end --

-- object: public.evento_alarma_id_seq | type: SEQUENCE --
-- DROP SEQUENCE IF EXISTS public.evento_alarma_id_seq CASCADE;
CREATE SEQUENCE public.evento_alarma_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 9223372036854775807
	START WITH 1
	CACHE 1
	NO CYCLE
	OWNED BY NONE;

-- ddl-end --
ALTER SEQUENCE public.evento_alarma_id_seq OWNER TO gabs;
-- ddl-end --

-- object: public.evento_alarma | type: TABLE --
-- DROP TABLE IF EXISTS public.evento_alarma CASCADE;
CREATE TABLE public.evento_alarma (
	id bigint NOT NULL DEFAULT nextval('public.evento_alarma_id_seq'::regclass),
	alarma_id smallint NOT NULL,
	ciclo_id bigint NOT NULL,
	instante timestamp with time zone NOT NULL DEFAULT now(),
	activa boolean NOT NULL,
	detalle character varying(200),
	CONSTRAINT evento_alarma_pkey PRIMARY KEY (id)
);
-- ddl-end --
ALTER TABLE public.evento_alarma OWNER TO gabs;
-- ddl-end --

-- object: public.verificar_limites_variables | type: FUNCTION --
-- DROP FUNCTION IF EXISTS public.verificar_limites_variables() CASCADE;
CREATE FUNCTION public.verificar_limites_variables ()
	RETURNS trigger
	LANGUAGE plpgsql
	VOLATILE 
	CALLED ON NULL INPUT
	SECURITY INVOKER
	PARALLEL UNSAFE
	COST 100
	AS $$
DECLARE
    r variable%ROWTYPE;
BEGIN
    SELECT * INTO r FROM variable WHERE id = NEW.variable_id;
    IF NEW.valor < r.rango_min OR NEW.valor > r.rango_max THEN
        INSERT INTO evento_alarma (alarma_id, ciclo_id, instante, activa, detalle)
        SELECT a.id, NEW.ciclo_id, clock_timestamp(), true,
               format('%s = %s %s fuera de [%s, %s]', r.tag_isa, NEW.valor, r.unidad, r.rango_min, r.rango_max)
        FROM alarma a WHERE a.codigo = 'limite_variable';
        UPDATE sistema SET en_operacion = false
        WHERE id = (SELECT sistema_id FROM ciclo_operacion WHERE id = NEW.ciclo_id);
        RAISE WARNING 'muestra descartada: % = % % fuera de [%, %]',
            r.tag_isa, NEW.valor, r.unidad, r.rango_min, r.rango_max;
        RETURN NULL;
    END IF;
    RETURN NEW;
END;
$$;
-- ddl-end --
ALTER FUNCTION public.verificar_limites_variables() OWNER TO gabs;
-- ddl-end --

-- object: muestra_en_rango | type: TRIGGER --
-- DROP TRIGGER IF EXISTS muestra_en_rango ON public.muestra CASCADE;
CREATE TRIGGER muestra_en_rango
	BEFORE INSERT OR UPDATE
	ON public.muestra
	FOR EACH ROW
	EXECUTE PROCEDURE public.verificar_limites_variables();
-- ddl-end --

-- object: public.historico_telemetria | type: VIEW --
-- DROP VIEW IF EXISTS public.historico_telemetria CASCADE;
CREATE VIEW public.historico_telemetria
AS 
SELECT id,
    ciclo_id,
    variable_id,
    instante,
    valor
   FROM muestra;;
-- ddl-end --
ALTER VIEW public.historico_telemetria OWNER TO gabs;
-- ddl-end --

-- object: public.registro_alertas | type: VIEW --
-- DROP VIEW IF EXISTS public.registro_alertas CASCADE;
CREATE VIEW public.registro_alertas
AS 
SELECT e.id,
    a.codigo AS alarma,
    e.ciclo_id,
    (e.instante AT TIME ZONE 'UTC'::text) AS instante_utc,
    e.activa,
    e.detalle
   FROM (evento_alarma e
     JOIN alarma a ON ((a.id = e.alarma_id)));;
-- ddl-end --
ALTER VIEW public.registro_alertas OWNER TO gabs;
-- ddl-end --

-- object: public.v_ciclo | type: VIEW --
-- DROP VIEW IF EXISTS public.v_ciclo CASCADE;
CREATE VIEW public.v_ciclo
AS 
SELECT c.id,
    c.modo,
    p.nombre AS programa,
    c.inicio,
    c.fin,
    (COALESCE(c.fin, now()) - c.inicio) AS duracion
   FROM (ciclo_operacion c
     LEFT JOIN programa_plc p ON ((p.id = c.programa_id)));;
-- ddl-end --
ALTER VIEW public.v_ciclo OWNER TO gabs;
-- ddl-end --

-- object: public.v_ultima_posicion | type: VIEW --
-- DROP VIEW IF EXISTS public.v_ultima_posicion CASCADE;
CREATE VIEW public.v_ultima_posicion
AS 
SELECT DISTINCT ON (m.variable_id) v.tag_isa,
    v.nombre,
    v.unidad,
    m.valor,
    m.instante
   FROM (muestra m
     JOIN variable v ON ((v.id = m.variable_id)))
  WHERE (v.clase = 'PV'::bpchar)
  ORDER BY m.variable_id, m.instante DESC;;
-- ddl-end --
ALTER VIEW public.v_ultima_posicion OWNER TO gabs;
-- ddl-end --

-- object: eje_sistema_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.eje DROP CONSTRAINT IF EXISTS eje_sistema_id_fkey CASCADE;
ALTER TABLE public.eje ADD CONSTRAINT eje_sistema_id_fkey FOREIGN KEY (sistema_id)
REFERENCES public.sistema (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: punto_io_sistema_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.punto_io DROP CONSTRAINT IF EXISTS punto_io_sistema_id_fkey CASCADE;
ALTER TABLE public.punto_io ADD CONSTRAINT punto_io_sistema_id_fkey FOREIGN KEY (sistema_id)
REFERENCES public.sistema (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: punto_io_eje_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.punto_io DROP CONSTRAINT IF EXISTS punto_io_eje_id_fkey CASCADE;
ALTER TABLE public.punto_io ADD CONSTRAINT punto_io_eje_id_fkey FOREIGN KEY (eje_id)
REFERENCES public.eje (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: variable_eje_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.variable DROP CONSTRAINT IF EXISTS variable_eje_id_fkey CASCADE;
ALTER TABLE public.variable ADD CONSTRAINT variable_eje_id_fkey FOREIGN KEY (eje_id)
REFERENCES public.eje (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: usuario_rol_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.usuario DROP CONSTRAINT IF EXISTS usuario_rol_id_fkey CASCADE;
ALTER TABLE public.usuario ADD CONSTRAINT usuario_rol_id_fkey FOREIGN KEY (rol_id)
REFERENCES public.rol (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: sesion_usuario_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.sesion DROP CONSTRAINT IF EXISTS sesion_usuario_id_fkey CASCADE;
ALTER TABLE public.sesion ADD CONSTRAINT sesion_usuario_id_fkey FOREIGN KEY (usuario_id)
REFERENCES public.usuario (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: ciclo_operacion_sistema_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.ciclo_operacion DROP CONSTRAINT IF EXISTS ciclo_operacion_sistema_id_fkey CASCADE;
ALTER TABLE public.ciclo_operacion ADD CONSTRAINT ciclo_operacion_sistema_id_fkey FOREIGN KEY (sistema_id)
REFERENCES public.sistema (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: ciclo_operacion_programa_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.ciclo_operacion DROP CONSTRAINT IF EXISTS ciclo_operacion_programa_id_fkey CASCADE;
ALTER TABLE public.ciclo_operacion ADD CONSTRAINT ciclo_operacion_programa_id_fkey FOREIGN KEY (programa_id)
REFERENCES public.programa_plc (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: muestra_ciclo_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.muestra DROP CONSTRAINT IF EXISTS muestra_ciclo_id_fkey CASCADE;
ALTER TABLE public.muestra ADD CONSTRAINT muestra_ciclo_id_fkey FOREIGN KEY (ciclo_id)
REFERENCES public.ciclo_operacion (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: muestra_variable_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.muestra DROP CONSTRAINT IF EXISTS muestra_variable_id_fkey CASCADE;
ALTER TABLE public.muestra ADD CONSTRAINT muestra_variable_id_fkey FOREIGN KEY (variable_id)
REFERENCES public.variable (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: estado_io_ciclo_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.estado_io DROP CONSTRAINT IF EXISTS estado_io_ciclo_id_fkey CASCADE;
ALTER TABLE public.estado_io ADD CONSTRAINT estado_io_ciclo_id_fkey FOREIGN KEY (ciclo_id)
REFERENCES public.ciclo_operacion (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: estado_io_punto_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.estado_io DROP CONSTRAINT IF EXISTS estado_io_punto_id_fkey CASCADE;
ALTER TABLE public.estado_io ADD CONSTRAINT estado_io_punto_id_fkey FOREIGN KEY (punto_id)
REFERENCES public.punto_io (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: orden_ciclo_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.orden DROP CONSTRAINT IF EXISTS orden_ciclo_id_fkey CASCADE;
ALTER TABLE public.orden ADD CONSTRAINT orden_ciclo_id_fkey FOREIGN KEY (ciclo_id)
REFERENCES public.ciclo_operacion (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: orden_usuario_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.orden DROP CONSTRAINT IF EXISTS orden_usuario_id_fkey CASCADE;
ALTER TABLE public.orden ADD CONSTRAINT orden_usuario_id_fkey FOREIGN KEY (usuario_id)
REFERENCES public.usuario (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: orden_parametro_orden_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.orden_parametro DROP CONSTRAINT IF EXISTS orden_parametro_orden_id_fkey CASCADE;
ALTER TABLE public.orden_parametro ADD CONSTRAINT orden_parametro_orden_id_fkey FOREIGN KEY (orden_id)
REFERENCES public.orden (id) MATCH SIMPLE
ON DELETE CASCADE ON UPDATE CASCADE;
-- ddl-end --

-- object: orden_parametro_eje_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.orden_parametro DROP CONSTRAINT IF EXISTS orden_parametro_eje_id_fkey CASCADE;
ALTER TABLE public.orden_parametro ADD CONSTRAINT orden_parametro_eje_id_fkey FOREIGN KEY (eje_id)
REFERENCES public.eje (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: evento_alarma_alarma_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.evento_alarma DROP CONSTRAINT IF EXISTS evento_alarma_alarma_id_fkey CASCADE;
ALTER TABLE public.evento_alarma ADD CONSTRAINT evento_alarma_alarma_id_fkey FOREIGN KEY (alarma_id)
REFERENCES public.alarma (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --

-- object: evento_alarma_ciclo_id_fkey | type: CONSTRAINT --
-- ALTER TABLE public.evento_alarma DROP CONSTRAINT IF EXISTS evento_alarma_ciclo_id_fkey CASCADE;
ALTER TABLE public.evento_alarma ADD CONSTRAINT evento_alarma_ciclo_id_fkey FOREIGN KEY (ciclo_id)
REFERENCES public.ciclo_operacion (id) MATCH SIMPLE
ON DELETE RESTRICT ON UPDATE CASCADE;
-- ddl-end --


