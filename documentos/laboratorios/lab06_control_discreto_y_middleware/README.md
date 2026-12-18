# Laboratorio 6: Control discreto en el PLC y middleware de telemetría

Guía: [`guia_laboratorio_6.pdf`](../../guias/guia_laboratorio_6.pdf) · entrega: 24/11/2026 · estado: en curso

**Informe completo:** [`informe_lab06.pdf`](informe_lab06.pdf)

## Entregables que pide la guía 6 (Definition of Done)

| Entregable | Archivo | Estado |
|---|---|---|
| Código fuente del PLC (.mwp) con interrupción y ecuación de diferencias | [`plc`](../../../programas/gemelo-digital/plc/) | parcial: brazo_gemelo.mwp + pi_lazo_flotante.awl (sin cargar en el PLC) |
| Flujo del middleware (Python) con JSON e inserción en PostgreSQL | [`telemetria.py`](../../../programas/gemelo-digital/app/telemetria.py) | cumplido: probado con la planta real, 27 074 muestras sin duplicados ([auditoría](salida_auditoria_insercion.txt)) |
| Bitácora lazo abierto frente a lazo cerrado | [`lazo_abierto_vs_cerrado.png`](lazo_abierto_vs_cerrado.png) | parcial: simulada (pérdida de pasos simulada); medirla requiere un sensor de posición |
| Informe del laboratorio | [`informe_lab06.pdf`](informe_lab06.pdf) | cumplido |

## Programas y material de soporte

| Material | Archivo |
|---|---|
| Diseño del PI y prueba de lazo flotante | [`pi_discreto.py`](pi_discreto.py) |
| Bitácora lazo abierto frente a cerrado (simulación con pérdida de pasos) | [`lazo_abierto_vs_cerrado.py`](lazo_abierto_vs_cerrado.py) · [salida](salida_lazo_abierto_vs_cerrado.txt) · [figura](lazo_abierto_vs_cerrado.png) |
| Lo mismo en MATLAB | [`pi_discreto.m`](pi_discreto.m) |
| Registro de la prueba de lazo flotante en el PLC | [`lazo_flotante_PLC_20261215_132838.csv`](lazo_flotante_PLC_20261215_132838.csv) |
| Auditoría de inserción con la planta real (tarea 39) | [`auditoria_insercion.sql`](auditoria_insercion.sql) · [`salida_auditoria_insercion.txt`](salida_auditoria_insercion.txt) |
| Middleware completo | [`app`](../../../programas/gemelo-digital/app/) |

Las fuentes LaTeX del informe están en [`../../desarrollo/fuentes/laboratorios/`](../../desarrollo/fuentes/laboratorios/) y se compilan con `python3 desarrollo/compilar_documentos.py`.
