# Certificado de seguridad RBAC · brazo XK-JS1-1

- Fecha: 2026-12-15 07:31
- Servidor: `https://localhost:8443`
- Usuarios de prueba: operador `prueba_operador`, observador `prueba_investigador`, público `prueba_publico`
- Resultado: **23 de 23 pruebas aprobadas**

| Prueba | Petición | Esperado | Obtenido | Resultado | Respuesta del servidor |
|---|---|---|---|---|---|
| API sin token | GET /api/v1/kpi | 401 | 401 | APROBADA | falta un token válido: POST /api/v1/token |
| Token inventado (32 bytes aleatorios) | GET /api/v1/alertas/activas | 401 | 401 | APROBADA | falta un token válido: POST /api/v1/token |
| Token vacío en la cabecera | GET /api/v1/kpi | 401 | 401 | APROBADA | falta un token válido: POST /api/v1/token |
| Token del observador alterado en 1 carácter | GET /api/v1/kpi | 401 | 401 | APROBADA | falta un token válido: POST /api/v1/token |
| Estado en vivo sin token | GET /api/estado | 401 | 401 | APROBADA | sesión vencida: vuelva a ingresar |
| Orden de movimiento sin token | POST /api/orden/mover | 401 | 401 | APROBADA | sesión vencida: vuelva a ingresar |
| Orden de movimiento con token inventado | POST /api/orden/mover | 401 | 401 | APROBADA | sesión vencida: vuelva a ingresar |
| Observador: orden de movimiento | POST /api/orden/mover | 403 | 403 | APROBADA | su rol (investigador) solo permite ver el brazo |
| Observador: orden de garra | POST /api/orden/garra | 403 | 403 | APROBADA | su rol (investigador) solo permite ver el brazo |
| Observador: tomar el mando | POST /api/mando | 403 | 403 | APROBADA | su rol (investigador) solo permite ver el brazo |
| Observador: rearmar la planta en la base | POST /api/v1/planta/rearmar | 403 | 403 | APROBADA | solo un operador puede rearmar la planta |
| Observador: historial de sesiones | GET /api/v1/sesiones | 403 | 403 | APROBADA | solo un operador puede ver el historial de sesiones |
| Observador: lectura de telemetría (permitida) | GET /api/v1/telemetria/planta/1 | 200 | 200 | APROBADA | correcto |
| Observador: KPI (permitido) | GET /api/v1/kpi | 200 | 200 | APROBADA | correcto |
| Operador: historial de sesiones (permitido) | GET /api/v1/sesiones | 200 | 200 | APROBADA | correcto |
| Menú de administración desde la red | GET /api/app | 403 | 403 | APROBADA | solo desde la PC del laboratorio |
| Cambio de modo desde la red | POST /api/app/modo | 403 | 403 | APROBADA | solo desde la PC del laboratorio |
| Clave incorrecta al pedir token | POST /api/v1/token | 401 | 401 | APROBADA | usuario o contraseña incorrectos |
| Público: orden de movimiento | POST /api/orden/mover | 403 | 403 | APROBADA | su rol (publico) solo permite ver el brazo |
| Público: tomar el mando | POST /api/mando | 403 | 403 | APROBADA | su rol (publico) solo permite ver el brazo |
| Público: descarga de históricos en CSV | GET /api/v1/telemetria/planta/1 | 403 | 403 | APROBADA | el rol público ve las curvas pero no descarga históricos: pida el rol investigador |
| Público: registro de órdenes | GET /api/v1/ordenes | 403 | 403 | APROBADA | el rol público no ve el registro de órdenes |
| Público: curvas de telemetría (permitido) | GET /api/v1/telemetria/planta/1 | 200 | 200 | APROBADA | correcto |

401 = sin sesión válida; 403 = sesión válida sin permiso para esa acción.
