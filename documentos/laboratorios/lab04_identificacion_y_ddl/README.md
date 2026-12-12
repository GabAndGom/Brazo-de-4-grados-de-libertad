# Laboratorio 4: Identificación, espacio de estados y estructura física de la base

Guía: [`guia_laboratorio_4.pdf`](../../guias/guia_laboratorio_4.pdf) · entrega: 29/09/2026 · estado: entregado

**Informe completo:** [`informe_lab04.pdf`](informe_lab04.pdf)

## Entregables que pide la guía 4 (Definition of Done)

| Entregable | Archivo | Estado |
|---|---|---|
| Informe (bitácora de la fase 2, parte 1) | [`informe_lab04.pdf`](informe_lab04.pdf) | cumplido |
| Script SQL ejecutable (.sql) | [`brazo_4gdl.sql`](../../database/scripts/brazo_4gdl.sql) | cumplido; registro en registro_ejecucion.txt |
| Archivo de telemetría cruda del escalón (.csv) | [`datos`](datos/) | parcial: cuatro escalones del 18/11 con procedencia física confirmada por el equipo; [discrepancia de rótulo y cadencia documentada](procedencia_escalon_20261118.md). Los 26 movimientos del 28/11 y `datos/sintetico/` son conjuntos aparte |
| Modelo continuo identificado y matrices de espacio de estados | [`informe_lab04.pdf`](informe_lab04.pdf) | parcial: K del conteo y tiempo según bandera; falta posición independiente para identificar tau. Matrices A, B(κ) y C = J(q0) cumplidas: la salida es la cinemática directa, con inversa y jacobiano verificados |

## Programas y material de soporte

| Material | Archivo |
|---|---|
| Prueba escalón automatizada y análisis | [`prueba_escalon.py`](prueba_escalon.py) |
| Movimientos reales del 28/11/2026: extracción y análisis | [`analisis_planta.py`](analisis_planta.py) |
| Generador de la tabla y figura de referencia (usa el ejemplo sintético si solo encuentra CSV con rótulo discrepante) | [`resumen_escalon.py`](resumen_escalon.py) |
| Herramienta CASE (pgModeler): modelo físico, DDL regenerado, diagrama y diccionario | [`brazo_4gdl.dbm`](../../database/modelo/pgmodeler/brazo_4gdl.dbm) · [`brazo_4gdl_pgmodeler.sql`](../../database/scripts/brazo_4gdl_pgmodeler.sql) · [diagrama](../../database/modelo/pgmodeler/diagrama_fisico_pgmodeler.png) · [verificación](../../database/scripts/registro_case_pgmodeler.txt) |
| Registro de ejecución del script SQL | [`registro_ejecucion.txt`](../../database/scripts/registro_ejecucion.txt) |
| Ecuación de salida: cinemática directa e inversa, C = J(q0), singularidades y error de la linealización ([figura](datos/linealizacion_salida.png)) | [`cinematica_salida.py`](cinematica_salida.py) (usa `web/js/cinematica.js`) |
| Desarrollo numérico paso a paso de la directa, la inversa y el jacobiano en q0 (tablas del informe) | [`desarrollo_cinematica.py`](desarrollo_cinematica.py) |
| Cálculo de las matrices (Python) | [`espacio_estados_brazo.py`](../lab05_gemelo_y_triggers/espacio_estados_brazo.py) |

Las fuentes LaTeX del informe están en [`../../desarrollo/fuentes/laboratorios/`](../../desarrollo/fuentes/laboratorios/) y se compilan con `python3 desarrollo/compilar_documentos.py`.
