# Laboratorio 5: Gemelo digital, discretización y triggers PL/pgSQL (cierre de la fase 2)

Guía: [`guia_laboratorio_5.pdf`](../../guias/guia_laboratorio_5.pdf) · entrega: 27/10/2026 · estado: entregado

**Informe completo:** [`informe_lab05.pdf`](informe_lab05.pdf)

## Entregables que pide la guía 5 (Definition of Done)

| Entregable | Archivo | Estado |
|---|---|---|
| Archivos de simulación (.slx / .m) y cálculo de rangos | [`gemelo_brazo.slx`](gemelo_brazo.slx), [`espacio_estados_brazo.m`](espacio_estados_brazo.m) | cumplido: ejecutados en MATLAB R2026b el 04/12/2026 (ajuste 99,4–99,9 % frente al conteo PLC del 18/11; [procedencia declarada y rótulo discrepante](../lab04_identificacion_y_ddl/procedencia_escalon_20261118.md)); salidas en [`matlab/`](matlab/) |
| Script SQL de lógica de servidor (funciones y triggers) | [`brazo_4gdl.sql`](../../database/scripts/brazo_4gdl.sql) | cumplido; trigger `verificar_limites_variables()` y vistas `historico_telemetria` / `registro_alertas` con los nombres de la guía; 8 de 8 pruebas ([registro](../../database/scripts/registro_ejecucion_guia5.txt)) |
| Informe de cierre de la fase 2 (fidelidad del gemelo y resiliencia del backend) | [`informe_lab05.pdf`](informe_lab05.pdf) | cumplido; falta la medición con calibre y la firma |

## Programas y material de soporte

| Material | Archivo |
|---|---|
| Generador del modelo de Simulink | [`crear_gemelo_simulink.m`](crear_gemelo_simulink.m) |
| Modelo de Simulink generado y resultados de MATLAB | [`gemelo_brazo.slx`](gemelo_brazo.slx), [`matlab/`](matlab/) |
| Espacio de estados en Python y su salida | [`espacio_estados_brazo.py`](espacio_estados_brazo.py) |
| Salida del cálculo | [`salida_espacio_estados.txt`](salida_espacio_estados.txt) |
| Índice de fidelidad del gemelo | [`indice_fidelidad.py`](indice_fidelidad.py) |
| Salida del índice de fidelidad (Python) con los cuatro ensayos | [`salida_indice_fidelidad.txt`](salida_indice_fidelidad.txt) |
| Plantilla de medición con calibre | [`medicion_calibre.csv`](medicion_calibre.csv) |
| Pruebas de inyección de datos erróneos | [`prueba_reglas.sql`](../../database/scripts/prueba_reglas.sql) |
| Datos reales de la planta (28/11) para cargar en otra PC | [`datos_planta_20261128.sql`](../../database/datos/datos_planta_20261128.sql) · [cómo cargarlos](../../database/datos/LEEME.md) |
| Gemelo digital (app) | [`gemelo-digital`](../../../programas/gemelo-digital/) |

Las fuentes LaTeX del informe están en [`../../desarrollo/fuentes/laboratorios/`](../../desarrollo/fuentes/laboratorios/) y se compilan con `python3 desarrollo/compilar_documentos.py`.
