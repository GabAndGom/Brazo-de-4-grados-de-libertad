/* Habilidades del equipo II/2026 y su evidencia en el repositorio.
 * r: ruta del archivo en el repositorio (se abre en el visor de la página si está en el catálogo; si no, en GitHub).
 * u: enlace externo (GitHub) cuando la evidencia no es un archivo.
 * Cada habilidad de un integrante apunta (ref) a una habilidad del equipo; si no trae su propia evidencia (ev),
 * hereda la de esa habilidad.
 */
window.HABILIDADES = {
  repo: 'GabAndGom/Brazo-de-4-grados-de-libertad',

  integrantes: [
    { id: 'gabriel', nombre: 'Gabriel Andrés Gómez Calla', corto: 'Gabriel', iniciales: 'GG', mencion: 'Control (ETN-902 y ETN-1034)' },
    { id: 'roman', nombre: 'Román Abner Machicado Arequipa', corto: 'Román', iniciales: 'RM', mencion: 'Control (ETN-902 y ETN-1034)' },
    { id: 'lenin', nombre: 'José Lenin Mamani Choque', corto: 'Lenin', iniciales: 'LM', mencion: 'Control (ETN-902 y ETN-1034)' },
    { id: 'miguel', nombre: 'Miguel Alejandro Lima Huarachi', corto: 'Miguel', iniciales: 'ML', mencion: 'Control y Cómputo (ETN-902, ETN-1034 y ETN-1000)' },
    { id: 'eduardo', nombre: 'Marco Eduardo Chura Rondo', corto: 'Eduardo', iniciales: 'EC', mencion: 'Cómputo (ETN-1000)' }
  ],

  grupos: [
    { id: 'ing', titulo: 'Competencias de ingeniería', texto: 'Modelar, diseñar y analizar el sistema completo: mecanismo, dinámica, control y datos.' },
    { id: 'met', titulo: 'Habilidades metodológicas', texto: 'Cómo se trabajó: auditar lo heredado, documentar con normas, validar frente a la planta y versionar todo.' },
    { id: 'ins', titulo: 'Destrezas instrumentales', texto: 'Herramientas y equipos que el equipo aprendió a usar para producir los entregables.' }
  ],

  habilidades: [
    // ------------------------------------------------------------ competencias de ingeniería
    {
      id: 'ing-arquitectura', grupo: 'ing',
      titulo: 'Arquitectura de automatización en tres capas',
      texto: 'Diseño de la cadena PLC, middleware y base de datos relacional para operar el brazo y registrar su telemetría sin que la base frene a la máquina.',
      ev: [
        { t: 'Arquitectura del gemelo digital', r: 'programas/gemelo-digital/manual/arquitectura_gemelo_digital.pdf' },
        { t: 'Middleware de telemetría (lectura del PLC y registro en PostgreSQL)', r: 'programas/gemelo-digital/app/telemetria.py' },
        { t: 'Protocolo PPI implementado para el S7-200', r: 'programas/gemelo-digital/app/ppi.py' },
        { t: 'Auditoría de 27 074 muestras reales: sin duplicados ni valores fuera de rango', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/salida_auditoria_insercion.txt' },
        { t: 'Informe del laboratorio 6', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/informe_lab06.pdf' }
      ]
    },
    {
      id: 'ing-cinematica', grupo: 'ing',
      titulo: 'Modelado cinemático de un mecanismo no cartesiano',
      texto: 'Cinemática directa e inversa y jacobiano del brazo, cuyo carro Y mueve la garra en arco a través de una biela; validada en 2205 poses sin singularidades.',
      ev: [
        { t: 'Informe de cinemática y modelo 3D', r: 'planta/modelo-3d/informe/informe_cinematica_modelo_3d.pdf' },
        { t: 'Modelo cinemático integral en MATLAB (Live Script)', r: 'planta/modelo-3d/cinematica/modelo_cinematico_xk_js1_1.m' },
        { t: 'Cinemática usada por la página, la app y el gemelo', r: 'web/js/cinematica.js' },
        { t: 'Pruebas de ida y vuelta y del jacobiano', r: 'planta/modelo-3d/cinematica/salida_pruebas_cinematica.txt' }
      ]
    },
    {
      id: 'ing-modelado', grupo: 'ing',
      titulo: 'Modelado dinámico e identificación de la planta',
      texto: 'Diagrama fenomenológico del brazo en lazo abierto, identificación por ensayos de escalón en la planta real y representación en espacio de estados con análisis de controlabilidad y observabilidad.',
      ev: [
        { t: 'Diagrama de bloques fenomenológico', r: 'documentos/documentacion/manuales_inversa/diagrama_bloques_fenomenologico.png' },
        { t: 'Ensayos de escalón en la planta real (1000 a 4000 Hz)', r: 'documentos/laboratorios/lab04_identificacion_y_ddl/datos/escalon_planta.png' },
        { t: 'Datos del ensayo a 1000 Hz', r: 'documentos/laboratorios/lab04_identificacion_y_ddl/datos/escalon_X_1000Hz_20261205_104205.csv' },
        { t: 'Modelo en espacio de estados (Python)', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/espacio_estados_brazo.py' },
        { t: 'Salida: controlabilidad y observabilidad', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/salida_espacio_estados.txt' },
        { t: 'Informe del laboratorio 4', r: 'documentos/laboratorios/lab04_identificacion_y_ddl/informe_lab04.pdf' }
      ]
    },
    {
      id: 'ing-discreto', grupo: 'ing',
      titulo: 'Discretización y estabilidad de sistemas discretos',
      texto: 'Paso de modelos continuos a discretos con retención de orden cero al periodo del PLC (25 ms) y análisis de estabilidad por la ubicación de los polos en el plano z.',
      ev: [
        { t: 'Informe del laboratorio 5 (discretización)', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/informe_lab05.pdf' },
        { t: 'Gemelo continuo y discreto en Simulink', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/gemelo_brazo.slx' },
        { t: 'Diseño en el plano z (polos del lazo cerrado)', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/pi_discreto.m' },
        { t: 'Periodo de muestreo medido en el PLC: 24,997 ms', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/ts_plc_20261215.txt' }
      ]
    },
    {
      id: 'ing-control', grupo: 'ing',
      titulo: 'Diseño de controladores discretos',
      texto: 'PI por ubicación de polos y LQR con la ecuación de Riccati resuelta analíticamente, verificados en simulación y, el PI, dentro del PLC en lazo flotante.',
      ev: [
        { t: 'PI en el PLC: interrupción de 25 ms', r: 'programas/gemelo-digital/plc/pi_lazo_flotante.awl' },
        { t: 'Prueba en lazo flotante: 0 Hz de diferencia con el diseño', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/lazo_flotante_PLC_20261215_132838.csv' },
        { t: 'Cálculo del LQR', r: 'documentos/laboratorios/lab07_lqr_dashboard_y_rbac/lqr_brazo.m' },
        { t: 'Salida del LQR', r: 'documentos/laboratorios/lab07_lqr_dashboard_y_rbac/salida_lqr.txt' },
        { t: 'Informe del laboratorio 7', r: 'documentos/laboratorios/lab07_lqr_dashboard_y_rbac/informe_lab07.pdf' }
      ]
    },
    {
      id: 'ing-datos', grupo: 'ing',
      titulo: 'Diseño de bases de datos industriales',
      texto: 'Modelo entidad-relación a partir de los requerimientos de la planta, normalizado hasta tercera forma normal e implementado en PostgreSQL con llaves foráneas, dominios y triggers que rechazan datos fuera de rango.',
      ev: [
        { t: 'Diagrama entidad-relación', r: 'documentos/database/modelo/er_brazo.pdf' },
        { t: 'Modelo de operación con atributos y tipos', r: 'documentos/database/modelo/er_operacion_atributos.png' },
        { t: 'Script de la base (DDL y triggers PL/pgSQL)', r: 'documentos/database/scripts/brazo_4gdl.sql' },
        { t: 'Catálogo estático de la planta (DDL y DML)', r: 'documentos/database/scripts/brazo_4gdl_catalogo.sql' },
        { t: 'Documentación de la base de datos', r: 'documentos/database/documentacion/base_datos_brazo.pdf' },
        { t: 'Informe del laboratorio 3 (normalización paso a paso)', r: 'documentos/laboratorios/lab03_git_y_modelo_er/informe_lab03.pdf' }
      ]
    },

    // ------------------------------------------------------------ habilidades metodológicas
    {
      id: 'met-auditoria', grupo: 'met',
      titulo: 'Auditoría Kaizen e ingeniería inversa de la planta heredada',
      texto: 'Levantamiento del brazo tal como estaba: ficha técnica desde los datasheets, comparación del plano histórico con el cableado real y lectura del programa original del PLC.',
      ev: [
        { t: 'Informe del laboratorio 1 (auditoría)', r: 'documentos/laboratorios/lab01_auditoria/informe_lab01.pdf' },
        { t: 'Plano eléctrico histórico', r: 'documentos/documentacion/planos_isa/electrico/brazo_electrico_historico.dwg' },
        { t: 'Datasheets de la instrumentación', r: 'planta/datasheets/README.md' },
        { t: 'Ingeniería inversa del programa original del PLC', r: 'programas/plc/ingenieria-inversa/README.md' },
        { t: 'Manual técnico (ciclo de vida y Kaizen)', r: 'programas/gemelo-digital/manual/manual_tecnico.pdf' }
      ]
    },
    {
      id: 'met-planos', grupo: 'met',
      titulo: 'Documentación técnica con normas',
      texto: 'Planos P&ID con la simbología ANSI/ISA-5.1, plano eléctrico con IEC 60617 y plano mecánico con carimbo, en AutoCAD.',
      ev: [
        { t: 'P&ID versión 2.0 (ISA-5.1)', r: 'documentos/documentacion/planos_isa/pid/brazo_pid_v2.pdf' },
        { t: 'Plano eléctrico versión 2.0 (IEC 60617)', r: 'documentos/documentacion/planos_isa/electrico/brazo_electrico_v2.pdf' },
        { t: 'Plano mecánico XKJS1-MEC-01', r: 'documentos/documentacion/plano_mecanico/XKJS1-MEC-01_Plano_Mecanico.pdf' },
        { t: 'Guía de lectura de los planos', r: 'documentos/documentacion/planos_isa/guia_lectura_planos.pdf' },
        { t: 'Informe del laboratorio 2', r: 'documentos/laboratorios/lab02_planos_e_interfaces/informe_lab02.pdf' }
      ]
    },
    {
      id: 'met-interfaces', grupo: 'met',
      titulo: 'Diseño de interfaces ligadas al modelo de datos',
      texto: 'Mockups de la interfaz de operación y dashboard, donde cada elemento visual corresponde a un campo de la base de datos.',
      ev: [
        { t: 'Mockups y organigrama del laboratorio 2', r: 'documentos/database/mockups/lab2_mockups_y_organigrama.pdf' },
        { t: 'Dashboard del ERP', r: 'documentos/database/interfaz/dashboard_erp.png' },
        { t: 'Dashboard conectado a PostgreSQL', r: 'programas/gemelo-digital/app/ui/dashboard.html' }
      ]
    },
    {
      id: 'met-validacion', grupo: 'met',
      titulo: 'Validación experimental frente a la planta real',
      texto: 'Contraste de modelos y sistemas con mediciones: fidelidad del gemelo con calibre, cortes del tren de pulsos ante cada paro, prueba de estrés y pruebas de la base con datos erróneos en transacciones que se deshacen.',
      ev: [
        { t: 'Medición con calibre en 11 poses (fidelidad 82,3 %)', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/medicion_calibre.csv' },
        { t: 'Índice de fidelidad frente a la planta', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/salida_indice_fidelidad_planta.txt' },
        { t: 'Corte del tren de pulsos ante paros y fallas', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/resultados_corte_tren.md' },
        { t: 'Prueba de estrés con la planta real', r: 'documentos/laboratorios/lab08_modbus_api_y_cierre/resultados_estres_planta.md' },
        { t: 'Pruebas de las reglas de la base (inyección de datos erróneos)', r: 'documentos/database/scripts/prueba_reglas.sql' }
      ]
    },
    {
      id: 'met-git', grupo: 'met',
      titulo: 'Gestión del proyecto con control de versiones',
      texto: 'Repositorio único con ramas por tarea, pull requests revisados y el ciclo de vida del software documentado.',
      ev: [
        { t: 'Pull requests fusionados', u: 'https://github.com/GabAndGom/Brazo-de-4-grados-de-libertad/pulls?q=is%3Apr+is%3Amerged' },
        { t: 'Aportes de cada integrante', u: 'https://github.com/GabAndGom/Brazo-de-4-grados-de-libertad/graphs/contributors' },
        { t: 'Informe del laboratorio 3 (Git y estructura del repositorio)', r: 'documentos/laboratorios/lab03_git_y_modelo_er/informe_lab03.pdf' }
      ]
    },

    // ------------------------------------------------------------ destrezas instrumentales
    {
      id: 'ins-matlab', grupo: 'ins',
      titulo: 'Modelado y simulación en MATLAB y Simulink',
      texto: 'Gemelo del brazo en Simulink con bloques de espacio de estados continuo y discreto, generado por script y comparado con los ensayos.',
      ev: [
        { t: 'Script que arma el modelo de Simulink', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/crear_gemelo_simulink.m' },
        { t: 'Modelo gemelo_brazo.slx', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/gemelo_brazo.slx' },
        { t: 'Salida de Simulink: ajuste de 99,8 % en simulación', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/matlab/salida_simulink_MATLAB.txt' }
      ]
    },
    {
      id: 'ins-cad', grupo: 'ins',
      titulo: 'Diseño asistido por computadora',
      texto: 'Planos en AutoCAD y piezas y ensambles del brazo en Inventor, base del modelo 3D articulado.',
      ev: [
        { t: 'Piezas y ensambles en Inventor', r: 'planta/modelo-3d/inventor/README.md' },
        { t: 'P&ID en AutoCAD (DWG)', r: 'documentos/documentacion/planos_isa/pid/brazo_pid_v2.dwg' },
        { t: 'Plano eléctrico en AutoCAD (DWG)', r: 'documentos/documentacion/planos_isa/electrico/brazo_electrico_v2.dwg' }
      ]
    },
    {
      id: 'ins-plc', grupo: 'ins',
      titulo: 'Programación e interpretación del PLC S7-200',
      texto: 'Lectura de la lógica existente y su relación con sensores y actuadores; programa nuevo con trenes de pulsos, finales de carrera, watchdog e interrupciones.',
      ev: [
        { t: 'Programa original del PLC (ingeniería inversa)', r: 'programas/plc/ingenieria-inversa/README.md' },
        { t: 'Programa del gemelo: PTO, finales de carrera y watchdog', r: 'programas/gemelo-digital/plc/brazo_gemelo.awl' },
        { t: 'Interrupción temporizada del PI', r: 'programas/gemelo-digital/plc/pi_lazo_flotante.awl' }
      ]
    },
    {
      id: 'ins-comunicaciones', grupo: 'ins',
      titulo: 'Servicios de datos y comunicaciones industriales',
      texto: 'Publicación de los datos con una API REST protegida por token, control de acceso por roles y pasarela Modbus TCP hacia el PLC.',
      ev: [
        { t: 'API REST del ERP', r: 'programas/gemelo-digital/app/api_erp.py' },
        { t: 'Certificado de control de acceso por roles: 23 de 23 pruebas', r: 'documentos/laboratorios/lab07_lqr_dashboard_y_rbac/certificado_rbac_20261215_0731.md' },
        { t: 'Pasarela Modbus TCP', r: 'programas/gemelo-digital/app/modbus.py' },
        { t: 'Mapa de registros Modbus', r: 'documentos/laboratorios/lab08_modbus_api_y_cierre/mapa_registros_modbus.md' }
      ]
    },
    {
      id: 'ins-case', grupo: 'ins',
      titulo: 'Herramientas CASE y gestión de bases de datos',
      texto: 'Modelado y documentación de la base en pgModeler, administración en PostgreSQL y respaldos verificados.',
      ev: [
        { t: 'Modelo en pgModeler', r: 'documentos/database/modelo/pgmodeler/brazo_4gdl.dbm' },
        { t: 'Script de respaldo', r: 'documentos/database/scripts/respaldo.sh' },
        { t: 'Registro de respaldos', r: 'documentos/database/scripts/registro_respaldo.txt' }
      ]
    }
  ],

  // Habilidades declaradas por cada integrante (redactadas a nivel de ingeniería), con su habilidad del equipo
  porIntegrante: {
    gabriel: [
      { ref: 'ing-arquitectura', texto: 'Diseño de arquitecturas de automatización industrial en tres capas (PLC, middleware y base de datos).' },
      { ref: 'ing-cinematica', texto: 'Modelado cinemático de mecanismos no cartesianos: cinemática directa, inversa y jacobiano.' },
      { ref: 'ing-modelado', tambien: ['ing-discreto'], texto: 'Modelado en espacio de estados: identificación de la planta, discretización y análisis de controlabilidad y observabilidad.' },
      { ref: 'ing-control', texto: 'Diseño de controladores discretos (PI por ubicación de polos y LQR), verificados en simulación y en el PLC en lazo flotante.' },
      { ref: 'ing-datos', texto: 'Diseño de bases de datos industriales con integridad a nivel de datos (PostgreSQL normalizado a tercera forma normal y triggers PL/pgSQL).' },
      { ref: 'met-git', texto: 'Gestión de proyectos de ingeniería con control de versiones (Git y GitHub) y ciclo de vida del software.' },
      { ref: 'met-validacion', texto: 'Validación experimental de modelos y sistemas frente a la planta real.' }
    ],
    roman: [
      { ref: 'ing-modelado', texto: 'Modelado matemático y análisis fenomenológico del brazo robótico.',
        ev: [{ t: 'Diagrama de bloques fenomenológico', r: 'documentos/documentacion/manuales_inversa/diagrama_bloques_fenomenologico.png' },
             { t: 'Informe del laboratorio 1', r: 'documentos/laboratorios/lab01_auditoria/informe_lab01.pdf' }] },
      { ref: 'ing-modelado', texto: 'Identificación de sistemas mediante ensayos de escalón.',
        ev: [{ t: 'Ensayos de escalón en la planta real', r: 'documentos/laboratorios/lab04_identificacion_y_ddl/datos/escalon_planta.png' },
             { t: 'Informe del laboratorio 4', r: 'documentos/laboratorios/lab04_identificacion_y_ddl/informe_lab04.pdf' }] },
      { ref: 'ing-modelado', texto: 'Representación de sistemas dinámicos en espacio de estados.',
        ev: [{ t: 'Modelo en espacio de estados', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/espacio_estados_brazo.m' },
             { t: 'Salida del análisis', r: 'documentos/laboratorios/lab05_gemelo_y_triggers/salida_espacio_estados.txt' }] },
      { ref: 'ing-discreto', texto: 'Discretización de modelos continuos.' },
      { ref: 'ing-discreto', texto: 'Análisis de estabilidad de sistemas discretos.' },
      { ref: 'ing-cinematica', texto: 'Cinemática directa del brazo robótico.' },
      { ref: 'met-auditoria', texto: 'Ingeniería inversa de la planta y aplicación de la metodología Kaizen.' },
      { ref: 'met-git', texto: 'Control de versiones y trabajo colaborativo con Git y GitHub.' },
      { ref: 'ins-plc', texto: 'Interpretación de la lógica de control del PLC y de su interacción con sensores y actuadores.' },
      { ref: 'met-planos', tambien: ['ins-cad'], texto: 'Diseño e interpretación de planos mecánicos, eléctricos y P&ID en AutoCAD.' },
      { ref: 'ins-matlab', texto: 'Modelado y simulación de sistemas de control en MATLAB y Simulink.' }
    ],
    lenin: [
      { ref: 'ing-cinematica', texto: 'Modelado cinemático directo e inverso del brazo.' },
      { ref: 'ing-modelado', texto: 'Modelado en diagrama de bloques de la planta en lazo abierto con supervisión discreta.',
        ev: [{ t: 'Diagrama de bloques fenomenológico', r: 'documentos/documentacion/manuales_inversa/diagrama_bloques_fenomenologico.png' }] },
      { ref: 'met-auditoria', texto: 'Auditoría Kaizen e ingeniería inversa de activos heredados.' },
      { ref: 'met-auditoria', texto: 'Reporte de discrepancias entre el plano histórico y la planta real.',
        ev: [{ t: 'Plano eléctrico histórico', r: 'documentos/documentacion/planos_isa/electrico/brazo_electrico_historico.dwg' },
             { t: 'P&ID histórico', r: 'documentos/documentacion/planos_isa/pid/brazo_pid_historico.dwg' },
             { t: 'Informe del laboratorio 1', r: 'documentos/laboratorios/lab01_auditoria/informe_lab01.pdf' }] },
      { ref: 'met-auditoria', texto: 'Levantamiento de la ficha técnica de la instrumentación a partir de datasheets.',
        ev: [{ t: 'Datasheets de la instrumentación', r: 'planta/datasheets/README.md' },
             { t: 'Informe del laboratorio 1', r: 'documentos/laboratorios/lab01_auditoria/informe_lab01.pdf' }] },
      { ref: 'met-git', texto: 'Control de versiones con Git y GitHub en un repositorio compartido.' },
      { ref: 'met-planos', tambien: ['ins-cad'], texto: 'Planos P&ID con ANSI/ISA-5.1 y planos eléctricos con IEC 60617 en AutoCAD.' },
      { ref: 'ins-cad', texto: 'Diseño de piezas y ensambles en CAD 3D (AutoCAD e Inventor).' }
    ],
    miguel: [
      { ref: 'ing-arquitectura', texto: 'Diseño de la telemetría entre el PLC y la computadora en un modelo de tres capas.' },
      { ref: 'met-planos', texto: 'Elaboración e interpretación de diagramas P&ID con la norma ISA-5.1.',
        ev: [{ t: 'P&ID versión 2.0', r: 'documentos/documentacion/planos_isa/pid/brazo_pid_v2.pdf' },
             { t: 'Guía de lectura de los planos', r: 'documentos/documentacion/planos_isa/guia_lectura_planos.pdf' }] },
      { ref: 'ing-datos', texto: 'Diseño de diagramas entidad-relación a partir del universo del discurso.',
        ev: [{ t: 'Diagrama entidad-relación', r: 'documentos/database/modelo/er_brazo.pdf' }] },
      { ref: 'ing-datos', texto: 'Normalización del modelo entidad-relación e implementación en el modelo físico con restricciones de integridad.',
        ev: [{ t: 'Script de la base con restricciones', r: 'documentos/database/scripts/brazo_4gdl.sql' },
             { t: 'Informe del laboratorio 3', r: 'documentos/laboratorios/lab03_git_y_modelo_er/informe_lab03.pdf' }] },
      { ref: 'ing-cinematica', texto: 'Análisis de la cinemática directa e inversa a partir de la geometría del brazo, relacionada con la teoría de control.',
        ev: [{ t: 'Modelo cinemático integral en MATLAB', r: 'planta/modelo-3d/cinematica/modelo_cinematico_xk_js1_1.m' }] },
      { ref: 'ing-discreto', texto: 'Discretización de modelos continuos de primer y segundo orden.' },
      { ref: 'met-git', texto: 'Control de la documentación del proyecto con GitHub.' }
    ],
    eduardo: [
      { ref: 'ing-arquitectura', texto: 'Diseño de arquitecturas de datos en tres capas (PLC, middleware y base de datos relacional) para la telemetría de una planta industrial.' },
      { ref: 'ing-datos', texto: 'Modelado de bases de datos a partir de requerimientos: diagrama entidad-relación y normalización hasta tercera forma normal.',
        ev: [{ t: 'Modelo de operación con atributos', r: 'documentos/database/modelo/er_operacion_atributos.png' },
             { t: 'Catálogo estático de la planta', r: 'documentos/database/modelo/er_catalogo_estatico.png' },
             { t: 'Informe del laboratorio 3', r: 'documentos/laboratorios/lab03_git_y_modelo_er/informe_lab03.pdf' }] },
      { ref: 'ing-datos', texto: 'Implementación física de bases de datos en PostgreSQL mediante scripts SQL (DDL y DML).',
        ev: [{ t: 'Catálogo estático (DDL y DML)', r: 'documentos/database/scripts/brazo_4gdl_catalogo.sql' },
             { t: 'Script de la base', r: 'documentos/database/scripts/brazo_4gdl.sql' }] },
      { ref: 'ing-datos', texto: 'Protección de la integridad de los datos con llaves foráneas, restricciones de dominio y triggers en PL/pgSQL.',
        ev: [{ t: 'Script de la base con triggers', r: 'documentos/database/scripts/brazo_4gdl.sql' },
             { t: 'Documentación de la base de datos', r: 'documentos/database/documentacion/base_datos_brazo.pdf' }] },
      { ref: 'ing-arquitectura', texto: 'Desarrollo de un middleware en Python que lleva los datos del PLC a la base de datos en formato JSON.',
        ev: [{ t: 'Middleware de telemetría', r: 'programas/gemelo-digital/app/telemetria.py' },
             { t: 'Auditoría de la inserción', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/salida_auditoria_insercion.txt' }] },
      { ref: 'met-interfaces', texto: 'Diseño de interfaces de usuario (mockups y dashboard) que relacionan cada elemento visual con su campo en la base de datos.' },
      { ref: 'met-validacion', texto: 'Validación de la base con inyección de datos erróneos y con datos reales de la planta, en transacciones que se deshacen.',
        ev: [{ t: 'Pruebas de las reglas de la base', r: 'documentos/database/scripts/prueba_reglas.sql' },
             { t: 'Auditoría con datos reales', r: 'documentos/laboratorios/lab06_control_discreto_y_middleware/auditoria_insercion.sql' }] },
      { ref: 'met-git', texto: 'Gestión del proyecto con control de versiones (Git y GitHub) y ciclo de vida del software.' },
      { ref: 'ins-comunicaciones', texto: 'Publicación de datos mediante una API REST y un dashboard web con control de acceso por roles.',
        ev: [{ t: 'API REST del ERP', r: 'programas/gemelo-digital/app/api_erp.py' },
             { t: 'Certificado de control de acceso por roles', r: 'documentos/laboratorios/lab07_lqr_dashboard_y_rbac/certificado_rbac_20261215_0731.md' },
             { t: 'Dashboard conectado a PostgreSQL', r: 'programas/gemelo-digital/app/ui/dashboard.html' }] },
      { ref: 'ins-case', texto: 'Uso de herramientas CASE y gestores de bases de datos (pgModeler y PostgreSQL) para modelar, documentar y respaldar la base.' }
    ]
  }
};
