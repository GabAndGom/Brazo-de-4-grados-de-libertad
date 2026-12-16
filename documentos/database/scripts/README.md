# Scripts de la base de datos

| Archivo | Para qué sirve |
|---|---|
| `brazo_4gdl.sql` | Esquema físico completo de la base (tablas, restricciones, triggers). Es el script principal |
| `brazo_4gdl_catalogo.sql` | Catálogo estático de la planta: componentes, características eléctricas, documentos e intervenciones. Se ejecuta después de `brazo_4gdl.sql` |
| `brazo_4gdl_pgmodeler.sql` | DDL regenerado desde pgModeler (herramienta CASE) |
| `datos_sinteticos.sql` | Datos sintéticos para probar la base. No son mediciones de la planta |
| `prueba_reglas.sql` | Pruebas del trigger de seguridad y de las reglas de la base |
| `consultas_kpi.sql` | Consultas del dashboard y de control, una por cada elemento de los mockups del laboratorio 2 |
| `exportar_datos_planta.py` | Exporta la telemetría real de la planta guardada por la app, para cargarla en otra PC (sin usuarios ni sesiones) |
| `respaldo.sh`, `respaldo.bat` | Respaldo programado (`pg_dump`) en Linux y Windows |
| `registro_*.txt` | Salidas guardadas de las ejecuciones, como evidencia |

El modelo entidad-relación está en [`../modelo/`](../modelo/).
