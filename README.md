<div align="center">

# 🦾 Brazo robótico didáctico de 4 GDL · XK-JS1-1

**Laboratorio de Control · Carrera de Ingeniería Electrónica · UMSA**

Sistemas de Control II (ETN-902) · Aplicación de Técnicas de Control (ETN-1034) · Bases de Datos (ETN-1000)

Repositorio de la escuadra del brazo de 4 GDL: auditoría, planos v2.0, base de datos, programas del PLC, **gemelo digital** (cinemática, modelo 3D y operación local y remota) e informes de los 8 laboratorios.

[![Página](https://img.shields.io/badge/Página-Ver%20documentación-f08a24?style=for-the-badge)](https://brazo-4gdl.pages.dev/)
[![PLC](https://img.shields.io/badge/PLC-S7--200%20CPU%20224-00646E?style=for-the-badge&logo=siemens)](#ficha-técnica-del-hardware)
[![Gestión](https://img.shields.io/badge/Gestión-II%2F2026-2f7fc1?style=for-the-badge)](#avance-por-semestre)
[![Normas](https://img.shields.io/badge/Normas-ISA%20S5.1%20·%20IEC%2060617-8b1e1e?style=for-the-badge)](planta/normativas)

<img src="galeria/brazo_vista_general.jpg" alt="Brazo XK-JS1-1 en el Laboratorio de Control" width="720">

[Descripción](#descripción) ·
[Hardware](#ficha-técnica-del-hardware) ·
[E/S del PLC](#mapa-de-entradas-y-salidas) ·
[Cinemática y 3D](#cinemática-y-modelo-3d) ·
[Control](#arquitectura-de-control) ·
[Datos](#arquitectura-de-datos) ·
[Avance](#avance-por-semestre) ·
[Repositorio](#estructura-del-repositorio) ·
[Equipo](#equipo)

</div>

---

## Descripción

El **XK-JS1-1** es un brazo manipulador didáctico de 4 grados de libertad: desplazamiento en los ejes **X, Y y Z** y la acción de sujeción de la **garra**. Cada eje lo mueve un motor paso a paso con su driver, comandado por un **PLC Siemens S7-200 (CPU 224)** mediante trenes de pulsos. La garra es un solenoide de 24 V accionado por relé.

El brazo **no tiene encoders**. El PLC estima la posición contando pulsos (`q_est = q0 + Np·Δq`), y solo recibe referencias discretas de los finales de carrera (X, Y) y del sensor inductivo (Z). Por eso el sistema trabaja en **lazo abierto con supervisión discreta**: la acción de control mueve el eje, pero la posición real no vuelve al controlador (`u(t) → y(t)`, pero `y(t) ↛ u(t)`).

En la gestión II/2026 el brazo es una de las cuatro plantas del **laboratorio integrado** de ETN-902, ETN-1034 y ETN-1000. El trabajo sigue el ciclo de vida del desarrollo de sistemas con mejora continua **Kaizen**. Este repositorio reúne los informes, planos, programas, datasheets y la base de datos del proyecto, que también se pueden consultar en la **[página del proyecto](https://brazo-4gdl.pages.dev/)**.

## Ficha técnica del hardware

Levantamiento por inspección física y medición pasiva (Informe 1, II-2026).

<table>
  <tr>
    <td align="center" width="33%"><img src="galeria/plc_s7-200_cpu224.jpg" width="240" alt="PLC S7-200 CPU 224"><br><b>PLC S7-200 CPU 224</b></td>
    <td align="center" width="33%"><img src="galeria/drivers_2m542_2m530.jpg" width="240" alt="Drivers 2M542 y 2M530"><br><b>Drivers 2M542 y 2M530</b></td>
    <td align="center" width="33%"><img src="galeria/motores_nema23_ejes_xy.jpg" width="240" alt="Motores NEMA 23 (X-Y)"><br><b>Motores NEMA 23 (X-Y)</b></td>
  </tr>
  <tr>
    <td align="center"><img src="galeria/eje_z_sensor_inductivo.jpg" width="240" alt="Eje Z y sensor inductivo"><br><b>Eje Z y sensor inductivo</b></td>
    <td align="center"><img src="galeria/garra_solenoide.jpg" width="240" alt="Garra con solenoide"><br><b>Garra con solenoide</b></td>
    <td align="center"><img src="galeria/botonera.jpg" width="240" alt="Botonera de operación"><br><b>Botonera de operación</b></td>
  </tr>
</table>

| # | Componente | Modelo | Datos principales | Función |
|---|---|---|---|---|
| 1 | Estructura mecánica | XK-JS1-1 | Metálica, guías lineales | Convierte el giro de los motores en desplazamiento X, Y, Z |
| 2 | PLC | Siemens S7-200 CPU 224 | 14 DI / 10 DO a 24 V DC, RS-485 (PPI), PTO hasta 20 kHz | Lógica secuencial, trenes de pulsos y mando de relés |
| 3 | Fuente | Conmutada industrial | 220 V AC → 24 V y 5 V DC | Alimentación del PLC, sensores y control |
| 4 | Disyuntor | DZ47LE-63 | 16 A, 230-400 V, fuga 30 mA, curva C | Protección general |
| 5 | Drivers | 2M542 (X, Y) · 2M530 (Z) | 20-50 V / 1.0-4.2 A · 18-50 V / 0.5-3.0 A | Entradas PUL, DIR, ENA optoacopladas; microstepping |
| 6 | Motores X, Y | NEMA 23 · 57J1854-828 | 24-48 V DC, 2.8 A, 1.8°/paso | Movimiento de los ejes X e Y |
| 7 | Motor Z | NEMA 17 · 42J1848-604 | 1.2 A, 200 pasos/rev | Movimiento vertical |
| 8 | Relés | Omron MY2NJ | DPDT, bobina 24 V DC, 5 A | K1, K2 conmutan pulsos X/Y; K3 acciona la garra |
| 9 | Finales de carrera | M102-011 | NO/NC, 5 A a 250 V AC | Homing y límites de X e Y |
| 10 | Sensor inductivo | LJ12A3-4-Z/BX | NPN NA, 6-36 V DC, 4 mm, IP67 | Homing del eje Z |
| 11 | Garra | Solenoide | 24 V DC, ON/OFF | Abrir y cerrar la pinza |
| 12 | Botonera | — | Start, Stop, Reset, S1-S7, Manual/Auto (QA), general (QS) | Interfaz del operador |

Hojas de datos y manuales: [`planta/datasheets`](planta/datasheets) · [`planta/manuales`](planta/manuales) · todas las fotos en [`galeria`](galeria).

## Mapa de entradas y salidas

Según el vector multifase medido con multímetro (Informe 1, II-2026).

| Señal | Dirección PLC | Elemento | Tipo |
|---|---|---|---|
| Finales de carrera X/Y (LS1-LS4) | `I0.0` - `I0.3` | M102-011 | Digital NPN, 24 V |
| Botonera (QA, Reset, Start, Stop, S1-S7) | `I0.4` - `I1.5` | Panel frontal | Digital, 24 V |
| Sensor inductivo Z | Por confirmar | LJ12A3-4-Z/BX | Digital NPN, 6-36 V |
| Pulsos eje X / Y / Z | `Q0.5` / `Q0.6` / `Q0.0` | Drivers 2M542, 2M530 | Tren de pulsos |
| Dirección eje X / Y / Z | `Q0.3` / `Q0.4` / `Q0.2` | Drivers 2M542, 2M530 | Digital |
| Garra | `Q0.7` | Relé K3 → solenoide | Digital, 24 V |

> En la verificación se encontró un desfase de 1 bit en `I0.0`-`I0.3` respecto a la tabla 2-1 del manual heredado. `Q0.7` (garra) es la única señal validada por completo contra el manual.

> **Por confirmar (II-2026).** La CPU 224 solo genera trenes de pulsos por hardware en `Q0.0` y `Q0.1`. Según la tabla 2-1 del manual y el Informe Lab 2, `Q0.1` es un PTO **compartido** por X e Y, y `Q0.5` / `Q0.6` accionan los relés K1 / K2, independientes, que llevan esos pulsos a cada driver. X e Y **sí pueden moverse a la vez** (cada uno con su DIR), pero mientras van juntos reciben los mismos pulsos a la misma frecuencia: avanzan a la misma velocidad y el de menor recorrido se detiene abriendo su relé. El manual asigna además `I0.0` al sensor inductivo e `I0.1`-`I0.4` a los finales de carrera.

## Cinemática y modelo 3D

<p align="center">
  <img src="documentos/desarrollo/fuentes/modelo-3d/informe/figuras/modelo_3d_lateral.png" width="640" alt="Modelo 3D articulado del brazo, vista lateral"><br>
  <sub>Modelo 3D articulado con las piezas del modelo de Inventor del equipo (<code>planta/modelo-3d/inventor/</code>), generado con <code>planta/modelo-3d/generar_modelo.js</code>.</sub>
</p>

El brazo **no es cartesiano**:

- El **carro X** (husillo inferior) desliza todo el bastidor de husillos a través del bloque fijo a la columna, y con eso traslada el brazo en dirección radial.
- El **carro Y** (husillo superior) mueve un bloque que, mediante la biela 12, hace girar el brazo 9 (mecanismo biela-manivela). La garra se mueve sobre un arco.
- La varilla 13 y los postes 14 orientan la pinza. Los postes miden distinto (56 y 63,5 mm) a propósito: no es un paralelogramo y la pinza se inclina entre 0,2° y 13,3°.

En el plano del brazo la movilidad es 2 (Grübler: 7 eslabones, 8 pares). Con el giro de la base y la garra suman 4 GDL.

| | |
|---|---|
| Directa | $r = u_{50} + s_X + u_A + L_9\cos\varphi + d_g\cos\gamma$, $z = h_A + L_9\sin\varphi + d_g\sin\gamma$, con $\varphi(s_Y)$ y $\gamma(\varphi)$ de los dos lazos; $(X, Y) = r(\cos\theta, \sin\theta)$ |
| Inversa | $\varphi$ por bisección y el resto analítico. Una solución válida por cada $\theta$, con aviso si la posición es inalcanzable |
| Espacio de trabajo | $r$ de 399 a 667 mm, $z$ de 61 a 518 mm, $\theta$ ±175°. Sin singularidades |
| Resolución | 0.005 mm/pulso (X, Y; drivers JMC 2M542-N a 1000 pulsos/rev) y 190,3 pulsos/° en la base (0,00526 °/pulso, medido con transportador) |

Las cotas del mecanismo vienen del modelo de Inventor del equipo (la cinemática reproduce su ensamble con 0,4 mm de error) y se corroboraron en la planta: husillo de 5 mm/rev (200 pulsos/mm), base con 190,3 pulsos/° (reducción efectiva 68,5:1) y finales de carrera a 170 mm de recorrido en cada carro.

- Desarrollo completo: [informe de cinemática y modelo 3D](planta/modelo-3d/informe/informe_cinematica_modelo_3d.pdf).
- Ecuaciones resumidas: [cinematica_y_modelo_3d.md](documentos/desarrollo/notas/cinematica_y_modelo_3d.md).
- Medidas: [levantamiento](documentos/desarrollo/fuentes/modelo-3d/levantamiento/levantamiento_medidas.md).

En la [página](https://brazo-4gdl.pages.dev/#modelo3d) el modelo se controla desde el navegador:

- Control articular y cartesiano (cinemática inversa con trayectoria interpolada).
- Homing simulado y telemetría de pulsos y E/S.
- Secuencias pick & place exportables a CSV de pulsos para el PLC.
- Interfaz `web/js/conexion-plc.js` preparada para el middleware.

## Arquitectura de control

```mermaid
flowchart LR
    OP([Operador<br>botonera]) -->|"r(t)"| PLC[PLC S7-200<br>CPU 224]
    PLC -->|"PUL + DIR<br>Q0.5 Q0.6 Q0.3 Q0.4"| DXY[Driver 2M542<br>ejes X, Y]
    PLC -->|"PUL + DIR<br>Q0.0 Q0.2"| DZ[Driver 2M530<br>eje Z]
    PLC -->|"Q0.7 · K3"| SOL[Solenoide<br>garra]
    DXY --> MXY[NEMA 23<br>X, Y]
    DZ --> MZ[NEMA 17<br>Z]
    MXY --> BR[(Brazo 4 GDL<br>posición y)]
    MZ --> BR
    SOL --> BR
    D[/"Perturbaciones d(t)<br>fricción · carga · pérdida de pasos"/] -.-> BR
    BR -.->|"Finales de carrera<br>I0.0-I0.3"| PLC
    BR -.->|"Sensor inductivo Z"| PLC
```

<p align="center">
  <img src="documentos/documentacion/manuales_inversa/diagrama_bloques_fenomenologico.png" width="720" alt="Diagrama de bloques fenomenológico"><br>
  <sub>Diagrama de bloques fenomenológico: lazo abierto con supervisión discreta.</sub>
</p>

### Clasificación de variables

| Tipo | Variable | Descripción |
|---|---|---|
| **MV** | Tren de pulsos por eje (`Np`, `fp`) | `Q0.5` (X), `Q0.6` (Y), `Q0.0` (Z). Define el desplazamiento por conteo de pasos |
| **MV** | Dirección (DIR) | `Q0.3` (X), `Q0.4` (Y), `Q0.2` (Z). Sentido de giro |
| **MV** | Garra ON/OFF (`yG`) | `Q0.7`, 24 V. Activa el solenoide |
| **PV** | Posición estimada por eje (`q_est`) | No medible directamente: `q0 + Np·Δq` |
| **PV** | Estado de la garra | Inferido del nivel de `Q0.7` |
| **PV discreta** | Homing (`sFC`, `sIND`) | Finales de carrera y sensor inductivo; solo indican puntos fijos |
| **DV** | Fricción, carga en la garra, holguras, pérdida de pasos | No medibles; separan `q_real` de `q_est` |

## Arquitectura de datos

Propuesta cliente-servidor de 3 capas (ETN-1000). La posición almacenada es la estimada por conteo de pulsos, no una medición.

```mermaid
flowchart LR
    subgraph C1 [Capa de campo y control]
        S[Sensores y botonera] --> P[PLC S7-200<br>control y conteo]
    end
    subgraph C2 [Capa de aplicación]
        M[Middleware<br>adquisición, validación,<br>marca de tiempo] <--> UI[Interfaz de usuario<br>ciclos, estados, alarmas]
    end
    subgraph C3 [Capa de datos]
        DB[(Base de datos relacional<br>ciclos · comandos · E/S ·<br>posiciones estimadas · alertas)]
    end
    P <-->|red industrial| M
    M -->|INSERT · ACID| DB
    DB -->|históricos| UI
```

El modelo entidad-relación preliminar está en [`documentos/database/modelo`](documentos/database/modelo), y los mockups de la interfaz local en [`documentos/database`](documentos/database).

## Avance por semestre

### II-2026

Cada laboratorio tiene su carpeta en [`documentos/laboratorios/`](documentos/laboratorios) con el **informe completo** y el índice de los entregables que pide su guía. La carpeta del semestre contiene solo entregables; las fuentes y el material de trabajo están en [`documentos/desarrollo/`](documentos/desarrollo).

| Lab | Tema | Informe |
|---|---|---|
| [Guía 1](documentos/guias/guia_laboratorio_1.pdf) | Auditoría Kaizen y levantamiento de requerimientos | [Informe 1](documentos/laboratorios/lab01_auditoria/informe_lab01.pdf) |
| [Guía 2](documentos/guias/guia_laboratorio_2.pdf) | Planos v2.0 (ISA-5.1 / IEC 60617) y mockups | [Informe 2](documentos/laboratorios/lab02_planos_e_interfaces/informe_lab02.pdf) |
| [Guía 3](documentos/guias/guia_laboratorio_3.pdf) | Git/GitHub y modelo relacional (cierre de la fase 1) | [Informe 3](documentos/laboratorios/lab03_git_y_modelo_er/informe_lab03.pdf) · [Cierre de la fase 1](documentos/laboratorios/lab03_git_y_modelo_er/informe_cierre_fase1.pdf) |
| [Guía 4](documentos/guias/guia_laboratorio_4.pdf) | Identificación, espacio de estados y base física | [Informe 4](documentos/laboratorios/lab04_identificacion_y_ddl/informe_lab04.pdf) |
| [Guía 5](documentos/guias/guia_laboratorio_5.pdf) | Gemelo digital, discretización y triggers (cierre de la fase 2) | [Informe 5](documentos/laboratorios/lab05_gemelo_y_triggers/informe_lab05.pdf) |
| [Guía 6](documentos/guias/guia_laboratorio_6.pdf) | Control discreto y middleware | [Informe 6](documentos/laboratorios/lab06_control_discreto_y_middleware/informe_lab06.pdf) |
| [Guía 7](documentos/guias/guia_laboratorio_7.pdf) | LQR, dashboard y roles | [Informe 7](documentos/laboratorios/lab07_lqr_dashboard_y_rbac/informe_lab07.pdf) |
| [Guía 8](documentos/guias/guia_laboratorio_8.pdf) | Modbus, API REST y cierre | [Informe 8](documentos/laboratorios/lab08_modbus_api_y_cierre/informe_lab08.pdf) |

**Todo el proyecto en un solo documento:** [informe integral](documentos/informe_integral_brazo_4gdl.pdf) (planta, modelado, control, gemelo digital, validación y gestión).

Documentos de apoyo: [manual técnico](programas/gemelo-digital/manual/manual_tecnico.pdf), [base de datos](documentos/database/documentacion/base_datos_brazo.pdf), [cinemática y modelo 3D](planta/modelo-3d/informe/informe_cinematica_modelo_3d.pdf), [planos v2.0](documentos/documentacion/planos_isa).

**Discrepancias Kaizen** encontradas entre el plano histórico y la planta real:

1. Pines de E/S del PLC activos que el plano no dibuja.
2. Conexión del solenoide de la garra (K3) dibujada de forma incorrecta.
3. Pin DIR+ del driver 2M542 del eje X no aparece en el plano.
4. Pin DIR+ del driver 2M542 del eje Y no aparece en el plano.
5. Desfase de 1 bit en las direcciones de los finales de carrera `I0.0`-`I0.3`.
6. El diseño no documenta la ausencia de encoders: el sistema opera en lazo abierto.

En el mantenimiento preventivo se resoldaron conexiones de los finales de carrera, se protegieron con termocontraíble y se aseguraron las borneras. Las pruebas funcionales posteriores fueron correctas.

### I-2026

| Laboratorio | Tema |
|---|---|
| [Informe 1](repositorio/2026_I/informes/informe_1_identificacion_de_variables.pdf) | Identificación de variables y sistemas del brazo |
| [Informe 2](repositorio/2026_I/informes/informe_2_simbologia_pid_y_esquemas.pdf) | Simbología P&ID (ISA S5.1) y esquemas eléctricos (IEC 60617). Planos en [`repositorio/2026_I/planos`](repositorio/2026_I/planos) |

## Estructura del repositorio

La estructura sigue el menú de la [página](https://brazo-4gdl.pages.dev/): Inicio · Planta · Documentos · Programas · Galería · Repositorio · Equipo · Versiones.

```
├── planta/                   Descripción general y modelo 3D (no depende del semestre)
│   ├── componentes/          Fotos de componentes (I-2026)
│   ├── datasheets/           PLC, drivers, sensores, finales de carrera, relés
│   ├── manuales/             Manual XK-JS1-1, Ladder (KOP) y MAP_SERV de Siemens
│   ├── normativas/           ISA S5.1 e IEC 60617
│   └── modelo-3d/            Modelo 3D (.glb), su generador, Inventor, cinematica/ e informe/
│
├── documentos/               Gestión en curso (II-2026), organizada según las guías
│   ├── guias/                guías 1 a 8 del docente
│   ├── laboratorios/         lab01 ... lab08: informe, entregables y resultados de cada guía
│   ├── documentacion/        planos_isa/ (P&ID y eléctrico) · manuales_inversa/ (auditoría)
│   ├── database/             scripts/ (SQL) · modelo/ · mockups/ · documentacion/
│   ├── presentaciones/       diapositivas de las defensas
│   ├── plantillas/           plantilla LaTeX de informes
│   └── desarrollo/           fuentes LaTeX y seguimiento (no se publica en la página)
│
├── programas/
│   ├── plc/                  Proyecto Micro/WIN, librería MAP_SERV e ingenieria-inversa/ (programa original)
│   └── gemelo-digital/       app (middleware Python, API, dashboard, Modbus), programa del PLC y manuales
│
├── galeria/                  Fotos reales de cada componente de la planta
├── repositorio/              Semestres pasados
│   └── 2026_I/               informes/ · planos/electrico · planos/pid (sin modificar)
├── equipo/                   Integrantes y roles
├── versiones/                Cómo se trabaja con ramas, pull requests y merges
│
├── config/                   Títulos, descripciones, semestres, equipo, videos y avance de los laboratorios
├── scripts/build-catalog.js  Genera el catálogo de la página
├── scripts/build-busqueda.js Genera el índice del buscador (texto de los PDF y del código, en web/busqueda/)
├── web/                      Estilos, código e imágenes de la página
│                             (js/cinematica.js: cinemática y parámetros del brazo)
├── index.html                Página principal
└── .github/workflows/        Publicación alternativa en GitHub Pages
```

## Cómo subir archivos

La guía completa está en **[CONTRIBUTING.md](CONTRIBUTING.md)**. En resumen:

1. Lo de este semestre va en `documentos/<carpeta>/` (programas en `programas/`). Lo que es del brazo en general va en `planta/`; las fotos, en `galeria/`.
2. Nombres **sin tildes, sin ñ y sin espacios**: `informe_2_modelado.pdf`, `eje_z_homing.awl`.
3. En GitHub: entrar a la carpeta → **Add file → Upload files** → commit en `main`. La página se actualiza sola en uno o dos minutos.
4. Para darle título y descripción en la página, agregarlo en [`config/archivos.json`](config/archivos.json).
5. Los videos van a YouTube (no listados), y el enlace en [`config/videos.json`](config/videos.json).

## Página web

**https://brazo-4gdl.pages.dev/**

Está alojada en **Cloudflare Pages** (gratis), en el proyecto `brazo-4gdl`. La app del gemelo digital usa además la copia publicada en https://brazo-4gdl-gemelo-digital.pages.dev/ para el acceso remoto. En cada push a `main`, Cloudflare clona el repositorio, ejecuta `node scripts/build-catalog.js` (que recorre `planta/`, `documentos/`, `programas/`, `galeria/` y `repositorio/` y genera el catálogo; carpeta de salida `/`) y publica el sitio en uno o dos minutos. El estado de cada despliegue aparece junto al commit en GitHub. El workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) queda como alternativa para publicar en GitHub Pages. La página muestra la ficha técnica con fotos, los documentos por subsistema, semestre y categoría, los programas, una galería y un explorador de carpetas. PDF, imágenes, Markdown y código se abren ahí mismo. El **buscador** (lupa de la cabecera o tecla `/`) busca en los títulos y dentro del texto de los PDF, los informes y el código, y abre cada documento en la página donde aparece la palabra; su índice (`web/busqueda/indice.js`) se regenera con `node scripts/build-busqueda.js` (necesita `pdftotext`, del paquete poppler-utils).

> Cloudflare no publica archivos de más de 25 MB: si se sube uno, la página lo descarga directamente desde GitHub.

Para verla en tu computadora:

```bash
node scripts/build-catalog.js && node scripts/build-busqueda.js && python3 -m http.server 8044
```

## Equipo

**Docente:** Ing. Jorge Antonio Nava Amador · **Auxiliares de docencia:** Limber Ajnota, Fabián Plata, Franz Choque

| Gestión | Equipo | Integrantes |
|---|---|---|
| II-2026 | Control (ETN-902 / ETN-1034) | Gabriel Andres Gomez Calla · Jose Lenin Mamani Choque · Miguel Alejandro Lima Huarachi · Román Abner Machicado Arequipa |
| II-2026 | Cómputo (ETN-1000) | Miguel Alejandro Lima Huarachi · Marco Eduardo Chura Rondo |
| I-2026 | Control (ETN-902 / ETN-1034) | Jorge Alex Arriata Paco · Gabriel Andres Gomez Calla · Domingo Fabio Layme Patzi |

---

<div align="center"><sub>Universidad Mayor de San Andrés · Facultad de Ingeniería · Carrera de Ingeniería Electrónica · La Paz, Bolivia</sub></div>
